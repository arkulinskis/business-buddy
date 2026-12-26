"""French and Spanish texts: which English lines still have no translation, and which dictionary lines nobody uses.

    python tools/i18n.py            summary per language (tools/check.py runs this: a missing line is a failure)
    python tools/i18n.py --list fr  every missing English line, one JSON string per line
    python tools/i18n.py --unused   dictionary lines that no longer match an English text

The keys come from three places: the templates of the translated pages (lang.FULL) with the items they use; t("...") and
shell("...") in the Python; and the rule modules, run over every kind of business, borough and answer with a dictionary
that writes down what it is asked for. A page that isn't in lang.FULL stays English as a whole, with a line that says so."""
import ast
import html.parser
import importlib
import itertools
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
C = ROOT / "client_code"
sys.path.insert(0, str(ROOT))
PAGES = {"landing": "Landing", "auth": "Auth", "path": "Path", "here": "Here", "letters": "Letters", "dates": "Dates", "home": "Home", "sources": "Sources",
         "desk": "Desk", "cash": "Cash", "poster": "Poster", "stories": "Stories"}
ITEMS = {"landing": ["FeeRow", "CatTile", "Chip"], "path": ["PathStep", "ReadyLink", "FeeRow", "Question"], "here": ["LeaseItem", "SayRow", "FactRow"], "letters": ["LetterPick", "FieldRow"],
         "dates": ["DateRow"], "home": ["PlanCard", "SideLink", "DateRow", "ReadyLink"], "sources": ["SourceRow"], "desk": ["HelpRow", "PartnerCard"], "cash": ["NumField"], "stories": ["StoryCard"]}
CONSTS = {"PLACES", "NAMES", "SALES", "PREP", "EXTRAS", "FIELDS", "SCENARIOS", "KINDS", "PAPERS", "HELP", "WORDS", "HEADINGS"}
# whole sentences of the lifetime offer (Dialogs/LifetimeOffer, lifetime.py: kit files without lang.t; bb-i18n.js swaps the finished text)
OFFER = ["Business Buddy: lifetime access", "$19 once", "This letter is part of lifetime access.", "What you unlock", "Free for everyone", "Not now", "Get lifetime access",
         "Sign in to buy", "Thank you! Lifetime access is on.", "No payment was taken."]
SERVER = ["Community.py", "Accounts.py"]
SKIP = re.compile(r"^(EN|FR|ES|Business Buddy|PlanPlate|YouTube|\d+:\d+|[^A-Za-z]*|planplate\.com|arkvital\.com|addanapp\.com|https?://.*|BB-X+|1234 rue Wellington|Promo|Fermé|you@example\.com|Futurpreneur|Evol|PME MTL|SR|Ouvert|Bonjour(, %s)?!|This letter|(?!or$|slow$)[a-z_]+)$")


class Texts(html.parser.HTMLParser):
    VOID = {"input", "br", "img", "hr", "path", "rect", "meta", "link"}

    def __init__(self):
        super().__init__()
        self.out, self.stack = set(), []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        off = bool(self.stack and self.stack[-1][1]) or "data-en" in d or tag in ("style", "script") or "admin" in (d.get("anvil:name") or "") or (d.get("anvil:name") == "slot_part")
        if not off:
            for k in ("placeholder", "aria-label", "title", "alt", "prop:text", "prop:placeholder", "prop:tooltip"):
                if d.get(k):
                    self.out.add(d[k])
        if tag not in self.VOID:
            self.stack.append((tag, off))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        while self.stack:
            if self.stack.pop()[0] == tag:
                break

    def handle_data(self, data):
        v = " ".join(data.split())
        if v and not (self.stack and self.stack[-1][1]):
            self.out.add(v)


def template(path):
    raw = path.read_text(encoding="utf-8")
    if raw.startswith("---"):
        raw = raw.split("---", 2)[2]
    p = Texts()
    p.feed(re.sub(r"<!--.*?-->", "", raw, flags=re.S))
    return p.out


def python_keys(path):
    out = set()
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if name in ("t", "shell"):
                for a in n.args[:1]:
                    out |= {c.value for c in ast.walk(a) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
        if isinstance(n, ast.comprehension) and isinstance(n.iter, (ast.Tuple, ast.List)):
            out |= {c.value for c in ast.walk(n.iter) if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value[:1].isupper()}
    # sentences kept in tuples or shown without lang.t (error lines): any capitalised literal on a translated page counts
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
    if "Pages" in path.parts:
        out |= {c.value for c in ast.walk(tree) if isinstance(c, ast.Constant) and isinstance(c.value, str) and id(c) not in docs and re.match(r"[A-Z][a-z]+[^,]*$", c.value)}
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id in CONSTS for x in n.targets):
            out |= {c.value for c in ast.walk(n.value) if isinstance(c, ast.Constant) and isinstance(c.value, str) and re.search(r"[A-Z].|\d to", c.value)}
    return out


class Recorder(dict):
    def get(self, k, default=None):
        self[k] = k
        return k


def rule_keys():
    """Everything the rule modules say, over every business type, borough and answer."""
    sys.path.insert(0, str(ROOT / "tools" / "testing"))
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        T = importlib.import_module("test_rules")
    lang, O, P, D, K = T.lang, T.O, T.P, T.D, T.K
    lease, letters = importlib.import_module("bbr.lease_rules"), importlib.import_module("bbr.letters_rules")
    rec = Recorder()
    lang._s.update(chosen="fr", page="fr", dict=rec)
    import subprocess
    kb = json.loads(subprocess.run(["node", "-e", "global.window=global;global.document=undefined;try{require(process.argv[1])}catch(e){};const B=global.BB;console.log(JSON.stringify({permits:B.permits,guides:B.guides.map(g=>({slug:g.slug,name:g.name,permits:g.permits})),categories:B.categories}))",
                                    str(ROOT / "theme" / "assets" / "bb.js")], capture_output=True, encoding="utf-8").stdout)
    try:
        for g in kb["guides"]:
            rec.get(g["name"])
            for b in [""] + [x["c"] for x in O.BOROUGHS]:
                for place, flag in itertools.product(("premises", "home", "away"), (False, True)):
                    for name, sales, prep in (("own", "low", "general"), ("other", "high", "hold"), ("inc", "unsure", "buffet"), ("partners", "low", "general")):
                        f = {"type": g["slug"], "borough": b, "place": place, "name": name, "sales": sales, "prep": prep}
                        f.update({k: flag for k in ("renovate", "sign", "alcohol", "terrace", "hire")})
                        P.build(f, g["permits"], "2026-12-26", kb["permits"])
                        if name == "own":
                            P.build(f, g["permits"], "2027-01-02", kb["permits"])
        for c in kb["categories"]:
            rec.get(c["name"])
        for sid in O.all_ids():
            rec.get(O.source(sid)["title"])
        for name in ("own", "other", "inc", "partners"):
            for gst in ("none", "annual", "quarterly", "monthly"):
                for hire in (False, True):
                    f = {"name": name, "start": "2026-01-10", "reg_year": "2024", "year_end": "08-31", "gst": gst, "hire": hire, "hire_start": "2027-01-05" if hire else "", "instalments": True, "mapaq": "2027-02-01", "racj": "2027-02-01", "lease": "2027-02-01"}
                    D.build(f, "2026-12-26")
                    D.missing({"hire": True})
        qs = lease.questions()
        for g in ("", "cafe", "bakery", "barber-shop", "depanneur"):
            for b in [""] + [x["name"] for x in O.BOROUGHS]:
                for i in range(max(len(q[2]) for q in qs) + 1):
                    a = {"type": g, "borough": b, "address": "1 rue X"}
                    if i:
                        a.update({q[0]: q[2][min(i, len(q[2])) - 1][0] for q in qs})
                    lease.evaluate(a)
                    lease.script(a)
        for q in qs:   # each answer on its own, so no sentence hides behind another
            for o in q[2]:
                lease.evaluate({q[0]: o[0]})
                rest = {r[0]: r[2][0][0] for r in qs}
                rest[q[0]] = o[0]
                lease.evaluate(rest)
        L = letters.FREE + _paid()
        for x in L:
            for v in [x["title"], x["to"], x["when"]] + x["says"]:
                rec.get(v)
        for v in letters.FIELDS.values():
            rec.get(v[0])
        for n in ast.walk(ast.parse((C / "deadlines.py").read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "add":   # every date's title, whatever today is
                rec.update({a.value: a.value for a in n.args[2:3] if isinstance(a, ast.Constant)})
    finally:
        lang._s.update(chosen="en", page="en", dict={})
    return set(rec), kb


def _paid():
    ns = {}
    tree = ast.parse((ROOT / "server_code" / "letters_data.py").read_text(encoding="utf-8"))
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.List):
            ns[n.targets[0].id] = ast.literal_eval(n.value)
    return max(ns.values(), key=len)


def server_keys():
    out = set()
    for f in SERVER:
        for n in ast.walk(ast.parse((ROOT / "server_code" / f).read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "fail" and n.args and isinstance(n.args[0], ast.Constant):
                out.add(n.args[0].value)
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("PERMISSION", "KINDS", "SETUP"):
                out |= {c.value for c in ast.walk(n.value) if isinstance(c, ast.Constant) and c.value[:1].isupper()}
    return out


def full():
    ns = {}
    exec((C / "lang.py").read_text(encoding="utf-8"), ns)
    return ns["FULL"]


def keys(code, rules):
    out = set(rules)
    pages = full()[code]
    for p in pages:
        out |= template(C / "Pages" / PAGES[p] / "form_template.html") | python_keys(C / "Pages" / PAGES[p] / "__init__.py")
        for i in ITEMS.get(p, []):
            out |= template(C / "Items" / i / "form_template.html") | python_keys(C / "Items" / i / "__init__.py")
    out |= set(OFFER) | template(C / "Layouts" / "Shell" / "form_template.html") | python_keys(C / "Layouts" / "Shell" / "__init__.py") | server_keys()
    router = ast.parse((C / "router.py").read_text(encoding="utf-8"))
    for n in router.body:
        if isinstance(n, ast.Assign) and n.targets[0].id == "PAGES":
            out |= {v.elts[1].value for k, v in zip(n.value.keys, n.value.values) if k.value in pages}
        if isinstance(n, ast.Assign) and n.targets[0].id == "NAV":
            out |= {e.elts[1].value for e in n.value.elts}
    return {k for k in (" ".join(x.split()) if not re.search(r"^\s|\s$", x) else x for x in out) if k.strip() and not SKIP.match(k.strip()) and re.search("[A-Za-z]{2}", k)}


def dictionary(code):
    raw = (ROOT / "theme" / "assets" / ("bb-%s.js" % code)).read_text(encoding="utf-8")
    m = re.search(r"window\.BBL\.dict = (\{.*\});", raw, re.S)
    return json.loads(m.group(1)) if m else {}


def main():
    rules, _ = rule_keys()
    bad = 0
    for code in ("fr", "es"):
        need, have = keys(code, rules), dictionary(code)
        miss = sorted(need - set(have))
        holes = [k for k in have if sorted(re.findall(r"%(?:\.\d)?[sd]", k)) != sorted(re.findall(r"%(?:\.\d)?[sd]", have[k])) or re.search("[\u2013\u2014]", have[k].replace("Neiges\u2013Notre", ""))]
        bad += len(miss) + len(holes)
        if "--list" in sys.argv and sys.argv[-1] == code:
            sys.stdout.buffer.write("\n".join(json.dumps(k, ensure_ascii=False) for k in miss).encode("utf-8") + b"\n")
            return
        if "--unused" in sys.argv:
            sys.stdout.buffer.write((code + "\n" + "\n".join(sorted(set(have) - need)) + "\n").encode("utf-8"))
            continue
        if "--list" not in sys.argv:
            print("%s: %d lines, %d missing, %d with a wrong %%s or a dash%s" % (code, len(need), len(miss), len(holes), (" e.g. " + ascii((miss + holes)[:3])) if miss or holes else ""))
    if "--list" not in sys.argv and "--unused" not in sys.argv:
        print("i18n: ALL OK" if not bad else "i18n: %d TO FIX" % bad)
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

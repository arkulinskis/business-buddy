"""The reader's language: English, French or Spanish (theme/assets/bb-i18n.js keeps the choice and loads the dictionary).

    lang.t("Text")        the text in the page's language; English text is the key, so a missing line shows as English
    lang.t("Fee: %s") % x  templates are translated first, then filled in
    lang.code()           "en" | "fr" | "es": the language THIS page is shown in ("en" on pages not translated yet)
    lang.money(n)         $1,234.50 or, in French, 1 234,50 $;  lang.date("2027-04-30") a full date in that language

FULL lists the pages that are translated from top to bottom. Every other page keeps its English body, marked lang="en",
with a visible line that says so (Layouts/Shell); the menus and footer around it still follow the choice.
Pure Python apart from set_dict (startup.py feeds it), so the rule modules that use it run in plain unit tests."""

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
}
SHORT = {"en": [m[:3] for m in MONTHS["en"]], "es": [m[:3] for m in MONTHS["es"]],
         "fr": ["janv", "févr", "mars", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc"]}
NAMES = {"en": "English", "fr": "Français", "es": "Español"}
_CORE = ["landing", "auth", "path", "here", "letters", "dates", "home", "sources", "desk"]
FULL = {"fr": _CORE + ["cash", "poster", "stories"], "es": _CORE}
_s: dict = {"chosen": "en", "page": "en", "dict": {}}


def set_dict(code, entries):
    _s["chosen"] = code if code in NAMES else "en"
    _s["dict"] = entries or {}
    _s["page"] = _s["chosen"]


def chosen():
    return _s["chosen"]


def code():
    return _s["page"]


def for_page(name):
    """Called by the router before a page is built. Returns True when this page is shown in the chosen language."""
    full = _s["chosen"] == "en" or name in FULL.get(_s["chosen"], [])
    _s["page"] = _s["chosen"] if full else "en"
    return full


def t(text):
    if _s["page"] == "en" or not text:
        return text
    return _s["dict"].get(text) or text


def shell(text):
    """For the frame around the page (menus, footer, toasts from it): always the chosen language."""
    return text if _s["chosen"] == "en" else (_s["dict"].get(text) or text)


def money(n, cents=None):
    n = float(n or 0)
    neg, n = n < 0, abs(n)
    if cents is None:
        cents = abs(n - round(n)) > 0.004
    s = "{:,.2f}".format(n) if cents else "{:,.0f}".format(n)
    if code() == "fr":
        s = s.replace(",", "\u00a0").replace(".", ",") + "\u00a0$"
        return ("-" if neg else "") + s
    return ("-$" if neg else "$") + s


def date(iso, year=True):
    """'2027-04-30' -> 'April 30, 2027' / '30 avril 2027' / '30 de abril de 2027'; '2026-10' -> 'October 2026'."""
    if not iso:
        return ""
    p = iso[:10].split("-")
    m = MONTHS[code()][int(p[1]) - 1]
    c = code()
    if len(p) < 3:
        return ("%s de %s" if c == "es" else "%s %s") % (m, p[0])
    d = int(p[2])
    if c == "fr":
        return "%s %s" % ("1er" if d == 1 else d, m) + (" " + p[0] if year else "")
    if c == "es":
        return "%d de %s" % (d, m) + (" de " + p[0] if year else "")
    return "%s %d" % (m, d) + (", " + p[0] if year else "")


def join(parts):
    """'a, b and c' in the page's language."""
    parts = [p for p in parts if p]
    if len(parts) < 2:
        return parts[0] if parts else ""
    word = {"en": " and ", "fr": " et ", "es": " y "}[code()]
    return ", ".join(parts[:-1]) + word + parts[-1]

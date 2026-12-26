import datetime

from anvil import *
from anvil.js import window

from ._anvil_designer import PathTemplate
from ... import bb, lang, mine, official, path_rules, router, state

t = lang.t
PLACES = [["premises", "A shop, studio or office", "store"], ["home", "At home", "home"], ["away", "At my customers' or online only", "laptop"]]
NAMES = [["own", "My own first and last name"], ["other", "Another name"], ["partners", "Two or more partners"], ["inc", "A company (incorporated)"]]
SALES = [["low", "Under $30,000"], ["high", "Over $30,000"], ["unsure", "Not sure"]]
PREP = [["general", "I cook or prepare food"], ["hold", "I only keep food hot or cold"], ["buffet", "I run a buffet"]]
EXTRAS = [["renovate", "Building work", "hammer"], ["sign", "A sign", "store"], ["alcohol", "Alcohol", "cup"], ["terrace", "A terrace", "sun"], ["hire", "Employees", "users"]]


class Path(PathTemplate):
    """#path (anyone) and #path/<plan id> (members): the permits for one business in the order they can really be asked for,
    with the fee, the time, the papers and the official page of that borough. Rules: client_code/path_rules.py; facts and
    check dates: client_code/official.py. Ticks are the plan's own checklist ticks. The shopfront shows what is still shut."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        plan_id = args[0] if args and args[0] != "new" else ("" if args else mine.newest_id())
        self.sheet = mine.Sheet("path", plan_id)
        plan = self.sheet.plan
        f = dict(self.sheet.data)
        if plan:
            f["type"] = plan["guide"]
            f.setdefault("borough", plan.get("area") or "")
            f.setdefault("hire", bool(plan.get("hiring")))
        elif not f.get("type"):
            f["type"] = "cafe"
        self.checks = state.call_quiet("source_checks") or {}
        self.answers = f
        self.today = datetime.date.today().isoformat()
        self.type_box.items = [(t(g["name"]), g["slug"]) for g in bb.DATA["guides"]]
        self.type_box.selected_value = f["type"] if bb.guide_info(f["type"]) else "cafe"
        self.type_field.visible = not plan
        n = self.dom_nodes
        n["plan_name"].textContent = plan["title"] if plan else ""
        self.plan_line.visible = bool(plan)
        self.picker_field.visible = mine.plan_picker(self.picker, "path", self.sheet)
        self.borough_box.items = [(b["name"], b["name"]) for b in official.BOROUGHS] + [(t("Another city on the island"), "-"), (t("I don't know yet"), "")]
        self.borough_box.selected_value = f.get("borough") if official.borough(f.get("borough")) else ("-" if f.get("borough") else "")
        self.save_note.visible = not plan
        self.guest_save.visible = not state.me()
        self.make_plan.visible = bool(state.me()) and not plan
        self.questions()
        self.draw(True)

    # ---- the questions (Items/Question asks this page: answers, answer)
    def _host_answers(self):
        f = path_rules.clean(self.answers)
        a = {k: f[k] for k in ("place", "name", "sales", "prep")}
        a["extras"] = [e[0] for e in EXTRAS if f[e[0]]]
        return a

    def questions(self):
        f = path_rules.clean(self.answers)
        self.view = Host(self)
        extras = [e for e in EXTRAS if not (e[0] == "alcohol" and f["type"] not in path_rules.FOOD) and not (e[0] == "terrace" and f["place"] != "premises")
                  and not (e[0] in ("renovate", "sign") and f["place"] == "away")]
        rows = [("place", False, "Where will you work?", PLACES), ("extras", True, "What else is part of it?", extras), ("name", False, "Which name will you use?", NAMES),
                ("sales", False, "Sales in the first year?", SALES)]
        if f["type"] in path_rules.FOOD:
            rows.insert(2, ("prep", False, "What will you do with food?", PREP))
        self.q_panel.items = [{"key": k, "multi": m, "label": t(label), "opts": [[o[0], t(o[1])] + o[2:] for o in opts], "host": self.view} for k, m, label, opts in rows]

    def set_answer(self, key, value):
        redo = key in ("place", "type")
        if key == "extras":
            self.answers[value] = not path_rules.clean(self.answers)[value]
        else:
            self.answers[key] = value
        self.sheet.save(path_rules.clean(self.answers))
        if redo:
            k = state.focus_key()
            self.questions()
            state.refocus(self.q_panel, k)
        self.draw(True)

    @handle("type_box", "change")
    def type_box_change(self, **event_args):
        self.set_answer("type", self.type_box.selected_value)

    @handle("borough_box", "change")
    def borough_box_change(self, **event_args):
        self.set_answer("borough", self.borough_box.selected_value or "")

    @handle("picker", "change")
    def picker_change(self, **event_args):
        mine.picked(self.picker, "path")

    # ---- the path
    def draw(self, steps=False):
        done = self.sheet.done()
        g = bb.guide(self.answers.get("type"))
        if steps:
            self.res = path_rules.build(self.answers, (g or {}).get("permits") or [], self.today, bb.DATA["permits"])
            st = path_rules.status(self.res["steps"], done)
            self.steps_panel.items = [{"s": s, "n": i + 1, "host": self, "st": st} for i, s in enumerate(self.res["steps"])]
        r = self.res
        st = path_rules.status(r["steps"], done)
        if not steps:
            rows: list = self.steps_panel.get_components()
            for row in rows:
                row.draw(st)
        n = self.dom_nodes
        names = {s["key"]: s["title"] for s in r["steps"]}
        n["count"].textContent = t("%d of %d steps done") % (len(st["done"]), len(r["steps"]))
        n["bar"].style.width = "%d%%" % int(round(100.0 * len(st["done"]) / max(1, len(r["steps"]))))
        self.ready_list.items = [{"text": names[k], "key": k, "host": self} for k in st["ready"]]
        self.ready_none.visible = not st["ready"]
        n["known"].textContent = lang.money(r["known"])
        n["unknown"].textContent = (t("Not counted, because the amount depends on your answers: %s.") % ", ".join(r["unknown"])) if r["unknown"] else ""
        b = r["borough"]
        n["city_note"].textContent = "" if b else t("Another city sets its own fees and rules: ask its town hall. The provincial steps stay the same.") if self.answers.get("borough") == "-" else t("Choose a borough: fees and rules change a lot from one to the next.")
        d = path_rules.door(r["steps"], done)
        n["door_word"].textContent = "Ouvert" if d["open"] else "Ferm\u00e9"
        n["door_word"].classList.toggle("is-open", d["open"])
        n["door_text"].textContent = t("Every paper this path asks for before opening is ticked.") if d["open"] else t("The door stays closed until these are ticked: %s.") % ", ".join(d["missing"])
        f = r["facts"]
        self.shop.set({"type": f["type"], "sign": d["sign"] and f["sign"], "permit": d["permit"], "food": d["food"], "wantsFood": f["type"] in path_rules.FOOD, "lights": d["lights"],
                       "terrace": d["terrace"], "open": d["open"]})
        self.next_tool.visible = f["type"] == "cafe" and d["open"] and not bb.store_get("planplate.hidden", False)
        kind, home = path_rules.kind_of(f), f["place"] == "home"
        self.cmp = (kind, home, b["c"] if b else "")
        if getattr(n["compare"], "open"):
            self._compare()

    def _compare(self):
        rows = path_rules.compare(self.cmp[0], self.cmp[1])
        top = rows[-1]["fee"]
        self.fees_panel.items = [dict(r, pct=100.0 * r["fee"] / top, on=r["c"] == self.cmp[2]) for r in rows]
        self.dom_nodes["cmp_text"].textContent = t("Occupancy permit for a restaurant or coffee shop") if self.cmp[0] == "resto" else (
            t("Occupancy permit for a business inside a home") if self.cmp[1] else t("Occupancy permit for a shop, studio or office"))

    def compare_toggle(self, event):
        if getattr(self.dom_nodes["compare"], "open"):
            self._compare()

    def tick(self, step, on):
        if self.sheet.tick(step["id"], on) and on:
            d = path_rules.door(self.res["steps"], self.sheet.done())
            if d["open"]:
                state.toast(t("Every paper is ready. You can open the door!"), "ok")
        self.draw()

    def is_done(self, step):
        return step["id"] in self.sheet.done()

    def show_step(self, key):
        rows: list = self.steps_panel.get_components()
        for row in rows:
            if row.item["s"]["key"] == key:
                row.show()
                return

    @handle("shop", "x_part")
    def shop_x_part(self, part, **event_args):
        keys = [s["key"] for s in self.res["steps"]]
        for k in {"sign": ["sign"], "permit": ["occupancy", "mapaq"], "lights": ["lease", "zoning"], "terrace": ["terrace"], "door": ["occupancy", "mapaq", "req"]}.get(part, []):
            if k in keys:
                self.show_step(k)
                return

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("make_plan", "click")
    def make_plan_click(self, **event_args):
        router.go("plan", "new", self.answers.get("type") or "cafe")

    def hide_planplate(self, event):
        bb.store_set("planplate.hidden", True)
        self.next_tool.visible = False


class Host:
    """What Items/Question needs: the answers now, and where a new one goes."""

    def __init__(self, page):
        self.page = page

    @property
    def answers(self):
        return self.page._host_answers()

    def answer(self, key, value):
        self.page.set_answer(key, value)

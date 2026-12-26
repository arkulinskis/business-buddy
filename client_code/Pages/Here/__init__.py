from anvil import *
from anvil.js import window

from ._anvil_designer import HereTemplate
from ... import bb, lang, lease_rules, official, state

t = lang.t
MAX = 3


class Here(HereTemplate):
    """#here (anyone; the old address #tools/lease still opens it): is this space safe to sign for? Up to three spaces side
    by side, the borough's own fees and limits, what to say at the counter in French, clauses for the lease.
    Rules: client_code/lease_rules.py. Answers stay in this browser ("here"; the old "lease" answers become space 1)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        kept = bb.store_get("here", None)
        spaces = (kept or {}).get("spaces") if isinstance(kept, dict) else None
        if not isinstance(spaces, list) or not spaces:
            old = bb.store_get("lease", None)
            spaces = [old if isinstance(old, dict) else {}]
        self.spaces = [s if isinstance(s, dict) else {} for s in spaces[:MAX]]
        self.i = min(len(self.spaces) - 1, int((kept or {}).get("i") or 0)) if isinstance(kept, dict) else 0
        self.type_box.items = [(t("Choose a business"), "")] + [(t(g["name"]), g["slug"]) for g in bb.DATA["guides"]]
        self.borough_box.items = [(t("Choose a borough"), "")] + [(b["name"], b["name"]) for b in official.BOROUGHS]
        state.set_control_attr(self.address, "maxlength", "120")
        state.set_control_attr(self.address, "autocomplete", "off")
        self.spaces_panel.add_event_handler("x-chip", self._pick_space)
        self.load()

    @property
    def answers(self):
        return self.spaces[self.i]

    def answer(self, key, value):
        self.answers[key] = value
        self.draw()

    def load(self):
        a = self.answers
        self.type_box.selected_value = a.get("type") if bb.guide_info(a.get("type")) else ""
        self.borough_box.selected_value = a.get("borough") if official.borough(a.get("borough")) else ""
        self.address.text = a.get("address") or ""
        self.q_panel.items = [{"key": k, "multi": False, "label": label, "opts": opts, "host": self} for k, label, opts in lease_rules.questions()]
        self.draw()

    def draw(self):
        bb.store_set("here", {"spaces": self.spaces, "i": self.i})
        a = self.answers
        r = lease_rules.evaluate(a)
        n = self.dom_nodes
        for v in ("red", "amber", "green", "none"):
            n["verdict"].classList.remove("ls-" + v)
        n["verdict"].classList.add("ls-" + (r["verdict"] or "none"))
        n["headline"].textContent, n["summary"].textContent = r["headline"], r["summary"]
        self.progress.text = t("%d of %d answered") % (r["answered"], r["total"])
        self.facts_part.visible = bool(r["facts"])
        n["facts_title"].textContent = a.get("borough") or ""
        self.facts_panel.items = [{"label": f[0], "text": f[1], "src": f[2]} for f in r["facts"]]
        self.ask_panel.items, self.lease_panel.items, self.order_panel.items = r["ask"], r["lease"], r["order"]
        self.ask_none.visible = not r["ask"]
        self.say_panel.items = lease_rules.script(a)
        n["print_address"].textContent = ", ".join([x for x in (a.get("address"), a.get("borough")) if x])
        words = {"red": t("Stop"), "amber": t("Check"), "green": t("OK")}
        chips = []
        for i, s in enumerate(self.spaces):
            v = lease_rules.evaluate(s)["verdict"]
            name = (s.get("address") or "").strip()[:28] or t("Space %d") % (i + 1)
            chips.append({"key": str(i), "label": name + ((": " + words[v]) if v else ""), "on": i == self.i, "group": "space"})
        self.spaces_panel.items = chips
        self.add_space.visible = len(self.spaces) < MAX

    def _pick_space(self, key, **event_args):
        self.i = int(key)
        self.load()
        state.refocus(self.spaces_panel, "space:" + key)

    @handle("add_space", "click")
    def add_space_click(self, **event_args):
        self.spaces.append({"type": self.answers.get("type")})
        self.i = len(self.spaces) - 1
        self.load()
        self.address.focus()

    @handle("type_box", "change")
    def type_box_change(self, **event_args):
        self.answer("type", self.type_box.selected_value)

    @handle("borough_box", "change")
    def borough_box_change(self, **event_args):
        self.answer("borough", self.borough_box.selected_value)

    @handle("address", "change")
    def address_change(self, **event_args):
        self.answer("address", (self.address.text or "")[:120])

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        if len(self.spaces) > 1:
            self.spaces.pop(self.i)
            self.i = 0
        else:
            self.spaces[0] = {}
            bb.store_set("lease", {})
        self.load()

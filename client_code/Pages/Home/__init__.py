import datetime

from anvil import *

from ._anvil_designer import HomeTemplate
from ... import bb, deadlines, lang, mine, path_rules, router, state

t = lang.t


class Home(HomeTemplate):
    """#home (Operate, members): the newest plan as a shopfront with what can be started today, every plan with its progress,
    the next real dates of that business, saved pages and what others read. Server: get_home."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me() or {}
        d: dict = state.call("get_home") or {}
        plans: list = d.get("plans") or []
        n = self.dom_nodes
        first = (me.get("name") or "").split(" ")[0]
        n["hello"].textContent = ("Bonjour, %s!" % first) if first else "Bonjour!"
        self.plan = plans[0] if plans else None
        self.ready_part.visible = bool(plans)
        self.start_part.visible = not plans
        self.plans_h.visible = self.another_link.visible = bool(plans)
        self.plans_panel.items = plans
        if self.plan:
            self._plan(self.plan)
        else:
            n["lead"].textContent = t("Pick the business you want to open. You get its permits in order, a checklist, a budget and your deadlines.")
            n["door_text"].textContent = t("Your shop goes here. The door opens when its papers are ready.")
            self.shop.set({"type": "cafe", "sign": False, "permit": False, "food": False, "wantsFood": False, "lights": False, "terrace": False, "open": False})
            n["dates_note"].textContent = t("Your tax and permit dates show here once you have a plan or fill in the deadlines page.")
        saved = []
        for s in d.get("saved") or []:
            it = bb.guide_info(s["slug"]) if s["kind"] == "guide" else bb.topic_info(s["slug"])
            if it:
                saved.append({"href": router.href(s["kind"], s["slug"]), "icon": it["icon"], "tile": "teal" if s["kind"] == "topic" else it.get("cat"), "label": t(it.get("name") or it.get("title"))})
        self.saved_panel.items = saved
        self.saved_part.visible = bool(saved)
        popular = []
        for p in d.get("popular") or []:
            g = bb.guide_info(p["slug"])
            if g and p["views"] > 1:   # real visits only: nothing is shown until there are some
                popular.append({"href": router.href("guide", g["slug"]), "icon": g["icon"], "tile": g["cat"], "label": t(g["name"]), "extra": t("%d reads") % p["views"]})
        self.popular_panel.items = popular
        self.popular_part.visible = bool(popular)

    def _plan(self, plan):
        n = self.dom_nodes
        s = mine.shopfront(plan)
        steps = s["res"]["steps"]
        st = path_rules.status(steps, plan.get("done") or [])
        self.shop.set(s["shop"])
        n["lead"].textContent = t("%s: %d of %d permit steps done.") % (plan["title"], len(st["done"]), len(steps))
        n["lead"].setAttribute("data-en", "")
        names = {x["key"]: x["title"] for x in steps}
        self.ready_list.items = [{"text": names[k], "key": k, "host": self} for k in st["ready"][:3]]
        n["door_word"].textContent = "Ouvert" if s["open"] else "Ferm\u00e9"
        n["door_word"].classList.toggle("is-open", s["open"])
        n["door_text"].textContent = t("Every paper is ready. You can open the door!") if s["open"] else t("The door stays closed until these are ticked: %s.") % ", ".join(s["missing"])
        n["path_link"].setAttribute("href", router.href("path", plan["id"]))
        n["plan_link"].setAttribute("href", router.href("plan", plan["id"]))
        n["dates_link"].setAttribute("href", router.href("dates", plan["id"]))
        facts = mine.dates_of(plan)
        items = deadlines.build(facts, datetime.date.today().isoformat())
        self.dates_panel.items = items[:3]
        missing = deadlines.missing(facts)
        n["dates_note"].textContent = missing[0] if missing else ""

    def show_step(self, key):
        router.go("path", self.plan["id"] if self.plan else "")

    @handle("shop", "x_part")
    def shop_x_part(self, part, **event_args):
        self.show_step(part)

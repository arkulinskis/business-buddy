from anvil import *

from ._anvil_designer import PlanCardTemplate
from ... import bb, lang, router


class PlanCard(PlanCardTemplate):
    """Home: one launch plan with its progress ring, opening countdown and the next three steps. item = a plan."""

    def __init__(self, **properties):
        super().__init__(**properties)
        p = self.item
        g = bb.guide_info(p["guide"])
        pr = bb.progress(p)
        days = bb.days_until(p.get("target_date"))
        href = router.href("plan", p["id"])
        n = self.dom_nodes
        n["ring"].style.setProperty("--p", str(pr["pct"]))
        n["ring"].setAttribute("aria-label", lang.t("%d%% done") % pr["pct"])
        n["pct"].textContent = "%d%%" % pr["pct"]
        n["title"].textContent = p["title"]
        n["meta"].textContent = (lang.t(g["name"]) if g else p["guide"]) + (", " + p["area"] if p.get("area") else "")
        if days is None:
            n["cal"].remove()
            n["date"].textContent = lang.t("No opening date yet")
            n["date"].classList.add("muted")
        elif days >= 0:
            n["date"].textContent = lang.t("Opening in %d days") % days if days != 1 else lang.t("Opening tomorrow")
        else:
            n["date"].textContent = lang.t("Opened %d days ago") % -days if days != -1 else lang.t("Opened yesterday")
        n["open"].setAttribute("href", href)
        n["open"].setAttribute("aria-label", lang.t("Open %s") % p["title"])
        n["bar"].style.width = "%d%%" % pr["pct"]
        count = lang.t("%d of %d steps done") % (pr["done"], pr["total"])
        if p.get("cost_once"):
            count += lang.t(". Budget: %s, then %s a month") % (lang.money(p["cost_once"]), lang.money(p.get("cost_monthly") or 0))
        n["count"].textContent = count
        nxt = bb.next_tasks(p, 3) if lang.code() == "en" or bb.progress(p)["pct"] == 100 else []   # the checklist itself is in English
        if nxt:
            self.next_panel.items = [{"t": x["t"], "phase": x["phase"], "href": href} for x in nxt]
            n["all_done"].remove()
        else:
            n["next_box"].remove()
            if pr["pct"] < 100:
                n["all_done"].remove()

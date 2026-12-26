from anvil import *

from ._anvil_designer import DateRowTemplate
from ... import bb, lang, official


class DateRow(DateRowTemplate):
    """Deadlines (also "Next dates" on Home): one date, what it depends on, its official page. item from deadlines.build."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n, t = self.item, self.dom_nodes, lang.t
        n["date"].textContent = lang.date(it["date"])
        n["date"].setAttribute("datetime", it["date"])
        n["title"].textContent, n["why"].textContent = it["title"], it["why"]
        days = bb.days_until(it["date"]) or 0
        left = t("Today") if days == 0 else t("Tomorrow") if days == 1 else t("In %d days") % days
        n["left"].textContent = left + (". " + t("It falls on a weekend: the next business day counts.") if it.get("weekend") else "")
        if it["src"]:
            n["link"].setAttribute("href", official.link(it["src"], lang.code()))
        else:
            n["link"].remove()

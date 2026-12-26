from anvil import *

from ._anvil_designer import FeeRowTemplate
from ... import lang, official


class FeeRow(FeeRowTemplate):
    """Permit path: one borough's occupancy fee as a bar. item = {name, c, fee, pct, on}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["name"].textContent = it["name"]
        n["name"].setAttribute("href", official.link("occ." + it["c"], lang.code()))
        n["fee"].textContent = lang.money(it["fee"])
        n["bar"].style.width = "%.1f%%" % it["pct"]
        n["row"].classList.toggle("is-on", bool(it["on"]))

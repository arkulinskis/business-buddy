from anvil import *

from ._anvil_designer import CatTileTemplate
from ... import lang, router


class CatTile(CatTileTemplate):
    """Landing: one business category. item = a category from bb.DATA + n (its number of guides)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c = self.item
        n = self.dom_nodes
        n["link"].setAttribute("href", router.href("library", c["id"]))
        n["link"].classList.add("bb-cat-" + c["id"])
        n["icon"].classList.add("ic-" + c["icon"])
        n["name"].textContent = lang.t(c["name"])
        n["count"].textContent = lang.t("%d guides") % c["n"]

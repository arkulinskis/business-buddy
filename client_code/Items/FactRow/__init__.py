from anvil import *

from ._anvil_designer import FactRowTemplate
from ... import lang, official


class FactRow(FactRowTemplate):
    """Can I open here?: one fact from the borough's own page. item = {label, text, src}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        n = self.dom_nodes
        n["label"].textContent, n["text"].textContent = self.item["label"], self.item["text"]
        n["link"].setAttribute("href", official.link(self.item["src"], lang.code()))
        n["link"].setAttribute("title", lang.t("Checked %s") % lang.date(official.checked(self.item["src"])))

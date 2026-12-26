from anvil import *

from ._anvil_designer import HelpRowTemplate
from ... import lang, official


class HelpRow(HelpRowTemplate):
    """People who can help: one organization. item = {src (id in official.py), name, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["name"].textContent, n["text"].textContent = it["name"], it["text"]
        n["link"].setAttribute("href", official.link(it["src"], lang.code()))
        n["date"].textContent = lang.t("Checked %s") % lang.date(official.checked(it["src"]))

from anvil import *

from ._anvil_designer import ReadyLinkTemplate


class ReadyLink(ReadyLinkTemplate):
    """Permit path: a step that can start today; pressing it opens that step. item = {text, key, host}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["text"].textContent = self.item["text"]

    def click(self, event):
        self.item["host"].show_step(self.item["key"])

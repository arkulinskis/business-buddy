from anvil import *

from ._anvil_designer import SayRowTemplate


class SayRow(SayRowTemplate):
    """Can I open here?: a French sentence for the permit counter and what it means. item = {fr, means}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["fr"].textContent, self.dom_nodes["means"].textContent = self.item["fr"], self.item["means"]

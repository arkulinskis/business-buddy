from anvil import *

from ._anvil_designer import FieldRowTemplate


class FieldRow(FieldRowTemplate):
    """Letters: one blank to fill in. item = {key, label, value, host}; host.typed(key, value) on every keystroke."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["label"].textContent = self.item["label"]
        self.dom_nodes["box"].value = self.item["value"]

    def typed(self, event):
        self.item["host"].typed(self.item["key"], str(self.dom_nodes["box"].value))

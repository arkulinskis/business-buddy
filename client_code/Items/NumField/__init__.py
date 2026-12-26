from anvil import *

from ._anvil_designer import NumFieldTemplate
from ... import bb, cash_rules


class NumField(NumFieldTemplate):
    """Cash plan: one number. item = {key, label, hint, unit, value, host}; host.put(key, value) when it changes."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["label"].textContent, n["hint"].textContent, n["unit"].textContent = it["label"], it["hint"], it["unit"]
        n["box"].value = bb.fmt_num(it["value"])

    def changed(self, event):
        key = self.item["key"]
        v = cash_rules.clean({key: bb.number(self.dom_nodes["box"].value)})[key]
        self.dom_nodes["box"].value = bb.fmt_num(v)   # what really counts: no letters, inside the limits
        self.item["host"].put(key, v)

from anvil import *

from ._anvil_designer import LetterPickTemplate


class LetterPick(LetterPickTemplate):
    """Letters: one letter in the list. item = {id, title, to, on, locked, host}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["title"].textContent, n["to"].textContent = it["title"], it["to"]
        n["lock"].hidden = not it["locked"]
        n["btn"].classList.toggle("on", it["on"])
        n["btn"].setAttribute("aria-pressed", "true" if it["on"] else "false")
        n["btn"].setAttribute("data-key", "letter:" + it["id"])

    def click(self, event):
        self.item["host"].pick(self.item["id"])

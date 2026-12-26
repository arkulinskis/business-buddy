from anvil import *
from anvil.js import window

from ._anvil_designer import LettersTemplate
from ... import lang, letters_rules, lifetime, router, state

t = lang.t
_typed: dict = {}   # what was typed, for this visit only: never stored, never sent


class Letters(LettersTemplate):
    """#letters/<id> (anyone): ready letters in Québec French with a plain explanation in the reader's language and blanks
    to fill in. Free letters: client_code/letters_rules.py. The others come from the server (letters_list) only with
    Lifetime access. Nothing typed here leaves the page."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call_quiet("letters_list") or {}
        self.letters = letters_rules.FREE + (r.get("letters") or [])
        ids = [x["id"] for x in self.letters]
        self.cur = args[0] if args and args[0] in ids else ids[0]
        self.draw()

    def letter(self):
        return [x for x in self.letters if x["id"] == self.cur][0]

    def draw(self):
        x, n = self.letter(), self.dom_nodes
        self.list_panel.items = [{"id": y["id"], "title": t(y["title"]), "to": t(y["to"]), "on": y["id"] == self.cur, "locked": bool(y.get("locked")), "host": self} for y in self.letters]
        n["title"].textContent, n["when"].textContent = t(x["title"]), t(x["when"])
        locked = bool(x.get("locked"))
        self.locked_part.visible = locked
        self.open_part.visible = self.paper_part.visible = not locked
        if locked:
            return
        n["says"].innerHTML = ""
        for s in x["says"]:
            li = window.document.createElement("li")
            li.textContent = t(s)
            n["says"].appendChild(li)
        self.fields_panel.items = [{"key": k, "label": t(letters_rules.FIELDS[k][0]), "value": _typed.get(k) or "", "host": self} for k in x["fields"]]
        self.paper()

    def paper(self):
        box = self.dom_nodes["paper"]
        box.innerHTML = ""
        for kind, text in letters_rules.fill(self.letter(), _typed):
            s = window.document.createElement("mark" if kind == "gap" else "span")
            s.textContent = text
            box.appendChild(s)

    def typed(self, key, value):
        _typed[key] = value
        self.paper()

    def pick(self, letter_id):
        self.cur = letter_id
        router.replace("letters", letter_id)
        self.draw()
        state.refocus(self.list_panel, "letter:" + letter_id)

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        text = letters_rules.plain(self.letter(), _typed)
        try:
            window.navigator.clipboard.writeText(text)
        except Exception:
            alert(text, title=t("Copy this letter"))
            return
        state.toast(t("Copied. Some blanks are still empty: look for the brackets.") if "[" in text else t("Letter copied."), "ok")

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("unlock_button", "click")
    def unlock_button_click(self, **event_args):
        lifetime.offer("This letter")

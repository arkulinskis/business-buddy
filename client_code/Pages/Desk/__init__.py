from anvil import *

from ._anvil_designer import DeskTemplate
from ... import lang, state

t = lang.t
HELP = [("pme", "PME MTL", "Free advice, training and financing for businesses on the island of Montréal."),
        ("ccmm", "Chamber of Commerce of Metropolitan Montréal", "A list of the organizations that serve businesses in every region."),
        ("futur", "Futurpreneur", "Loans of up to $75,000 with a mentor, for founders aged 18 to 39."),
        ("evol", "Evol", "Loans from $20,000 to $450,000 for businesses led by women and people from diverse groups.")]


class Desk(DeskTemplate):
    """#desk (anyone): help organizations we checked, and the partner desk. The partner part and its request form exist
    for visitors only once an admin has entered a real partner and switched it on (Community.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.help_panel.items = [{"src": s, "name": name, "text": t(text)} for s, name, text in HELP]
        partners = (state.call_quiet("community") or {}).get("partners") or []
        self.partners_part.visible = bool(partners)
        self.slot_part.visible = state.is_admin() and not partners
        self.back_part.visible = bool(partners) or bool(args and args[0] == "withdraw")
        self.partners_panel.items = partners

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        r = state.call("withdraw_request", self.code_box.text or "")
        if r:
            self.code_box.text = ""
            state.toast(t("Deleted here. It was already passed on: ask the partner to delete it too.") if r["passed"] else t("Deleted. Nothing was passed on."), "ok")

from anvil import *

from ._anvil_designer import AdminPartnerTemplate
from ... import state

KINDS = [("Accountant", "accountant"), ("Insurance broker", "insurance"), ("Lawyer or notary", "lawyer"), ("Bank or lender", "bank"), ("Other", "other")]


class AdminPartner(AdminPartnerTemplate):
    """Admin, Partners: one partner to edit, or the empty form for a new one (item without id)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item
        self.kind.items = KINDS
        for k in ("name", "url", "languages", "about"):
            getattr(self, k).text = it.get(k) or ""
        self.kind.selected_value = it.get("kind") or "accountant"
        self.active.checked = bool(it.get("active"))

    @handle("save", "click")
    def save_click(self, **event_args):
        d = {k: getattr(self, k).text or "" for k in ("name", "url", "languages", "about")}
        d.update(kind=self.kind.selected_value, active=bool(self.active.checked))
        if state.call("admin_save_partner", self.item.get("id"), d):
            state.toast("Saved", "ok")
            self.item["host"]._partners()

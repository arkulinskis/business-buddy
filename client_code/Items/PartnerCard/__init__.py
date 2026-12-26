from anvil import *

from ._anvil_designer import PartnerCardTemplate
from ... import lang, official, state

t = lang.t


class PartnerCard(PartnerCardTemplate):
    """Partner desk: one real partner with its request form. item from Community._partner (consent = the exact sentence)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["name"].textContent, n["about"].textContent = it["name"], it["about"]
        n["kind"].textContent = t(it["kind_label"]) + (", " + it["languages"] if it["languages"] else "")
        n["url"].setAttribute("href", it["url"])
        self.consent.text = t("I agree that Business Buddy passes my name, my contact and this message to %s, so they can answer me. Nobody else gets them.") % it["name"]
        self.borough.items = [(t("Choose a borough"), "")] + [(b["name"], b["name"]) for b in official.BOROUGHS]
        self.form_part.visible = self.sent.visible = False

    @handle("ask", "click")
    def ask_click(self, **event_args):
        self.form_part.visible, self.ask.visible = True, False
        self.who.focus()

    @handle("send", "click")
    def send_click(self, **event_args):
        r = state.call("partner_request", self.item["id"], self.who.text or "", self.contact.text or "", self.item["kind"], self.borough.selected_value or "",
                       self.message.text or "", bool(self.consent.checked))
        if r:
            self.form_part.visible, self.sent.visible = False, True
            self.dom_nodes["code"].textContent = r["code"]

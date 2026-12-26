from anvil import *

from ._anvil_designer import StoryCardTemplate
from ... import bb, lang, state

t = lang.t
WORDS = {"waiting": "Waiting: a person reads it first", "approved": "Published", "declined": "Not published"}


class StoryCard(StoryCardTemplate):
    """One opening story. item = the story + mine (the owner's own list) or admin (Admin, Stories)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        admin, own = bool(it.get("admin")), bool(it.get("mine"))
        n["business"].textContent = it["business"]
        g = bb.guide_info(it["guide"])
        n["meta"].textContent = ", ".join([x for x in (it["shown_name"], t(g["name"]) if g else "", it["borough"]) if x])
        for k in ("months", "delay", "cost", "advice"):
            n[k].textContent = it[k]
            n["r_" + k].hidden = not it[k]
        n["url"].hidden = not it["url"]
        if it["url"]:
            n["url"].setAttribute("href", it["url"])
        n["status"].hidden = not (own or admin)
        text = t(WORDS.get(it["status"], it["status"])) + (": " + it["reason"] if it.get("reason") else "")
        if admin:
            text += ". Sent by %s. Permission given %s: \"%s\"" % (it["email"], (it["permission_at"] or "")[:10], it["permission"])
        n["status"].textContent = text
        self.take_back.visible = own
        self.approve.visible = admin and it["status"] != "approved"
        self.decline.visible = admin and it["status"] != "declined"

    @handle("take_back", "click")
    def take_back_click(self, **event_args):
        if confirm(t("It is deleted at once, from the site and from our database."), title=t("Take this story back?"),
                   buttons=[(t("Cancel"), False), (t("Take it back"), True)], role="app-dialog") and state.call("take_back_story", self.item["id"]):
            state.toast(t("Your story is deleted."), "ok")
            host = self.item["host"]
            host.load_public()   # a published one leaves the list above at once too
            host.load_mine()

    @handle("approve", "click")
    def approve_click(self, **event_args):
        if state.call("admin_story_status", self.item["id"], "approved", ""):
            self.item["host"]._stories()

    @handle("decline", "click")
    def decline_click(self, **event_args):
        box = TextBox(placeholder="Reason, shown to the owner")
        if alert(box, title="Don't publish this story", buttons=[("Cancel", False), ("Save", True)], role="app-dialog") and state.call(
                "admin_story_status", self.item["id"], "declined", box.text or ""):
            self.item["host"]._stories()

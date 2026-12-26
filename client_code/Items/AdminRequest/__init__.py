from anvil import *

from ._anvil_designer import AdminRequestTemplate
from ... import state


class AdminRequest(AdminRequestTemplate):
    """Admin, Partners: one request to be contacted, with the consent it was sent with. The app emails nobody: an admin
    passes it on by hand, then says so here."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.draw()

    def draw(self):
        it, n = self.item, self.dom_nodes
        n["head"].textContent = "%s, for %s (%s)" % (it["code"], it["partner"], it["status"])
        gone = it["status"] == "withdrawn"
        n["text"].textContent = "Taken back: name, contact and message are deleted." if gone else "%s, %s, %s. %s" % (it["name"], it["contact"], it["borough"] or "no borough", it["message"])
        n["consent"].textContent = "" if gone else "Agreed %s: \"%s\"" % ((it["consent_at"] or "")[:16].replace("T", " "), it["consent"])
        self.passed.visible, self.closed.visible = it["status"] == "new", it["status"] in ("new", "passed")

    def _set(self, status):
        if state.call("admin_request_status", self.item["id"], status):
            self.item["status"] = status
            self.draw()

    @handle("passed", "click")
    def passed_click(self, **event_args):
        self._set("passed")

    @handle("closed", "click")
    def closed_click(self, **event_args):
        self._set("closed")

from anvil import *

from ._anvil_designer import SourceRowTemplate
from ... import lang, official, state


class SourceRow(SourceRowTemplate):
    """Sources: one official page. item = {id, title, borough, date, note, host}; the confirm form is for admins."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it, n = self.item, self.dom_nodes
        n["link"].textContent, n["borough"].textContent = it["title"], it["borough"]
        n["link"].setAttribute("href", official.link(it["id"], lang.code()))
        n["date"].textContent = lang.t("Checked %s") % lang.date(it["date"])
        self.admin_part.visible = it["host"].admin
        if it["note"]:
            n["last"].textContent = "%s: %s" % (it["note"]["by"], it["note"]["note"])

    @handle("confirm_button", "click")
    def confirm_button_click(self, **event_args):
        r = state.call("confirm_source", self.item["id"], self.note.text or "")
        if r:
            self.item["date"] = r["checked"]
            self.dom_nodes["date"].textContent = lang.t("Checked %s") % lang.date(r["checked"])
            self.dom_nodes["last"].textContent = self.note.text
            self.note.text = ""
            state.toast("The date is now %s." % lang.date(r["checked"]), "ok")

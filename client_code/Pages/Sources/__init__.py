from anvil import *

from ._anvil_designer import SourcesTemplate
from ... import bb, lang, official, state

t = lang.t


class Sources(SourcesTemplate):
    """#sources (anyone): every official page behind the permit path, deadlines and lease check, oldest check first.
    Admins confirm a page here with a note (Facts.confirm_source): the only way a date moves."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        seen = state.call_quiet("source_checks") or {}
        self.admin = state.is_admin()
        self.notes = (state.call_quiet("source_notes") or {}) if self.admin else {}
        self.admin_note.visible = self.admin
        rows = []
        for sid in official.all_ids():
            s = official.source(sid)
            rows.append({"id": sid, "title": t(s["title"]), "borough": s.get("borough") or "", "date": official.checked(sid, seen), "note": self.notes.get(sid), "host": self})
        rows.sort(key=lambda r: (r["date"], r["title"], r["borough"]))
        self.rows = rows
        self.dom_nodes["count"].textContent = t("%d pages. Oldest check: %s. Newest: %s.") % (len(rows), lang.date(rows[0]["date"]), lang.date(rows[-1]["date"]))
        self.draw()

    def draw(self):
        q = bb.norm(self.search_box.text or "")
        rows = [r for r in self.rows if q in bb.norm(r["title"] + " " + r["borough"])]
        self.list_panel.items = rows
        self.none.visible = not rows

    @handle("search_box", "change")
    def search_box_change(self, **event_args):
        self.draw()

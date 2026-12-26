from anvil import *

from ._anvil_designer import StoriesTemplate
from ... import bb, lang, official, state

t = lang.t
TEXTS = ("business", "shown_name", "months", "url", "delay", "cost", "advice")


class Stories(StoriesTemplate):
    """#stories (anyone) and #stories/new (members: the form first). Approved stories only (Community.list_stories);
    the owner sees their own with its status and can take it back at any time."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.load_public()
        me = state.me()
        self.form_part.visible = bool(me)
        self.guest_part.visible = not me
        self.mine_part.visible = False
        if me:
            self.guide.items = [(t("Choose a business"), "")] + [(t(g["name"]), g["slug"]) for g in bb.DATA["guides"]]
            self.borough.items = [(t("Choose a borough"), "")] + [(b["name"], b["name"]) for b in official.BOROUGHS]
            self.shown_name.text = me.get("name") or ""
            self.load_mine()

    def load_public(self):
        rows = (state.call_quiet("list_stories") or {}).get("stories") or []
        self.list_panel.items = [dict(r, mine=False, host=self) for r in rows]
        self.none.visible = not rows

    def load_mine(self):
        r = state.call("my_stories") or {}
        self.permission.text = t(r.get("permission") or "")
        rows = r.get("stories") or []
        self.mine_panel.items = [dict(x, mine=True, host=self) for x in rows]
        self.mine_part.visible = bool(rows)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        data = {k: getattr(self, k).text or "" for k in TEXTS}
        data.update(guide=self.guide.selected_value or "", borough=self.borough.selected_value or "")
        if state.call("send_story", data, bool(self.permission.checked)):
            for k in TEXTS:
                getattr(self, k).text = ""
            self.permission.checked = False
            self.load_mine()
            state.toast(t("Thank you. A person reads it before it shows."), "ok")

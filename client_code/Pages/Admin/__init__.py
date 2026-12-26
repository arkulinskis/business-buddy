from anvil import *

from ._anvil_designer import AdminTemplate
from ... import bb, lang, official, state
from ...Dialogs.LifetimeSales import LifetimeSales
from ...Items.PathStep import fill_list

TABS = ["overview", "content", "feedback", "partners", "stories", "users", "demo"]


class Admin(AdminTemplate):
    """#admin/<tab>: overview numbers, content stats (views / helpful votes / plans per guide and topic, so you know
    what to update first), the old feedback inbox, users (admin / active switches) and the demo data.
    Each tab is its own address, so the browser's back button works."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.tab = args[0] if args and args[0] in TABS else "overview"
        self._filter = "new"
        parts = {"overview": self.overview_part, "content": self.content_part, "feedback": self.feedback_part,
                 "partners": self.partners_part, "stories": self.stories_part, "users": self.users_part, "demo": self.demo_part}
        tabs = {"overview": self.tab_overview, "content": self.tab_content, "feedback": self.tab_feedback,
                "partners": self.tab_partners, "stories": self.tab_stories, "users": self.tab_users, "demo": self.tab_demo}
        for name in TABS:
            parts[name].visible = name == self.tab
            tabs[name].classes["on"] = name == self.tab
        self.feedback_panel.add_event_handler("x-changed", self._feedback_changed)
        getattr(self, "_" + self.tab)()

    # ---- overview
    def _overview(self):
        d = state.call("admin_overview")
        self.s_users.text, self.s_admins.text = str(d["users"]), str(d["admins"])
        self.s_admins_label.text = "admin" if d["admins"] == 1 else "admins"
        self.s_feedback.text, self.s_items.text = str(d["feedback_new"]), str(d["plans"])
        self.s_votes.text = str(d["votes"])
        self.demo_line.text = "Demo data is %s (%d demo people). Manage it in the Demo data tab." % (
            d["demo"]["state"], d["demo"]["counts"].get("users", 0))

        seen = state.call_quiet("source_checks") or {}
        rows = sorted((official.checked(s, seen), official.source(s)["title"], official.source(s).get("borough") or "") for s in official.all_ids())
        fill_list(self.dom_nodes["oldest"], ["%s: %s %s" % (lang.date(d), title, b) for d, title, b in rows[:12]])

    @handle("sales_button", "click")
    def sales_button_click(self, **event_args):
        alert(LifetimeSales(), buttons=[], role="app-dialog", large=True)

    # ---- partners and stories (Community.py)
    def _partners(self):
        d = state.call("admin_partners")
        self.partners_setup.visible = not d["ready"]
        self.new_partner.items = [{"host": self}]
        self.partners_panel.items = [dict(p, host=self) for p in d["partners"]]
        self.partners_h.visible = bool(d["partners"])
        self.requests_panel.items = d["requests"]
        self.no_requests.visible = not d["requests"]

    def _stories(self):
        d = state.call("admin_stories")
        self.stories_panel.items = [dict(s, admin=True, host=self) for s in d["stories"]]
        self.no_stories.visible = not d["stories"]

    # ---- content
    def _content(self):
        d = state.call("admin_content")
        if not d:
            return
        rows = []
        for p in d["pages"]:
            it = bb.guide_info(p["slug"]) if p["kind"] == "guide" else bb.topic_info(p["slug"])
            r = dict(p)
            r["title"] = (it.get("name") or it.get("title")) if it else p["slug"] + " (unknown)"
            r["pct"] = int(round(p["up"] * 100.0 / (p["up"] + p["down"]))) if p["up"] + p["down"] else None
            rows.append(r)
        have = set((r["kind"], r["slug"]) for r in rows)
        # pages nobody opened yet still show, so the list doubles as a content inventory
        for g in bb.DATA["guides"]:
            if ("guide", g["slug"]) not in have:
                rows.append({"kind": "guide", "slug": g["slug"], "title": g["name"], "views": 0, "up": 0, "down": 0, "plans": 0, "pct": None})
        for t in bb.DATA["topics"]:
            if ("topic", t["slug"]) not in have:
                rows.append({"kind": "topic", "slug": t["slug"], "title": t["title"], "views": 0, "up": 0, "down": 0, "plans": 0, "pct": None})
        self.content_panel.items = rows
        self.content_note.text = ("Views include demo numbers while the demo data is loaded. Content lives in theme/assets/bb.js "
                                  "(last checked %s). Pages with \"not helpful\" votes or outdated-info reports are the first to review." % bb.DATA["updated"])

    # ---- feedback
    def _feedback(self):
        d = state.call("list_feedback", None)
        self._fb = d
        items = [i for i in d["items"] if self._filter == "all" or i["status"] == self._filter]
        self.feedback_panel.items = items
        self.no_feedback.visible = not items
        labels = {"new": "New", "read": "Read", "done": "Done", "all": "All"}
        for key, el in (("new", self.f_new), ("read", self.f_read), ("done", self.f_done), ("all", self.f_all)):
            n = len(d["items"]) if key == "all" else d["counts"].get(key, 0)
            el.text = "%s (%d)" % (labels[key], n)
            el.role = ["seg", "on"] if key == self._filter else ["seg"]

    def _set_filter(self, value):
        self._filter = value
        self._feedback()

    @handle("f_new", "click")
    def f_new_click(self, **event_args):
        self._set_filter("new")

    @handle("f_read", "click")
    def f_read_click(self, **event_args):
        self._set_filter("read")

    @handle("f_done", "click")
    def f_done_click(self, **event_args):
        self._set_filter("done")

    @handle("f_all", "click")
    def f_all_click(self, **event_args):
        self._set_filter("all")

    def _feedback_changed(self, **event_args):
        self._feedback()

    # ---- users
    def _users(self, query=None):
        d = state.call("list_users", query or None)
        self.users_panel.items = d["users"]
        self.users_count.text = state.plural(d["total"], "person", "people")

    @handle("search_box", "pressed_enter")
    def search_box_pressed_enter(self, **event_args):
        self._users(self.search_box.text)

    @handle("search_button", "click")
    def search_button_click(self, **event_args):
        self._users(self.search_box.text)

    # ---- demo data
    def _demo(self):
        d = state.call("admin_overview")["demo"]
        counts = ", ".join("%s %s" % (v, k) for k, v in d["counts"].items())
        self.demo_status.text = "Status: %s · %s" % (d["state"], counts)
        self.demo_load_button.text = "Reload demo data" if d["state"] == "loaded" else "Load demo data"

    @handle("demo_load_button", "click")
    def demo_load_button_click(self, **event_args):
        if confirm("Demo people and content are added (any old demo rows are replaced).", title="Load the demo data?",
                   buttons=[("Cancel", False), ("Load", True)], role="app-dialog"):
            if state.call("demo_load"):
                state.toast("Done", "ok")
                self._demo()

    @handle("demo_remove_button", "click")
    def demo_remove_button_click(self, **event_args):
        if confirm("Every demo row is deleted. Real data stays.", title="Remove the demo data?",
                   buttons=[("Cancel", False), ("Remove", True)], role="app-dialog"):
            if state.call("demo_remove"):
                state.toast("Done", "ok")
                self._demo()

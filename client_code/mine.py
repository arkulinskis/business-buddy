"""One person's answers for a page (permit path, deadlines, cash plan, this check): in a launch plan when there is one,
otherwise in this browser only.

    s = mine.Sheet("path", plan_id)   s.data (dict), s.plan (the plan dict or None), s.save(data)
    s.done() / s.tick(step_id, on)    the ticks: the plan's own checklist, or this browser's for a visitor
    mine.plans()                      the member's plans for a picker ([] for visitors)
Until the database has the new column, answers for a plan stay in this browser too (nothing is lost, nothing breaks)."""
from . import bb, router, state


def plans():
    if not state.me():
        return []
    r = state.call_quiet("list_plans") or {}
    return r.get("plans") or []


def newest_id():
    p = plans()
    return p[0]["id"] if p else ""


class Sheet:
    def __init__(self, part, plan_id=""):
        self.part, self.plan = part, None
        if plan_id and state.me():
            r = state.call("get_plan", plan_id)
            if r:
                self.plan = r["plan"]
        self.key = "facts." + part + (("." + self.plan["id"]) if self.plan else "")
        here = bb.store_get(self.key, None)
        there = (self.plan.get("facts") or {}).get(part) if self.plan else None
        self.data: dict = there if isinstance(there, dict) else here if isinstance(here, dict) else {}

    def save(self, data):
        """True when it is stored where it belongs. A refusal from the server is shown."""
        self.data = dict(data)
        if not self.plan:
            bb.store_set(self.key, self.data)
            return True
        r = state.call_quiet("set_facts", self.plan["id"], self.part, self.data)
        if isinstance(r, dict) and r.get("ok"):
            self.plan["facts"] = r["facts"]
            return True
        bb.store_set(self.key, self.data)
        if isinstance(r, dict) and r.get("setup"):
            return True
        state.toast((r or {}).get("error") or "That didn't save. Try again.", "error")
        return False

    def done(self):
        if self.plan:
            return list(self.plan.get("done") or [])
        v = bb.store_get("path.done", [])
        return v if isinstance(v, list) else []

    def tick(self, step_id, on):
        have = [x for x in self.done() if x != step_id] + ([step_id] if on else [])
        if not self.plan:
            bb.store_set("path.done", have)
            return True
        r = state.call_quiet("set_task", self.plan["id"], step_id, on)
        if isinstance(r, dict) and r.get("ok"):
            self.plan["done"] = r["done"]
            return True
        state.toast((r or {}).get("error") or "That didn't save. Try again.", "error")
        return False


def plan_picker(box, page, sheet):
    """Fill a DropDown with the member's plans (hidden with fewer than two). Its change handler calls picked()."""
    rows = plans()
    box.items = [(p["title"], p["id"]) for p in rows]
    if sheet.plan:
        box.selected_value = sheet.plan["id"]
    return len(rows) > 1


def picked(box, page):
    router.go(page, box.selected_value)

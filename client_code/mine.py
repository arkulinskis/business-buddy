"""One person's answers for a page (permit path, deadlines, cash plan, this check): in a launch plan when there is one,
otherwise in this browser only.

    s = mine.Sheet("path", plan_id)   s.data (dict), s.plan (the plan dict or None), s.save(data)
    s.done() / s.tick(step_id, on)    the ticks: the plan's own checklist, or this browser's for a visitor
    mine.plans()                      the member's plans for a picker ([] for visitors)
Until the database has the new column, answers for a plan stay in this browser too (nothing is lost, nothing breaks)."""
import datetime

from . import bb, deadlines, path_rules, router, state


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


def path_of(plan):
    """The permit path of a plan: its saved answers, or what the plan itself says."""
    f = dict((plan.get("facts") or {}).get("path") or {})
    f["type"] = plan["guide"]
    f.setdefault("borough", plan.get("area") or "")
    f.setdefault("hire", bool(plan.get("hiring")))
    g = bb.guide(f["type"])
    return path_rules.build(f, (g or {}).get("permits") or [], datetime.date.today().isoformat(), bb.DATA["permits"])


def shopfront(plan, res=None):
    """What Components/Shopfront shows for a plan: {"shop": its state, "open", "missing": titles, "res": the path}."""
    res = res or path_of(plan)
    d, f = path_rules.door(res["steps"], plan.get("done") or []), res["facts"]
    return {"open": d["open"], "missing": d["missing"], "res": res,
            "shop": {"type": f["type"], "sign": bool(d["sign"] and f["sign"]), "permit": d["permit"], "food": d["food"], "wantsFood": f["type"] in path_rules.FOOD,
                     "lights": d["lights"], "terrace": d["terrace"], "open": d["open"]}}


def dates_of(plan, kept=None):
    """The deadline answers of a plan: what was filled in on #dates, completed from the plan and its permit path."""
    facts = plan.get("facts") or {}
    path, f = facts.get("path") or {}, dict(kept if kept is not None else facts.get("dates") or {})
    f.setdefault("start", plan.get("target_date") or "")
    f.setdefault("name", path.get("name") or "other")
    f.setdefault("hire", bool(plan.get("hiring") or path.get("hire")))
    return deadlines.clean(f)

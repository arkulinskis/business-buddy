"""What a plan remembers beyond its checklist: answers for the permit path, the deadlines and the cash plan (plans.facts).

Private to the owner. Shares.py never sends these (a shared link shows the checklist only).
    read(row)                       {} when the column isn't there yet (Schema Mismatch not accepted) or nothing is saved
    set_facts(plan_id, part, data)  part = "path" | "dates" | "cash"; the pages clean the values again when they read them
    source_checks()                 {source id: "YYYY-MM-DD"}: pages someone really read again after the date in official.py
    confirm_source(key, note)       admin only: "I opened this page today and the facts still match" (a note is required)
"""
import datetime as dt
import json
import re

import anvil.server
from anvil.tables import app_tables

from . import common as C

PARTS = ("path", "dates", "cash")
SETUP = "This is being set up. Your answers stay in this browser meanwhile."
KEY = re.compile(r"^[A-Za-z0-9]{2,20}(\.[A-Z]{2,8})?$")


def read(row):
    try:
        return dict(row["facts"] or {})
    except Exception:   # the column arrives when the owner of the app accepts the Schema Mismatch
        return {}


def _tidy(v, depth=0):
    """Plain JSON of a sensible size: short strings, numbers, bools, small lists and dicts."""
    if v is None or isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return max(-1e9, min(1e9, v)) if v == v else 0
    if isinstance(v, str):
        return v[:120]
    if isinstance(v, list) and depth < 4:
        return [_tidy(x, depth + 1) for x in v[:40]]
    if isinstance(v, dict) and depth < 4:
        return {str(k)[:40]: _tidy(x, depth + 1) for k, x in list(v.items())[:40]}
    return None


@anvil.server.callable(require_user=True)
def set_facts(plan_id, part, data):
    from . import Lifetime, Plans
    me = C.require_user()
    r = Plans._mine(plan_id)
    if r is None:
        return C.fail("That plan doesn't exist, or it isn't yours.")
    if part not in PARTS or not isinstance(data, dict):
        return C.fail("Those answers didn't come through. Try again.")
    data = _tidy(data)
    if part == "cash" and len(data.get("versions") or []) > 1:
        before = len((read(r).get("cash") or {}).get("versions") or [])
        if len(data["versions"]) > 3:
            return C.fail("A plan keeps up to three versions of the cash plan.")
        if len(data["versions"]) > before and not Lifetime.unlocked(me, was_free=True):
            return dict(C.fail("One saved cash plan is free. More versions are part of lifetime access."), locked=True)
    if len(json.dumps(data)) > 12000:
        return C.fail("That's more than a plan can keep.")
    facts = read(r)
    facts[part] = data
    try:
        r["facts"] = facts
    except Exception:
        return dict(C.fail(SETUP), setup=True)
    r["updated"] = C.now()
    return C.ok(facts=facts)


def _checks():
    try:
        return getattr(app_tables, "source_checks")
    except Exception:
        return None


@anvil.server.callable
def source_checks():
    tbl = _checks()
    out = {}
    if tbl is None:
        return out
    try:
        for r in tbl.search():
            d = C.iso(r["checked"])
            if d and d > out.get(r["key"], ""):
                out[r["key"]] = d
    except Exception as e:
        print("source_checks: table not ready (%r)" % (e,))
    return out


@anvil.server.callable(require_user=True)
def confirm_source(key, note):
    """The date moves only here, by a person, with a note about what they compared."""
    me = C.require_admin()
    if not isinstance(key, str) or not KEY.match(key):
        return C.fail("Unknown source.")
    note = C.text(note, 300)
    if len(note) < 10:
        return C.fail("Say in a few words what you compared on the page (at least 10 characters).")
    tbl = _checks()
    if tbl is None:
        return C.fail("The table isn't there yet: accept the schema change in the Anvil editor first.")
    today = dt.datetime.now(dt.timezone.utc).date()
    try:
        tbl.add_row(key=key, checked=today, note=note, by=me, created=C.now())
    except Exception:
        return C.fail("The table isn't there yet: accept the schema change in the Anvil editor first.")
    return C.ok(checked=today.isoformat())


@anvil.server.callable(require_user=True)
def source_notes():
    """The last note per source, for the admin list."""
    C.require_admin()
    tbl = _checks()
    out = {}
    try:
        for r in sorted(tbl.search() if tbl is not None else [], key=lambda x: x["created"]):
            out[r["key"]] = {"note": r["note"], "by": C.name_of(r["by"]), "checked": C.iso(r["checked"])}
    except Exception as e:
        print("source_notes: table not ready (%r)" % (e,))
    return out

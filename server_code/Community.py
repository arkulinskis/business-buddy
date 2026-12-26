"""Partner desk and Shop opening stories. Both stay hidden from visitors until something real is behind them.

Partners: an admin enters a real, named partner and switches it on. Only then does the request form show. A request
stores the exact consent sentence and its time before anything can be passed on; "passed on" is a button an admin
presses after sending it by hand (this app emails nobody). The sender can withdraw it with its code.
Stories: a member sends their own story with written permission; an admin approves it; the public list shows only
approved ones, without the sender's account name or email. The owner can take it back at any time.
"""
import secrets

import anvil.server
from anvil.tables import app_tables

from . import common as C

SETUP = "This is being set up. Please try again in a little while."
KINDS = {"accountant": "Accountant", "insurance": "Insurance broker", "lawyer": "Lawyer or notary", "bank": "Bank or lender", "other": "Other"}
CONSENT = "I agree that Business Buddy passes my name, my contact and this message to %s, so they can answer me. Nobody else gets them."
PERMISSION = "I am the owner, this story is true, and I allow Business Buddy to publish it under the name I typed. I can take it back at any time."


def _table(name):
    try:
        return getattr(app_tables, name)
    except Exception:
        return None


def _rows(name, **q):
    tbl = _table(name)
    if tbl is None:
        return []
    try:
        return list(tbl.search(**q))
    except Exception as e:
        print("%s: table not ready (%r)" % (name, e))
        return []


def _url(v):
    v = C.text(v, 300)
    return v if v.startswith("https://") or v.startswith("http://") else ""


# ------------------------------------------------------------------ partners
def _partner(r):
    return {"id": r.get_id(), "name": r["name"], "kind": r["kind"], "kind_label": KINDS.get(r["kind"], "Other"), "about": r["about"] or "", "url": r["url"] or "",
            "languages": r["languages"] or "", "active": bool(r["active"]), "consent": CONSENT % r["name"]}


@anvil.server.callable
def community():
    """What the menus may show: active partners and approved stories only (both usually empty)."""
    return {"partners": [_partner(r) for r in _rows("partners", active=True)], "stories": len(_rows("stories", status="approved"))}


@anvil.server.callable
def partner_request(partner_id, name, contact, need, borough, message, consent):
    tbl, reqs = _table("partners"), _table("partner_requests")
    p = C.row_by_id(tbl, partner_id) if tbl is not None else None
    if p is None or not p["active"] or reqs is None:
        return C.fail("This partner isn't taking requests right now.")
    name, contact, message = C.text(name, 80), C.text(contact, 120), C.text(message, 1500, multiline=True)
    if len(name) < 2:
        return C.fail("Please add your name.")
    digits = len([c for c in contact if c.isdigit()])
    if not ("@" in contact and "." in contact.split("@")[-1]) and digits < 10:
        return C.fail("Please add an email or a full phone number, so they can answer you.")
    if len(message) < 10:
        return C.fail("Say in a sentence what you need.")
    if consent is not True:
        return C.fail("Tick the box first: without your OK nothing is passed on.")
    if C.rate_limited("partner_request", 5, 3600):
        return C.fail("That's a lot of requests in one hour. Try again a bit later.")
    code = "BB-" + "".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ23456789") for _ in range(8))
    reqs.add_row(code=code, user=C.me(), partner=p, name=name, contact=contact, need=C.text(need, 60), borough=C.text(borough, 60), message=message,
                 consent_text=CONSENT % p["name"], consent_at=C.now(), status="new", passed_at=None, created=C.now())
    return C.ok(code=code)


@anvil.server.callable
def withdraw_request(code):
    """Consent can be taken back: the name, contact and message are deleted at once; the code stays."""
    if C.rate_limited("withdraw_request", 10, 3600):
        return C.fail("Too many tries. Wait a little and try again.")
    rows = _rows("partner_requests", code=C.text(code, 20).upper())
    if not rows:
        return C.fail("We don't know that code. Check it and try again.")
    r = rows[0]
    passed = r["passed_at"] is not None
    r.update(name=None, contact=None, message=None, user=None, status="withdrawn")
    return C.ok(passed=passed)


@anvil.server.callable(require_user=True)
def admin_partners():
    C.require_admin()
    ready = _table("partners") is not None and _table("partner_requests") is not None
    reqs = sorted(_rows("partner_requests"), key=lambda r: r["created"], reverse=True)[:200]
    return {"ready": ready, "partners": [_partner(r) for r in _rows("partners")],
            "requests": [{"id": r.get_id(), "code": r["code"], "partner": r["partner"]["name"] if r["partner"] is not None else "(removed)", "name": r["name"] or "",
                          "contact": r["contact"] or "", "need": r["need"] or "", "borough": r["borough"] or "", "message": r["message"] or "",
                          "consent": r["consent_text"], "consent_at": C.iso(r["consent_at"]), "status": r["status"], "passed_at": C.iso(r["passed_at"])} for r in reqs]}


@anvil.server.callable(require_user=True)
def admin_save_partner(partner_id, data):
    C.require_admin()
    tbl = _table("partners")
    if tbl is None:
        return C.fail("The table isn't there yet: accept the schema change in the Anvil editor first.")
    data = data if isinstance(data, dict) else {}
    v = {"name": C.text(data.get("name"), 80), "kind": data.get("kind") if data.get("kind") in KINDS else "other", "about": C.text(data.get("about"), 400),
         "url": _url(data.get("url")), "languages": C.text(data.get("languages"), 80), "active": data.get("active") is True, "updated": C.now()}
    if len(v["name"]) < 2 or not v["url"]:
        return C.fail("A partner needs a real name and a website address that starts with https://")
    if partner_id:
        r = C.row_by_id(tbl, partner_id)
        if r is None:
            return C.fail("That partner no longer exists.")
        r.update(**v)
    else:
        r = tbl.add_row(created=C.now(), **v)
    return C.ok(partner=_partner(r))


@anvil.server.callable(require_user=True)
def admin_request_status(request_id, status):
    C.require_admin()
    tbl = _table("partner_requests")
    r = C.row_by_id(tbl, request_id) if tbl is not None else None
    if r is None or status not in ("new", "passed", "closed"):
        return C.fail("That request no longer exists.")
    if r["status"] == "withdrawn" or r["consent_at"] is None:
        return C.fail("This person took back their OK: nothing may be passed on.")
    r["status"] = status
    if status == "passed":
        r["passed_at"] = C.now()
    return C.ok()


# ------------------------------------------------------------------ stories
FIELDS = (("shown_name", 60), ("business", 80), ("guide", 40), ("borough", 60), ("months", 200), ("delay", 600), ("cost", 600), ("advice", 600))


def _story(r, mine=False):
    d = {"id": r.get_id(), "url": r["url"] or "", "created": C.iso(r["created"]), "status": r["status"]}
    for k, _ in FIELDS:
        d[k] = r[k] or ""
    if mine:
        d["reason"] = r["reason"] or ""
    return d


@anvil.server.callable
def list_stories():
    return {"stories": [_story(r) for r in sorted(_rows("stories", status="approved"), key=lambda r: r["updated"], reverse=True)[:60]]}


@anvil.server.callable(require_user=True)
def my_stories():
    me = C.require_user()
    return {"stories": [_story(r, True) for r in _rows("stories", owner=me)], "permission": PERMISSION}


@anvil.server.callable(require_user=True)
def send_story(data, permission):
    me = C.require_user()
    tbl = _table("stories")
    if tbl is None:
        return C.fail(SETUP)
    data = data if isinstance(data, dict) else {}
    v = {k: C.text(data.get(k), n, multiline=n >= 600) for k, n in FIELDS}
    v["url"] = _url(data.get("url"))
    if len(v["business"]) < 2 or len(v["shown_name"]) < 2:
        return C.fail("Add the name of the shop and the name to show.")
    if len(v["delay"]) < 20 or len(v["advice"]) < 20:
        return C.fail("Tell us what took longest and what you would do differently (a sentence or two each).")
    if permission is not True:
        return C.fail("Tick the permission first: without it nothing is published.")
    if len(_rows("stories", owner=me)) >= 3:
        return C.fail("You already sent three stories. Take one back first.")
    try:
        r = tbl.add_row(owner=me, permission_text=PERMISSION, permission_at=C.now(), status="waiting", reason="", created=C.now(), updated=C.now(), **v)
    except Exception:
        return C.fail(SETUP)
    return C.ok(story=_story(r, True))


@anvil.server.callable(require_user=True)
def take_back_story(story_id):
    me = C.require_user()
    tbl = _table("stories")
    r = C.row_by_id(tbl, story_id) if tbl is not None else None
    if r is None or r["owner"] != me:
        return C.fail("That story isn't yours.")
    r.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
def admin_stories():
    C.require_admin()
    rows = sorted(_rows("stories"), key=lambda r: r["created"], reverse=True)
    return {"ready": _table("stories") is not None,
            "stories": [dict(_story(r, True), email=r["owner"]["email"] if r["owner"] is not None else "", permission=r["permission_text"], permission_at=C.iso(r["permission_at"]))
                        for r in rows]}


@anvil.server.callable(require_user=True)
def admin_story_status(story_id, status, reason=""):
    C.require_admin()
    tbl = _table("stories")
    r = C.row_by_id(tbl, story_id) if tbl is not None else None
    if r is None or status not in ("approved", "declined", "waiting"):
        return C.fail("That story no longer exists.")
    if status == "approved" and r["permission_at"] is None:
        return C.fail("There is no written permission on this story, so it can't be published.")
    r.update(status=status, reason=C.text(reason, 300), updated=C.now())
    return C.ok()

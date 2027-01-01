"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r

def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "", "a name is never built from the email address"
assert M["common"].name_of(bob) == "Someone"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- library: views, votes, bookmarks
as_user(None)
DD = M["DemoData"]
st = ok(call("page_state", "guide", "barber-shop"))
assert DD.state() == "loaded", "demo loads on first visit"
demo_views = DD.DEMO_VIEWS["guide"]["barber-shop"]
assert st["views"] == demo_views + 1 and st["saved"] is False and st["plan"] is None and st["my_vote"] is None
ok(call("page_state", "guide", "barber-shop"))
assert call("page_state", "guide", "barber-shop")["views"] == demo_views + 1, "one view per page per session"
bad(call("page_state", "guide", "../etc"))
bad(call("page_state", "recipe", "barber-shop"))
v = ok(call("vote", "guide", "barber-shop", True))
assert v["my_vote"] is True and v["votes"] == 2
v = ok(call("vote", "guide", "barber-shop", False))
assert v["votes"] == 2 and v["helpful"] == 1, "a guest changes their vote instead of voting twice"
assert call("page_state", "guide", "barber-shop")["my_vote"] is False
bad(call("vote", "topic", "Bad Slug", True))
assert denied("toggle_save", "guide", "bakery")
pop = call("get_popular")["guides"]
assert pop[0]["slug"] == "barber-shop"
as_user(ana)
assert ok(call("toggle_save", "guide", "bakery"))["saved"] is True
assert ok(call("toggle_save", "topic", "gst-qst"))["saved"] is True
assert call("page_state", "guide", "bakery")["saved"] is True
assert ok(call("toggle_save", "guide", "bakery"))["saved"] is False
bad(call("toggle_save", "guide", "NOPE!"))
ok(call("vote", "topic", "gst-qst", True))
ok(call("vote", "topic", "gst-qst", True))
assert len(T.votes.search(user=ana)) == 1, "one vote per member per page"

# ---------------------------------------------------------------------------------- plans
as_user(None)
for fn, args in [("list_plans", ()), ("create_plan", ("bakery", "X")), ("get_plan", ("x",)), ("set_task", ("x", "idea.talk", True)),
                 ("set_note", ("x", "idea.talk", "n")), ("save_costs", ("x", [])), ("update_plan", ("x", "T")), ("delete_plan", ("x",)), ("get_home", ())]:
    assert denied(fn, *args), fn
as_user(ana)
bad(call("create_plan", "", "My bakery"))
bad(call("create_plan", "bakery", " "))
bad(call("create_plan", "bakery", "Pain Perdu", "Verdun", "31/12/2026"))
p = ok(call("create_plan", "bakery", "  Pain   Perdu ", "Verdun", "2027-03-01",
             [{"label": "Oven", "amount": "12000", "kind": "once"}, {"label": "Rent", "amount": 2500, "kind": "monthly"}, "junk", {"amount": -5}]))["plan"]
assert p["title"] == "Pain Perdu" and p["target_date"] == "2027-03-01" and p["cost_once"] == 12000 and p["cost_monthly"] == 2500
assert len(p["costs"]) == 2, "junk and empty cost rows are dropped, not trusted"
pid = p["id"]
assert ok(call("set_task", pid, "idea.talk", True))["done_count"] == 1
ok(call("set_task", pid, "idea.talk", True))
assert ok(call("set_task", pid, "bakery.kitchen", True))["done"] == ["idea.talk", "bakery.kitchen"], "ticking twice doesn't duplicate"
assert ok(call("set_task", pid, "idea.talk", False))["done"] == ["bakery.kitchen"]
bad(call("set_task", pid, "<script>", True))
ok(call("set_note", pid, "idea.talk", "Called 12 people.\nMost want sourdough."))
assert call("get_plan", pid)["plan"]["notes"] == {"idea.talk": "Called 12 people.\nMost want sourdough."}
ok(call("set_note", pid, "idea.talk", "  "))
assert call("get_plan", pid)["plan"]["notes"] == {}, "an empty note removes it"
saved = ok(call("save_costs", pid, [{"label": "Mixer", "amount": 4200.555, "kind": "once"}]))["plan"]
assert saved["costs"] == [{"label": "Mixer", "amount": 4200.56, "kind": "once"}]
bad(call("save_costs", pid, "not a list"))
bad(call("save_costs", pid, [{"label": "x", "amount": 1}] * 61))
up = ok(call("update_plan", pid, "Boulangerie Pain Perdu", "Verdun", "", True))["plan"]
assert up["hiring"] is True and up["target_date"] is None and up["title"] == "Boulangerie Pain Perdu"
bad(call("update_plan", pid, "B", "Verdun", "2027-01-01"))
bad(call("update_plan", pid, "Bakery", "Verdun", "1800-01-01"))
assert call("page_state", "guide", "bakery")["plan"]["id"] == pid, "the guide page knows your plan"
home = call("get_home")
assert [x["id"] for x in home["plans"]] == [pid] and home["saved"][0]["slug"] == "gst-qst" and home["builders"] == 1, "demo people are not counted"
assert home["popular"][0]["views"] < 10, "demo views are never shown as real reads"
assert len(call("list_plans")["plans"]) == 1
as_user(bob)
for fn, args in [("get_plan", (pid,)), ("set_task", (pid, "idea.talk", True)), ("set_note", (pid, "idea.talk", "x")),
                 ("save_costs", (pid, [])), ("update_plan", (pid, "Mine now"))]:
    bad(call(fn, *args), "bob can't touch Ana's plan: " + fn)
ok(call("delete_plan", pid))
assert T.plans.get_by_id(pid) is not None, "deleting someone else's plan does nothing"
assert call("list_plans")["plans"] == []
for i in range(12):
    ok(call("create_plan", "cleaning", "Plan %d" % i))
bad(call("create_plan", "cleaning", "One too many"), "plan limit")
for r in T.plans.search(owner=bob):
    r.delete()
as_user(ana)
ok(call("delete_plan", pid))
assert call("list_plans")["plans"] == []

# ---------------------------------------------------------------------------------- admin content + demo data
as_user(ana)
assert denied("admin_content")
as_user(admin)
ov = call("admin_overview")
assert ov["plans"] == 0 and ov["votes"] == 2, ov
rows = {r["kind"] + ":" + r["slug"]: r for r in call("admin_content")["pages"]}
assert rows["guide:barber-shop"]["views"] == demo_views + 1 and rows["guide:barber-shop"]["down"] == 1
assert rows["guide:bakery"]["plans"] == 1, "demo plans count"
as_user(ana)
ok(call("create_plan", "cafe", "Café Ana"))
as_user(admin)
ok(call("demo_remove"))
assert DD.state() == "removed" and not T.users.search(is_demo=True)
assert len(T.plans.search()) == 1 and len(T.saved.search()) == 1, "removing demo data keeps real data"
assert call("page_state", "guide", "barber-shop")["views"] == 2, "demo views removed, real views kept (guest + this admin visit)"
as_user(None)
call("get_popular")
assert DD.state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
ok(call("demo_load"))
assert len(T.plans.search(is_demo=True)) == len(DD.DEMO_PLANS), "reloading replaces the demo instead of doubling it"
# every demo task id exists in the content (the browser's checklist ids)
import re as _re  # noqa: E402
content = (PROJECT / "theme" / "assets" / "bb.js").read_text(encoding="utf-8")  # the knowledge base engine
known = set(_re.findall(r"id: '([a-z0-9.\-]+)'", content))
slugs = set(_re.findall(r"slug: '([a-z0-9\-]+)'", content))
for plan in DD.DEMO_PLANS:
    assert plan[1] in slugs, "demo plan guide %s missing from the content" % plan[1]
    for t in plan[5]:
        assert t in known, "demo task id %s missing from the content" % t
for kind, views in DD.DEMO_VIEWS.items():
    for s in views:
        assert s in slugs, "demo view slug %s missing from the content" % s

# ---------------------------------------------------------------------------------- plan facts, source checks, letters
as_user(None)
for fn, args in [("set_facts", ("x", "path", {})), ("confirm_source", ("occ", "note")), ("my_stories", ()), ("send_story", ({}, True)), ("admin_partners", ())]:
    assert denied(fn, *args), fn
as_user(ana)
fp = ok(call("create_plan", "cafe", "Facts plan"))["plan"]
assert fp["facts"] == {}
f = ok(call("set_facts", fp["id"], "path", {"type": "cafe", "borough": "Verdun", "evil": {"a": {"b": {"c": {"d": 1}}}}, "long": "x" * 999}))["facts"]
assert f["path"]["borough"] == "Verdun" and len(f["path"]["long"]) == 120
bad(call("set_facts", fp["id"], "nope", {}))
bad(call("set_facts", fp["id"], "path", "text"))
bad(call("set_facts", fp["id"], "cash", {"versions": [{}, {}, {}, {}]}))
ok(call("set_facts", fp["id"], "cash", {"versions": [{"name": "A", "cash": 90000}]}))
tok = ok(call("create_share", fp["id"], True))["share"]["token"]
as_user(None)
shared = json.dumps(call("get_shared_plan", tok))
assert "90000" not in shared and "facts" not in shared and "costs" not in shared and "@" not in shared, "a shared link never carries the budget, the cash plan or an email"
as_user(bob)
bad(call("set_facts", fp["id"], "path", {}), "bob can't write Ana's answers")
assert denied("confirm_source", "occ", "a long enough note")
as_user(admin)
bad(call("confirm_source", "occ", "short"))
bad(call("confirm_source", "../x", "a long enough note"))
ok(call("confirm_source", "occ.PMR", "Compared the fee and the 14 days"))
as_user(None)
assert list(call("source_checks")) == ["occ.PMR"]
L = call("letters_list")
assert L["unlocked"] and len(L["letters"]) == 6
_real = M["Lifetime"].unlocked
M["Lifetime"].unlocked = lambda *a, **k: False
try:
    L = call("letters_list")
    assert not L["unlocked"] and all("body" not in x for x in L["letters"])
    as_user(ana)
    assert call("create_plan", "cafe", "Second")["locked"], "the second plan is paid while the sale is on"
    assert call("set_facts", fp["id"], "cash", {"versions": [{}, {}]})["locked"]
    ok(call("set_facts", fp["id"], "cash", {"versions": [{}]}))
finally:
    M["Lifetime"].unlocked = _real

# ---------------------------------------------------------------------------------- partners and stories
as_user(None)
assert call("community") == {"partners": [], "stories": 0}, "nothing shows until something real is entered"
bad(call("partner_request", "x", "Sam", "sam@example.com", "", "", "I need an accountant", True))
as_user(admin)
bad(call("admin_save_partner", None, {"name": "No site"}))
pa = ok(call("admin_save_partner", None, {"name": "Test Partner", "url": "https://example.com", "kind": "accountant"}))["partner"]
as_user(None)
assert call("community")["partners"] == [], "a partner is off until it is switched on"
as_user(admin)
ok(call("admin_save_partner", pa["id"], {"name": "Test Partner", "url": "https://example.com", "kind": "accountant", "active": True}))
as_user(None)
assert "Test Partner" in call("community")["partners"][0]["consent"]
bad(call("partner_request", pa["id"], "Sam", "sam@example.com", "tax", "Verdun", "I need an accountant", False), "no consent, no request")
bad(call("partner_request", pa["id"], "Sam", "call me", "tax", "Verdun", "I need an accountant", True))
code = ok(call("partner_request", pa["id"], "Sam", "514 555 0101", "tax", "Verdun", "I need an accountant", True))["code"]
as_user(admin)
rq = call("admin_partners")["requests"][0]
assert rq["consent"].startswith("I agree") and rq["consent_at"]
ok(call("admin_request_status", rq["id"], "passed"))
as_user(None)
bad(call("withdraw_request", "BB-NOPE"))
assert ok(call("withdraw_request", code.lower()))["passed"] is True
as_user(admin)
rq = call("admin_partners")["requests"][0]
assert rq["name"] == "" and rq["contact"] == "" and rq["message"] == ""
bad(call("admin_request_status", rq["id"], "passed"), "withdrawn: nothing may be passed on")
as_user(ana)
story = {"shown_name": "Ana", "business": "Test shop", "delay": "The borough asked for a new plan of the space.", "advice": "I would ask the permit counter before the lease.", "url": "javascript:alert(1)"}
bad(call("send_story", story, False), "no permission, no story")
bad(call("send_story", {"business": "x"}, True))
sid = ok(call("send_story", story, True))["story"]["id"]
as_user(None)
assert call("list_stories")["stories"] == [] and call("community")["stories"] == 0
as_user(bob)
bad(call("take_back_story", sid))
assert denied("admin_story_status", sid, "approved")
as_user(admin)
ok(call("admin_story_status", sid, "approved"))
as_user(None)
pub = call("list_stories")["stories"]
assert len(pub) == 1 and pub[0]["url"] == "" and "@" not in json.dumps(pub)
as_user(ana)
ok(call("take_back_story", sid))
as_user(None)
assert call("list_stories")["stories"] == []

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "session_ping", "get_me", "submit_feedback", "legal_state", "legal_accept", "page_state", "vote", "get_popular", "get_shared_plan", "lifetime_status", "lifetime_confirm",
          "source_checks", "community", "partner_request", "withdraw_request", "list_stories", "letters_list", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all",}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))

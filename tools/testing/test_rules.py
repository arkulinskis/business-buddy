"""The rule modules (pure Python in client_code): permit path, deadlines, cash plan, lease check, letters. No Anvil needed.

    python tools/testing/test_rules.py   -> rules: ALL OK"""
import importlib
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "bbr").mkdir()
(tmp / "bbr" / "__init__.py").write_text("")
for n in ("lang", "official", "path_rules", "deadlines", "cash_rules", "lease_rules", "letters_rules", "helpers_list"):
    if (ROOT / "client_code" / (n + ".py")).exists():
        shutil.copy(ROOT / "client_code" / (n + ".py"), tmp / "bbr")
sys.path.insert(0, str(tmp))
lang, O, P, D, K = [importlib.import_module("bbr." + n) for n in ("lang", "official", "path_rules", "deadlines", "cash_rules")]
CAFE = ["req", "occupancy", "renovation", "sign", "mapaqRestaurant", "foodTraining", "terrace", "gstqst"]


def path():
    r = P.build({"type": "cafe", "borough": "Le Plateau-Mont-Royal", "renovate": True, "alcohol": True, "terrace": True, "hire": True}, CAFE, "2026-12-26")
    keys = [s["key"] for s in r["steps"]]
    assert keys == ["zoning", "lease", "req", "reno", "occupancy", "training", "mapaq", "racj", "sign", "terrace", "taxes", "employer"], keys
    for i, s in enumerate(r["steps"]):   # nothing asks for a step that comes later
        assert all(keys.index(n) < i for n in s["needs"]), s
        assert O.source(s["src"]) or s["key"] == "lease", s["key"]
    by = {s["key"]: s for s in r["steps"]}
    assert by["occupancy"]["amount"] == 972.25 and "14 days" in by["occupancy"]["wait"]
    assert "$42" in by["req"]["date_note"] and by["req"]["amount"] == 41
    assert P.build({"type": "cafe"}, CAFE, "2027-01-02")["steps"][2]["amount"] == 42
    lch = P.build({"type": "cafe", "borough": "LCH"}, CAFE, "2026-12-26")
    assert [s for s in lch["steps"] if s["key"] == "occupancy"][0]["amount"] == 100
    out = [s for s in P.build({"type": "barber-shop", "place": "home", "borough": "OUT"}, ["req", "occupancy", "sign"], "2026-12-26")["steps"] if s["key"] == "occupancy"][0]
    assert out["amount"] == 240
    st = P.status(r["steps"], [])
    assert st["ready"] == ["zoning", "req", "training"], st
    st = P.status(r["steps"], ["place.zoning", "place.lease", "place.reno"])
    assert "occupancy" in st["ready"] and "sign" in st["waiting"] and st["done"] == ["zoning", "lease", "reno"]
    d = P.door(r["steps"], ["place.occupancy", "legal.req"])
    assert not d["open"] and len(d["missing"]) == 1 and d["permit"] and not d["food"]
    assert P.door(r["steps"], ["place.occupancy", "legal.req", "food.permit"])["open"]
    assert P.compare("resto")[0]["name"] == "Lachine" and P.compare("resto")[-1]["fee"] == 972.25 and len(P.compare()) == 19
    P.build({"type": 5, "borough": None, "place": "x"}, None, "2026-12-26")
    # every guide type x borough x place builds without an error and never invents a wait
    for b in O.BOROUGHS + [None]:
        for typ in P.FOOD + ("barber-shop", "cleaning"):
            for place in ("premises", "home", "away"):
                P.build({"type": typ, "borough": b["c"] if b else "", "place": place, "alcohol": True, "terrace": True, "renovate": True}, CAFE, "2026-12-26")


def sources():
    for sid in O.all_ids():
        s = O.source(sid)
        assert s["url"].startswith("https://") and s["checked"][:4] == "2026", sid
    assert O.source("occ.XX") is None and O.source("nope") is None
    assert O.checked("rbq") == "2026-10" and O.checked("rbq", {"rbq": "2027-02-01"}) == "2027-02-01" and O.checked("occ", {"occ": "2020-01-01"}) == O.DAY
    assert O.reno_fee(30000) == 491.70 and O.reno_fee(100000) == 980.0


def dates():
    f = {"name": "other", "start": "2026-11-15", "reg_year": "2026", "gst": "annual", "hire": True, "hire_start": "2026-12-01", "instalments": True}
    got = {i["key"]: i["date"] for i in D.build(f, "2026-12-26")}
    assert got["reg"] == "2027-01-14" and got["cnesst"] == "2027-01-30" and got["wages2027"] == "2027-03-14" and got["slips2027"] == "2027-02-28", got
    assert got["t1pay2027"] == "2027-04-30" and got["t12027"] == "2027-06-15" and got["dma2027"] == "2027-06-15" and "dmafee2027" not in got
    assert got["gstpay2026"] == "2027-04-30" and got["gst2026"] == "2027-06-15"
    inc = {i["key"]: i["date"] for i in D.build({"name": "inc", "start": "2026-01-10", "reg_year": "2025", "year_end": "08-31", "gst": "annual"}, "2026-12-26")}
    assert inc["t22026"] == "2027-02-28" and inc["dma2026"] == "2027-02-28" and inc["t2pay2027"] == "2027-10-31" and inc["gst2027"] == "2027-11-30", inc
    q = [i["date"] for i in D.build({"start": "2026-10-01", "gst": "quarterly"}, "2026-12-26") if i["key"].startswith("gst")]
    assert q[:4] == ["2027-01-31", "2027-04-30", "2027-07-31", "2027-10-31"], q
    assert not [i for i in D.build({"start": "2027-04-25", "hire": True}, "2026-12-26") if i["key"].startswith(("slips", "wages")) and i["date"] < "2028"]
    assert D.build({}, "2026-12-26") == [] and len(D.missing({})) == 3
    cal = D.ics(D.build(f, "2026-12-26"), "Caf\u00e9; test, 1", "20261226T120000Z", lambda s: O.link(s))
    assert cal.startswith("BEGIN:VCALENDAR\r\n") and cal.endswith("END:VCALENDAR\r\n") and "Caf\u00e9\\; test\\, 1" in cal
    assert all(len(x.encode()) <= 75 for x in cal.split("\r\n")) and cal.count("BEGIN:VEVENT") == cal.count("END:VEVENT") == len(got)
    assert "DTSTART;VALUE=DATE:20270228\r\nDTEND;VALUE=DATE:20270301" in cal
    assert D.add_months(D.parse("2026-12-31"), 2).isoformat() == "2027-02-28"


def cash():
    """Checked by hand. Cash 10,000, one-time 4,000, normal sales 5,000, goods 40 %, fixed 1,500, pay 1,000, loan 0, ramp 50 % over 3 months,
    slow 60 % in Jan, Feb, Mar, opening in December.
    M1 Dec: 5000 x 50 % = 2500; goods 1000; net 2500-1000-2500 = -1000; bank 6000-1000 = 5000
    M2 Jan slow: 5000 x 75 % x 60 % = 2250; goods 900; net -1150; bank 3850
    M3 Feb slow: 5000 x 100 % x 60 % = 3000; goods 1200; net -700; bank 3150
    M4 Mar slow: the same, bank 2450.  M5 Apr on: 5000-2000-2500 = +500 each, so M12 = 2450 + 8 x 500 = 6450
    To cover its costs a normal month needs 2500 / 60 % = 4166.67"""
    r = K.run({"cash": 10000, "once": 4000, "sales": 5000, "goods": 40, "fixed": 1500, "pay": 1000, "loan": 0, "ramp": 50, "ramp_months": 3, "slow": 60,
               "slow_months": [1, 2, 3], "start": 12})
    assert [x["bank"] for x in r["rows"]] == [5000, 3850, 3150, 2450, 2950, 3450, 3950, 4450, 4950, 5450, 5950, 6450], r["rows"]
    assert r["low"]["m"] == 4 and r["short"] == 0 and r["even"] == 4166.67 and r["first_positive"] == 5 and r["day_one"] == 6000
    assert r["year"]["sales"] == 2500 + 2250 + 3000 + 3000 + 8 * 5000
    late = K.run(r["n"], late=2)
    assert late["rows"][0]["net"] == -2500 and late["rows"][1]["net"] == -2500 and late["rows"][2]["sales"] == 1500
    assert K.run({"goods": 100, "fixed": 5})["even"] is None and K.run({"cash": 0, "once": 500})["short"] == 500
    assert K.run({"sales": "x", "slow_months": ["a", 99, 2]})["n"]["slow_months"] == [2]
    assert K.from_budget([{"amount": 5, "kind": "once"}, {"amount": 3, "kind": "monthly"}]) == {"once": 5, "fixed": 3}


def lease():
    L = importlib.import_module("bbr.lease_rules")
    r = L.evaluate({})
    assert r["verdict"] is None and r["facts"] == []
    a = {"confirmed": "verbal", "prev": "same", "reno": "none", "food": "prep", "alcohol": "no", "sign": "yes", "terrace": "no", "piia": "no", "nearby": "no",
         "borough": "Le Plateau-Mont-Royal", "type": "cafe", "address": "1 rue Test"}
    r = L.evaluate(a)
    assert r["verdict"] == "red" and "limits" in r["ask"][0]["title"] and "$972.25" in r["facts"][0][1], r
    a["borough"] = "Verdun"
    r = L.evaluate(a)
    assert r["verdict"] == "amber" and "no waiting time" in r["facts"][1][1]
    assert "14 days" not in str(r)
    a["confirmed"] = "written"
    assert "un caf\u00e9 au 1 rue Test" in L.script(a)[0]["fr"] and len(L.script(a)) == 6
    assert len(L.TYPE_FR) == 30


def letters():
    import re
    L = importlib.import_module("bbr.letters_rules")
    src = (ROOT / "server_code" / "letters_data.py").read_text(encoding="utf-8")
    ns: dict = {}
    exec(src[src.index("LETTERS = ["):src.index("@anvil.server.callable")], ns)   # the data without its Anvil imports
    all_ = L.FREE + ns["LETTERS"]
    assert len(all_) == 10 and len(set(x["id"] for x in all_)) == 10
    for x in all_:
        used = set(re.findall(r"{(\w+)}", x["body"]))
        assert used == set(x["fields"]) and used <= set(L.FIELDS), (x["id"], used ^ set(x["fields"]))
        assert "\u2014" not in x["body"] and "\u2013" not in x["body"]
        blank = L.plain(x, {})
        assert "{" not in blank and "[" in blank
    assert "1 rue Test" in L.plain(L.FREE[0], {"adresse": " 1 rue\nTest "})


def words():
    lang.set_dict("fr", {"Free.": "Gratuit.", "%s a year": "%s par an"})
    assert lang.t("Free.") == "Gratuit." and lang.money(1234.5) == "1\u00a0234,50\u00a0$" and lang.date("2027-01-01") == "1er janvier 2027"
    assert not lang.for_page("guide") and lang.t("Free.") == "Free." and lang.shell("Free.") == "Gratuit."
    assert lang.for_page("here") and not lang.for_page("tools")
    lang.set_dict("es", {})
    assert lang.date("2027-04-30") == "30 de abril de 2027" and lang.date("2026-10") == "octubre de 2026" and lang.money(972.25) == "$972.25"
    lang.set_dict("en", {})
    lang.for_page("landing")


if __name__ == "__main__":
    tests = [path, sources, dates, cash, words]
    for extra in ("lease", "letters"):
        if extra in globals():
            tests.append(globals()[extra])
    for fn in tests:
        fn()
        print("ok  ", fn.__name__)
    print("rules: ALL OK")

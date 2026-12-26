"""My permit path (#path): the permits and registrations for one business, in the order you can really ask for them.
Pure Python (no Anvil, no browser), so tools/testing/test_rules.py can check it.

    build(facts, permit_ids, today)  -> {"steps": [...], "known": total of the fees with an exact amount,
                                         "unknown": [titles without an exact amount], "borough": dict or None}
    step = {"id" (the same id as the launch plan's tick), "key", "title", "fr", "who", "cost", "amount" (number or None),
            "wait", "why", "needs": [keys], "docs": [...], "notes": [...], "src" (official.py id), "topic", "date_note"}
    status(steps, done)   -> {"done", "ready", "waiting"} lists of keys: ready = everything it needs is ticked
    compare(kind, home)   -> the 19 boroughs with the occupancy fee for this kind of business, cheapest first
    door(steps, done)     -> what the 3D shopfront shows: {"sign", "permit", "lights", "terrace", "open", "missing"}

facts: type (guide slug), borough (name or code), place premises|home|away, name own|other|inc|partners, sales low|high|unsure,
renovate, sign, alcohol, terrace, hire (bools), prep general|hold|buffet. Fees and times come from official.py only."""
from . import lang, official as O

t = lang.t
FOOD = ("bakery", "cafe", "food-truck", "home-food", "catering", "depanneur")
SERVED = ("cafe",)                        # a place the boroughs clearly count as a restaurant
MAYBE = ("bakery", "catering", "food-truck")   # may count as one, depending on seats and what is made on site
LICENCES = ("rbq", "cmeq", "cmmtq", "dogwalker", "daycare", "tobacco")   # no work before these arrive
DEFAULTS = {"type": "cafe", "borough": "", "place": "premises", "name": "other", "sales": "low", "renovate": False,
            "sign": True, "alcohol": False, "terrace": False, "hire": False, "prep": "general"}
# where this kind of business usually works, until the person says otherwise
PLACE = {"home-food": "home", "home-daycare": "home", "online-shop": "home", "freelance-studio": "home", "bookkeeping": "home", "tutoring": "home", "alterations": "home",
         "cleaning": "away", "dog-walking": "away", "handyman-renovation": "away", "painting": "away", "landscaping-snow": "away", "moving": "away", "electrician": "away", "photography": "away"}
TRADES = {"rbq": "reno.rbq", "cmeq": "elec.cmeq", "cmmtq": "path.cmmtq", "dogwalker": "dog.permit", "animals15": "path.animals15",
          "daycare": "daycare.bc", "tobacco": "dep.tobacco", "itinerant": "path.itinerant", "heavyVehicle": "move.truck",
          "drone": "path.drone", "autoDecree": "auto.decree"}


def clean(facts, home_ok=True):
    """Fill the gaps and keep only known answers (facts can come from storage, a link or an older version)."""
    f = dict(DEFAULTS)
    for k in DEFAULTS:
        v = (facts or {}).get(k)
        if v is None:
            continue
        if isinstance(DEFAULTS[k], bool):
            f[k] = bool(v)
        elif isinstance(v, str) and len(v) <= 80:
            f[k] = v
    for k, allowed in (("place", ("premises", "home", "away")), ("name", ("own", "other", "inc", "partners")),
                       ("sales", ("low", "high", "unsure")), ("prep", ("general", "hold", "buffet"))):
        if f[k] not in allowed:
            f[k] = DEFAULTS[k]
    if not (facts or {}).get("place"):
        f["place"] = PLACE.get(f["type"], "premises")
    if f["place"] != "premises":
        f["terrace"] = False
    if f["place"] == "away":
        f["renovate"] = f["sign"] = False
    if f["type"] not in FOOD:
        f["alcohol"] = False
    return f


def kind_of(f):
    return "resto" if f["type"] in SERVED else "other"


def _occ_cost(b, f):
    """(sentence, exact amount or None) for the occupancy permit."""
    home = f["place"] == "home"
    if b is None:
        lo, hi, b1, b2 = O.fee_range(kind_of(f))
        return t("From %s (%s) to %s (%s). Choose your borough to see its fee.") % (lang.money(lo), b1, lang.money(hi), b2), None
    fee = O.occ_fee(b, kind_of(f), home)
    if f["type"] in MAYBE and b.get("resto") and not home:
        return t("%s, or %s if the borough counts you as a restaurant. Ask at the counter.") % (
            lang.money(O.occ_fee(b)), lang.money(b["resto"])), None
    return t("%s, set by this borough.") % lang.money(fee), fee


def _sign_cost(b):
    if b is None:
        return t("From %s to %s for one sign, depending on the borough.") % (lang.money(100), lang.money(355)), None
    s = t("At least %s for one sign") % lang.money(b["sign"])
    if b.get("sign_m2"):
        s += t(", or %s per m\u00b2 if that is more") % lang.money(b["sign_m2"])
    if b.get("sign_extra"):
        s += ", " + t(b["sign_extra"])
    return s + ".", None


def build(facts, permit_ids, today, permits=None):
    f = clean(facts)
    ids = list(permit_ids or [])
    b = O.borough(f["borough"])
    c = b["c"] if b else ""
    home, premises = f["place"] == "home", f["place"] == "premises"
    here = f["place"] != "away"
    food = f["type"] in FOOD
    steps = []

    def add(key, tid, title, fr, who, cost, amount, wait, why, needs=(), docs=(), notes=(), src="", topic="", date_note=""):
        have = [s["key"] for s in steps]
        steps.append({"key": key, "id": tid, "title": t(title), "fr": fr, "who": t(who), "cost": cost, "amount": amount, "wait": wait,
                      "why": t(why), "needs": [n for n in needs if n in have], "docs": [t(d) for d in docs], "notes": [t(n) for n in notes if n],
                      "src": src, "topic": topic, "date_note": date_note})

    no_time = t("The official page gives no waiting time.")
    city = "Your borough's permit counter"
    if here:
        add("zoning", "place.zoning", "Ask if your business is allowed at this address", "V\u00e9rification du zonage", city,
            t("The page lists no fee for asking."), None, no_time,
            "The city says to check this before you rent or buy. Zoning decides which businesses may open on each street.",
            docs=["The exact address", "One sentence that says what you will do there"],
            notes=[b.get("quota") if b and (kind_of(f) == "resto" or f["type"] in MAYBE) else None], src="open", topic="occupancy-permit")
    if premises:
        add("lease", "place.lease", "Sign a lease that depends on your permits", "Bail avec condition de permis", "You and the landlord",
            t("Your own agreement."), None, t("As long as you both need."),
            "Ask for a clause that ends the lease without penalty if the borough refuses the permit. Our letter to the landlord asks for it in French.",
            needs=["zoning"], docs=["The borough's answer about zoning, in writing"], topic="commercial-lease")
    if "req" in ids or f["name"] != "own" or "tobacco" in ids or f["hire"]:
        solo, inc, part = O.req_fees(today)
        fee = {"inc": inc, "partners": part}.get(f["name"], solo)
        solo27, inc27, part27 = O.req_fees("2027-01-01")
        fee27 = {"inc": inc27, "partners": part27}.get(f["name"], solo27)
        if f["name"] == "own" and "tobacco" not in ids:
            cost, amount = t("%s, only if you register. It is optional when you trade under your own first and last name.") % lang.money(solo), None
        else:
            cost, amount = t("%s for this kind of business.") % lang.money(fee), fee
        add("req", "legal.req", "Register your business and get your number (NEQ)", "Immatriculation, num\u00e9ro d'entreprise du Qu\u00e9bec (NEQ)",
            "Registraire des entreprises", cost, amount, no_time,
            "Other offices ask for this number. A sole proprietor who uses any other name than their own must register within 60 days of starting.",
            docs=["Your identity and address", "The business name, with a French version", "The start date and what you do"], src="reqfee", topic="register",
            date_note=t("On January 1, 2027 this fee becomes %s.") % lang.money(fee27) if today < "2027-01-01" else "")
    if f["renovate"] and here:
        add("reno", "place.reno", "Get the renovation permit before any work starts", "Permis de transformation", city,
            t("$9.80 for each $1,000 of work, at least %s. Not refunded.") % lang.money(O.reno_fee(0, home)), None, no_time,
            "Changing walls, plumbing, ventilation or the front needs a permit. Do not start before you have it.",
            needs=["zoning", "lease"], docs=["Plans of the space before and after", "The owner's written permission", "An estimate of the cost of the work"],
            notes=["If you renovate, the renovation permit must come before you ask for the occupancy permit." if b and b.get("reno_first") else
                   "Ask your borough if it wants this permit before the occupancy permit."], src="reno", topic="signs-renovations")
    if here:
        cost, amount = _occ_cost(b, f)
        notes = list(b["notes"]) if b else []
        if b and kind_of(f) == "resto":
            notes += b.get("notes_resto") or []
        if home:
            notes += (b.get("notes_home") or []) if b else []
            notes.append("A home business has limits on space, clients and staff. Ask which ones apply before you spend anything.")
        add("occupancy", "place.occupancy", "Get the occupancy permit from your borough", "Certificat (permis) d'occupation", city, cost, amount,
            t(b["wait"]) if b and b.get("wait") else (t("This borough's page gives no waiting time. Ask at the counter.") if b else no_time),
            "The permit belongs to one address and one operator. The permit of the business that was there before you does not count.",
            needs=["zoning", "lease", "reno"], docs=["The owner's written permission (or your lease)", "Your registration (NEQ) or company papers",
            "A plan of the space with its measurements", "The renovation permit, if there is work"], notes=notes, src="occ." + c if c else "occ", topic="occupancy-permit")
    if food:
        add("training", "food.training", "Take the food hygiene course", "Formation en hygi\u00e8ne et salubrit\u00e9 alimentaires", "A trainer recognized by MAPAQ",
            t("Set by the trainer. The official page gives no price."), None, t("Set by the trainer's calendar."),
            "Every food business needs a trained manager. When staff handle food without the manager there, a trained handler must be present.",
            src="foodtrain", topic="food-permits")
        hold, buffet = f["prep"] == "hold", f["prep"] == "buffet"
        fee = 283 if hold else 566 if buffet else 367
        add("mapaq", "food.permit", "Get the MAPAQ food permit before your first sale",
            "Permis de vente au d\u00e9tail (MAPAQ)" if "mapaqRetail" in ids else "Permis de restauration (MAPAQ)", "MAPAQ",
            t("%s a year, plus %s to open the file the first time.") % (lang.money(fee), lang.money(144)), fee + 144, t("2 to 6 weeks."),
            "You may not sell anything before the permit is on your wall. The smallest fine for selling without one is $5,000. The request goes by mail with a cheque or money order.",
            needs=["zoning", "training"], docs=["The form for restaurants and retail", "A cheque or money order", "The date you want to start"],
            notes=["MAPAQ asks you to check with your municipality first.", "In a home kitchen: at most 100 kg a month, sold directly to the people who eat it." if home else None],
            src="mapaq", topic="food-permits")
    if f["alcohol"] or "racj" in ids and f["type"] == "depanneur":
        if f["type"] == "depanneur":
            cost, amount, wait = t("%s when you ask, then %s a year.") % (lang.money(169), lang.money(202)), 169 + 202, t("About 70 days on average.")
        else:
            cost, amount, wait = t("%s when you ask, then %s a year plus $0.75 for each person the room holds (at most $800).") % (
                lang.money(289), lang.money(688)), None, t("About 90 days on average.")
        add("racj", "dep.racj" if f["type"] == "depanneur" else "path.racj", "Ask for the alcohol permit", "Permis d'alcool (RACJ)",
            "R\u00e9gie des alcools, des courses et des jeux", cost, amount, wait,
            "The city says a bar or restaurant needs its occupancy permit before it asks for this one. A public notice is part of the process.",
            needs=["occupancy"], docs=["Your occupancy permit", "Your NEQ", "Your lease or proof you own the place"], src="racjfee", topic="food-permits")
    if f["sign"] and here:
        cost, amount = _sign_cost(b)
        notes = ["French must be clearly larger than any other language: at least twice the space, and just as easy to see."]
        if b:
            notes += (b.get("notes_sign") or []) + ((b.get("notes_sign_home") or []) if home else [])
        if b and not b.get("sign_occ"):
            notes.append("Ask if the borough wants the occupancy permit first: some do.")
        add("sign", "place.sign", "Get the sign permit, then put up the sign", "Permis d'enseigne", city, cost, amount,
            t(b["sign_wait"]) if b and b.get("sign_wait") else no_time,
            "This borough wants your occupancy permit, or proof that you asked for it, before it looks at a sign." if b and b.get("sign_occ") else
            "A sign on or in front of a building needs its own permit. Do not order the sign before you have it.",
            needs=["occupancy"], docs=["A drawing of the sign with its size and colours", "A photo of the front of the building", "The owner's written permission"],
            notes=notes, src="sign." + c if c else "sign", topic="signs-renovations")
    if f["terrace"]:
        cost = t("The borough's page gives no fee. Ask at the counter.") if b and not b["terr"] else (
            t("%s. Rent for the public space may come on top.") % t(b["terr"]) if b else t("Each borough sets its own. Choose your borough to see it."))
        add("terrace", "cafe.terrace" if f["type"] == "cafe" else "path.terrace", "Ask for the terrace permit", "Permis de terrasse sur le domaine public", city,
            cost, None, no_time, "Tables on the sidewalk or in the street are on public property, so they need their own permit every season.",
            needs=["occupancy"], docs=["A plan with the tables and the free walking space", "Proof of insurance"], src="terr." + c if c else "terr", topic="signs-renovations")
    forced = f["alcohol"] or "tobacco" in ids or f["type"] == "depanneur"
    why = ("You sell alcohol or tobacco, so the QST is required from your first sale, even if your sales are small." if forced else
           "You expect more than $30,000 of sales in four quarters, so both taxes will be required." if f["sales"] == "high" else
           "Below $30,000 of sales in four quarters this is optional. Many people register early to get back the tax on what they buy.")
    add("taxes", "legal.taxes", "Register for the GST and QST" if forced or f["sales"] == "high" else "Decide if you register for the GST and QST",
        "Inscription aux fichiers de la TPS et de la TVQ", "Revenu Qu\u00e9bec", t("Free."), 0, no_time, why, needs=["req"],
        docs=["Your NEQ", "Your social insurance number if you are a sole proprietor"], src="gst", topic="gst-qst")
    if f["hire"]:
        add("employer", "hire.register", "Register as an employer", "Inscription comme employeur", "Revenu Qu\u00e9bec, CRA and CNESST", t("Free. You pay contributions on wages."), 0,
            no_time, "The CNESST gives you 60 days from the first day of your first worker, and lets you register up to 30 days before.",
            needs=["req"], docs=["Your NEQ", "The first day of work", "The wages you expect to pay this year"], src="cnesst", topic="hiring")
    for pid in ids:   # trade permits: the texts of the permit cards (their own, older check date)
        p = (permits or {}).get(pid)
        if pid in TRADES and p and not (pid == "autoDecree" and not f["hire"]):
            add(pid, TRADES[pid], p["name"], p["fr"], p["who"], t(p["cost"]) + ".", None, no_time, p["when"], needs=["req"] if pid != "dogwalker" else [], src=pid,
                topic=p.get("topic") or "")
    return {"facts": f, "borough": b, "steps": steps,
            "known": round(sum(s["amount"] for s in steps if s["amount"]), 2),
            "unknown": [s["title"] for s in steps if s["amount"] is None and s["key"] not in ("zoning", "lease")]}


def status(steps, done):
    """What can start today. A step is ready when every step it needs is ticked."""
    done = set(done or [])
    ticked = [s["key"] for s in steps if s["id"] in done]
    out = {"done": ticked, "ready": [], "waiting": []}
    for s in steps:
        if s["key"] not in ticked:
            out["waiting" if [n for n in s["needs"] if n not in ticked] else "ready"].append(s["key"])
    return out


def door(steps, done):
    """The shopfront: which parts are lit, and which papers keep the door closed."""
    done = set(done or [])
    have = {s["key"]: s["id"] in done for s in steps}
    must = [s for s in steps if s["key"] in ("occupancy", "mapaq", "req") + LICENCES]
    missing = [s["title"] for s in must if s["id"] not in done]
    return {"sign": have.get("sign", True), "permit": have.get("occupancy", True), "food": have.get("mapaq", True), "neq": have.get("req", True),
            "lights": have.get("lease", have.get("zoning", True)), "terrace": have.get("terrace", False), "open": not missing, "missing": missing}


def compare(kind="other", home=False):
    rows = sorted([(O.occ_fee(b, kind, home), b["name"], b["c"]) for b in O.BOROUGHS])
    return [{"fee": r[0], "name": r[1], "c": r[2]} for r in rows]

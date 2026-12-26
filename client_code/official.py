"""Facts from official pages, each with its link and the day someone really read that page. Pure Python.

    SOURCES     {id: {"title", "url", "fr" (French page or ""), "checked"}}; borough pages are "occ.PMR", "sign.PMR", "terr.PMR"
    BOROUGHS    the 19 boroughs with their own fees and rules (code, name, occ, sign, terr, counter, notes ...)
    source(id)  one source; borough ids are built on the fly
    checked(id, confirmed)   the date to show: a later confirmation from the admin list wins (server table source_checks)
    all_ids()   every source, for the "Oldest first" list on #sources and in Admin

Rule for whoever edits this: "checked" moves only when you opened the page and compared the fact. A "2026-10" date means
"checked in October 2026" (the first round of guides). If a page gives no price or time, say so; never estimate.
Texts are English keys for lang.t(); lang files are theme/assets/bb-fr.js and bb-es.js."""

DAY = "2026-12-26"
_Q = "https://www.quebec.ca/"
_RQ = "https://www.revenuquebec.ca/en/"
_MTL = "https://montreal.ca/"
OCC_EN = _MTL + "en/how-to/get-occupancy-permit-commercial-industrial-or-professional-activity"
OCC_FR = _MTL + "demarches/obtenir-un-permis-doccupation-pour-activite-commerciale-industrielle-ou-professionnelle"
SIGN_EN, SIGN_FR = _MTL + "en/how-to/get-commercial-sign-permit", _MTL + "demarches/obtenir-un-permis-denseigne-commerciale"
TERR_EN = _MTL + "en/how-to/apply-permit-to-build-commercial-terrace-public-property"
TERR_FR = _MTL + "demarches/demander-un-permis-pour-amenager-une-terrasse-commerciale-sur-le-domaine-public"


def _src(title, url, fr="", checked=DAY):
    return {"title": title, "url": url, "fr": fr, "checked": checked}


SOURCES = {
    "open": _src("City of Montréal: open a business", _MTL + "en/articles/open-business-or-launch-company-18507",
                 _MTL + "articles/ouvrir-un-commerce-ou-lancer-une-entreprise-18507"),
    "occ": _src("City of Montréal: occupancy permit", OCC_EN, OCC_FR),
    "sign": _src("City of Montréal: commercial sign permit", SIGN_EN, SIGN_FR),
    "terr": _src("City of Montréal: terrace on public property", TERR_EN, TERR_FR),
    "reno": _src("City of Montréal: what a renovation permit costs", _MTL + "articles/renovations-combien-coute-un-permis-2715"),
    "mapaq": _src("MAPAQ: restaurant and retail food permits", _Q + "entreprises-et-travailleurs-autonomes/industries/industrie-bioalimentaire/permis-alimentaires/permis-restauration-vente-detail"),
    "foodtrain": _src("MAPAQ: required food hygiene training", _Q + "sante/alimentation/salubrite-aliments-prevention-risques/etablissements-alimentaires/hygiene-nettoyage/formation-obligatoire-hygiene-salubrite-alimentaires"),
    "racjfee": _src("RACJ: alcohol permit fees", "https://www.racj.gouv.qc.ca/alcool/boite-a-outils/frais-et-droits-payables-se-rattachant-au-secteur-de-lalcool"),
    "req": _src("Registraire des entreprises: registering", _Q + "en/businesses-and-self-employed-workers/start-entreprise/register-constitute-enterprise"),
    "reqfee": _src("Registraire des entreprises: all fees", _Q + "en/businesses-and-self-employed-workers/registraire-entreprises-fees/all-fees",
                   _Q + "entreprises-et-travailleurs-autonomes/tarifs-registraire-entreprises/tous-tarifs"),
    "reqdma": _src("Registraire des entreprises: yearly updating declaration", _Q + "entreprises-et-travailleurs-autonomes/mettre-a-jour-informations/declaration-mise-a-jour/annuelle"),
    "gstfile": _src("Revenu Québec: GST and QST filing dates", _RQ + "businesses/consumption-taxes/gsthst-and-qst/reporting-gsthst-and-qst/filing-frequency/"),
    "gst": _src("Revenu Québec: registering for the GST and QST", _RQ + "businesses/consumption-taxes/gsthst-and-qst/registering-for-the-gst-and-qst/"),
    "cragst": _src("Canada Revenue Agency: when to register for and start charging the GST", "https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/when-register-charge.html"),
    "cradates": _src("Canada Revenue Agency: tax deadlines for self-employed people", "https://www.canada.ca/en/services/taxes/resources-for-small-and-medium-businesses/2026-tax-deadlines-canadian-businesses-self-employed-individuals.html"),
    "rl1": _src("Revenu Québec: filing RL-1 slips", _RQ + "businesses/source-deductions-and-employer-contributions/filing-rl-slips-and-the-rl-1-summary-general-information/"),
    "cnesst": _src("CNESST: registering as an employer", "https://www.cnesst.gouv.qc.ca/fr/demarches-formulaires/employeurs/inscription-cnesst"),
    "cnsal": _src("CNESST: yearly statement of wages", "https://www.cnesst.gouv.qc.ca/fr/demarches-formulaires/employeurs/assurance-sante-securite-travail/obligations-annuelles-prime-assurance/declaration-salaires/obligation-declarer-salaires"),
    "oqlf": _src("OQLF: signs, trademarks and business names", "https://www.oqlf.gouv.qc.ca/francisation/entreprises/affichage-marques-noms.html"),
    "pme": _src("PME MTL: free advice for businesses in Montréal", "https://pmemtl.com/en", "https://pmemtl.com/"),
    "futur": _src("Futurpreneur: loans for founders aged 18 to 39", "https://futurpreneur.ca/en/offering/core-startup/", "https://futurpreneur.ca/fr/"),
    "evol": _src("Evol: loans for diverse and inclusive businesses", "https://evol.ca/en", "https://evol.ca/"),
    "ccmm": _src("Chamber of Commerce of Metropolitan Montréal: who helps businesses", "https://www.ccmm.ca/en/business-support---organizations-serving-all-regions"),
    "statcan": _src("Statistics Canada: languages spoken in Montréal, 2021 Census", "https://www150.statcan.gc.ca/n1/daily-quotidien/220817/g-a007-eng.htm"),
    # not opened again today: the date from the first round stays
    "employer": _src("Revenu Québec: source deductions", _RQ + "businesses/source-deductions-and-employer-contributions/", "", "2026-10"),
    "tobacco": _src("Revenu Québec: tobacco tax", _RQ + "businesses/consumption-taxes/tobacco-tax/", "", "2026-10"),
    "rbq": _src("Régie du bâtiment du Québec", "https://www.rbq.gouv.qc.ca/en/", "https://www.rbq.gouv.qc.ca/", "2026-10"),
    "cmeq": _src("Corporation des maîtres électriciens du Québec", "https://www.cmeq.org/", "", "2026-10"),
    "cmmtq": _src("Corporation des maîtres mécaniciens en tuyauterie du Québec", "https://www.cmmtq.org/", "", "2026-10"),
    "dogwalker": _src("City of Montréal: dog walker permit", _MTL + "demarches/obtenir-ou-renouveler-un-permis-pour-promeneur-de-chiens", "", "2026-10"),
    "animals15": _src("MAPAQ: permit for 15 or more cats or dogs", "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/agriculture-pecheries-alimentation/sante-animale/obligations/permis-chats-chiens/FO_Formulaire_permis_chatschiens_ProprioGardien_MAPAQ.pdf", "", "2026-10"),
    "daycare": _src("Québec: recognized home childcare", _Q + "famille-et-soutien-aux-personnes/enfance/garderies-et-services-de-garde/reconnus-non-reconnus", "", "2026-10"),
    "itinerant": _src("Office de la protection du consommateur: merchants", "https://www.opc.gouv.qc.ca/en/merchant/", "https://www.opc.gouv.qc.ca/commercant/", "2026-10"),
    "heavyVehicle": _src("Commission des transports du Québec", "https://www.ctq.gouv.qc.ca/", "", "2026-10"),
    "drone": _src("Transport Canada: drone safety", "https://tc.canada.ca/en/aviation/drone-safety", "https://tc.canada.ca/fr/aviation/securite-drones", "2026-10"),
    "autoDecree": _src("Comité paritaire de l'industrie des services automobiles", "https://www.cpamontreal.ca/", "", "2026-10"),
}

# occ: what the permit costs. "resto" / "bar" = the fee the page gives for those uses when it differs.
# occ_home: the fee for a business inside a home when it differs. first / wait / valid / notes = sentences from that page.
# sign: smallest fee for one sign; sign_m2: the price per square metre when the page gives one; sign_extra: other fees.
# sign_occ: True when the page asks for the occupancy permit, or proof you applied, before it accepts a sign file.
# terr: the fixed fees on the page (rent for the public space comes on top); None = the page gives no fee.
BOROUGHS = [
    {"c": "AC", "name": "Ahuntsic-Cartierville", "occ": 237, "sign": 237, "sign_m2": 15, "terr": "$362, plus $133.16 per m\u00b2",
     "counter": "555 rue Chabanel Ouest, suite 600",
     "notes": [], "notes_home": ["In a home: at most 50 m\u00b2 or a third of the home, with its own separate entrance from outside."]},
    {"c": "ANJ", "name": "Anjou", "occ": 250, "sign": 150, "sign_m2": 15, "sign_extra": "plus $100 per sign when a design review (PIIA) applies", "terr": "$50",
     "counter": "7171 rue Bombardier, 2nd floor, 514 493-5115", "notes": [], "notes_sign": ["Sign files are handed in by appointment."]},
    {"c": "CDNNDG", "name": "C\u00f4te-des-Neiges\u2013Notre-Dame-de-Gr\u00e2ce", "occ": 317, "sign": 317, "sign_occ": True, "terr": "$335 plus $55",
     "counter": "5160 boulevard D\u00e9carie", "notes": ["The fee is not refunded."], "quota": "This borough limits the streets where a new fast-food restaurant may open."},
    {"c": "IBZSGV", "name": "L'\u00cele-Bizard\u2013Sainte-Genevi\u00e8ve", "occ": 301.40, "sign": 316.50, "sign_extra": "plus $233.20 when a design review (PIIA) applies", "terr": None,
     "counter": "15795 boulevard Gouin Ouest", "notes": ["The permit ends if the space is not in use within 3 months, or stays empty for more than 6 months."]},
    {"c": "LCH", "name": "Lachine", "occ": 100, "sign": 100, "sign_m2": 10, "terr": "$55 plus $25, $30 per m\u00b2 and a $1,000 deposit",
     "counter": "", "notes": ["The page asks for plans sealed by an architect, or a certificate of compliance."], "notes_sign": ["Sign requests are made online only."]},
    {"c": "LSL", "name": "LaSalle", "occ": 300, "sign": 300, "terr": "$500", "counter": "55 avenue Dupras, by appointment",
     "notes": ["The permit ends if the space is not in use within 3 months.", "Bring a copy of your registration (NEQ)."], "notes_sign": ["A sign permit ends after 3 months if the sign is not up."]},
    {"c": "PMR", "name": "Le Plateau-Mont-Royal", "occ": 376, "resto": 972.25, "bar": 972.25, "sign": 273, "terr": "$149.25, plus a share of the land value",
     "counter": "201 avenue Laurier Est, 5th floor", "wait": "Someone contacts you within 14 days. The page gives no time for the permit itself.",
     "notes": [], "quota": "This borough limits how many restaurants, bars and breweries may open on each stretch of street. Ask before you sign anything."},
    {"c": "SO", "name": "Le Sud-Ouest", "occ": 348, "resto": 639, "bar": 628, "sign": 355, "sign_m2": 40, "sign_extra": "plus $203 when a design review (PIIA) applies", "terr": "$709, plus $65 to $245 per m\u00b2",
     "counter": "", "notes": ["The permit must be displayed in the shop.", "New premises, a change of use or building work can mean a conversion permit first."], "notes_sign_home": ["No sign is allowed for a business inside a home."]},
    {"c": "MHM", "name": "Mercier\u2013Hochelaga-Maisonneuve", "occ": 320.85, "sign": 320.85, "sign_m2": 39.33, "terr": "$320.85 plus $65.22 and $44.77, and $15.25 per m\u00b2", "counter": "", "notes": []},
    {"c": "MTN", "name": "Montr\u00e9al-Nord", "occ": 263, "sign": 263, "terr": "$92", "counter": "4241 place de l'H\u00f4tel-de-Ville",
     "notes": ["The permit is cancelled if the space is not in use within 6 months."]},
    {"c": "OUT", "name": "Outremont", "occ": 420, "occ_home": 240, "sign": 240, "terr": "$479.44, plus $165 per m\u00b2", "counter": "1431 avenue Van Horne, 2nd floor",
     "notes": ["The borough asks you to come to the counter first."], "notes_sign": ["Two signs at most."]},
    {"c": "PFDROX", "name": "Pierrefonds-Roxboro", "occ": 250, "occ_home": 125, "sign": 120, "terr": None, "counter": "13665 boulevard de Pierrefonds",
     "notes": [], "notes_sign": ["You have 90 days to put up the sign, with one free renewal."]},
    {"c": "RDPPAT", "name": "Rivi\u00e8re-des-Prairies\u2013Pointe-aux-Trembles", "occ": 242, "sign": 187.50, "sign_m2": 13.25, "terr": "$57, or $123 in all", "counter": "12090 rue Notre-Dame Est", "notes": []},
    {"c": "RPP", "name": "Rosemont\u2013La Petite-Patrie", "occ": 264, "resto": 630, "bar": 948, "sign": 354, "sign_m2": 41, "sign_occ": True, "terr": "$328 plus $91, and $128 per m\u00b2",
     "counter": "5650 rue D'Iberville, 2nd floor", "wait": "6 to 8 weeks on average once every document is in. The borough does not guarantee it.",
     "sign_wait": "8 to 10 weeks on average. The sign must be up within 6 months.", "reno_first": True,
     "notes": []},
    {"c": "SLR", "name": "Saint-Laurent", "occ": 311, "sign": 248, "terr": None, "counter": "777 boulevard Marcel-Laurin", "notes": [], "notes_sign": ["Sign requests are made in person."]},
    {"c": "SLN", "name": "Saint-L\u00e9onard", "occ": 189, "sign": 327, "sign_occ": True, "terr": None, "counter": "8400 boulevard Lacordaire",
     "notes": ["The permit must be used within 6 months."], "notes_sign": ["Sign work must start within 3 months. The sign permit is valid for 6 months."]},
    {"c": "VRD", "name": "Verdun", "occ": 288, "sign": 221, "sign_m2": 23, "sign_occ": True, "terr": "$414, plus $56 per m\u00b2, with $2 million of insurance",
     "counter": "4555 rue de Verdun, suite 109", "notes": [], "notes_resto": ["Bars and restaurants must ask at the counter."], "notes_sign": ["Every sign is reviewed by the borough's planning committee."]},
    {"c": "VM", "name": "Ville-Marie", "occ": 281, "sign": 203, "sign_m2": 15, "sign_occ": True, "terr": "$150 plus $83, and $6 or $12 per m\u00b2",
     "counter": "800 boulevard De Maisonneuve Est, ground floor", "notes": ["There is an extra fee when your use needs a conditional-use authorization."]},
    {"c": "VSMPE", "name": "Villeray\u2013Saint-Michel\u2013Parc-Extension", "occ": 307, "sign": 317, "sign_m2": 20, "sign_occ": True, "terr": "$165 plus $54, and $130 per m\u00b2",
     "counter": "", "notes": ["The permit must be used within 6 months."], "notes_sign": ["The sign must be up within 6 months."]},
]
_BY_CODE = {b["c"]: b for b in BOROUGHS}
_BY_NAME = {b["name"]: b for b in BOROUGHS}


def borough(key):
    """By code ("PMR") or by the full name stored on plans. None for "Another city" and "Not decided yet"."""
    return _BY_CODE.get(key or "") or _BY_NAME.get(key or "")


def occ_fee(b, kind="other", home=False):
    """The occupancy fee this borough's page gives for a use: kind = "resto", "bar" or "other"."""
    if home and b.get("occ_home"):
        return b["occ_home"]
    return b.get(kind) or b["occ"]


def fee_range(kind="other"):
    """(lowest, highest, lowest borough, highest borough)."""
    rows = sorted([(occ_fee(b, kind), b["name"]) for b in BOROUGHS])
    return rows[0][0], rows[-1][0], rows[0][1], rows[-1][1]


def source(sid):
    if "." in sid:
        base, c = sid.split(".", 1)
        b = _BY_CODE.get(c)
        if b is None or base not in ("occ", "sign", "terr"):
            return None
        s = SOURCES[base]
        return {"title": s["title"], "borough": b["name"], "url": s["url"] + "?arrondissement=" + c, "fr": s["fr"] + "?arrondissement=" + c, "checked": s["checked"]}
    return SOURCES.get(sid)


def all_ids():
    return [k for k in SOURCES] + ["%s.%s" % (k, b["c"]) for k in ("occ", "sign", "terr") for b in BOROUGHS]


def checked(sid, confirmed=None):
    """The true date. confirmed = {source id: "YYYY-MM-DD"} from the server; only a later date counts."""
    s = source(sid)
    if s is None:
        return ""
    later = (confirmed or {}).get(sid) or ""
    return later if later > s["checked"] else s["checked"]


def link(sid, code="en"):
    s = source(sid)
    if s is None:
        return ""
    return s["fr"] if code == "fr" and s["fr"] else s["url"]


# ---------------------------------------------------------------- fees that change on a date
def req_fees(iso):
    """Registraire des entreprises fees for a registration on this day: (sole proprietor, incorporation, partnership)."""
    return (42, 410, 65) if (iso or "") >= "2027-01-01" else (41, 397, 63)


def reno_fee(cost, home=False):
    """City of Montr\u00e9al: $9.80 for each $1,000 of work, at least $491.70 (commercial or mixed) or $167.40 (home)."""
    return max(round(float(cost or 0) / 1000.0 * 9.80, 2), 167.40 if home else 491.70)

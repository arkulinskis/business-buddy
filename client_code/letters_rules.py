"""Letters in French (#letters): the free ones, and how any letter is filled in. Pure Python, nothing is ever sent.

    FREE       letters everyone gets: writing to the city, to MAPAQ, and the permit clause for the landlord
    fill(letter, values) -> [("text", "...") | ("gap", "[adresse du local]")] pieces, so the page can mark what is still missing
    plain(letter, values) -> the letter as one text to copy or print
letter = {"id", "title", "to", "when", "says": [plain explanation, one per paragraph], "fields": [key], "body": French text with {key}}
FIELDS: key -> (label in the reader's language, what an empty field looks like inside the French letter).
The six other letters live in server_code/letters_data.py (Lifetime access) in the same shape."""

FIELDS = {
    "nom": ("Your name", "votre nom"), "entreprise": ("Name of your business", "nom de l'entreprise"), "adresse": ("Address of the space", "adresse du local"),
    "activite": ("What you will do there, in French if you can", "votre activit\u00e9, par exemple \u00ab caf\u00e9 de 20 places \u00bb"),
    "telephone": ("Your phone", "votre t\u00e9l\u00e9phone"), "courriel": ("Your email", "votre courriel"),
    "proprietaire": ("Name of the landlord", "nom du propri\u00e9taire"), "date": ("Date", "date"), "dossier": ("File number", "num\u00e9ro de dossier"),
    "travaux": ("The work, in a few words", "description des travaux"), "mois": ("How many months", "nombre de mois"),
    "fournisseur": ("Name of the supplier", "nom du fournisseur"), "produits": ("What you want to buy", "produits"),
    "montant": ("Amount in dollars", "montant"), "projet": ("What the money is for", "utilisation du financement"),
    "client": ("Name of the customer", "nom du client"), "facture": ("Invoice number", "num\u00e9ro de la facture"),
    "ouverture": ("Opening day", "date d'ouverture"), "heures": ("Hours of the work", "heures des travaux"),
}

FREE = [
    {"id": "zonage", "title": "Ask the borough if your business is allowed at an address", "to": "The permit counter of the borough",
     "when": "Before you sign a lease. Send it by email so the answer is in writing.",
     "says": ["You say who you are and which address you are looking at.", "You ask if zoning allows your business there, and if a limit on distance or number applies.",
              "You ask which permits you need, in which order, what they cost and how long they take.", "You ask for the answer by email."],
     "fields": ["activite", "adresse", "nom", "telephone", "courriel"],
     "body": """Objet : Usage permis au {adresse}

Bonjour,

Je pr\u00e9pare l'ouverture d'une entreprise ({activite}) et j'envisage de louer un local situ\u00e9 au {adresse}.

Avant de signer un bail, j'aimerais savoir si le zonage autorise cet usage \u00e0 cette adresse. Pourriez-vous aussi me dire si une r\u00e8gle de distance ou un nombre maximal d'\u00e9tablissements s'applique sur cette rue?

Pourriez-vous m'indiquer les permis \u00e0 demander, dans quel ordre, ainsi que leur co\u00fbt et le d\u00e9lai habituel de traitement?

J'aimerais recevoir votre r\u00e9ponse par courriel, afin de pouvoir la conserver dans mon dossier.

Merci de votre aide.

{nom}
{telephone}
{courriel}"""},
    {"id": "clause", "title": "Ask the landlord for a permit clause", "to": "The landlord or their agent",
     "when": "When you like the space but do not have the permits yet.",
     "says": ["You confirm that you are interested in the space.", "You propose a sentence for the lease: if the borough refuses a permit by a certain date, the lease ends and you get your deposit back.",
              "You ask for written permission to file the permit requests, because the borough wants it.", "Have a lawyer or notary read the lease before you sign: this letter is not legal advice."],
     "fields": ["proprietaire", "adresse", "activite", "date", "nom", "telephone"],
     "body": """Objet : Local situ\u00e9 au {adresse}, condition relative aux permis

Bonjour {proprietaire},

Je vous remercie de m'avoir fait visiter le local situ\u00e9 au {adresse}. J'aimerais y exploiter l'entreprise suivante : {activite}.

Avant de signer, je souhaite ajouter au bail la condition suivante :

\u00ab Le pr\u00e9sent bail est conditionnel \u00e0 l'obtention, par le locataire, du permis d'occupation et des autres permis n\u00e9cessaires \u00e0 l'exploitation de son entreprise. Si l'un de ces permis est refus\u00e9, ou n'est pas d\u00e9livr\u00e9 au plus tard le {date}, le locataire peut mettre fin au bail par avis \u00e9crit, sans p\u00e9nalit\u00e9, et le d\u00e9p\u00f4t lui est rembours\u00e9. \u00bb

L'arrondissement demande aussi une autorisation \u00e9crite du propri\u00e9taire pour traiter les demandes de permis. Accepteriez-vous de me la fournir?

Je reste \u00e0 votre disposition pour en discuter.

Cordialement,

{nom}
{telephone}"""},
    {"id": "suivi", "title": "Follow up on a permit request", "to": "The permit counter of the borough",
     "when": "When you have heard nothing and want to know what is missing.",
     "says": ["You name your file and the day you sent it.", "You ask if the file is complete and which document is missing.", "You ask for an idea of the date, and say when you hope to open."],
     "fields": ["dossier", "date", "adresse", "ouverture", "nom", "telephone"],
     "body": """Objet : Suivi de la demande de permis {dossier}

Bonjour,

Le {date}, j'ai d\u00e9pos\u00e9 une demande de permis pour le local situ\u00e9 au {adresse}. Le num\u00e9ro de dossier est {dossier}.

Pourriez-vous me confirmer que le dossier est complet? S'il manque un document, dites-moi lequel et je vous le ferai parvenir rapidement.

Je pr\u00e9vois ouvrir le {ouverture}. Pourriez-vous me donner une id\u00e9e du moment o\u00f9 la demande sera trait\u00e9e?

Merci de votre suivi.

{nom}
{telephone}"""},
    {"id": "mapaq", "title": "Ask MAPAQ which food permit you need", "to": "MAPAQ, the food permit service",
     "when": "Before you fill in the form, if you are not sure of the category.",
     "says": ["You describe what you will prepare and sell, and where.", "You ask which permit and which category fit.", "You ask what the kitchen needs before the permit can be issued, and who must have the hygiene training."],
     "fields": ["activite", "produits", "adresse", "ouverture", "nom", "telephone", "courriel"],
     "body": """Objet : Choix du permis alimentaire

Bonjour,

Je pr\u00e9pare l'ouverture d'une entreprise alimentaire ({activite}) au {adresse}. L'ouverture est pr\u00e9vue le {ouverture}.

Voici ce que je compte pr\u00e9parer ou vendre : {produits}.

Pourriez-vous m'indiquer le permis et la cat\u00e9gorie qui correspondent \u00e0 ces activit\u00e9s?

J'aimerais \u00e9galement savoir quels am\u00e9nagements sont exig\u00e9s dans la cuisine avant la d\u00e9livrance du permis, et quelles personnes doivent avoir suivi la formation en hygi\u00e8ne et salubrit\u00e9 alimentaires.

Merci de votre aide.

{nom}
{telephone}
{courriel}"""},
]


def fill(letter, values):
    """The French text cut into pieces: filled text and the gaps that are still open."""
    out, rest = [], letter["body"]
    while "{" in rest:
        a, b = rest.split("{", 1)
        key, rest = b.split("}", 1)
        if a:
            out.append(("text", a))
        v = " ".join(str((values or {}).get(key) or "").split())[:200]
        out.append(("text", v) if v else ("gap", "[" + FIELDS[key][1] + "]"))
    if rest:
        out.append(("text", rest))
    return out


def plain(letter, values):
    return "".join(p[1] for p in fill(letter, values))

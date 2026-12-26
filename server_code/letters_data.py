"""Six more letters in French (Lifetime access). Same shape as client_code/letters_rules.py FREE; the text only leaves the
server for people who may read it (letters_list). Free letters cover everything the city, MAPAQ and the permits need."""
import anvil.server
import anvil.users

from . import Lifetime

LETTERS = [
    {"id": "loyer", "title": "Ask for free months of rent during the work", "to": "The landlord or their agent",
     "when": "When the space needs work before you can open.",
     "says": ["You describe the work and why the space cannot earn money during it.", "You ask for some months without rent and offer to improve the space in return.", "You ask who pays for which part, and you ask for the answer in writing."],
     "fields": ["proprietaire", "adresse", "travaux", "mois", "nom", "telephone"],
     "body": """Objet : Local situ\u00e9 au {adresse}, gratuit\u00e9 de loyer pendant les travaux

Bonjour {proprietaire},

Le local situ\u00e9 au {adresse} me convient, mais il faut y faire des travaux avant l'ouverture : {travaux}.

Pendant ces travaux, je ne pourrai ni recevoir de clients ni r\u00e9aliser de ventes. Je vous propose donc une gratuit\u00e9 de loyer de {mois} mois \u00e0 compter du d\u00e9but du bail. En contrepartie, les am\u00e9liorations apport\u00e9es au local y resteront \u00e0 la fin du bail.

Pourriez-vous aussi me pr\u00e9ciser quels travaux seront \u00e0 votre charge, notamment pour la ventilation, l'\u00e9lectricit\u00e9 et la plomberie?

Si cette proposition vous convient, j'aimerais qu'elle soit inscrite dans le bail.

Cordialement,

{nom}
{telephone}"""},
    {"id": "soumission", "title": "Ask a contractor for a quote", "to": "A contractor with an RBQ licence",
     "when": "Send the same letter to three contractors, so the prices can be compared.",
     "says": ["You describe the space and the work.", "You ask for a written price with the details, the dates and the payment terms.", "You ask for the RBQ licence number and proof of insurance."],
     "fields": ["adresse", "travaux", "date", "nom", "telephone", "courriel"],
     "body": """Objet : Demande de soumission pour des travaux au {adresse}

Bonjour,

Je cherche un entrepreneur pour r\u00e9aliser les travaux suivants dans un local commercial situ\u00e9 au {adresse} : {travaux}.

Pourriez-vous venir visiter le local et me remettre une soumission \u00e9crite d'ici le {date}? J'aimerais y trouver le d\u00e9tail des travaux et des mat\u00e9riaux, le prix avant et apr\u00e8s taxes, la dur\u00e9e pr\u00e9vue et les modalit\u00e9s de paiement.

Merci d'y joindre votre num\u00e9ro de licence de la R\u00e9gie du b\u00e2timent du Qu\u00e9bec et une preuve d'assurance responsabilit\u00e9 civile.

Au plaisir de vous rencontrer,

{nom}
{telephone}
{courriel}"""},
    {"id": "fournisseur", "title": "Open an account with a supplier", "to": "A wholesaler or supplier",
     "when": "A few weeks before opening, to get prices for businesses.",
     "says": ["You introduce your business and the opening day.", "You say what you want to buy.", "You ask for the price list, the smallest order, the delivery days and the payment terms."],
     "fields": ["fournisseur", "entreprise", "adresse", "ouverture", "produits", "nom", "telephone", "courriel"],
     "body": """Objet : Ouverture d'un compte commercial, {entreprise}

Bonjour,

Je m'appelle {nom} et j'ouvrirai {entreprise} au {adresse} le {ouverture}.

Je souhaite ouvrir un compte chez {fournisseur} pour l'achat des produits suivants : {produits}.

Pourriez-vous me faire parvenir votre liste de prix, le montant minimal de commande, les jours de livraison dans mon secteur et vos modalit\u00e9s de paiement?

Si vous avez un formulaire d'ouverture de compte, je le remplirai volontiers.

Merci et \u00e0 bient\u00f4t,

{nom}
{entreprise}
{telephone}
{courriel}"""},
    {"id": "financement", "title": "Ask for a meeting about a loan", "to": "Your bank, your caisse or a lender",
     "when": "When your budget and your cash plan are ready.",
     "says": ["You name your business and the amount you are looking for.", "You say what the money will pay for.", "You ask for a meeting and for the list of documents to bring."],
     "fields": ["entreprise", "activite", "montant", "projet", "nom", "telephone", "courriel"],
     "body": """Objet : Demande de rendez-vous pour un financement d'entreprise

Bonjour,

Je pr\u00e9pare l'ouverture de {entreprise} ({activite}) \u00e0 Montr\u00e9al et je cherche un financement de {montant} $.

Cette somme servira \u00e0 ce qui suit : {projet}.

Mon budget de d\u00e9marrage et mes pr\u00e9visions de tr\u00e9sorerie pour la premi\u00e8re ann\u00e9e sont pr\u00eats. Pourrions-nous fixer un rendez-vous pour en parler?

Pourriez-vous aussi m'envoyer la liste des documents \u00e0 apporter?

Merci de votre attention.

{nom}
{telephone}
{courriel}"""},
    {"id": "voisins", "title": "Tell the neighbours about the work and the opening", "to": "The people who live and work next door",
     "when": "A week before the work begins. A paper under the door is fine.",
     "says": ["You introduce yourself and what is opening.", "You say when the work takes place and apologize for the noise.", "You give your phone number and invite them to the opening."],
     "fields": ["nom", "entreprise", "adresse", "date", "heures", "ouverture", "telephone"],
     "body": """Bonjour,

Je m'appelle {nom} et j'ouvrirai bient\u00f4t {entreprise} au {adresse}.

Des travaux commenceront le {date}. Ils auront lieu aux heures suivantes : {heures}. Je vous prie d'excuser le bruit que cela pourrait causer. Je ferai tout pour le limiter.

Si quelque chose vous d\u00e9range, appelez-moi directement au {telephone}. Je pr\u00e9f\u00e8re le savoir tout de suite.

L'ouverture est pr\u00e9vue le {ouverture}. Passez nous voir, vous serez les bienvenus!

{nom}
{entreprise}"""},
    {"id": "facture", "title": "Remind a customer about an unpaid invoice", "to": "A business that has not paid you",
     "when": "The first reminder, a few days after the date on the invoice.",
     "says": ["You name the invoice, the amount and the date it was due.", "You ask politely for the payment, or the date it will come.", "You thank them if the payment is already on its way."],
     "fields": ["client", "facture", "montant", "date", "nom", "entreprise", "telephone"],
     "body": """Objet : Rappel, facture {facture}

Bonjour {client},

Sauf erreur de ma part, la facture {facture}, d'un montant de {montant} $, est toujours impay\u00e9e. Elle \u00e9tait payable le {date}.

Pourriez-vous effectuer le paiement au cours des prochains jours, ou me dire \u00e0 quelle date je peux l'attendre?

Si le paiement a d\u00e9j\u00e0 \u00e9t\u00e9 envoy\u00e9, merci de ne pas tenir compte de ce message.

Cordialement,

{nom}
{entreprise}
{telephone}"""},
]


@anvil.server.callable
def letters_list():
    """Titles for everyone; the letters themselves only with Lifetime access (always while the sale is off)."""
    user = anvil.users.get_user()
    allowed = Lifetime.unlocked(user, was_free=True)
    if allowed:
        return {"ok": True, "unlocked": True, "letters": [dict(x) for x in LETTERS]}
    return {"ok": True, "unlocked": False, "letters": [{"id": x["id"], "title": x["title"], "to": x["to"], "when": x["when"], "locked": True} for x in LETTERS]}

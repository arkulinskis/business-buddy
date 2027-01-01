"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Rule for this app: legal duties, permits, deadlines and safety information are never paid.
"""
APP_NAME = "Business Buddy"
FREE = [
    "Every guide, the permit path, fees and deadlines",
    "The lease check and the letters to the city and MAPAQ",
    "One launch plan with its budget and cash plan",
]
PAID = [
    "72 recordings: the course read aloud, 3 hours",
    "All ten letters in French, with explanations",
    "More than one launch plan",
    "Up to three versions of each cash plan, side by side",
]
PRICE = 19
CAPS = {}
FREE_CAPS = {}

"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    PRICE      one payment, no subscription
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what lifetime access adds (shown on the offer); keep each line short
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Where the locks are: Practice.py (tenders, the kit) and Workshop.py. Accounts from before the sale keep everything.
"""
APP_NAME = "Innovation Lead"
PRICE = 39
FREE = ["The whole course, both classes, exams and certificates", "One full workshop and one full tender in each class",
        "Question deck, vocabulary, value lab, interview practice", "The follow-up email template"]
PAID = ["339 recordings: the course read aloud, 21 hours",
        "Four more workshops: two in English, two in French", "Four more tenders to read, score and decide",
        "Business case, workshop agenda and pilot plan, in both languages", "Word files, ready for your next client meeting"]
CAPS = {}
FREE_CAPS = {}

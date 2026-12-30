"""Demo content, so the app never looks empty: a cohort of fictional pre-sales architects, consultants and strategy leads (English and French classes) with progress, challenge
attempts and credentials (they appear on the Honour Roll and their codes verify, marked as sample records).
Loaded automatically the first time anyone opens the app (ensure_loaded), removed or reloaded from
Admin -> Demo data. Removing it is remembered: it doesn't come back.

Demo users have is_demo=True and @example.com emails; they can't sign in (no password). Every demo row
is flagged is_demo=True, so remove() deletes exactly what load() added.
"""
import datetime as dt

import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C

# name, email, job title, credentials [(track, days ago, code)], xp  (fictional people; codes are sample records)
DEMO_USERS = [
    ("Priya Raman", "priya.demo@example.com", "Solution architect moving into strategy", [("role", 41, "ILC-ROL-2026-M7KQ2R"), ("value", 12, "ILC-VAL-2026-T4WX9N")], 2400),
    ("Tomás Herrera", "tomas.demo@example.com", "Strategy and innovation lead, AI consultancy", [("role", 70, "ILC-ROL-2026-H3PZ8L"), ("deal", 52, "ILC-DEL-2026-R9DF2K"), ("value", 30, "ILC-VAL-2026-B6YV4M"), ("ai", 14, "ILC-AIX-2026-C2LW7J"), ("exec", 3, "ILC-EXE-2026-K5MP8W")], 4300),
    ("Geneviève Tremblay", "genevieve.demo@example.com", "Conseillère principale, transformation numérique", [("fr-role", 33, "ILC-FRO-2026-Q2NC7X"), ("fr-value", 9, "ILC-FVA-2026-K7PQ2M")], 2100),
    ("Lukas Brenner", "lukas.demo@example.com", "Forward-deployed engineer, data platforms", [("role", 25, "ILC-ROL-2026-J8LM3T"), ("data", 9, "ILC-DAT-2026-W5KR6P")], 2100),
    ("Mathieu Gagnon-Ouellet", "mathieu.demo@example.com", "Architecte avant-vente, infonuagique", [("fr-role", 15, "ILC-FRO-2026-F4GT9Z")], 1300),
    ("Wei Chen", "wei.demo@example.com", "Product manager, new to client work", [], 640),
]
FELLOW_CODE = "ILC-CIL-2026-D9RV3C"   # Tomás holds The Role and the Firm + 4 other certificates

# Tables that hold demo rows (each has an is_demo column). Children before parents.
DEMO_TABLES = ["checks", "loops", "studio_docs", "bookmarks", "lab_runs", "practice_runs", "credentials", "exams", "attempts", "module_progress", "card_state"]


def state():
    return C.get_setting("demo", "never")  # "never" | "loaded" | "removed"


def ensure_loaded():
    """Call from the app's main data callables: loads the demo once, unless an admin removed it."""
    if state() == "never":
        _first_load()


@tables.in_transaction
def _first_load():
    """Two people can open the app for the first time at the same moment: only one of them may load the demo."""
    if state() == "never":
        load()


def load():
    from . import Curriculum as K
    remove(remember=False)
    now = C.now()
    for name, email, title, creds, xp in DEMO_USERS:
        u = app_tables.users.get(email=email) or app_tables.users.add_row(email=email, enabled=False)
        u.update(display_name=name, is_demo=True, signed_up=now - dt.timedelta(days=60), job_title=title, honour_roll=True,
                 xp=xp, streak=3, last_study=now.date())
        if creds:
            mods = [mid for track, _d, _c in creds for mid in K.TRACK_BY_ID[track]["modules"]]
        else:
            mods = K.TRACK_BY_ID["role"]["modules"][:3]
        for mid in mods:
            app_tables.module_progress.add_row(user=u, module=mid, read_at=now - dt.timedelta(days=50), challenge_score=80,
                                               completed_at=now - dt.timedelta(days=45), is_demo=True)
            ch = K.MODULES[mid]["challenge"]
            app_tables.attempts.add_row(user=u, challenge=ch["id"], module=mid, score=80, created=now - dt.timedelta(days=45),
                                        answer="(Sample answer from a demo learner.)", points=[True, True, True, True, False], is_demo=True)
            for item in K.module_items(mid):
                app_tables.card_state.add_row(user=u, item=item, module=mid, box=3, due=(now + dt.timedelta(days=4)).date(),
                                              reviews=4, lapses=0, last=now - dt.timedelta(days=3), is_demo=True)
        for track, days, code in creds:
            when = now - dt.timedelta(days=days)
            app_tables.exams.add_row(user=u, track=track, started=when - dt.timedelta(minutes=40), finished=when, card_score=92,
                                     scenario_score=80, passed=True, detail={"items": []}, is_demo=True)
            app_tables.credentials.add_row(user=u, track=track, code=code, holder=name, issued=when, score=86, revoked=False, is_demo=True)
        if name.startswith("Tomás"):
            app_tables.credentials.add_row(user=u, track="fellow", code=FELLOW_CODE, holder=name, issued=now - dt.timedelta(days=1),
                                           score=100, revoked=False, is_demo=True)
        _demo_check(u, name, now)
    C.set_setting("demo", "loaded")
    return counts()


# Gap quiz results for the demo cohort: how many of the 5 areas each one missed.
DEMO_MISSED = {"Priya": 1, "Tomás": 0, "Geneviève": 2, "Lukas": 2, "Mathieu": 3, "Wei": 3}


def _demo_check(u, name, now):
    from . import Check
    from . import Curriculum as K
    lang = "fr" if name.split(" ")[0] in ("Geneviève", "Mathieu") else "en"
    n = DEMO_MISSED.get(name.split(" ")[0], 2)
    qids = [K.GAPS[("fr-" if lang == "fr" else "") + a[1][0]]["id"] for a in Check.AREAS]
    missed = qids[len(qids) - n:] if n else []
    by_track = {K.QUESTIONS[q]["track"]: (0 if q in missed else 1) for q in qids}
    app_tables.checks.add_row(code=Check._new_code(), user=u, scope=("fr-" if lang == "fr" else "") + "gap", score=5 - n,
                              by_track=by_track, missed=missed, created=now - dt.timedelta(days=20), is_demo=True)


def remove(remember=True):
    for name in DEMO_TABLES:
        for r in getattr(app_tables, name).search(is_demo=True):
            r.delete()
    for u in app_tables.users.search(is_demo=True):
        u.delete()
    if remember:
        C.set_setting("demo", "removed")
    return counts()


def counts():
    out = {"users": len(app_tables.users.search(is_demo=True))}
    for name in DEMO_TABLES:
        out[name] = len(getattr(app_tables, name).search(is_demo=True))
    return out

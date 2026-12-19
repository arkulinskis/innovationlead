"""Checks (#check): the 5-question "Where are my gaps?" quiz and each program's 5-question check, open to anyone.

- Gap quiz (scope "gap", lang en|fr): one judgement question per area of the job (deals and RFPs, business value, tech
  breadth, executives and politics, the role and delivery), drawn from the programs' `gap` questions (tech and the
  role/delivery areas pick one of their programs at random). The result maps strong and weak areas to programs.
- Program check (scope = a track id): the program's 5 `check` questions. 5/5 = skip it: the final examination opens
  at once (Curriculum.tested_out); 3 to 4 = review the modules missed; 0 to 2 = take the program.

How it stays honest: get_check() deals the questions WITHOUT their answers. Each choice goes to reveal_check(), which
records the FIRST choice for that question in the server session and only then returns the right option and the
why. save_check() scores from those recorded choices only. A result gets a short public code: #check/r/<code> shows it
to anyone without user fields; a guest's result can be claimed after signing up (claim_check).

Table checks: code, user (None for guests), scope ("gap" | "fr-gap" | track id), score (0-5), by_track {track: right},
missed [question ids], created, is_demo.
"""
import random

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K

AREAS = [
    ("deals", ["deal"], "Deals and RFPs", "Grands comptes et appels d'offres"),
    ("value", ["value"], "Business value", "Valeur d'affaires"),
    ("tech", ["ai", "data", "mod"], "Tech breadth: AI, data, modernization", "Étendue technique : IA, données, modernisation"),
    ("people", ["exec"], "Executives and politics", "Direction et dynamiques politiques"),
    ("field", ["role", "work"], "The role, workshops and delivery", "Le rôle, les ateliers et la livraison"),
]
VERDICTS = {
    "en": {"skip": ("Skip it", "You answered like a practitioner. The final examination is open: take it when you're ready."),
           "review": ("Review the modules you missed", "Most of it is there. Read the Essentials of the modules below, then take the exam."),
           "take": ("Take this program", "These calls trip up people who haven't done the job yet. Start with module 1: Essentials take about 10 minutes each.")},
    "fr": {"skip": ("Passez votre tour", "Vous avez répondu comme une personne du métier. L'examen final est ouvert : passez-le quand vous voulez."),
           "review": ("Revoyez les modules manqués", "L'essentiel y est. Lisez l'Essentiel des modules ci-dessous, puis passez l'examen."),
           "take": ("Suivez ce programme", "Ces décisions piègent ceux qui n'ont pas encore fait le métier. Commencez au module 1 : environ 10 minutes d'Essentiel chacun.")},
}
GAP_BANDS = {
    "en": [(5, "Ready for the role", "No gap showed up. Confirm it program by program with the 5-question checks, then sit the exams."),
           (3, "A few gaps to close", "Solid ground with a couple of gaps. Start with the programs marked below."),
           (0, "Start with the basics", "Several areas are new to you. Follow the 30-day plan: Essentials first, deeper where you need it.")],
    "fr": [(5, "Prêt pour le rôle", "Aucune lacune n'est apparue. Confirmez programme par programme avec les vérifications de 5 questions, puis passez les examens."),
           (3, "Quelques lacunes à combler", "Une bonne base avec quelques lacunes. Commencez par les programmes indiqués ci-dessous."),
           (0, "Commencez par les bases", "Plusieurs domaines sont nouveaux pour vous. Suivez le plan de 30 jours : l'Essentiel d'abord, en profondeur là où il le faut.")],
}
CODE_CHARS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
SESSION_KEY = "check_run"


def _pre(lang):
    return "fr-" if lang == "fr" else ""


def _new_code():
    for _i in range(20):
        code = "".join(random.choice(CODE_CHARS) for _j in range(8))
        if app_tables.checks.get(code=code) is None:
            return code
    raise RuntimeError("Couldn't make a result code.")


def _run():
    return anvil.server.session.get(SESSION_KEY) or {}


def _area_of(track_id):
    base = track_id[3:] if track_id.startswith("fr-") else track_id
    for a in AREAS:
        if base in a[1]:
            return a
    return AREAS[-1]


def scope_lang(scope):
    return "fr" if str(scope).startswith("fr-") else "en"


def question_public(qid):
    q = K.QUESTIONS[qid]
    m = K.MODULES[q["module"]]
    t = K.TRACK_BY_ID[q["track"]]
    a = _area_of(t["id"])
    return {"id": qid, "q": q["q"], "options": list(q["options"]), "module": m["id"], "module_title": m["title"],
            "track": t["id"], "track_code": t["code"], "track_title": t["title"], "area": a[0],
            "area_title": a[3] if t["lang"] == "fr" else a[2]}


def deal(scope, lang):
    """The question ids for a run."""
    if scope in ("gap", "fr-gap"):
        pre = _pre(lang)
        return [K.GAPS[pre + random.choice(a[1])]["id"] for a in AREAS]
    return [q["id"] for q in K.CHECKS[scope]]


def verdict_for(score, lang):
    v = VERDICTS[lang]
    key = "skip" if score >= 5 else ("review" if score >= 3 else "take")
    return {"key": key, "title": v[key][0], "text": v[key][1]}


def band_for(score, lang):
    for floor, title, text in GAP_BANDS[lang]:
        if score >= floor:
            return {"title": title, "text": text, "floor": floor}
    b = GAP_BANDS[lang][-1]
    return {"title": b[1], "text": b[2], "floor": 0}


def result_public(row):
    """A saved result for anyone with its code: no user fields."""
    scope = row["scope"] or "gap"
    lang = scope_lang(scope)
    score, by_track, missed = int(row["score"] or 0), dict(row["by_track"] or {}), list(row["missed"] or [])
    out = {"code": row["code"], "scope": scope, "lang": lang, "score": score, "of": 5, "created": C.iso(row["created"]),
           "demo": bool(row["is_demo"])}
    if scope in ("gap", "fr-gap"):
        areas = []
        for a in AREAS:
            tids = [_pre(lang) + p for p in a[1]]
            asked = [t for t in tids if t in by_track]
            ok = bool(asked) and all(by_track[t] >= 1 for t in asked)
            areas.append({"id": a[0], "title": a[3] if lang == "fr" else a[2], "ok": ok,
                          "tracks": [{"id": t, "code": K.TRACK_BY_ID[t]["code"], "title": K.TRACK_BY_ID[t]["title"]} for t in tids]})
        out.update(kind="gap", band=band_for(score, lang), areas=areas)
    else:
        t = K.TRACK_BY_ID.get(scope)
        seen, review = set(), []
        for qid in missed:
            q = K.QUESTIONS.get(qid)
            if q is None or q["module"] in seen:
                continue
            seen.add(q["module"])
            m = K.MODULES[q["module"]]
            review.append({"id": m["id"], "title": m["title"], "n": m["n"]})
        out.update(kind="program", verdict=verdict_for(score, lang), review=review,
                   track={"id": t["id"], "code": t["code"], "title": t["title"]} if t else None)
    return out


@anvil.server.callable
def get_check(scope="gap", lang="en"):
    """Public: a fresh run of the gap quiz (scope "gap", lang) or of one program's check (scope = track id)."""
    lang = K.clean_lang(lang)
    if scope in ("gap", "fr-gap"):
        scope = _pre(lang) + "gap"
    elif scope in K.TRACK_BY_ID:
        lang = K.TRACK_BY_ID[scope]["lang"]
    else:
        return C.fail("That check doesn't exist.")
    run_id = "".join(random.choice(CODE_CHARS) for _j in range(10))
    qids = deal(scope, lang)
    getattr(anvil.server, "session")[SESSION_KEY] = {"id": run_id, "scope": scope, "qids": qids, "answers": {}}
    out = {"run": run_id, "scope": scope, "lang": lang, "items": [question_public(q) for q in qids]}
    if scope in K.TRACK_BY_ID:
        t = K.TRACK_BY_ID[scope]
        out["track"] = {"id": t["id"], "code": t["code"], "title": t["title"], "order": t["order"]}
    return out


@anvil.server.callable
def reveal_check(run_id, qid, choice):
    """Public: record the first choice for one question in this run, then return the right option and the why."""
    run = _run()
    if not run or run.get("id") != run_id:
        return C.fail("This check has expired. Start it again (it takes about three minutes).")
    if qid not in (run.get("qids") or []):
        return C.fail("Unknown question.")
    try:
        choice = int(choice)
    except (TypeError, ValueError):
        return C.fail("Pick one of the four answers.")
    if choice not in (0, 1, 2, 3):
        return C.fail("Pick one of the four answers.")
    if C.rate_limited("check_reveal", 200, 3600):
        return C.fail("That's a lot of answers in one hour. Take a break and come back.")
    answers = dict(run.get("answers") or {})
    if qid not in answers:
        answers[qid] = choice
        getattr(anvil.server, "session")[SESSION_KEY] = dict(run, answers=answers)
    q = K.QUESTIONS[qid]
    return C.ok(answer=int(q["answer"]), correct=answers[qid] == int(q["answer"]), why=q["why"], first=answers[qid])


@anvil.server.callable
def save_check(run_id):
    """Public, rate-limited: score the run from the choices recorded by reveal_check and return the result code."""
    run = _run()
    if not run or run.get("id") != run_id:
        return C.fail("This check has expired. Start it again (it takes about three minutes).")
    recorded = dict(run.get("answers") or {})
    qids = run.get("qids") or []
    if any(q not in recorded for q in qids):
        return C.fail("Answer all five questions first.")
    if C.rate_limited("check_save", 20, 3600):
        return C.fail("That's a lot of checks in one hour. Take a break and come back.")
    by_track, missed = {}, []
    for qid in qids:
        q = K.QUESTIONS[qid]
        right = recorded[qid] == int(q["answer"])
        by_track[q["track"]] = by_track.get(q["track"], 0) + (1 if right else 0)
        if not right:
            missed.append(qid)
    score = len(qids) - len(missed)
    row = app_tables.checks.add_row(code=_new_code(), user=C.me(), scope=run["scope"], score=score, by_track=by_track,
                                    missed=missed, created=C.now(), is_demo=False)
    getattr(anvil.server, "session")[SESSION_KEY] = {}
    return C.ok(code=row["code"], result=result_public(row))


@anvil.server.callable
def get_check_result(code):
    """Public: a saved result by its code (no user fields). mine = the signed-in person owns it."""
    code = C.text(code, 20).upper()
    row = app_tables.checks.get(code=code) if code else None
    if row is None:
        return C.fail("No check result has that code.")
    me = C.me()
    owner = row["user"]
    return C.ok(result=result_public(row), mine=bool(me is not None and owner is not None and owner == me),
                claimable=bool(me is not None and owner is None and not row["is_demo"]))


@anvil.server.callable(require_user=True)
def claim_check(code):
    """Attach a guest's result (made in the last two days) to the signed-in account."""
    me = C.require_user()
    row = app_tables.checks.get(code=C.text(code, 20).upper())
    if row is None or row["is_demo"]:
        return C.fail("No check result has that code.")
    if row["user"] is not None:
        return C.ok(claimed=row["user"] == me)
    if (C.now() - row["created"]).total_seconds() > 2 * 86400:
        return C.fail("That result is too old to add to your account. Take the check again.")
    row["user"] = me
    return C.ok(claimed=True)


def latest(user, lang="en"):
    """The member's most recent gap quiz in this class, plus their best program-check scores (dashboard), or None."""
    gap = _pre(K.clean_lang(lang)) + "gap"
    out = None
    programs = {}
    for row in app_tables.checks.search(tables.order_by("created", ascending=False), user=user):
        scope = row["scope"] or "gap"
        if scope == gap and out is None:
            r = result_public(row)
            out = {"code": r["code"], "score": r["score"], "of": 5, "band": r["band"]["title"], "created": r["created"],
                   "weak": [a["title"] for a in r["areas"] if not a["ok"]]}
        elif scope in K.TRACK_BY_ID and K.TRACK_BY_ID[scope]["lang"] == K.clean_lang(lang):
            programs[scope] = max(programs.get(scope, 0), int(row["score"] or 0))
    if out is None and not programs:
        return None
    return {"gap": out, "programs": programs}


@anvil.server.callable(require_user=True)
def my_checks():
    me = C.require_user()
    rows = app_tables.checks.search(tables.order_by("created", ascending=False), user=me)
    out = []
    for row in rows:
        out.append({"code": row["code"], "scope": row["scope"] or "gap", "score": int(row["score"] or 0), "of": 5,
                    "created": C.iso(row["created"])})
        if len(out) >= 20:
            break
    return {"items": out}

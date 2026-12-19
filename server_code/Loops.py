"""Client Day (#loop): one client engagement in seven timed rounds, or the Interview in six.

Formats come from content_en_days.DAYS and content_fr_days.DAYS (each class has its own: three engagements, from the
RFP landing to the steering committee, and an interview for the role). Every round is put to you by a fictional
person on the client's side (or an interviewer) and is registered as a challenge "cd-<format>-<kind>" tied to the
module that teaches it, so a Client Day answer counts as an attempt at that challenge (Learning._record_attempt).
The timer is soft: the page shows it, the answer is accepted late, and the minutes used are recorded. After the last
round the debrief shows each round's model answer and rubric (loop_debrief); the member ticks what they covered and
finish_loop scores every round and gives a verdict, with the weakest round's module.

Table loops: user, fmt, rounds (obj: [{kind, title, minutes, challenge, persona, answer, seconds, submitted, points,
score}]), started, finished, verdict, score, is_demo. Only the owner can open, answer or finish a loop.
"""
import random

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K
from . import content_en_days, content_fr_days

LOOPS: dict = {}
ORDER = {"en": [], "fr": []}
for _lang, _mod in (("en", content_en_days), ("fr", content_fr_days)):
    _day: dict
    for _day in _mod.DAYS:
        _did = str(_day["id"])
        _f: dict = dict(_day, lang=_lang, interview=_did.endswith("interview"))
        LOOPS[_did] = _f
        ORDER[_lang].append(_did)
        _rounds: list = list(_day["rounds"])
        _r: dict
        for _r in _rounds:
            _cid = "cd-%s-%s" % (_did, _r["kind"])
            K.CHALLENGES[_cid] = {"id": _cid, "title": _r["title"], "fig": _r["module"], "situation": _r["situation"],
                                  "ask": _r["ask"], "model": _r["model"], "rubric": list(_r["rubric"]), "module": _r["module"],
                                  "client_day": _did}
VERDICTS = {
    ("en", False): ["Signed and funded", "Approved with conditions", "Sent back for rework", "Lost to no decision"],
    ("en", True): ["Offer extended", "Next round", "On hold", "Not this time"],
    ("fr", False): ["Signé et financé", "Approuvé sous conditions", "Renvoyé pour révision", "Perdu faute de décision"],
    ("fr", True): ["Offre d'emploi", "Prochaine ronde", "En attente", "Pas cette fois"],
}
VERDICT_TEXT = {
    ("en", False): ["Clear, prepared and client-centred in every round. The client signs, funds it and would hire you again.",
                    "They want to go ahead. Tighten the weakest round below before it turns into a slipped quarter.",
                    "Good instincts, but at least one round left the client without a reason to move. Engagements like this drift.",
                    "Not yet: the client stayed with the status quo. Study the weakest round's module and run the day again."],
    ("en", True): ["You answered like someone already doing the job. Expect the offer.",
                   "Strong enough for the next round. Fix the weakest answer below before it.",
                   "Some good answers, but one round raised doubts. Rehearse it and run the interview again.",
                   "Not this time. Study the weakest round's module and rehearse again."],
    ("fr", False): ["Clair, préparé et centré sur le client à chaque ronde. Le client signe, finance et vous rappellerait.",
                    "Le client veut aller de l'avant. Renforcez la ronde la plus faible avant que le dossier glisse d'un trimestre.",
                    "De bons réflexes, mais au moins une ronde n'a pas donné au client de raison d'agir. Ces mandats s'enlisent.",
                    "Pas encore : le client garde le statu quo. Étudiez le module de la ronde la plus faible et recommencez."],
    ("fr", True): ["Vous avez répondu comme quelqu'un qui fait déjà le travail. Attendez-vous à une offre.",
                   "Assez solide pour la prochaine ronde. Corrigez d'abord la réponse la plus faible ci-dessous.",
                   "De bonnes réponses, mais une ronde a semé le doute. Répétez-la et refaites l'entrevue.",
                   "Pas cette fois. Étudiez le module de la ronde la plus faible et répétez."],
}
MIN_ANSWER = 40


def verdict_for(scores, lang="en", interview=False):
    """Round scores (0-100) -> (verdict, average)."""
    v = VERDICTS[(lang, bool(interview))]
    avg = int(round(sum(scores) / float(len(scores)))) if scores else 0
    low = min(scores) if scores else 0
    if avg >= 85 and low >= 70:
        return v[0], avg
    if avg >= 70 and low >= 50:
        return v[1], avg
    if avg >= 50:
        return v[2], avg
    return v[3], avg


def formats_public(lang="en"):
    out = []
    for fid in ORDER[K.clean_lang(lang)]:
        f = LOOPS[fid]
        out.append({"id": fid, "title": f["title"], "company": f["client"], "blurb": f["blurb"], "interview": f["interview"],
                    "minutes": sum(r["minutes"] for r in f["rounds"]),
                    "rounds": [{"kind": r["kind"], "title": r["title"], "minutes": r["minutes"], "who": r["persona"],
                                "role": r["persona_role"]} for r in f["rounds"]]})
    return out


def _stage(rounds, finished):
    if finished:
        return "done", len(rounds)
    for i, r in enumerate(rounds):
        if not r.get("submitted"):
            return "round", i
    return "debrief", len(rounds)


def _ch_brief(cid, with_model=False):
    ch = K.CHALLENGES[cid]
    m = K.MODULES[ch["module"]]
    out = {"id": cid, "title": ch["title"], "situation": ch["situation"], "ask": ch["ask"], "fig": ch.get("fig") or "director",
           "module": m["id"], "module_title": m["title"]}
    if with_model:
        out["model"] = ch["model"]
        out["rubric"] = list(ch["rubric"])
    return out


def loop_public(row, with_models=False):
    rounds = list(row["rounds"] or [])
    stage, current = _stage(rounds, row["finished"])
    f = LOOPS.get(row["fmt"]) or LOOPS["insurer"]
    show_models = with_models or stage == "done"
    out_rounds = []
    for i, r in enumerate(rounds):
        x = {"i": i, "kind": r["kind"], "title": r["title"], "minutes": r["minutes"], "persona": r["persona"],
             "submitted": bool(r.get("submitted")), "seconds": int(r.get("seconds") or 0)}
        # the challenge itself shows only from the round it's asked in (no peeking at later rounds)
        if i <= current or stage != "round":
            x["challenge"] = _ch_brief(r["challenge"], with_model=show_models and stage != "round")
            x["answer"] = r.get("answer") or ""
        if stage == "done":
            x["score"] = int(r.get("score") or 0)
            x["points"] = list(r.get("points") or [])
        out_rounds.append(x)
    out = {"id": row.get_id(), "fmt": row["fmt"], "title": f["title"], "company": f["client"], "lang": f["lang"], "interview": f["interview"], "stage": stage, "current": current,
           "started": C.iso(row["started"]), "finished": C.iso(row["finished"]), "rounds": out_rounds,
           "verdict": row["verdict"], "score": int(row["score"] or 0) if row["finished"] else None,
           "minutes": sum(int(r["minutes"]) for r in rounds), "n": len(rounds)}
    names = VERDICTS[(f["lang"], bool(f["interview"]))]
    if row["verdict"] in names:
        tier = names.index(row["verdict"])
        out["tier"] = tier
        out["verdict_text"] = VERDICT_TEXT[(f["lang"], bool(f["interview"]))][tier]
    if stage == "done" and rounds:
        weakest = min(range(len(rounds)), key=lambda j: int(rounds[j].get("score") or 0))
        ch = K.CHALLENGES[rounds[weakest]["challenge"]]
        m = K.MODULES[ch["module"]]
        out["weakest"] = {"round": rounds[weakest]["title"], "module": m["id"], "module_title": m["title"],
                          "challenge": ch["id"], "score": int(rounds[weakest].get("score") or 0)}
    return out


def _own(loop_id, me):
    row = C.row_by_id(app_tables.loops, loop_id)
    if row is None or row["user"] != me:
        return None
    return row


@anvil.server.callable(require_user=True)
def get_loops(lang="en"):
    """One class's Client Day formats and the member's past loops in that class (newest first)."""
    me = C.require_user()
    lang = K.clean_lang(lang)
    rows = app_tables.loops.search(tables.order_by("started", ascending=False), user=me)
    mine = []
    for row in rows:
        if row["fmt"] not in ORDER[lang]:
            continue
        stage, current = _stage(list(row["rounds"] or []), row["finished"])
        mine.append({"id": row.get_id(), "title": LOOPS[row["fmt"]]["title"], "stage": stage,
                     "current": current, "started": C.iso(row["started"]), "verdict": row["verdict"],
                     "score": int(row["score"] or 0) if row["finished"] else None})
        if len(mine) >= 12:
            break
    return {"formats": formats_public(lang), "mine": mine}


@anvil.server.callable(require_user=True)
def start_loop(fmt):
    me = C.require_user()
    f = LOOPS.get(fmt)
    if f is None:
        return C.fail("That Client Day format doesn't exist.")
    if C.rate_limited("loop_start", 10, 3600):
        return C.fail("That's a lot of loops in one hour. Take a break and come back.")
    rounds = []
    for r in f["rounds"]:
        rounds.append({"kind": r["kind"], "title": r["title"], "minutes": r["minutes"], "challenge": "cd-%s-%s" % (fmt, r["kind"]),
                       "persona": {"name": r["persona"], "role": r["persona_role"], "line": r["line"]},
                       "answer": "", "seconds": 0, "submitted": False, "points": [], "score": 0})
    row = app_tables.loops.add_row(user=me, fmt=fmt, rounds=rounds, started=C.now(), finished=None, verdict=None, score=0,
                                   is_demo=False)
    return C.ok(id=row.get_id())


@anvil.server.callable(require_user=True)
def get_loop(loop_id):
    me = C.require_user()
    row = _own(loop_id, me)
    if row is None:
        return C.fail("That Client Day isn't yours, or it was deleted.")
    return C.ok(loop=loop_public(row))


@anvil.server.callable(require_user=True)
def submit_loop_round(loop_id, index, answer, seconds):
    """Hand in the current round (late is fine: the timer is soft). Short or empty answers are kept but score 0."""
    me = C.require_user()
    row = _own(loop_id, me)
    if row is None:
        return C.fail("That Client Day isn't yours, or it was deleted.")
    rounds = list(row["rounds"] or [])
    stage, current = _stage(rounds, row["finished"])
    if stage != "round" or index != current:
        return C.ok(loop=loop_public(row))  # already handed in (a double click or a second tab): show where it is
    r = dict(rounds[current])
    try:
        secs = int(seconds or 0)
    except Exception:
        secs = 0
    r.update(answer=C.text(answer, 6000, multiline=True), seconds=max(0, min(secs, r["minutes"] * 60 * 3)), submitted=True)
    rounds[current] = r
    row["rounds"] = rounds
    return C.ok(loop=loop_public(row))


@anvil.server.callable(require_user=True)
def loop_debrief(loop_id):
    """After the last round: every round with its model answer and rubric."""
    me = C.require_user()
    row = _own(loop_id, me)
    if row is None:
        return C.fail("That Client Day isn't yours, or it was deleted.")
    stage, _current = _stage(list(row["rounds"] or []), row["finished"])
    if stage == "round":
        return C.fail("Finish every round first.")
    return C.ok(loop=loop_public(row, with_models=True))


@anvil.server.callable(require_user=True)
def finish_loop(loop_id, points, client_day=None):
    """Score each round from the rubric ticks, record the answers as challenge attempts and give the verdict."""
    from .Learning import _record_attempt, score_points, today
    me = C.require_user()
    row = _own(loop_id, me)
    if row is None:
        return C.fail("That Client Day isn't yours, or it was deleted.")
    rounds = list(row["rounds"] or [])
    stage, _current = _stage(rounds, row["finished"])
    if stage == "round":
        return C.fail("Finish every round first.")
    if stage == "done":
        return C.ok(loop=loop_public(row), xp_gained=0)
    if not isinstance(points, (list, tuple)):
        points = []
    row["finished"] = C.now()  # first, so a double click can't record the attempts twice
    day = today(client_day)
    scores, gained = [], 0
    for i, r in enumerate(rounds):
        r = dict(r)
        ch = K.CHALLENGES[r["challenge"]]
        ticks = points[i] if i < len(points) else []
        if len((r.get("answer") or "").strip()) >= MIN_ANSWER:
            res = _record_attempt(me, ch, r["answer"], ticks, day)
            r["score"], r["points"] = res["score"], score_points(ticks, len(ch["rubric"]))[0]
            gained += res["xp_gained"]
        else:
            r["score"], r["points"] = 0, [False] * len(ch["rubric"])
        scores.append(r["score"])
        rounds[i] = r
    f = LOOPS.get(row["fmt"]) or LOOPS["insurer"]
    verdict, avg = verdict_for(scores, f["lang"], f["interview"])
    row.update(rounds=rounds, verdict=verdict, score=avg)
    return C.ok(loop=loop_public(row), xp_gained=gained)


def latest(user, lang="en"):
    """The member's most recent finished loop in this class (dashboard), or None."""
    for row in app_tables.loops.search(tables.order_by("started", ascending=False), user=user):
        if row["finished"] and row["fmt"] in ORDER[K.clean_lang(lang)]:
            return {"id": row.get_id(), "title": LOOPS[row["fmt"]]["title"], "verdict": row["verdict"],
                    "score": int(row["score"] or 0), "finished": C.iso(row["finished"])}
    return None

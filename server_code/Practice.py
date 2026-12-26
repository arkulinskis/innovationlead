"""The practice desk (#practice): tenders, interview questions, the pilot graveyard, hype or real, the value lab, the question
deck, the vocabulary and the template kit. The workshop simulator has its own module (Workshop.py).

One rule everywhere: what a learner should work out (the model answer, the rubric, the verdict, the right figure) stays on
the server until they have committed to an answer. Runs are kept in practice_runs, one row per finished run; marks (starred
cards, words known) are one row per person and list. Visitors can use everything free; only members' runs are kept.

Free: the first workshop and the first tender of each class and everything else except the kit's three longer templates.
Lifetime access adds the other workshops, tenders and templates (unlocked(); accounts from before the sale keep it all).
"""
import typing

import anvil
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Learning as L
from . import Lifetime
from . import content_deck, content_hype, content_kit, content_vocab, kitfile, valuemodel
from . import content_en_practice, content_en_tenders, content_fr_practice, content_fr_tenders
from . import content_en_workshops, content_fr_workshops

MIN_ANSWER = 60
SET = 10                     # hype cards in a set
PACKS = {"en": content_en_practice, "fr": content_fr_practice}
TENDERS = {"en": content_en_tenders.TENDERS, "fr": content_fr_tenders.TENDERS}
WORKSHOPS = {"en": content_en_workshops.WORKSHOPS, "fr": content_fr_workshops.WORKSHOPS}
KINDS = ("workshop", "tender", "interview", "grave", "value", "hype")
FACTORS = {
    "en": [("access", "Access to the buyer"), ("fit", "Fit with what we've done"), ("rivals", "A fair fight"), ("team", "The right people, free in time"),
           ("money", "Money worth the work"), ("risk", "Risk we can carry")],
    "fr": [("access", "Accès à l'acheteur"), ("fit", "Lien avec nos réalisations"), ("rivals", "Une vraie concurrence"), ("team", "Les bonnes personnes, libres à temps"),
           ("money", "Un montant qui vaut l'effort"), ("risk", "Un risque qu'on peut porter")],
}


def _index(rows):
    return {r["id"]: r for r in rows}


TENDER_BY_ID = _index(TENDERS["en"] + TENDERS["fr"])
INTERVIEW_BY_ID = _index(PACKS["en"].INTERVIEWS + PACKS["fr"].INTERVIEWS)
GRAVE_BY_ID = _index(PACKS["en"].GRAVES + PACKS["fr"].GRAVES)
VALUE_BY_ID = _index(PACKS["en"].VALUE_CASES + PACKS["fr"].VALUE_CASES)
FREE_TENDERS = {TENDERS[k][0]["id"] for k in TENDERS}


def _lang(v):
    return "fr" if v == "fr" else "en"


def _id_lang(some_id):
    return "fr" if str(some_id).startswith("fr-") else "en"


def _get(index, some_id) -> typing.Any:
    return index.get(some_id) if isinstance(some_id, str) else None


def _pick(d, *keys):
    return {k: d[k] for k in keys}


# ---------------------------------------------------------------------------------- lifetime access and saved runs
def unlocked():
    return Lifetime.unlocked(C.me(), was_free=True)


def locked():
    return {"ok": False, "locked": True, "error": Lifetime.LOCKED_MESSAGE}


def best(kind, ref):
    """The signed-in person's best score for one exercise, or None."""
    me = C.me()
    if me is None:
        return None
    scores = [int(r["score"] or 0) for r in app_tables.practice_runs.search(user=me, kind=kind, ref=ref)]
    return max(scores) if scores else None


def _bests(me):
    out = {}
    if me is not None:
        for r in app_tables.practice_runs.search(user=me):
            if r["kind"] in KINDS:
                key = (r["kind"], r["ref"])
                out[key] = max(out.get(key, 0), int(r["score"] or 0))
    return out


def record(me, kind, ref, score, data, client_day, xp=10):
    """Keep a finished run. XP in full the first time, 2 for a repeat."""
    if C.rate_limited("practice", 60, 3600):
        return C.fail("That's a lot of practice in one hour. Take a short break and come back.")
    score = max(0, min(100, int(score)))
    before = [int(r["score"] or 0) for r in app_tables.practice_runs.search(user=me, kind=kind, ref=ref)]
    now = C.now()
    app_tables.practice_runs.add_row(user=me, kind=kind, ref=ref, lang=_id_lang(ref), data=data, score=score, created=now, updated=now, finished=now, is_demo=False)
    gained = 2 if before else xp
    L.add_xp(me, gained, L.today(client_day))
    return C.ok(score=score, best=max([score] + before), first=not before, xp_gained=gained, xp=me["xp"])


# ---------------------------------------------------------------------------------- the calendar picks (from a fixed stock)
def week_set(day):
    """Which of the three hype sets this week shows: weeks start on Monday, and the sets come round again."""
    return (day.toordinal() - 1) // 7 % 3


@anvil.server.callable
def get_practice(lang="en", client_day=None):
    """The practice page: every exercise with the member's best score, and the week's and month's picks."""
    lang, me, day = _lang(lang), C.me(), L.today(client_day)
    done, open_all = _bests(me), unlocked()

    def rows(kind, items, free):
        return [{"id": x["id"], "title": x["title"], "sub": x.get("client") or x.get("buyer") or x.get("who") or "",
                 "best": done.get((kind, x["id"])), "locked": not (open_all or x["id"] in free)} for x in items]
    every = {x["id"] for x in PACKS[lang].INTERVIEWS + PACKS[lang].VALUE_CASES}
    graves = PACKS[lang].GRAVES
    pick = graves[day.month - 1]
    current = week_set(day)
    hype = done.get(("hype", _hype_ref(lang, current)))
    return {"workshops": rows("workshop", WORKSHOPS[lang], {WORKSHOPS[lang][0]["id"]}), "tenders": rows("tender", TENDERS[lang], FREE_TENDERS),
            "interviews": rows("interview", PACKS[lang].INTERVIEWS, every), "values": rows("value", PACKS[lang].VALUE_CASES, every),
            "graves_done": sum(1 for g in graves if ("grave", g["id"]) in done), "graves": len(graves),
            "month": {"id": pick["id"], "name": pick["name"], "client": pick["client"], "done": ("grave", pick["id"]) in done},
            "hype": {"set": current, "best": hype}, "terms": len(content_vocab.TERMS), "cards": len(content_deck.cards()), "signed_in": me is not None}


@anvil.server.callable(require_user=True)
def get_practice_log(lang="en"):
    """The member's last finished runs, for the practice page."""
    me, lang = C.require_user(), _lang(lang)
    names = {}
    for kind, index in (("tender", TENDER_BY_ID), ("interview", INTERVIEW_BY_ID), ("value", VALUE_BY_ID), ("workshop", _index(WORKSHOPS["en"] + WORKSHOPS["fr"]))):
        for k, x in index.items():
            names[(kind, k)] = x["title"]
    for k, g in GRAVE_BY_ID.items():
        names[("grave", k)] = g["name"]
    rows = [r for r in app_tables.practice_runs.search(user=me, lang=lang) if r["kind"] in KINDS]
    rows.sort(key=lambda r: r["created"], reverse=True)
    return {"runs": [{"id": r.get_id(), "kind": r["kind"], "ref": r["ref"], "title": names.get((r["kind"], r["ref"]), ""), "score": int(r["score"] or 0),
                      "created": C.iso(r["created"])} for r in rows[:12]], "total": len(rows)}


# ---------------------------------------------------------------------------------- tenders
def _tender(tender_id) -> typing.Any:
    x = _get(TENDER_BY_ID, tender_id)
    if x is None:
        return None, C.fail("That tender doesn't exist.")
    if x["id"] not in FREE_TENDERS and not unlocked():
        return None, dict(locked(), title=x["title"])
    return x, None


@anvil.server.callable
def get_tender(tender_id):
    x, refusal = _tender(tender_id)
    if refusal:
        return refusal
    out = _pick(x, "id", "title", "buyer", "module", "summary", "firm")
    bid = x["bid"]
    return C.ok(tender=dict(out, facts=[list(f) for f in x["facts"]], clauses=[[c[0], c[1]] for c in x["clauses"]],
                            factors=[list(f) for f in FACTORS[_id_lang(x["id"])]], bid={k: bid[k] for k in ("hours", "rate", "value", "margin")}),
                best=best("tender", x["id"]))


def _tender_work(x, work) -> typing.Any:
    """The learner's sheet, cleaned: ({clauses, scores, chance, decision, text}, None) or (None, what is missing)."""
    work = work if isinstance(work, dict) else {}
    marks: typing.Any = work.get("clauses") if isinstance(work.get("clauses"), dict) else {}
    marks = {c[0]: marks.get(c[0]) for c in x["clauses"]}
    if any(v not in ("ok", "ask", "stop") for v in marks.values()):
        return None, "Mark every clause first."
    given: typing.Any = work.get("scores") if isinstance(work.get("scores"), dict) else {}
    chosen: typing.Any = work.get("chance")
    try:
        scores = {s[0]: max(0, min(5, int(given[s[0]]))) for s in x["scores"]}
        chance = max(1, min(95, int(chosen)))
    except (KeyError, TypeError, ValueError):
        return None, "Score all six factors first."
    if work.get("decision") not in ("go", "cond", "no"):
        return None, "Decide first: bid, bid on a condition, or pass."
    text = C.text(work.get("text"), 4000, multiline=True)
    if len(text) < MIN_ANSWER:
        return None, "Write your reasons first: at least a few sentences (%d characters)." % MIN_ANSWER
    return {"clauses": marks, "scores": scores, "chance": chance, "decision": work["decision"], "text": text}, None


def _tender_points(x, w):
    clauses = 5 * sum(1 for c in x["clauses"] if w["clauses"][c[0]] == c[2])
    scores = 5 * sum(1 for s in x["scores"] if abs(w["scores"][s[0]] - s[1]) <= 1)
    right = w["decision"] == x["decision"]
    near = not right and "cond" in (w["decision"], x["decision"])
    return {"clauses": clauses, "scores": scores, "decision": 20 if right else 10 if near else 0}


@anvil.server.callable
def reveal_tender(tender_id, work):
    x, refusal = _tender(tender_id)
    if refusal:
        return refusal
    w, missing = _tender_work(x, work)
    if missing:
        return C.fail(missing)
    return C.ok(clauses=[list(c) for c in x["clauses"]], scores=[list(s) for s in x["scores"]], bid=x["bid"], decision=x["decision"], model=x["model"],
                questions=x["questions"], rubric=x["rubric"], parts=_tender_points(x, w))


@anvil.server.callable(require_user=True)
def save_tender(tender_id, work, points, client_day=None):
    me = C.require_user()
    x, refusal = _tender(tender_id)
    if refusal:
        return refusal
    w, missing = _tender_work(x, work)
    if missing:
        return C.fail(missing)
    ticks, _pct = L.score_points(points, len(x["rubric"]))
    parts = _tender_points(x, w)
    return record(me, "tender", x["id"], sum(parts.values()) + 4 * sum(ticks), dict(w, points=ticks), client_day, xp=20)


# ---------------------------------------------------------------------------------- the interview
@anvil.server.callable
def get_interview(question_id):
    x = _get(INTERVIEW_BY_ID, question_id)
    if x is None:
        return C.fail("That question doesn't exist.")
    ids = [q["id"] for q in PACKS[_id_lang(x["id"])].INTERVIEWS]
    n = ids.index(x["id"])
    return C.ok(question=_pick(x, "id", "title", "who", "q", "tests", "module"), n=n + 1, of=len(ids), next=ids[n + 1] if n + 1 < len(ids) else None,
                best=best("interview", x["id"]))


@anvil.server.callable
def reveal_interview(question_id, answer):
    x = _get(INTERVIEW_BY_ID, question_id)
    if x is None:
        return C.fail("That question doesn't exist.")
    if len(C.text(answer, 4000, multiline=True)) < MIN_ANSWER:
        return C.fail("Answer first, the way you'd say it: at least a few sentences (%d characters)." % MIN_ANSWER)
    return C.ok(model=x["model"], rubric=x["rubric"], trap=x["trap"])


@anvil.server.callable(require_user=True)
def save_interview(question_id, answer, points, client_day=None):
    me = C.require_user()
    x = _get(INTERVIEW_BY_ID, question_id)
    text = C.text(answer, 4000, multiline=True)
    if x is None or len(text) < MIN_ANSWER:
        return C.fail("Answer first, the way you'd say it: at least a few sentences (%d characters)." % MIN_ANSWER)
    ticks, pct = L.score_points(points, len(x["rubric"]))
    return record(me, "interview", x["id"], pct, {"text": text, "points": ticks}, client_day)


# ---------------------------------------------------------------------------------- the pilot graveyard
@anvil.server.callable
def get_graves(lang="en", client_day=None):
    lang, done = _lang(lang), _bests(C.me())
    rows: typing.Any = PACKS[lang].GRAVES
    pick = rows[L.today(client_day).month - 1]["id"]
    return {"graves": [dict(_pick(g, "id", "name", "client", "lived", "story", "module"), ask=list(g["ask"]), done=("grave", g["id"]) in done,
                            month=g["id"] == pick) for g in rows]}


@anvil.server.callable
def answer_grave(grave_id, choice, client_day=None):
    """The question that would have saved it. A member's first answer is kept."""
    g = _get(GRAVE_BY_ID, grave_id)
    if g is None or not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice < len(g["ask"]):
        return C.fail("Choose one of the questions.")
    me, saved = C.me(), None
    if me is not None and best("grave", g["id"]) is None:
        saved = record(me, "grave", g["id"], 100 if choice == g["right"] else 0, {"choice": choice}, client_day, xp=5)
        if not saved.get("ok"):
            return saved
    return C.ok(right=g["right"], why=g["why"], correct=choice == g["right"], xp_gained=saved["xp_gained"] if saved else 0)


# ---------------------------------------------------------------------------------- hype or real
def _hype_ref(lang, n):
    return ("fr-" if lang == "fr" else "") + "set%d" % (n + 1)


def _claim(claim_id):
    return next((c for c in content_hype.CLAIMS if c[0] == claim_id), None)


@anvil.server.callable
def get_hype(lang="en", number=None, client_day=None):
    lang, week = _lang(lang), week_set(L.today(client_day))
    n = number if isinstance(number, int) and not isinstance(number, bool) and 0 <= number < 3 else week
    side = 3 if lang == "fr" else 2
    return {"set": n, "week": week, "sets": 3, "cards": [{"id": c[0], "claim": c[side][0]} for c in content_hype.CLAIMS[n * SET:(n + 1) * SET]],
            "best": best("hype", _hype_ref(lang, n))}


@anvil.server.callable
def answer_hype(claim_id, verdict, lang="en"):
    c = _claim(claim_id)
    if c is None or verdict not in ("real", "hype", "depends"):
        return C.fail("Choose Real, Hype or It depends.")
    text = c[3 if _lang(lang) == "fr" else 2]
    return C.ok(verdict=c[1], right=verdict == c[1], evidence=text[1], ask=text[2], source=c[4], url=c[5], read=content_hype.READ)


@anvil.server.callable(require_user=True)
def save_hype(number, answers, lang="en", client_day=None):
    me = C.require_user()
    if not isinstance(number, int) or isinstance(number, bool) or not 0 <= number < 3 or not isinstance(answers, dict):
        return C.fail("That set doesn't exist.")
    cards = content_hype.CLAIMS[number * SET:(number + 1) * SET]
    clean = {c[0]: answers.get(c[0]) for c in cards}
    if any(v not in ("real", "hype", "depends") for v in clean.values()):
        return C.fail("Answer all ten cards first.")
    return record(me, "hype", _hype_ref(_lang(lang), number), 10 * sum(1 for c in cards if clean[c[0]] == c[1]), {"answers": clean}, client_day)


# ---------------------------------------------------------------------------------- the value lab
@anvil.server.callable
def get_value(case_id):
    x = _get(VALUE_BY_ID, case_id)
    if x is None:
        return C.fail("That case doesn't exist.")
    return C.ok(case=dict(_pick(x, "id", "title", "client", "module", "situation", "unit"),
                          inputs=[{"key": i["key"], "label": i["label"], "sources": [list(s) for s in i["sources"]]} for i in x["inputs"]]), best=best("value", x["id"]))


def _value_work(x, picks) -> typing.Any:
    v = valuemodel.clean(picks if isinstance(picks, dict) else {})
    if v is None:
        return None, "Choose a figure for every line first."
    return v, None


@anvil.server.callable
def ask_value(case_id, picks):
    """The finance director's two questions: about the two figures the result depends on most."""
    x = _get(VALUE_BY_ID, case_id)
    if x is None:
        return C.fail("That case doesn't exist.")
    v, missing = _value_work(x, picks)
    if v is None:
        return C.fail(missing or "")
    by = {i["key"]: i for i in x["inputs"]}
    return C.ok(questions=[{"key": k, "label": by[k]["label"], "q": by[k]["cfo"]} for k, _d in valuemodel.swings(v)[:2]])


def _value_points(x, v):
    return 10 * sum(1 for i in x["inputs"] if abs(v[i["key"]] - i["pick"]) <= 0.05 * max(i["pick"], 1))


def _value_answers(answers):
    rows = [C.text(a, 1500, multiline=True) for a in answers] if isinstance(answers, (list, tuple)) else []
    return rows if len(rows) == 2 and all(len(a) >= 30 for a in rows) else None


@anvil.server.callable
def reveal_value(case_id, picks, answers):
    x = _get(VALUE_BY_ID, case_id)
    if x is None:
        return C.fail("That case doesn't exist.")
    v, missing = _value_work(x, picks)
    if v is None:
        return C.fail(missing or "")
    if _value_answers(answers) is None:
        return C.fail("Answer both questions first: a sentence or two each.")
    return C.ok(lines=[{"key": i["key"], "label": i["label"], "pick": i["pick"], "why": i["why"]} for i in x["inputs"]], model=x["model"],
                result=valuemodel.result(valuemodel.clean({i["key"]: i["pick"] for i in x["inputs"]})), points=_value_points(x, v))


@anvil.server.callable(require_user=True)
def save_value(case_id, picks, answers, convinced, client_day=None):
    me = C.require_user()
    x = _get(VALUE_BY_ID, case_id)
    if x is None:
        return C.fail("That case doesn't exist.")
    v, missing = _value_work(x, picks)
    rows = _value_answers(answers)
    if v is None or rows is None:
        return C.fail(missing or "Answer both questions first: a sentence or two each.")
    ticks, _pct = L.score_points(convinced, 2)
    return record(me, "value", x["id"], _value_points(x, v) + 15 * sum(ticks), {"picks": v, "answers": rows, "points": ticks}, client_day, xp=15)


# ---------------------------------------------------------------------------------- the deck, the vocabulary and people's marks
@anvil.server.callable
def get_deck():
    return {"cards": content_deck.cards(), "roles": [list(r) for r in content_deck.ROLES], "industries": [list(r) for r in content_deck.INDUSTRIES],
            "marks": _marks("deck")}


@anvil.server.callable
def get_vocab():
    return {"terms": content_vocab.terms(), "cats": [list(c) for c in content_vocab.CATS], "read": content_vocab.READ, "marks": _marks("vocab")}


def _marks_row(me, name):
    rows = list(app_tables.practice_runs.search(user=me, kind="marks", ref=name))
    return rows[0] if rows else None


def _marks(name):
    me = C.me()
    row = _marks_row(me, name) if me is not None else None
    return list((row["data"] or {}).get("ids") or []) if row is not None else None


@anvil.server.callable(require_user=True)
def save_marks(name, ids):
    """Starred deck cards or words known: the whole list, replaced."""
    me = C.require_user()
    known = {"deck": {c["id"] for c in content_deck.cards()}, "vocab": {t["id"] for t in content_vocab.terms()}}.get(name if isinstance(name, str) else "")
    if known is None or not isinstance(ids, (list, tuple)):
        return C.fail("That list doesn't exist.")
    clean = [i for i in dict.fromkeys(x for x in ids if isinstance(x, str)) if i in known]
    row, now = _marks_row(me, name), C.now()
    if row is None:
        app_tables.practice_runs.add_row(user=me, kind="marks", ref=name, lang="", data={"ids": clean}, score=0, created=now, updated=now, finished=None, is_demo=False)
    else:
        row["data"], row["updated"] = {"ids": clean}, now
    return C.ok(count=len(clean))


# ---------------------------------------------------------------------------------- the template kit
def _template(lang, template_id) -> typing.Any:
    return next((t for t in content_kit.TEMPLATES[_lang(lang)] if t["id"] == template_id), None)


def _preview(blocks):
    """The first section: everything up to the second heading."""
    out, heads = [], 0
    for b in blocks:
        heads += b[0] == "h"
        if heads == 2:
            break
        out.append(b)
    return out


@anvil.server.callable
def get_kit(lang="en"):
    lang, open_all = _lang(lang), unlocked()
    out = []
    for t in content_kit.TEMPLATES[lang]:
        can = t["free"] or open_all
        out.append({"id": t["id"], "title": t["title"], "use": t["use"], "free": t["free"], "minutes": t["minutes"], "locked": not can,
                    "fields": [list(f) for f in t["fields"]], "outline": [b[1] for b in t["blocks"] if b[0] == "h"],
                    "blocks": [list(b) for b in (t["blocks"] if can else _preview(t["blocks"]))]})
    return {"templates": out, "lang": lang}


def fill(blocks, fields, values):
    """Every {key} replaced by what the person typed, or by the field's name in brackets."""
    values = values if isinstance(values, dict) else {}
    words = {key: (C.text(values.get(key), 300) or "[%s]" % label) for key, label, _ex in fields}

    def one(s):
        for key, word in words.items():
            s = s.replace("{%s}" % key, "\x00%s\x00" % key)
        for key, word in words.items():
            s = s.replace("\x00%s\x00" % key, word.rstrip(".?!") if "\x00%s\x00." % key in s else word)
        return s.replace("\x00", "")

    def walk(v):
        return one(v) if isinstance(v, str) else [walk(x) for x in v]
    return [[b[0]] + [walk(v) for v in b[1:]] for b in blocks if b[0] != "tip"]


@anvil.server.callable
def get_kit_file(lang, template_id, values, kind="docx"):
    """The filled-in template as a Word or Markdown file. Nothing typed into it is stored."""
    t = _template(lang, template_id)
    if t is None:
        return C.fail("That template doesn't exist.")
    if not t["free"] and not unlocked():
        return locked()
    if C.rate_limited("kitfile", 60, 3600):
        return C.fail("That's a lot of files in one hour. Take a short break and come back.")
    blocks = fill(t["blocks"], t["fields"], values)
    name = "innovation-lead-%s-%s" % (template_id, _lang(lang))
    if kind == "md":
        return C.ok(file=anvil.BlobMedia("text/markdown", kitfile.markdown(t["title"], blocks).encode("utf-8"), name=name + ".md"))
    return C.ok(file=anvil.BlobMedia("application/vnd.openxmlformats-officedocument.wordprocessingml.document", kitfile.docx(t["title"], blocks, _lang(lang)), name=name + ".docx"))

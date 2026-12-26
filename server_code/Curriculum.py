"""The curriculum: two classes (English "en" and French "fr"), each 8 programs (tracks) -> 4 modules -> drill items
(recall cards + "Sound call or trap?" calls), challenges, a 5-question program check and a gap question.

Content lives in content_<lang>_<program>.py (PACK + FIGS, see tools/CONTENT_BRIEF.md), the case files in
content_<lang>_cases.py and the Library in content_<lang>_library.py. tools/content_check.py checks them;
tools/build_figs.py turns every FIGS dict into theme/assets/bd-figs.js for the diagram engine.
The two classes share the skeleton; French ids are "fr-" + the English id. Progress, certificates and the Certified
Innovation Lead credential are kept per class (different ids), so someone can take both.

Each module has three layers: Essentials (summary, essentials, example, the 3 calls), Go deeper (briefing, do/dont,
cards, challenge, lab, cases) and Expert notes (expert, sources).

Ids: track "deal" / "fr-deal"; module "deal-rfp"; drill item "deal-rfp:c3" (card) / "deal-rfp:a1" (call, kind
"advice" internally); challenge "ch-deal-rfp"; capstone "cap-deal"; program check question "deal:q1"; gap "deal:g".
"""
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import content_en_role, content_en_deal, content_en_value, content_en_ai, content_en_data, content_en_mod, content_en_exec, content_en_work
from . import content_fr_role, content_fr_deal, content_fr_value, content_fr_ai, content_fr_data, content_fr_mod, content_fr_exec, content_fr_work
from . import content_en_cases, content_fr_cases, content_en_library, content_fr_library

LANGS = ("en", "fr")
PASS_CHALLENGE = 70        # % of the rubric to pass a module challenge or the exam scenario
PASS_EXAM_DRILL = 80       # % "Got it" in the exam's recall round
EXAM_ITEMS = 12            # recall items in a final examination
ESSENTIALS_MINUTES = 10

FELLOW_NEED = 4            # certificates needed (plus The Role and the Firm) for Certified Innovation Lead
FELLOW = {
    "en": {"id": "fellow", "lang": "en", "code": "CIL", "order": 99, "title": "Certified Innovation Lead",
           "credential": "Certified Innovation Lead (English class)", "fig": "director", "base": "role",
           "blurb": "Awarded automatically to holders of The Role and the Firm and any four other certificates of the English class."},
    "fr": {"id": "fr-fellow", "lang": "fr", "code": "CIF", "order": 99, "title": "Innovation Lead certifié",
           "credential": "Innovation Lead certifié (classe en français)", "fig": "director", "base": "fr-role",
           "blurb": "Décerné automatiquement aux titulaires du certificat Le rôle et la firme et de quatre autres certificats de la classe en français."},
}
FELLOW_BY_ID = {f["id"]: f for f in FELLOW.values()}

TRACKS = []          # ordered list of track dicts (with "modules": [ids], "capstone": {...}), both classes
TRACK_BY_ID = {}
MODULES = {}         # id -> module dict (+ "track", "n", "lang", "cases")
ITEMS = {}           # drill item id -> {"id","kind","module","track", ...}
CHALLENGES = {}      # challenge id -> challenge dict (+ "module" or "capstone_of")
CHECKS = {}          # track id -> [question dicts with "id"]
GAPS = {}            # track id -> the gap question (with "id")
QUESTIONS = {}       # question id -> question (+ "track")


def clean_lang(lang):
    return "fr" if lang == "fr" else "en"


def lang_of(some_id):
    return "fr" if str(some_id or "").startswith("fr-") else "en"


def _add_track(track, modules, capstone, check, gap):
    t = dict(track)
    t["lang"] = clean_lang(t.get("lang"))
    t["modules"] = [m["id"] for m in modules]
    t["capstone"] = dict(capstone, capstone_of=t["id"])
    TRACKS.append(t)
    TRACK_BY_ID[t["id"]] = t
    CHALLENGES[t["capstone"]["id"]] = t["capstone"]
    for n, m in enumerate(modules, 1):
        m: dict = dict(m, track=t["id"], n=n, lang=t["lang"], cases=[])
        MODULES[m["id"]] = m
        for i, (q, a, note) in enumerate(m["cards"], 1):
            ITEMS["%s:c%d" % (m["id"], i)] = {"id": "%s:c%d" % (m["id"], i), "kind": "card", "module": m["id"], "track": t["id"],
                                             "q": q, "a": a, "note": note}
        for i, (text, sound, why) in enumerate(m["calls"], 1):
            ITEMS["%s:a%d" % (m["id"], i)] = {"id": "%s:a%d" % (m["id"], i), "kind": "advice", "module": m["id"], "track": t["id"],
                                             "q": text, "sound": bool(sound), "a": why, "note": ""}
        ch = dict(m["challenge"], module=m["id"])
        CHALLENGES[ch["id"]] = ch
    CHECKS[t["id"]] = []
    for i, q in enumerate(check, 1):
        qd = dict(q, id="%s:q%d" % (t["id"], i), track=t["id"])
        CHECKS[t["id"]].append(qd)
        QUESTIONS[qd["id"]] = qd
    GAPS[t["id"]] = dict(gap, id="%s:g" % t["id"], track=t["id"])
    QUESTIONS[GAPS[t["id"]]["id"]] = GAPS[t["id"]]


for _mod in [content_en_role, content_en_deal, content_en_value, content_en_ai, content_en_data, content_en_mod,
             content_en_exec, content_en_work, content_fr_role, content_fr_deal, content_fr_value, content_fr_ai,
             content_fr_data, content_fr_mod, content_fr_exec, content_fr_work]:
    _p = _mod.PACK
    _add_track(_p["track"], _p["modules"], _p["capstone"], _p["check"], _p["gap"])
TRACKS.sort(key=lambda t: (t["lang"] != "en", t["order"]))

CASES = []
CASE_BY_ID = {}
for _lang, _cmod in (("en", content_en_cases), ("fr", content_fr_cases)):
    for _c in _cmod.CASES:
        _c: dict = dict(_c, lang=_lang)
        CASES.append(_c)
        CASE_BY_ID[_c["id"]] = _c
        for _mid in _c.get("modules", []):
            if _mid in MODULES:
                MODULES[_mid]["cases"].append(_c["id"])

LIBS = {"en": content_en_library, "fr": content_fr_library}
RES_BY_ID = {}
for _lib in LIBS.values():
    RES_BY_ID.update(_lib.RES_BY_ID)


def tracks_of(lang):
    lang = clean_lang(lang)
    return [t for t in TRACKS if t["lang"] == lang]


def cases_of(lang):
    lang = clean_lang(lang)
    return [c for c in CASES if c["lang"] == lang]


def lib_public(r):
    return LIBS[lang_of(r[0])].public(r)


def module_items(module_id):
    m = MODULES[module_id]
    return ["%s:c%d" % (module_id, i) for i in range(1, len(m["cards"]) + 1)] + \
           ["%s:a%d" % (module_id, i) for i in range(1, len(m["calls"]) + 1)]


def track_items(track_id):
    out = []
    for mid in TRACK_BY_ID[track_id]["modules"]:
        out += module_items(mid)
    return out


def track_title(track_id):
    if track_id in FELLOW_BY_ID:
        return FELLOW_BY_ID[track_id]["title"]
    t = TRACK_BY_ID.get(track_id)
    return t["title"] if t else track_id


def credential_name(track_id):
    if track_id in FELLOW_BY_ID:
        return FELLOW_BY_ID[track_id]["credential"]
    t = TRACK_BY_ID.get(track_id)
    return t["credential"] if t else track_id


# ------------------------------------------------------------------------------------------- serialising
def item_public(item_id):
    it = ITEMS[item_id]
    m = MODULES[it["module"]]
    out = {"id": it["id"], "kind": it["kind"], "q": it["q"], "a": it["a"], "note": it["note"], "lang": m["lang"],
           "module": m["id"], "module_title": m["title"], "track": it["track"], "track_code": TRACK_BY_ID[it["track"]]["code"]}
    if it["kind"] == "advice":
        out["sound"] = it["sound"]
    return out


def challenge_public(ch):
    """What the page may show before an answer is handed in: never the model answer or the rubric (see reveal())."""
    lang = lang_of(ch.get("module") or ch.get("capstone_of") or "")
    return {"id": ch["id"], "title": ch["title"], "fig": ch.get("fig") or "director", "situation": ch["situation"],
            "ask": ch["ask"], "criteria": len(ch["rubric"]), "module": ch.get("module"),
            "capstone_of": ch.get("capstone_of"), "lang": lang}


def reveal(ch):
    return {"model": ch["model"], "rubric": list(ch["rubric"])}


def case_brief(c):
    return {"id": c["id"], "title": c["title"], "company": c["company"], "year": c["year"], "role": c["role"],
            "tone": c["tone"], "summary": c["summary"], "lang": c["lang"]}


def track_brief(t):
    mods = [MODULES[mid] for mid in t["modules"]]
    return {"id": t["id"], "code": t["code"], "title": t["title"], "role": t["role"], "credential": t["credential"],
            "fig": t["fig"], "blurb": t["blurb"], "outcomes": t["outcomes"], "lang": t["lang"], "order": t["order"],
            "modules": [{"id": m["id"], "n": m["n"], "title": m["title"], "minutes": m["minutes"]} for m in mods],
            "minutes": sum(m["minutes"] for m in mods) + 30, "essentials_minutes": ESSENTIALS_MINUTES * len(mods),
            "items": sum(len(module_items(m["id"])) for m in mods), "challenges": len(mods) + 1}


def module_full(m):
    t = TRACK_BY_ID[m["track"]]
    idx = t["modules"].index(m["id"])
    nxt = t["modules"][idx + 1] if idx + 1 < len(t["modules"]) else None
    prv = t["modules"][idx - 1] if idx > 0 else None
    lib = LIBS[m["lang"]]
    return {"id": m["id"], "n": m["n"], "title": m["title"], "minutes": m["minutes"], "fig": m["fig"], "summary": m["summary"],
            "lang": m["lang"], "essentials": list(m["essentials"]), "example": dict(m["example"]),
            "essentials_minutes": ESSENTIALS_MINUTES,
            "calls": [{"id": "%s:a%d" % (m["id"], i), "q": c[0], "sound": bool(c[1]), "why": c[2]} for i, c in enumerate(m["calls"], 1)],
            "briefing": m["briefing"], "do": m["do"], "dont": m["dont"], "expert": list(m["expert"]),
            "sources": [{"label": s[0], "url": s[1]} for s in m["sources"]],
            "cases": [case_brief(CASE_BY_ID[c]) for c in m["cases"] if c in CASE_BY_ID],
            "track": {"id": t["id"], "title": t["title"], "code": t["code"], "count": len(t["modules"])},
            "next": {"id": nxt, "title": MODULES[nxt]["title"]} if nxt else None,
            "prev": {"id": prv, "title": MODULES[prv]["title"]} if prv else None,
            "items": len(module_items(m["id"])), "cards": len(m["cards"]), "advice": len(m["calls"]), "lab": m.get("lab"),
            "reading": [lib.public(r) for r in lib.RESOURCES if m["track"] in r[6]][:6],
            "challenge": {"id": m["challenge"]["id"], "title": m["challenge"]["title"]}}


# ------------------------------------------------------------------------------------------- progress
def user_states(user):
    """{item_id: card_state row} for one user."""
    return {r["item"]: r for r in app_tables.card_state.search(user=user)}


def user_progress(user):
    return {r["module"]: r for r in app_tables.module_progress.search(user=user)}


def module_status(module_id, states, prog):
    items = module_items(module_id)
    learned = sum(1 for i in items if i in states and (states[i]["box"] or 0) >= 1)
    mastered = sum(1 for i in items if i in states and (states[i]["box"] or 0) >= 4)
    p = prog.get(module_id)
    read = bool(p and p["read_at"])
    best = int(p["challenge_score"] or 0) if p else 0
    done = bool(p and p["completed_at"])
    steps = int(read) + int(learned == len(items)) + int(best >= PASS_CHALLENGE)
    return {"read": read, "learned": learned, "mastered": mastered, "total": len(items), "challenge": best,
            "challenge_passed": best >= PASS_CHALLENGE, "complete": done, "pct": int(round(100 * (
                (1 if read else 0) + learned / float(len(items)) + (1 if best >= PASS_CHALLENGE else 0)) / 3.0)), "steps": steps}


def tested_out(user):
    """Programs this person scored 5/5 on in their program check: they may go straight to the final examination."""
    out = set()
    try:
        for r in app_tables.checks.search(user=user, score=5):
            if r["scope"] and r["scope"] in TRACK_BY_ID:
                out.add(r["scope"])
    except Exception:  # the scope column arrives with the schema update; until then nobody has tested out
        return set()
    return out


def check_best(user):
    """{track id: best program-check score} for this person."""
    out = {}
    for r in app_tables.checks.search(user=user):
        sc = r["scope"]
        if sc and sc in TRACK_BY_ID:
            out[sc] = max(out.get(sc, 0), int(r["score"] or 0))
    return out


def track_status(track_id, states, prog, creds, skipped=None):
    t = TRACK_BY_ID[track_id]
    mods = [module_status(mid, states, prog) for mid in t["modules"]]
    done = sum(1 for s in mods if s["complete"])
    cred = creds.get(track_id)
    tested = bool(skipped and track_id in skipped)
    return {"modules_done": done, "modules": len(mods), "pct": int(round(sum(s["pct"] for s in mods) / float(len(mods)))),
            "exam_ready": done == len(mods) or tested, "tested_out": tested, "certified": bool(cred), "credential": cred,
            "started": any(s["pct"] > 0 for s in mods) or tested}


def user_credentials(user):
    """{track_id: {code, issued}} for valid (not revoked) credentials."""
    out = {}
    for r in app_tables.credentials.search(user=user):
        if not r["revoked"]:
            out[r["track"]] = {"code": r["code"], "issued": C.iso(r["issued"])}
    return out


# ------------------------------------------------------------------------------------------- public callables
# the landing page's sample certificates (demo credentials in DemoData)
SAMPLE_CODE = {"en": "ILC-VAL-2026-T4WX9N", "fr": "ILC-FVA-2026-K7PQ2M"}


def _sample_issued(lang):
    """The sample credential's real issue date, so the landing's sample certificate matches its verification page."""
    try:
        r = app_tables.credentials.get(code=SAMPLE_CODE[clean_lang(lang)])
        return C.iso(r["issued"]) if r is not None else None
    except Exception:
        return None


@anvil.server.callable
def get_catalog(lang="en"):
    """One class's programs, with the signed-in member's progress."""
    lang = clean_lang(lang)
    me = C.me()
    tracks = tracks_of(lang)
    out = [track_brief(t) for t in tracks]
    if me is not None:
        states, prog, creds, skipped = user_states(me), user_progress(me), user_credentials(me), tested_out(me)
        best = check_best(me)
        for t in out:
            t["status"] = track_status(t["id"], states, prog, creds, skipped)
            t["check_best"] = best.get(t["id"])
    mods = [m for m in MODULES.values() if m["lang"] == lang]
    return {"tracks": out, "cases": len(cases_of(lang)), "signed_in": me is not None, "lang": lang,
            "sample_issued": _sample_issued(lang), "sample_code": SAMPLE_CODE[lang],
            "totals": {"modules": len(mods), "items": sum(len(module_items(m["id"])) for m in mods),
                       "challenges": len(mods) + len(tracks), "essentials_hours": round(len(mods) * ESSENTIALS_MINUTES / 60.0, 1)}}


@anvil.server.callable
def get_track(track_id):
    t = TRACK_BY_ID.get(track_id)
    if t is None:
        return C.fail("That program doesn't exist.")
    me = C.me()
    out = track_brief(t)
    out["capstone"] = {"id": t["capstone"]["id"], "title": t["capstone"]["title"]}
    out["modules"] = [dict(module_full(MODULES[mid]), summary=MODULES[mid]["summary"]) for mid in t["modules"]]
    if me is not None:
        states, prog, creds = user_states(me), user_progress(me), user_credentials(me)
        for m in out["modules"]:
            m["status"] = module_status(m["id"], states, prog)
        out["status"] = track_status(track_id, states, prog, creds, tested_out(me))
    return C.ok(track=out)


@anvil.server.callable
def get_module(module_id):
    m = MODULES.get(module_id)
    if m is None:
        return C.fail("That module doesn't exist.")
    me = C.me()
    out = module_full(m)
    if me is not None:
        out["status"] = module_status(module_id, user_states(me), user_progress(me))
    return C.ok(module=out)


@anvil.server.callable
def get_cases(lang="en"):
    lang = clean_lang(lang)
    return {"cases": [dict(case_brief(c), modules=[{"id": mid, "title": MODULES[mid]["title"]} for mid in c.get("modules", []) if mid in MODULES])
                      for c in cases_of(lang)]}


@anvil.server.callable
def get_case(case_id):
    c = CASE_BY_ID.get(case_id)
    if c is None:
        return C.fail("That case file doesn't exist.")
    mods = [{"id": mid, "title": MODULES[mid]["title"], "track": TRACK_BY_ID[MODULES[mid]["track"]]["title"]}
            for mid in c.get("modules", []) if mid in MODULES]
    ids = [x["id"] for x in cases_of(c["lang"])]
    i = ids.index(case_id)
    return C.ok(case=dict(case_brief(c), story=c["story"], lesson=c["lesson"], modules=mods,
                          sources=[{"label": s[0], "url": s[1]} for s in c["sources"]],
                          prev=ids[i - 1] if i > 0 else None, next=ids[i + 1] if i + 1 < len(ids) else None))


# ------------------------------------------------------------------------------------------- the Library
@anvil.server.callable
def get_library(lang="en"):
    """One class's curated resources, plus the program titles for the filter (and the member's saved ones)."""
    lang = clean_lang(lang)
    lib = LIBS[lang]
    me = C.me()
    saved = []
    if me is not None:
        saved = [r["ref"] for r in app_tables.bookmarks.search(user=me)]
    return {"items": [lib.public(r) for r in lib.RESOURCES], "saved": saved,
            "tracks": [{"id": t["id"], "title": t["title"], "code": t["code"]} for t in tracks_of(lang)],
            "kinds": [{"id": k, "label": v} for k, v in lib.KINDS.items()], "signed_in": me is not None}


@anvil.server.callable(require_user=True)
def toggle_bookmark(ref):
    me = C.require_user()
    if ref not in RES_BY_ID:
        return C.fail("Unknown resource.")
    row = app_tables.bookmarks.get(user=me, ref=ref)
    if row is not None:
        row.delete()
        return C.ok(saved=False)
    if len(app_tables.bookmarks.search(user=me)) >= 300:
        return C.fail("Your reading list is full (300). Remove a few first.")
    app_tables.bookmarks.add_row(user=me, ref=ref, created=C.now(), is_demo=False)
    return C.ok(saved=True)

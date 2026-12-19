"""Study plans: fast by default, deep by choice. Three paces, per class:

- "week":  one week, Essentials only (every module's 10-minute layer, in an order that suits the background).
- "month": thirty days. Essentials of everything first, then the deep layer (drills, challenge) and the final exam
           of the focus programs: the three that matter most for the background, or the weak areas of the latest
           "Where are my gaps?" result when there is one.
- "full":  full depth, week by week at the hours chosen: every module and every final exam.

Stored on users.plan as {"background", "pace", "hours", "lang", "start" (ISO date)}. Day plans split by minutes a day
(hours a week / 7); week plans by hours a week.
"""
import datetime as dt

import anvil.server

from . import common as C
from . import Curriculum as K
from . import Learning as L

MODULE_EXTRA = 50      # drills + challenge on top of the deep reading minutes
EXAM_MINUTES = 45

BACKGROUNDS = {
    "presales": ("Pre-sales engineer or solution architect", "Avant-vente ou architecte de solutions"),
    "consult": ("Consultant or product manager", "Consultant ou gestionnaire de produit"),
    "engineer": ("Engineer moving to the client side", "Ingénieur qui passe du côté client"),
    "new": ("New to enterprise consulting", "Nouveau en services-conseils aux grandes entreprises"),
    "lead": ("Already leading client engagements", "Déjà responsable de mandats clients"),
}
PACES = {
    "week": ("One week: Essentials only", "Une semaine : l'Essentiel seulement"),
    "month": ("30 days: Essentials, then deep where it matters", "30 jours : l'Essentiel, puis en profondeur là où ça compte"),
    "full": ("Full depth, at my own pace", "Au complet, à mon rythme"),
}
HOURS = [3, 5, 8, 12]
ORDER = {   # program order per background (English ids; the French class adds "fr-"); the first three after "role" are the focus
    "presales": ["role", "value", "exec", "work", "deal", "ai", "data", "mod"],
    "consult": ["role", "deal", "value", "ai", "data", "mod", "exec", "work"],
    "engineer": ["role", "value", "exec", "deal", "work", "ai", "data", "mod"],
    "new": ["role", "deal", "value", "ai", "exec", "work", "data", "mod"],
    "lead": ["role", "ai", "data", "mod", "value", "deal", "exec", "work"],
}


def _label(table, key, lang):
    return table[key][1 if lang == "fr" else 0]


def _clean(background, pace, hours, lang):
    if background not in BACKGROUNDS:
        return None, "Choose your background."
    if pace not in PACES:
        return None, "Choose a pace."
    try:
        hours = int(hours)
    except (TypeError, ValueError):
        return None, "Choose how many hours a week you have."
    if hours not in HOURS:
        return None, "Choose how many hours a week you have."
    return {"background": background, "pace": pace, "hours": hours, "lang": K.clean_lang(lang)}, None


def _focus(plan, user, order):
    """The month plan's deep programs: weak areas of the latest gap quiz in this class, else the background's top 3."""
    from . import Check
    pre = "fr-" if plan["lang"] == "fr" else ""
    weak = []
    lat = Check.latest(user, plan["lang"])
    if lat and lat.get("gap"):
        for row in app_rows_weak(lat):
            weak.append(row)
    picks = [t for t in order if t[len(pre):] in weak] if weak else []
    rest = [t for t in order[1:] if t not in picks]
    return (picks + rest)[:3]


def app_rows_weak(latest):
    """English program ids behind the weak areas of a gap result (dashboard form of Check.latest)."""
    from . import Check
    out = []
    titles = latest["gap"].get("weak") or []
    for a in Check.AREAS:
        if a[2] in titles or a[3] in titles:
            out += a[1]
    return out


def build(plan, user):
    """The schedule: days or weeks of steps, marked done from the member's progress."""
    lang = plan.get("lang") or "en"
    pre = "fr-" if lang == "fr" else ""
    states, prog, creds = K.user_states(user), K.user_progress(user), K.user_credentials(user)
    order = [pre + t for t in ORDER[plan["background"]]]
    fr = lang == "fr"
    steps: list = []

    def essentials(tid):
        t = K.TRACK_BY_ID[tid]
        for mid in t["modules"]:
            m = K.MODULES[mid]
            st = K.module_status(mid, states, prog)
            steps.append({"kind": "essentials", "id": mid, "title": m["title"], "track": t["title"], "track_id": tid,
                          "label": "Essentiel" if fr else "Essentials", "minutes": K.ESSENTIALS_MINUTES,
                          "done": st["read"], "pct": 100 if st["read"] else 0})

    def deep(tid):
        t = K.TRACK_BY_ID[tid]
        for mid in t["modules"]:
            m = K.MODULES[mid]
            st = K.module_status(mid, states, prog)
            steps.append({"kind": "module", "id": mid, "title": m["title"], "track": t["title"], "track_id": tid,
                          "label": "En profondeur" if fr else "Go deeper", "minutes": m["minutes"] + MODULE_EXTRA,
                          "done": st["complete"], "pct": st["pct"]})
        steps.append({"kind": "exam", "id": tid, "title": t["title"], "track": t["title"], "track_id": tid,
                      "label": "Examen final" if fr else "Final exam", "minutes": EXAM_MINUTES,
                      "done": tid in creds, "pct": 100 if tid in creds else 0})

    if plan["pace"] == "week":
        for tid in order:
            essentials(tid)
        unit, span = "day", 7
    elif plan["pace"] == "month":
        for tid in order:
            essentials(tid)
        for tid in _focus(plan, user, order):
            deep(tid)
        unit, span = "day", 30
    else:
        for tid in order:
            deep(tid)
        unit, span = "week", None
    start = dt.date.fromisoformat(str(plan["start"])) if plan.get("start") else C.now().date()
    if unit == "day":   # spread over the span: at least the time a day you have, more if the pace needs it
        total = sum(int(s["minutes"]) for s in steps)
        budget = max(int(plan["hours"] * 60 / 7), -(-total // int(span or 7)))
        step_days = 1
    else:
        budget = plan["hours"] * 60
        step_days = 7

    def pack(limit):
        out_groups, cur, used = [], [], 0
        for s in steps:
            mins = int(s["minutes"])
            if cur and used + mins > limit:
                out_groups.append(cur)
                cur, used = [], 0
            cur.append(s)
            used += mins
        if cur:
            out_groups.append(cur)
        return out_groups
    groups = pack(budget)
    while span and len(groups) > span and budget < 24 * 60:   # whole steps don't divide evenly: widen the day a little
        budget += 5
        groups = pack(budget)
    today = C.now().date()
    out = []
    for i, w in enumerate(groups):
        begins = start + dt.timedelta(days=step_days * i)
        out.append({"n": i + 1, "unit": unit, "begins": begins.isoformat(), "steps": w, "done": all(s["done"] for s in w),
                    "minutes": sum(s["minutes"] for s in w), "current": begins <= today < begins + dt.timedelta(days=step_days)})
    done_steps = sum(1 for s in steps if s["done"])
    nxt = next((s for s in steps if not s["done"]), None)
    ends = start + dt.timedelta(days=step_days * len(groups))
    behind = 0
    for w in out:
        if dt.date.fromisoformat(str(w["begins"])) + dt.timedelta(days=step_days) <= today and not w["done"]:
            behind += 1
    lib = K.LIBS[lang]
    warm = [lib.public(r) for r in lib.RESOURCES if "start" in r[6]][:3]
    return {"weeks": out, "unit": unit, "total_weeks": len(groups), "ends": ends.isoformat(), "next": nxt, "behind": behind,
            "done_steps": done_steps, "total_steps": len(steps), "warmup": warm}


def _options(lang):
    return {"backgrounds": [{"id": k, "label": _label(BACKGROUNDS, k, lang)} for k in BACKGROUNDS],
            "paces": [{"id": k, "label": _label(PACES, k, lang)} for k in PACES], "hours": HOURS}


def _valid(plan):
    return bool(plan) and plan.get("background") in BACKGROUNDS and plan.get("pace") in PACES and plan.get("hours") in HOURS


def _plan_for(user, lang):
    """users.plan holds one plan per class: {"en": {...}, "fr": {...}}."""
    raw = user["plan"] if isinstance(user["plan"], dict) else {}
    p = raw.get(lang)
    return dict(p, lang=lang) if isinstance(p, dict) and _valid(p) else None


@anvil.server.callable(require_user=True)
def get_plan(lang="en"):
    me = C.require_user()
    lang = K.clean_lang(lang)
    plan = _plan_for(me, lang)
    out = {"options": _options(lang), "plan": None, "schedule": None, "lang": lang}
    if plan:
        out["plan"] = {"background": plan["background"], "pace": plan["pace"], "hours": plan["hours"], "start": plan.get("start"),
                       "background_label": _label(BACKGROUNDS, plan["background"], lang),
                       "pace_label": _label(PACES, plan["pace"], lang), "lang": lang}
        out["schedule"] = build(plan, me)
    return out


@anvil.server.callable(require_user=True)
def save_plan(background, pace, hours, lang="en", client_day=None):
    me = C.require_user()
    plan, err = _clean(background, pace, hours, lang)
    if plan is None:
        return C.fail(err or "Check your choices.")
    raw = dict(me["plan"]) if isinstance(me["plan"], dict) else {}
    old_raw = raw.get(plan["lang"])
    old: dict = old_raw if isinstance(old_raw, dict) else {}
    plan["start"] = old.get("start") or L.today(client_day).isoformat()
    raw[plan["lang"]] = plan
    me["plan"] = raw
    return C.ok(**get_plan(plan["lang"]))


@anvil.server.callable(require_user=True)
def restart_plan(lang="en", client_day=None):
    """Start the schedule again from today (keeps the choices and the progress already made)."""
    me = C.require_user()
    lang = K.clean_lang(lang)
    raw = dict(me["plan"]) if isinstance(me["plan"], dict) else {}
    if not isinstance(raw.get(lang), dict):
        return C.fail("Make a plan first.")
    raw[lang] = dict(raw[lang], start=L.today(client_day).isoformat())
    me["plan"] = raw
    return C.ok(**get_plan(lang))


def plan_brief(user, lang="en"):
    """For the dashboard: today's or this week's steps and the next step, or None."""
    plan = _plan_for(user, K.clean_lang(lang))
    if not plan:
        return None
    s = build(plan, user)
    week = next((w for w in s["weeks"] if w["current"]), None) or next((w for w in s["weeks"] if not w["done"]), None)
    return {"week": week, "unit": s["unit"], "total_weeks": s["total_weeks"], "ends": s["ends"], "behind": s["behind"],
            "done_steps": s["done_steps"], "total_steps": s["total_steps"],
            "goal_label": _label(PACES, plan["pace"], plan["lang"])}

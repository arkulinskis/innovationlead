"""Check Innovation Lead's content files against tools/CONTENT_BRIEF.md.

    python -I tools/content_check.py                              every content file that exists
    python -I tools/content_check.py server_code/content_en_deal.py   one file (a path or a bare name)

Files: content_<en|fr>_<prog>.py (programs), content_<en|fr>_cases.py, content_<en|fr>_library.py,
content_<en|fr>_days.py. Prints the problems, or OK. Exit code 1 if anything is wrong.
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(os.path.dirname(HERE), "server_code")

PROGS = {
    "role": ["role-toolkit", "role-firm", "role-lifecycle", "role-90"],
    "deal": ["deal-rfp", "deal-public", "deal-blueprint", "deal-poc"],
    "value": ["value-money", "value-case", "value-roadmap", "value-realize"],
    "ai": ["ai-kinds", "ai-agents", "ai-usecase", "ai-risk"],
    "data": ["data-ready", "data-stack", "data-gov", "data-bi"],
    "mod": ["mod-legacy", "mod-7r", "mod-patterns", "mod-arch"],
    "exec": ["exec-translate", "exec-cxo", "exec-politics", "exec-steer"],
    "work": ["work-discover", "work-facilitate", "work-handoff", "work-loop"],
}
ORDER = list(PROGS)
CODES = {"en": ["ROL", "DEL", "VAL", "AIX", "DAT", "MOD", "EXE", "WRK"],
         "fr": ["FRO", "FAO", "FVA", "FIA", "FDO", "FMO", "FDI", "FAT"]}
LABS = {"deal-rfp": "rfp", "value-money": "roi", "ai-usecase": "triage", "data-ready": "readiness",
        "mod-7r": "sevenr", "exec-politics": "stake"}
BANNED = ["—", "–", "‘", "’", "“", "”"]
BUZZ = {"en": ["streamline", "empower", "supercharge", "unlock", "elevate", "seamless", "cutting-edge", "game-changer",
               "game changer", "revolutioni", "synerg"],
        "fr": ["synergie", "révolutionn", "disruptif", "disruptive"]}
MODULE_KEYS = {"id", "title", "minutes", "fig", "summary", "essentials", "example", "briefing", "do", "dont", "cards",
               "calls", "challenge", "expert", "sources", "lab"}
CH_KEYS = {"id", "title", "fig", "situation", "ask", "model", "rubric"}
Q_KEYS = {"module", "q", "options", "answer", "why"}
ENGAGE = ["rfp", "bid", "workshop", "cfo", "cto", "poc", "steer"]
INTERVIEW = ["story", "blueprint", "case", "explain", "conflict", "plan"]
ROUND_KEYS = {"kind", "title", "minutes", "persona", "persona_role", "line", "situation", "ask", "model", "rubric", "module"}
CLINIC = {"case": ["headline", "baseline", "options", "costs", "benefits", "payback", "risks", "ask"],
          "rfp": ["understanding", "win_themes", "solution", "approach", "team", "pricing", "assumptions"],
          "onepager": ["answer", "context", "options", "recommendation", "numbers", "risks", "decision"],
          "agenda": ["objective", "outcomes", "attendees", "prework", "blocks", "roles", "followup"]}

problems = []


def bad(where, msg):
    problems.append("%s: %s" % (where, msg))


def words(s):
    return len(re.findall(r"\S+", s or ""))


def pre(lang):
    return "fr-" if lang == "fr" else ""


def mod_ids(lang):
    return {pre(lang) + m for ms in PROGS.values() for m in ms}


def rng(where, what, n, lo, hi, lang, slack=0.1):
    """lo..hi are the English range; French gets about 15% more room. A little slack, as in the brief."""
    if lang == "fr":
        lo, hi = int(lo * 1.1), int(hi * 1.18)
    if not int(lo * (1 - slack)) <= n <= int(hi * (1 + slack)) + 1:
        bad(where, "%s is %d (want %d to %d)" % (what, n, lo, hi))


def most(where, what, n, hi, lang):
    if lang == "fr":
        hi = int(hi * 1.2)
    if n > hi + 1:
        bad(where, "%s is %d (max %d)" % (what, n, hi))


def load(name):
    path = os.path.join(SERVER, name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, open(path, encoding="utf-8").read()


def text_rules(where, src, lang):
    for ch in BANNED:
        for ln, line in enumerate(src.splitlines(), 1):
            if ch in line:
                bad(where, "line %d has a banned character %r (no em/en dashes or curly quotes)" % (ln, ch))
                break
    low = src.lower()
    for b in BUZZ[lang]:
        if b in low:
            bad(where, "buzzword %r" % b)
    if re.search(r"</?(b|i|em|strong|a|br|p|span|div|ul|li)\b[^>]*>", src):
        bad(where, "HTML inside a string")
    if re.search(r"\*\*[^*]+\*\*", src):
        bad(where, "markdown bold inside a string")


def check_url(where, url):
    if not (isinstance(url, str) and url.startswith("https://") and " " not in url):
        bad(where, "url must be https: %r" % (url,))


def check_challenge(where, ch, fig, lang, capstone=False):
    if not isinstance(ch, dict):
        return bad(where, "challenge must be a dict")
    if set(ch) != CH_KEYS:
        bad(where, "challenge keys differ: %s" % sorted(set(ch) ^ CH_KEYS))
    if ch.get("fig") != fig:
        bad(where, "challenge fig should be %r" % fig)
    lo, hi = (90, 150) if capstone else (60, 120)
    rng(where, "situation words", words(ch.get("situation")), lo, hi, lang)
    lo, hi = (160, 260) if capstone else (110, 220)
    rng(where, "model words", words(ch.get("model")), lo, hi, lang)
    rub = ch.get("rubric", [])
    if len(rub) != 5:
        bad(where, "rubric needs exactly 5 criteria")
    for r in rub:
        most(where, "rubric criterion words", words(r), 15, lang)
    most(where, "challenge title chars", len(ch.get("title", "")), 34, lang)


def check_fig(where, spec):
    if not isinstance(spec, dict) or not spec.get("cap") or not isinstance(spec.get("n"), list):
        return bad(where, "fig spec needs cap, n, e")
    if len(spec["cap"]) > 80:
        bad(where, "fig caption over 80 chars")
    ids = set()
    boxes = []
    if not 3 <= len(spec["n"]) <= 8:
        bad(where, "fig wants 4 to 7 nodes")
    for n in spec["n"]:
        if len(n) != 6:
            bad(where, "node %r needs [id, x, y, w, label, kind]" % (n,))
            continue
        nid, x, y, w, label, kind = n
        ids.add(nid)
        if kind not in ("", "b", "a", "g"):
            bad(where, "node %s kind %r" % (nid, kind))
        if x < 4 or x + w > 396 or y < 6 or y > 194:
            bad(where, "node %s is off the 400x225 grid" % nid)
        if len(label) * 6.3 + 10 > w:
            bad(where, "node %s label %r is too long for width %d" % (nid, label, w))
        boxes.append((nid, x, y, w))
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[1] < b[1] + b[3] + 4 and b[1] < a[1] + a[3] + 4 and a[2] < b[2] + 26 + 4 and b[2] < a[2] + 26 + 4:
                bad(where, "nodes %s and %s overlap" % (a[0], b[0]))
    for e in spec.get("e", []):
        if len(e) < 2 or e[0] not in ids or e[1] not in ids:
            bad(where, "edge %r points at a missing node" % (e,))


def check_question(where, q, mids, lang):
    if not isinstance(q, dict) or set(q) != Q_KEYS:
        return bad(where, "question keys should be %s" % sorted(Q_KEYS))
    if q["module"] not in mids:
        bad(where, "question module %r is not in this program" % q["module"])
    rng(where, "question words", words(q["q"]), 20, 50, lang, slack=0.2)
    if not isinstance(q["options"], list) or len(q["options"]) != 4:
        return bad(where, "exactly 4 options")
    for o in q["options"]:
        most(where, "option words", words(o), 24, lang)
    if q["answer"] not in (0, 1, 2, 3) or isinstance(q["answer"], bool):
        bad(where, "answer must be 0 to 3")
    most(where, "why words", words(q["why"]), 40, lang)


def check_program(name, lang, prog):
    tid = pre(lang) + prog
    mids = [pre(lang) + m for m in PROGS[prog]]
    mod, src = load(name)
    text_rules(name, src, lang)
    pack = getattr(mod, "PACK", None)
    figs = getattr(mod, "FIGS", None)
    if not isinstance(pack, dict) or not isinstance(figs, dict):
        return bad(name, "needs PACK and FIGS dicts")
    t = pack.get("track", {})
    for k in ("id", "lang", "code", "order", "title", "role", "credential", "fig", "blurb", "outcomes"):
        if k not in t:
            bad(name, "track misses %s" % k)
    if t.get("id") != tid or t.get("fig") != tid:
        bad(name, "track id/fig should be %r" % tid)
    if t.get("lang") != lang:
        bad(name, "track lang should be %r" % lang)
    if t.get("code") != CODES[lang][ORDER.index(prog)]:
        bad(name, "track code should be %r" % CODES[lang][ORDER.index(prog)])
    if t.get("order") != ORDER.index(prog) + 1:
        bad(name, "track order should be %d" % (ORDER.index(prog) + 1))
    if len(t.get("outcomes", [])) != 4:
        bad(name, "track needs 4 outcomes")
    most(name, "blurb words", words(t.get("blurb", "")), 42, lang)
    mods = pack.get("modules", [])
    if [m.get("id") for m in mods] != mids:
        bad(name, "module ids should be %s, got %s" % (mids, [m.get("id") for m in mods]))
    for m in mods:
        w = m.get("id", "?")
        base = w[3:] if w.startswith("fr-") else w
        extra = set(m) - MODULE_KEYS
        missing = (MODULE_KEYS - {"lab"}) - set(m)
        if extra or missing:
            bad(w, "keys: extra %s missing %s" % (sorted(extra), sorted(missing)))
        if LABS.get(base) != m.get("lab"):
            bad(w, "lab should be %r" % LABS.get(base))
        if m.get("fig") != w:
            bad(w, "fig should be the module id")
        most(w, "title chars", len(m.get("title", "")), 48, lang)
        if not 12 <= m.get("minutes", 0) <= 26:
            bad(w, "minutes 14 to 25")
        most(w, "summary words", words(m.get("summary", "")), 47, lang)
        es = m.get("essentials", [])
        if not 5 <= len(es) <= 7:
            bad(w, "essentials: 5 to 7, got %d" % len(es))
        for e in es:
            rng(w, "essential words", words(e), 12, 40, lang, slack=0.15)
        ex = m.get("example", {})
        if not isinstance(ex, dict) or set(ex) != {"title", "text"}:
            bad(w, "example needs title and text")
        else:
            rng(w, "example words", words(ex["text"]), 80, 170, lang)
            most(w, "example title chars", len(ex["title"]), 50, lang)
        br = m.get("briefing", [])
        if not 4 <= len(br) <= 6:
            bad(w, "briefing has %d paragraphs (want 4 to 6)" % len(br))
        rng(w, "briefing words", sum(words(p) for p in br), 450, 800, lang, slack=0.07)
        xp = m.get("expert", [])
        if not 2 <= len(xp) <= 3:
            bad(w, "expert notes: 2 to 3 paragraphs, got %d" % len(xp))
        rng(w, "expert words", sum(words(p) for p in xp), 150, 320, lang)
        if len(m.get("do", [])) != 4 or len(m.get("dont", [])) != 4:
            bad(w, "do and dont need 4 each")
        for d in m.get("do", []) + m.get("dont", []):
            most(w, "do/dont words", words(d), 23, lang)
        cards = m.get("cards", [])
        if len(cards) != 6 or any(len(c) != 3 for c in cards):
            bad(w, "exactly 6 cards (q, a, note)")
        for c in cards:
            if len(c) == 3:
                most(w, "card answer words (%s)" % c[0][:40], words(c[1]), 37, lang)
        calls = m.get("calls", [])
        if len(calls) != 3 or any(len(c) != 3 for c in calls):
            bad(w, "exactly 3 calls (statement, is_sound, why)")
        else:
            flags = [c[1] for c in calls]
            if not all(isinstance(f, bool) for f in flags) or all(flags) or not any(flags):
                bad(w, "calls need at least one True and one False (real bools)")
            for c in calls:
                most(w, "call statement words", words(c[0]), 37, lang)
                most(w, "call why words", words(c[2]), 32, lang)
        check_challenge(w, m.get("challenge"), w, lang)
        if (m.get("challenge") or {}).get("id") != "ch-" + w:
            bad(w, "challenge id should be ch-%s" % w)
        srcs = m.get("sources", [])
        if not 2 <= len(srcs) <= 4:
            bad(w, "2 to 4 sources")
        for s in srcs:
            check_url(w, s[1] if len(s) == 2 else None)
        if w not in figs:
            bad(w, "no FIGS entry")
    cap = pack.get("capstone", {})
    check_challenge(name + " capstone", cap, tid, lang, capstone=True)
    if cap.get("id") != "cap-" + tid:
        bad(name, "capstone id should be cap-%s" % tid)
    chk = pack.get("check", [])
    if len(chk) != 5:
        bad(name, "check needs exactly 5 questions")
    for i, q in enumerate(chk, 1):
        check_question("%s check %d" % (name, i), q, mids, lang)
    if {q.get("module") for q in chk if isinstance(q, dict)} != set(mids):
        bad(name, "the 5 check questions must cover all 4 modules")
    answers = [q.get("answer") for q in chk if isinstance(q, dict)]
    if len(set(answers)) < 3:
        bad(name, "vary the position of the right answer (got %s)" % answers)
    check_question(name + " gap", pack.get("gap"), mids, lang)
    if tid not in figs:
        bad(name, "no FIGS entry for the track (%s)" % tid)
    for k, spec in figs.items():
        check_fig("%s FIGS[%s]" % (name, k), spec)


def check_cases(name, lang):
    mod, src = load(name)
    text_rules(name, src, lang)
    known = mod_ids(lang)
    seen = set()
    cases = getattr(mod, "CASES", [])
    if not 14 <= len(cases) <= 22:
        bad(name, "%d cases (want 16 to 20)" % len(cases))
    for c in cases:
        w = c.get("id")
        if w in seen:
            bad(w, "duplicate id")
        seen.add(w)
        if lang == "fr" and not str(w).startswith("fr-"):
            bad(w, "French case ids start with fr-")
        for k in ("id", "company", "year", "role", "tone", "title", "summary", "story", "lesson", "modules", "sources"):
            if k not in c:
                bad(w, "case misses %s" % k)
        if c.get("tone") not in ("exemplary", "cautionary", "mixed"):
            bad(w, "tone")
        if not 3 <= len(c.get("story", [])) <= 4:
            bad(w, "story 3 to 4 paragraphs")
        rng(w, "story words", sum(words(p) for p in c.get("story", [])), 250, 450, lang)
        most(w, "summary words", words(c.get("summary", "")), 47, lang)
        most(w, "lesson words", words(c.get("lesson", "")), 52, lang)
        mods = c.get("modules", [])
        if not 1 <= len(mods) <= 3 or any(x not in known for x in mods):
            bad(w, "modules must be 1 to 3 known module ids of this class: %r" % (mods,))
        if not 2 <= len(c.get("sources", [])) <= 4:
            bad(w, "2 to 4 sources")
        for s in c.get("sources", []):
            check_url(w, s[1])


def check_library(name, lang):
    mod, src = load(name)
    text_rules(name, src, lang)
    tracks = {pre(lang) + p for p in PROGS} | {"start"}
    seen = set()
    res = getattr(mod, "RESOURCES", [])
    for r in res:
        if len(r) != 8:
            bad(name, "resource needs 8 fields: %r" % (r[:2],))
            continue
        rid, title, by, kind, cost, url, trs, why = r
        if rid in seen:
            bad(rid, "duplicate id")
        seen.add(rid)
        if lang == "fr" and not rid.startswith("fr-"):
            bad(rid, "French library ids start with fr-")
        if kind not in mod.KINDS:
            bad(rid, "kind %r" % kind)
        if cost not in ("free", "paid"):
            bad(rid, "cost")
        check_url(rid, url)
        for t in trs:
            if t not in tracks:
                bad(rid, "track %r" % t)
        most(rid, "why words", words(why), 42, lang)
    if len(seen) < 48:
        bad(name, "only %d resources (want 50 to 70)" % len(seen))
    for t in tracks:
        n = sum(1 for r in res if len(r) == 8 and t in r[6])
        if n < 5:
            bad(name, "track %s has only %d resources" % (t, n))
    if not hasattr(mod, "public") or not hasattr(mod, "RES_BY_ID"):
        bad(name, "needs RES_BY_ID and public()")


def check_days(name, lang):
    mod, src = load(name)
    text_rules(name, src, lang)
    known = mod_ids(lang)
    days = getattr(mod, "DAYS", [])
    if len(days) != 4:
        bad(name, "DAYS needs exactly 4 formats")
    for d in days:
        w = d.get("id", "?")
        if lang == "fr" and not w.startswith("fr-"):
            bad(w, "French ids start with fr-")
        for k in ("id", "title", "client", "blurb", "rounds"):
            if k not in d:
                bad(w, "format misses %s" % k)
        kinds = [r.get("kind") for r in d.get("rounds", [])]
        want = INTERVIEW if w.endswith("interview") else ENGAGE
        if kinds != want:
            bad(w, "round kinds should be %s, got %s" % (want, kinds))
        for r in d.get("rounds", []):
            rw = "%s/%s" % (w, r.get("kind"))
            if set(r) != ROUND_KEYS:
                bad(rw, "round keys differ: %s" % sorted(set(r) ^ ROUND_KEYS))
                continue
            if r["module"] not in known:
                bad(rw, "module %r unknown" % r["module"])
            if not 5 <= r["minutes"] <= 15:
                bad(rw, "minutes 5 to 15")
            rng(rw, "line words", words(r["line"]), 12, 45, lang, slack=0.2)
            rng(rw, "situation words", words(r["situation"]), 50, 110, lang)
            rng(rw, "model words", words(r["model"]), 100, 190, lang)
            if len(r["rubric"]) != 5:
                bad(rw, "rubric needs 5 criteria")
            for c in r["rubric"]:
                most(rw, "rubric words", words(c), 15, lang)
    briefs = getattr(mod, "BRIEFS", [])
    if len(briefs) != 8:
        bad(name, "BRIEFS needs exactly 8")
    for kind in CLINIC:
        if sum(1 for b in briefs if b.get("kind") == kind) != 2:
            bad(name, "two briefs of kind %s" % kind)
    for b in briefs:
        w = b.get("id", "?")
        if lang == "fr" and not w.startswith("fr-"):
            bad(w, "French ids start with fr-")
        fields = CLINIC.get(b.get("kind"))
        if not fields:
            bad(w, "kind %r" % b.get("kind"))
            continue
        if b.get("module") not in known:
            bad(w, "module %r unknown" % b.get("module"))
        rng(w, "situation words", words(b.get("situation")), 60, 130, lang, slack=0.15)
        for side in ("start", "model"):
            doc = b.get(side, {})
            if set(doc) != set(fields):
                bad(w, "%s fields should be %s" % (side, fields))


def classify(name):
    m = re.fullmatch(r"content_(en|fr)_(\w+)", name)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def main(args):
    names = [os.path.basename(a).replace(".py", "") for a in args]
    if not names:
        names = sorted(f[:-3] for f in os.listdir(SERVER) if re.fullmatch(r"content_(en|fr)_\w+\.py", f))
    for n in names:
        lang, part = classify(n)
        try:
            if lang is None:
                bad(n, "not a content file name (content_en_xxx / content_fr_xxx)")
            elif part in PROGS:
                check_program(n, lang, part)
            elif part == "cases":
                check_cases(n, lang)
            elif part == "library":
                check_library(n, lang)
            elif part == "days":
                check_days(n, lang)
            else:
                bad(n, "unknown content file")
        except Exception as e:  # a syntax error or a missing name
            bad(n, "could not load: %r" % e)
    if problems:
        print("\n".join(problems))
        print("%d problem(s)" % len(problems))
        sys.exit(1)
    print("OK (%s)" % ", ".join(names))


if __name__ == "__main__":
    main(sys.argv[1:])

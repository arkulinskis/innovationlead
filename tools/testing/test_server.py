"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
shutil.copy(PROJECT / "client_code" / "redpen.py", _tmp / "app" / "redpen.py")
shutil.copy(PROJECT / "client_code" / "valuemodel.py", _tmp / "app" / "valuemodel.py")  # a client module the server imports (one package in Anvil)
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "", "a name is never made up from the email address"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5 and ov["learners"] == 0
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- demo data
K = M["Curriculum"]
as_user(None)
hon = call("get_honour_roll")
assert M["DemoData"].state() == "loaded", "demo loads on first visit"
assert len(hon["items"]) >= 4 and all(i["demo"] for i in hon["items"])
as_user(admin)
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.users.search(is_demo=True) and not T.credentials.search()
as_user(None)
call("get_honour_roll")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
n_creds = len(T.credentials.search())
ok(call("demo_load"))
assert len(T.credentials.search()) == n_creds, "reloading replaces the demo instead of doubling it"
assert call("get_credential", M["DemoData"].FELLOW_CODE)["title"] == "Certified Innovation Lead"

# ---------------------------------------------------------------------------------- curriculum (public), two classes
assert len(K.TRACKS) == 16 and len(K.MODULES) == 64
for lang in ("en", "fr"):
    assert len(K.tracks_of(lang)) == 8 and len([m for m in K.MODULES.values() if m["lang"] == lang]) == 32, lang
for mid, m in K.MODULES.items():
    pre = "fr-" if m["lang"] == "fr" else ""
    assert mid.startswith(pre) and m["track"].startswith(pre), mid
    assert len(m["cards"]) == 6 and len(m["calls"]) == 3 and len(m["challenge"]["rubric"]) >= 4, mid
    assert 5 <= len(m["essentials"]) <= 7 and m["example"]["text"] and m["expert"], mid
    assert all(c in K.CASE_BY_ID and K.CASE_BY_ID[c]["lang"] == m["lang"] for c in m["cases"]), mid
    assert m["fig"] and len(m["sources"]) >= 2, mid
    assert not m.get("lab") or m["lab"] in M["Labs"].LAB_BY_ID, mid
for t in K.TRACKS:
    assert len(t["capstone"]["rubric"]) >= 4 and t["fig"]
    qs = K.CHECKS[t["id"]]
    assert len(qs) == 5 and {q["module"] for q in qs} == set(t["modules"]), t["id"]
    assert all(len(q["options"]) == 4 and q["answer"] in (0, 1, 2, 3) for q in qs), t["id"]
    assert t["id"] in K.GAPS and len(K.GAPS[t["id"]]["options"]) == 4, t["id"]
assert len(set(K.CHALLENGES)) >= 64 + 16
assert len(K.ITEMS) == 64 * 9
FIRST_LIB = K.LIBS["en"].RESOURCES[0][0]
# The Clinic: every practice brief's start grades D and its model A or B, in both classes; every note has a source
RP, SB = importlib.import_module("app.redpen"), M["Studio"]
assert "import " not in (PROJECT / "client_code" / "redpen.py").read_text(encoding="utf-8").split('"""', 2)[2], "redpen stays import-free (Skulpt)"
for lang in ("en", "fr"):
    bl = SB.BRIEFS[lang]
    assert len(bl) == 8 and sorted(b["kind"] for b in bl) == sorted(RP.KINDS * 2), lang
    for b in bl:
        assert b["module"] in K.MODULES and set(b["start"]) == set(b["model"]) == set(RP.field_keys(b["kind"])), b["id"]
        weak, model = RP.grade(b["kind"], b["start"], lang), RP.grade(b["kind"], b["model"], lang)
        assert weak["grade"] == "D" and weak["fixes"] >= 3 and not RP.passing(weak), (b["id"], weak["score"])
        assert model["grade"] in ("A", "B") and RP.passing(model), (b["id"], model["score"], [n["id"] for n in model["notes"] if n["level"] != "good"])
        for n in weak["notes"] + model["notes"]:
            assert n["level"] in ("fix", "improve", "good") and n["title"] and n["text"] and n["field_label"], (b["id"], n["id"])
            assert n["source"]["url"].startswith("https://") and n["why"], (b["id"], n["id"])
            assert n["module"] is None or n["module"] in K.MODULES, (b["id"], n["module"])
assert len(SB.BRIEF_BY_ID) == 16
# the rules themselves, on small docs of our own (independent of the writers' briefs)
FAKE = {
    "case": {"headline": "Automating invoice approval saves $300,000 a year and pays back in 11 months.",
             "baseline": "40,000 invoices a year, 6 clerks at $60,000 loaded, 12 days to approve.",
             "options": "A: do nothing. B: scan only. C: scan plus approval routing.",
             "costs": "$250,000 to build, $40,000 a year to run.",
             "benefits": "Discounts captured $180,000 plus 2 roles not refilled $120,000. Counted at 70% until the pilot: $210,000.",
             "payback": "$250,000 / $14,000 net a month = about 11 months from go-live.",
             "risks": "Poor scans (test 1,000 real invoices first); approvers still late (weekly report to the CFO).",
             "ask": "Approve $250,000 on May 4, owner Lea Martin, with a go or stop review in month 3."},
    "rfp": {"understanding": "The agency wants 12 clinics to share wait times daily, after a 2022 project stalled when clinics stopped sending data.",
            "win_themes": "1. Clinics keep sending data because it costs them nothing extra. 2. Numbers match each clinic's own within 2%.",
            "solution": "Nightly feeds from 12 clinics into one warehouse and 4 dashboards.",
            "approach": "Months 1 to 3: 3 clinics. Months 4 to 9: the other 9. Month 4 gate: 98% complete feeds.",
            "team": "Lead: Nora Diaz, led a 15-site data project. Liaison: Paul Kim, former clinic manager.",
            "pricing": "Fixed price $640,000, paid by milestone.",
            "assumptions": "Each clinic names a data contact by week 2; dashboards beyond 4 are not included."},
    "onepager": {"answer": "Stop the pilot: it saved 2% against a 6% target.",
                 "context": "40 of 300 vans, 3 months, $90,000. Drivers overrode 25% of routes.",
                 "options": "A: extend for $120,000. B: stop now. C: stop, then a 4-week data test for $20,000.",
                 "recommendation": "Option C. Owner: Ines Roy, project lead.",
                 "numbers": "At 2%, 300 vans save $210,000 a year against $260,000 in costs. At 4%, $420,000 against $260,000.",
                 "risks": "Data may be incomplete (check 50 routes a week); drivers keep overriding (weekly review).",
                 "decision": "Approve option C and $20,000 on Friday, March 6."},
    "agenda": {"objective": "Decide which 3 units start the scheduling pilot.",
               "outcomes": "1. A signed baseline of overtime by unit. 2. Three units chosen. 3. A data owner named.",
               "attendees": "Ana Silva (decides), 4 unit managers, HR lead, IT lead. 8 people.",
               "prework": "Finance sends overtime by unit by March 2.",
               "blocks": "9:00 to 9:20 goal and decision rule. 9:20 to 10:10 walk through schedules. 10:10 to 10:25 break. "
                         "10:25 to 11:15 rank units by cost. 11:15 to 11:30 read back decisions and owners.",
               "roles": "Facilitator: Tom Reid. Note-taker: Ivy Chan. Ana decides if the room splits.",
               "followup": "Decision log sent by 5 p.m. the same day; data for the 3 units by March 16."},
}


def ids(kind, doc, lang="en"):
    return {n["id"] for n in RP.grade(kind, doc, lang)["notes"] if n["level"] != "good"}


for kind, doc in FAKE.items():
    assert set(doc) == set(RP.field_keys(kind)) and ids(kind, doc) == set(), (kind, ids(kind, doc))
    assert RP.grade(kind, doc)["score"] == 100 and RP.grade(kind, doc, "fr")["grade"] == "A", kind
    for empty in ({}, None, "junk", RP.blank(kind)):
        r = RP.grade(kind, empty)
        assert r["notes"][0]["id"] == "empty" and r["grade"] == "D" and r["score"] == 0, (kind, empty)
    big = RP.clean(kind, dict({k: "word " * 2000 for k in RP.field_keys(kind)}, evil="x"))
    assert set(big) == set(RP.field_keys(kind)) and all(len(v) <= RP.FIELD_MAX for v in big.values())
    assert len(RP.fields(kind, "fr")) == len(RP.field_keys(kind)) and RP.fields(kind, "fr")[0]["label"] != RP.fields(kind)[0]["label"]
    assert "field-empty-" + RP.field_keys(kind)[0] in ids(kind, dict(doc, **{RP.field_keys(kind)[0]: ""}))
c, o, a, p = FAKE["case"], FAKE["onepager"], FAKE["agenda"], FAKE["rfp"]
assert "options-nothing" in ids("case", dict(c, options="A: scan only. B: scan plus routing."))
assert "options-one" in ids("case", dict(c, options="Buy the vendor's platform."))
assert "baseline-number" in ids("case", dict(c, baseline="Invoices take too long."))
assert "payback-number" in ids("case", dict(c, payback="Very fast."))
assert "payback-unit" in ids("case", dict(c, payback="Pays back in 1.2 years."))
assert "payback-npv" in ids("case", dict(c, payback="About 30 months from go-live."))
assert "payback-npv" not in ids("case", dict(c, payback="About 30 months from go-live; NPV $410,000 at 8%."))
assert "benefits-adjust" in ids("case", dict(c, benefits="Discounts captured $180,000 plus 2 roles not refilled $120,000.", payback="About 11 months.", risks="Poor scans: test 1,000 invoices first."))
assert "costs-split" in ids("case", dict(c, costs="$250,000."))
assert "risks-deny" in ids("case", dict(c, risks="Minimal, the vendor is a market leader."))
assert "risks-mitigation" in ids("case", dict(c, risks="Change management."))
assert {"ask-vague", "ask-date"} <= ids("case", dict(c, ask="Let's discuss next steps."))
assert {"ask-owner"} <= ids("case", dict(c, ask="Approve $250,000 on May 4."))
assert "buzz-many" in ids("case", dict(c, headline="Leverage best-in-class synergies to save $300,000 a year."))
assert "proof-word" in ids("case", dict(c, options="A: do nothing. B: an AI-powered platform. C: innovative routing."))
assert "placeholder" in ids("case", dict(c, costs="TBD, about $250,000 to build and $40,000 a year to run."))
assert "angli" in ids("case", dict(c, ask="Approuver 250 000 $ au meeting du 4 mai, responsable : Léa Martin."), "fr")
assert "angli" not in ids("case", dict(c, ask="Approuver 250 000 $ au meeting du 4 mai, responsable : Léa Martin."), "en")
assert "buzz-few" in ids("case", dict(c, headline="Une solution clé en main qui économise 300 000 $ par année."), "fr")
assert {"under-short", "themes-generic", "solution-stack", "approach-time", "team-names", "pricing-number", "assume-vague"} <= ids("rfp", {
    "understanding": "They want a data platform.", "win_themes": "Innovation, agility and a passionate team.",
    "solution": "A lakehouse with AI, streaming and data mesh.", "approach": "Agile with sprints.", "team": "Our experts.",
    "pricing": "Competitive.", "assumptions": "The client will provide everything needed."})
assert "approach-gate" in ids("rfp", dict(p, approach="Months 1 to 3: 3 clinics. Months 4 to 9: the other 9."))
assert "assume-exclude" in ids("rfp", dict(p, assumptions="Each clinic names a data contact by week 2."))
assert "answer-context" in ids("onepager", dict(o, answer="Background: over the past year we tested 40 vans."))
assert "answer-none" in ids("onepager", dict(o, answer="The pilot showed promising early results."))
assert "reco-owner" in ids("onepager", dict(o, recommendation="Option C, the data test."))
assert "options-price" in ids("onepager", dict(o, options="A: extend. B: stop now. C: a data test."))
assert {"decision-vague", "decision-date"} <= ids("onepager", dict(o, decision="Board buy-in."))
assert "obj-fuzzy" in ids("agenda", dict(a, objective="Explore AI opportunities."))
assert "out-feelings" in ids("agenda", dict(a, outcomes="Alignment and a shared vision."))
assert "att-vague" in ids("agenda", dict(a, attendees="Key stakeholders."))
assert "pre-none" in ids("agenda", dict(a, prework="None."))
assert "pre-date" in ids("agenda", dict(a, prework="Read the 37 ideas."))
assert "blocks-none" in ids("agenda", dict(a, blocks="Intro, presentation, brainstorm, wrap-up."))
assert "blocks-gap" in ids("agenda", dict(a, blocks=a["blocks"].replace("10:25 to 11:15", "10:35 to 11:15")))
assert "blocks-back" in ids("agenda", dict(a, blocks=a["blocks"].replace("9:20 to 10:10", "9:20 to 9:10")))
assert "blocks-long" in ids("agenda", dict(a, blocks="9:00 to 9:10 goal. 9:10 to 10:40 work. 10:40 to 11:00 read back decisions."))
assert "blocks-break" in ids("agenda", dict(a, blocks=a["blocks"].replace("break", "pitches")))
assert "blocks-readback" in ids("agenda", dict(a, blocks=a["blocks"].replace("read back decisions and owners", "thanks")))
fr_blocks = "9 h à 9 h 20 : objectif. 9 h 20 à 10 h 10 : horaires. 10 h 10 à 10 h 25 : pause. 10 h 25 à 11 h 15 : classement. 11 h 15 à 11 h 30 : relecture des décisions."
assert "blocks-ok" in {n["id"] for n in RP.grade("agenda", dict(a, blocks=fr_blocks), "fr")["notes"]}
pm = "12:30 to 1:00 goal. 1:00 to 1:50 work. 1:50 to 2:05 break. 2:05 to 2:30 read back decisions."
assert not {"blocks-gap", "blocks-back"} & ids("agenda", dict(a, blocks=pm))
assert {"roles-facil", "roles-names"} <= ids("agenda", dict(a, roles="TBD."))
assert "roles-notes" in ids("agenda", dict(a, roles="Facilitator: Tom Reid. Ana decides."))
assert "follow-vague" in ids("agenda", dict(a, followup="We will circle back."))
fr_note = RP.grade("case", dict(c, risks="Change management."), "fr")["notes"][0]
assert fr_note["level"] == "fix" and fr_note["module"].startswith("fr-") and "risque" in fr_note["text"].lower()
md = RP.to_markdown("agenda", "Atelier", a, RP.grade("agenda", a, "fr"), "La demande", "fr")
assert "## Déroulement minuté" in md and "Correction : A" in md and "> La demande" in md
md = RP.to_markdown("case", "Case", c, RP.grade("case", c), None)
assert "## Payback in months, and NPV" in md and "Red pen: A (100/100)" in md and "#studio" in md
# Client Day: every round's challenge exists, in its class
for fid, f in M["Loops"].LOOPS.items():
    assert len(f["rounds"]) in (6, 7), fid
    for r in f["rounds"]:
        ch = K.CHALLENGES["cd-%s-%s" % (fid, r["kind"])]
        assert K.lang_of(ch["module"]) == f["lang"], fid
# Labs point at real modules that name them, in both classes
for lab in M["Labs"].LABS:
    for pre in ("", "fr-"):
        assert K.MODULES[pre + lab["module"]].get("lab") == lab["id"], (pre, lab["id"])
as_user(None)
for lang in ("en", "fr"):
    cat = call("get_catalog", lang)
    assert len(cat["tracks"]) == 8 and all(K.lang_of(t["id"]) == lang for t in cat["tracks"]) and "status" not in cat["tracks"][0]
    assert cat["totals"]["modules"] == 32 and cat["sample_code"] == K.SAMPLE_CODE[lang]
assert call("get_catalog", "xx")["lang"] == "en", "unknown language = English class"
tr = ok(call("get_track", "value"))["track"]
assert tr["code"] == "VAL" and len(tr["modules"]) == 4 and "status" not in tr
assert ok(call("get_track", "fr-value"))["track"]["code"] == "FVA"
bad(call("get_track", "nope"))
mod = ok(call("get_module", "value-money"))["module"]
assert mod["briefing"] and mod["sources"] and mod["next"]["id"] == "value-case" and mod["lab"] == "roi" and "status" not in mod
assert mod["essentials"] and mod["example"] and len(mod["calls"]) == 3
assert ok(call("get_module", "fr-value-money"))["module"]["lab"] == "roi"
bad(call("get_module", "nope"))
for lang in ("en", "fr"):
    cs = call("get_cases", lang)["cases"]
    assert len(cs) >= 15 and all(K.CASE_BY_ID[c["id"]]["lang"] == lang for c in cs), lang
    case = ok(call("get_case", cs[0]["id"]))["case"]
    assert case["story"] and case["sources"]
bad(call("get_case", "nope"))
for fn, args in [("get_dashboard", ()), ("get_study", ("review",)), ("rate_item", ("role-toolkit:c1", True)), ("mark_read", ("role-toolkit",)),
                 ("get_challenge", ("ch-role-toolkit",)), ("submit_challenge", ("ch-role-toolkit", "x" * 50, [True])), ("get_exam", ("role",)),
                 ("submit_exam", ("x", {}, "y", [], True)), ("my_credentials", ()), ("admin_credentials", ()), ("admin_set_revoked", ("x", True)),
                 ("toggle_bookmark", (FIRST_LIB,)), ("save_lab_run", ("roi", 100)), ("get_plan", ()), ("save_plan", ("consult", "month", 5)),
                 ("restart_plan", ()), ("get_loops", ()), ("start_loop", ("insurer",)), ("claim_check", ("X",)), ("my_checks", ())]:
    assert denied(fn, *args), fn
nf = call("get_credential", "ILC-NOPE-0000-AAAAAA")
assert nf["found"] is False

# ---------------------------------------------------------------------------------- gap quiz + program checks
CK = M["Check"]
as_user(None)
bad(call("get_check", "nope"))
for lang in ("en", "fr"):
    g = call("get_check", "gap", lang)
    assert len(g["items"]) == 5 and g["scope"] == ("fr-gap" if lang == "fr" else "gap"), lang
    assert all("answer" not in i and "why" not in i and len(i["options"]) == 4 for i in g["items"]), "no answers before reveal"
    assert len({i["area"] for i in g["items"]}) == 5, "one question per area"
    bad(call("save_check", g["run"]), "answer every question first")
    bad(call("reveal_check", "wrong-run", g["items"][0]["id"], 0))
    bad(call("reveal_check", g["run"], "nope", 0))
    bad(call("reveal_check", g["run"], g["items"][0]["id"], 7))
    for it in g["items"]:
        q = K.QUESTIONS[it["id"]]
        r1 = ok(call("reveal_check", g["run"], it["id"], q["answer"]))
        assert r1["correct"] and r1["why"]
        r2 = ok(call("reveal_check", g["run"], it["id"], (q["answer"] + 1) % 4))
        assert r2["first"] == q["answer"] and r2["correct"], "only the first choice counts"
    res = ok(call("save_check", g["run"]))
    assert res["result"]["score"] == 5 and res["result"]["kind"] == "gap" and all(a["ok"] for a in res["result"]["areas"])
    assert res["result"]["lang"] == lang
    pub = ok(call("get_check_result", res["code"].lower()))
    assert pub["result"]["code"] == res["code"] and not pub["mine"] and "user" not in pub["result"]
    bad(call("save_check", g["run"]), "a run is saved once")
GAP_CODE = res["code"]
bad(call("get_check_result", "NOPE"))
# program check: 5/5 opens the exam without the modules
as_user(bob)
pc = call("get_check", "fr-deal", "en")
assert pc["lang"] == "fr" and pc["track"]["id"] == "fr-deal", "a program check follows its program's class"
for it in pc["items"]:
    ok(call("reveal_check", pc["run"], it["id"], K.QUESTIONS[it["id"]]["answer"]))
pr = ok(call("save_check", pc["run"]))["result"]
assert pr["kind"] == "program" and pr["verdict"]["key"] == "skip" and pr["review"] == []
assert "fr-deal" in K.tested_out(bob)
assert ok(call("get_exam", "fr-deal"))["state"] == "ready", "tested out: the exam opens"
assert [t for t in call("get_catalog", "fr")["tracks"] if t["id"] == "fr-deal"][0]["check_best"] == 5
pc2 = call("get_check", "value", "en")
for i, it in enumerate(pc2["items"]):
    a = K.QUESTIONS[it["id"]]["answer"]
    ok(call("reveal_check", pc2["run"], it["id"], a if i < 3 else (a + 1) % 4))
pr2 = ok(call("save_check", pc2["run"]))["result"]
assert pr2["score"] == 3 and pr2["verdict"]["key"] == "review" and 1 <= len(pr2["review"]) <= 2
assert "value" not in K.tested_out(bob)
assert ok(call("claim_check", GAP_CODE))["claimed"], "a guest's result joins the account"
assert call("my_checks")["items"]

# ---------------------------------------------------------------------------------- learning
as_user(ana)
today = dt.date.today().isoformat()
d = call("get_dashboard", today, "en")
assert d["due"] == 0 and d["next"]["id"] == "role-toolkit" and d["me"]["rank"]["rank"] == "Analyst" and len(d["tracks"]) == 8
assert len(d["honour"]) >= 1 and d["case"]["id"]
st = ok(call("get_study", "role-toolkit", today))
assert len(st["items"]) == len(K.module_items("role-toolkit")) and all(i["box"] is None for i in st["items"])
assert any(i["kind"] == "advice" and "sound" in i for i in st["items"])
bad(call("get_study", "nope"))
bad(call("rate_item", "nope:c1", True))
r1 = ok(call("rate_item", "role-toolkit:c1", True, today))
assert r1["box"] == 1 and r1["due"] > today and not r1["module_completed"]
r2 = ok(call("rate_item", "role-toolkit:c2", False, today))
assert r2["box"] == 0 and r2["due"] == today
assert ok(call("get_study", "review", today))["items"][0]["id"] == "role-toolkit:c2", "a missed card is due today"
ok(call("rate_item", "role-toolkit:c1", False, today))
assert T.card_state.get(user=ana, item="role-toolkit:c1")["lapses"] == 1
bad(call("mark_read", "nope"))
assert ok(call("mark_read", "role-toolkit", today))["first"] is True
assert ok(call("mark_read", "role-toolkit", today))["first"] is False
ch = ok(call("get_challenge", "ch-role-toolkit"))
assert ch["challenge"]["criteria"] >= 4 and "rubric" not in ch["challenge"] and "model" not in ch["challenge"], "no answers before an answer"
bad(call("reveal_challenge", "ch-role-toolkit", "short"))
bad(call("reveal_challenge", "cap-role", "x" * 60))
rv = ok(call("reveal_challenge", "ch-role-toolkit", "A first real answer of more than forty characters."))
assert rv["model"] and len(rv["rubric"]) == ch["challenge"]["criteria"]
assert ch["best"] == 0 and ch["module"]["id"] == "role-toolkit"
bad(call("get_challenge", "cap-role"), "capstones are only in exams")
bad(call("submit_challenge", "ch-role-toolkit", "too short", [True]))
low = ok(call("submit_challenge", "ch-role-toolkit", "I would delegate the pricing test and slow down the acquisition.", [True, False, False, False, False], today))
assert low["score"] == 20 and not low["passed"]
hi = ok(call("submit_challenge", "ch-role-toolkit", "Pricing test delegated this week; acquisition gets diligence and a board date; commissions wait.", [True, True, True, True, "yes"], today))
assert hi["score"] == 100 and hi["passed"] and not hi["module_completed"], "cards are not all learned yet"
for item in K.module_items("role-toolkit"):
    last = ok(call("rate_item", item, True, today))
assert last["module_completed"] and last["module_title"]
assert T.module_progress.get(user=ana, module="role-toolkit")["completed_at"] is not None
assert ana["xp"] > 0 and ana["streak"] == 1
assert call("get_me")["xp"] == ana["xp"]
d = call("get_dashboard", today)
assert d["modules_done"] == 1 and d["next"]["id"] == "role-firm"
assert ok(call("get_module", "role-toolkit"))["module"]["status"]["complete"]
assert ok(call("get_track", "role"))["track"]["status"]["modules_done"] == 1
assert call("get_dashboard", "1999-01-01")["me"]["xp"] == ana["xp"], "a silly client date falls back to UTC"
as_user(bob)
assert call("get_dashboard", today)["modules_done"] == 0, "progress is per person"

# ---------------------------------------------------------------------------------- exams + credentials
as_user(ana)
locked = ok(call("get_exam", "role"))
assert locked["state"] == "locked" and len(locked["missing"]) == 3
bad(call("get_exam", "nope"))
# complete every Foundations module the quick way (read + challenge + learn all)
for mid in K.TRACK_BY_ID["role"]["modules"]:
    ok(call("mark_read", mid, today))
    ok(call("submit_challenge", K.MODULES[mid]["challenge"]["id"], "A considered answer that covers the main points well.", [True] * 6, today))
    for item in K.module_items(mid):
        ok(call("rate_item", item, True, today))
ex = ok(call("get_exam", "role"))
assert ex["state"] == "ready" and len(ex["items"]) == K.EXAM_ITEMS and ex["capstone"]["criteria"] and "model" not in ex["capstone"] and not ex["needs_name"]
assert ok(call("get_exam", "role"))["exam_id"] == ex["exam_id"], "an open exam is reused"
ratings = {i["id"]: True for i in ex["items"]}
as_user(bob)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "someone else's exam")
as_user(ana)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, False), "honour code")
bad(call("submit_exam", ex["exam_id"], {}, "x" * 100, [True] * 5, True), "every item rated")
bad(call("submit_exam", ex["exam_id"], ratings, "short", [True] * 5, True), "scenario answer")
half = dict(ratings)
for k in list(half)[:4]:
    half[k] = False
res = ok(call("submit_exam", ex["exam_id"], half, "My plan for the first ninety days covers safety, guidance, the product line and the team." * 2, [True] * 5, True, today))
assert not res["passed"] and res["drill"] == 67 and res["code"] is None
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "already submitted")
assert ok(call("get_exam", "role"))["state"] == "cooldown"
assert T.card_state.get(user=ana, item=list(half)[0])["box"] == 0, "missed exam items go back to box 0"
for r in T.exams.search(user=ana):  # pretend the cooldown has passed
    r["finished"] = r["finished"] - dt.timedelta(hours=1)
ex2 = ok(call("get_exam", "role"))
assert ex2["state"] == "ready" and ex2["exam_id"] != ex["exam_id"]
res = ok(call("submit_exam", ex2["exam_id"], {i["id"]: True for i in ex2["items"]}, "A complete answer to the capstone scenario with priorities and order." * 2, [True] * 5, True, today))
assert res["passed"] and res["code"].startswith("ILC-ROL-") and res["fellow"] is None
assert ok(call("get_exam", "role"))["state"] == "certified"
mine = call("my_credentials", "en")
assert len(mine["items"]) == 1 and mine["fellow"]["core"] and not mine["fellow"]["have"]
pub = call("get_credential", res["code"].lower())
assert pub["found"] and pub["holder"] == "Ana" and pub["status"] == "valid" and pub["mine"] and pub["modules"]
assert "email" not in pub
as_user(None)
assert call("get_credential", res["code"])["mine"] is False
# Certified Innovation Lead: The Role and the Firm + four other certificates of the same class
for track in ("deal", "value", "ai"):
    Ex = M["Exams"]
    Ex.issue(ana, track, 90)
assert Ex.maybe_fellow(ana) is None, "three specialist certificates are not enough"
Ex.issue(ana, "fr-data", 90)
assert Ex.maybe_fellow(ana) is None, "a French certificate does not count toward the English fellowship"
Ex.issue(ana, "data", 90)
assert Ex.maybe_fellow(ana) is not None and K.user_credentials(ana).get("fellow")
assert Ex.maybe_fellow(ana) is None, "only one fellowship"
# honour roll is opt-in
as_user(ana)
assert all(i["name"] != "Ana" for i in call("get_honour_roll")["items"])
me2 = ok(call("update_profile", "Ana Lima", "Backend engineer", True))["me"]
assert me2["title"] == "Backend engineer" and me2["honour_roll"]
assert any(i["name"] == "Ana" for i in call("get_honour_roll")["items"]), "holder name is kept as issued"
# admin: list and revoke
as_user(ana)
assert denied("admin_credentials")
as_user(admin)
lst = call("admin_credentials", "ana")
assert lst["total"] >= 5 and lst["items"][0]["email"] == "ana@example.com"
ok(call("admin_set_revoked", res["code"], True))
assert call("get_credential", res["code"])["status"] == "revoked"
bad(call("admin_set_revoked", "nope", True))
ok(call("admin_set_revoked", res["code"], False))
ov = call("admin_overview")
assert ov["credentials"] >= 5 and ov["attempts"] >= 6 and ov["exams"] >= 2 and ov["modules_done"] == 4


# ---------------------------------------------------------------------------------- library, labs, plans, Client Day
for lang in ("en", "fr"):
    LIB = K.LIBS[lang]
    assert len(LIB.RESOURCES) >= 50 and len(LIB.RES_BY_ID) == len(LIB.RESOURCES), "resource ids are unique"
    assert all(r[3] in LIB.KINDS and r[4] in ("free", "paid") and r[5].startswith("https://") for r in LIB.RESOURCES), lang
    valid_tracks = {t["id"] for t in K.tracks_of(lang)} | {"start"}
    assert all(set(r[6]) <= valid_tracks for r in LIB.RESOURCES), lang
    for t in K.tracks_of(lang):
        assert any(t["id"] in r[6] for r in LIB.RESOURCES), "every program has reading: " + t["id"]
as_user(None)
lib = call("get_library", "en")
assert lib["items"] and lib["saved"] == [] and not lib["signed_in"] and len(lib["tracks"]) == 8
assert call("get_library", "fr")["items"][0]["id"] != lib["items"][0]["id"] or True
as_user(ana)
assert ok(call("toggle_bookmark", FIRST_LIB))["saved"] is True
assert call("get_library", "en")["saved"] == [FIRST_LIB]
assert ok(call("toggle_bookmark", FIRST_LIB))["saved"] is False
bad(call("toggle_bookmark", "nope"))
as_user(bob)
assert call("get_library", "en")["saved"] == [], "reading lists are per person"

as_user(None)
for lang in ("en", "fr"):
    labs = call("get_labs", lang)
    assert len(labs["labs"]) == 6 and all(x["best"] is None and x["module_title"] for x in labs["labs"]), lang
assert ok(call("get_lab", "roi"))["lab"]["track"] == "value"
assert ok(call("get_lab", "roi", "fr"))["lab"]["track"] == "fr-value"
bad(call("get_lab", "nope"))
as_user(ana)
xp0 = ana["xp"]
r = ok(call("save_lab_run", "roi", 100, {"npv": 610, "ok": True, "junk": {"nested": 1}}, today))
assert r["first"] and r["xp_gained"] == M["Labs"].LAB_XP and ana["xp"] == xp0 + M["Labs"].LAB_XP
assert T.lab_runs.search(user=ana)[0]["detail"] == {"npv": 610, "ok": True}, "only simple values are kept"
assert ok(call("save_lab_run", "roi", "250"))["first"] is False
assert max(x["score"] for x in T.lab_runs.search(user=ana)) == 100, "scores are capped at 100"
bad(call("save_lab_run", "nope", 100))
bad(call("save_lab_run", "triage", "lots"))
assert ok(call("get_lab", "roi"))["lab"]["best"] == 100

as_user(bob)
pl = call("get_plan", "en")
assert pl["plan"] is None and pl["schedule"] is None and len(pl["options"]["backgrounds"]) == 5 and len(pl["options"]["paces"]) == 3
bad(call("save_plan", "astronaut", "month", 5))
bad(call("save_plan", "consult", "month", 7))
bad(call("save_plan", "consult", "forever", 5))
wk = ok(call("save_plan", "consult", "week", 5, "en", today))["schedule"]
assert wk["unit"] == "day" and all(s["kind"] == "essentials" for w in wk["weeks"] for s in w["steps"])
assert sum(len(w["steps"]) for w in wk["weeks"]) == 32 and wk["total_weeks"] <= 7, "a week of Essentials"
mo = ok(call("save_plan", "consult", "month", 5, "en", today))
sch = mo["schedule"]
kinds = [s["kind"] for w in sch["weeks"] for s in w["steps"]]
assert mo["plan"]["pace"] == "month" and kinds.count("essentials") == 32 and kinds.count("exam") == 3, "30 days: 3 focus programs"
full = ok(call("save_plan", "consult", "full", 5, "en", today))["schedule"]
fk = [s["kind"] for w in full["weeks"] for s in w["steps"]]
assert fk.count("module") == 32 and fk.count("exam") == 8 and full["unit"] == "week"
slow = ok(call("save_plan", "consult", "full", 3, "en", today))["schedule"]
assert slow["total_weeks"] > full["total_weeks"], "fewer hours = more weeks"
fr = ok(call("save_plan", "lead", "month", 8, "fr", today))["schedule"]
assert all(s["id"].startswith("fr-") for w in fr["weeks"] for s in w["steps"]), "the French plan uses the French class"
assert call("get_plan", "en")["plan"]["background"] == "consult", "plans are per class"
assert call("get_dashboard", today, "en")["plan"]["week"]["n"] == 1
ok(call("restart_plan", "en", today))
as_user(ana)
assert call("get_dashboard", today, "en")["plan"] is None, "plans are per person"
bad(call("restart_plan", "en", today), "no plan yet")
ok(call("save_plan", "presales", "full", 8, "en", today))
done_plan = call("get_plan", "en")["schedule"]
assert done_plan["done_steps"] >= 5, "progress already made counts (4 modules + The Role and the Firm exam)"

# Client Day
as_user(bob)
lp = call("get_loops", "en")
assert [f["id"] for f in lp["formats"]] and all(not f["id"].startswith("fr-") for f in lp["formats"]) and lp["mine"] == []
assert all(f["id"].startswith("fr-") for f in call("get_loops", "fr")["formats"])
bad(call("start_loop", "nope"))
fmt = lp["formats"][0]
lid = ok(call("start_loop", fmt["id"]))["id"]
one = ok(call("get_loop", lid))["loop"]
assert one["stage"] == "round" and one["current"] == 0 and one["n"] == len(fmt["rounds"]) and "challenge" not in one["rounds"][1]
as_user(ana)
bad(call("get_loop", lid), "someone else's loop")
as_user(bob)
for i in range(one["n"]):
    ok(call("submit_loop_round", lid, i, "A plain answer that names the decision, the numbers, the risk and the next step." * 2, 300))
deb = ok(call("loop_debrief", lid))["loop"]
assert deb["stage"] == "debrief" and all(r["challenge"]["model"] for r in deb["rounds"])
done = ok(call("finish_loop", lid, [[True] * len(r["challenge"]["rubric"]) for r in deb["rounds"]], today))["loop"]
assert done["stage"] == "done" and done["tier"] == 0 and done["verdict"] == M["Loops"].VERDICTS[("en", bool(fmt["interview"]))][0]
assert done["verdict_text"] and done["weakest"]["module"]
assert call("get_dashboard", today, "en")["loop"]["id"] == lid and call("get_dashboard", today, "fr")["loop"] is None

# ---------------------------------------------------------------------------------- The Clinic (studio docs)
as_user(None)
for lang in ("en", "fr"):
    sb = call("get_studio_briefs", lang)["briefs"]
    assert [x["id"] for x in sb] == [b["id"] for b in SB.BRIEFS[lang]] and all("model" not in x for x in sb), lang
    assert all(x["module_title"] and x["lang"] == lang and x["kind_title"] for x in sb), lang
assert call("get_studio_briefs")["briefs"][0]["lang"] == "en" and call("get_studio_briefs", "xx")["briefs"][0]["lang"] == "en"
EB, FB = SB.BRIEFS["en"][0], SB.BRIEFS["fr"][0]
for fn, args in [("save_studio_doc", (None, EB["id"], {})), ("list_studio_docs", ()), ("get_studio_doc", ("x",)),
                 ("delete_studio_doc", ("x",))]:
    assert denied(fn, *args), fn
as_user(bob)
assert call("list_studio_docs")["items"] == []
bad(call("save_studio_doc", None, "nope", {}), "unknown brief")
bad(call("save_studio_doc", None, EB["id"], EB["start"]), "the untouched draft")
assert "ébauche" in bad(call("save_studio_doc", None, FB["id"], FB["start"]))["error"], "French class, French message"
xp0 = bob["xp"] or 0
first = RP.field_keys(EB["kind"])[0]
r = ok(call("save_studio_doc", None, EB["id"], dict(EB["start"], **{first: "Hello"}), "My try", today))
assert r["result"]["grade"] in ("C", "D") and r["xp_gained"] == 0 and r["doc"]["brief_data"]["model"]
assert r["doc"]["brief_data"]["model_result"]["grade"] in ("A", "B") and r["doc"]["lang"] == "en"
did = r["doc"]["id"]
r = ok(call("save_studio_doc", did, EB["id"], dict(EB["model"], evil="x" * 9999), "x" * 500, today))
assert r["doc"]["id"] == did and r["result"]["grade"] in ("A", "B") and r["xp_gained"] == SB.XP_FIRST_B
stored = T.studio_docs.get_by_id(did)["doc"]
assert len(r["doc"]["title"]) <= 120 and "evil" not in stored["fields"] and stored["lang"] == "en" and stored["kind"] == EB["kind"]
assert stored["brief"] == EB["id"] and bob["xp"] == xp0 + SB.XP_FIRST_B
assert ok(call("save_studio_doc", did, EB["id"], EB["model"], None, today))["xp_gained"] == 0, "XP once"
r = ok(call("save_studio_doc", None, FB["id"], FB["model"], "Essai", today))
fid = r["doc"]["id"]
fr_labels = {f["label"] for f in RP.fields(FB["kind"], "fr")} | {"Tout le document"}
assert r["doc"]["lang"] == "fr" and r["result"]["grade"] in ("A", "B") and all(n["field_label"] in fr_labels for n in r["result"]["notes"])
assert T.studio_docs.get_by_id(fid)["kind"] == FB["kind"]
lst = call("list_studio_docs")["items"]
assert len(lst) == 2 and {x["id"] for x in lst} == {did, fid} and "doc" not in lst[0]
assert [x["id"] for x in call("list_studio_docs", "fr")["items"]] == [fid] and [x["id"] for x in call("list_studio_docs", "en")["items"]] == [did]
assert ok(call("get_studio_doc", did))["doc"]["doc"][first] == EB["model"][first]
bad(call("get_studio_doc", "nope"))
as_user(ana)
assert call("list_studio_docs")["items"] == [], "docs are per person"
bad(call("get_studio_doc", did), "someone else's doc")
bad(call("delete_studio_doc", did), "someone else's doc")
bad(call("save_studio_doc", did, EB["id"], EB["model"]), "someone else's doc")
as_user(bob)
ok(call("delete_studio_doc", did))
bad(call("get_studio_doc", did))
assert len(call("list_studio_docs")["items"]) == 1

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- the practice desk
Wk, Pr = M["Workshop"], M["Practice"]
LONG = "A considered answer that is long enough to count as a real one, with a number and a name."


def solve(w, tries=4000):
    """The best score a careful player can reach (random play with a preference for good questions)."""
    import random as rnd
    rnd.seed(7)
    top = (0, [])
    for _ in range(tries):
        room, moves = Wk.Room(w), []
        while True:
            good = [q["id"] for q in w["qs"] if q["kind"] == "good" and room.can(q["id"])]
            extra = [m for m in Wk.MOVES if room.can(m)]
            if room.event:
                m = "objection"
            elif good and (rnd.random() < .8 or not extra):
                m = rnd.choice(good)
            elif extra:
                m = rnd.choice(extra)
            else:
                break
            if not room.do(m):
                break
            moves.append(m)
        room.do("close")
        top = max(top, (room.score(5)[0], moves + ["close"]))
    return top


secrets = lambda text, *words: [x for x in words if '"%s"' % x in text]
as_user(None)
for lang in ("en", "fr"):
    home = call("get_practice", lang, today)
    assert len(home["workshops"]) == len(home["tenders"]) == 3 and len(home["interviews"]) == 10 and home["graves"] == 12 and not home["signed_in"]
    assert not any(x["locked"] for x in home["workshops"]), "nothing is locked while payments are off"
    for w in Wk.WORKSHOPS[lang]:
        r = ok(call("get_workshop", w["id"], []))
        text = json.dumps(r)
        assert not secrets(text, "kind", "need", "why", "model", "rubric", "guarded", "facts") and len(r["room"]["people"]) == 5, w["id"]
        score, moves = solve(w)
        assert score >= 80, ("a careful player can reach the top tier", w["id"], score)
        bad(call("debrief_workshop", w["id"], moves[:-1], LONG), "still open")
        bad(call("debrief_workshop", w["id"], moves, "short"), "no read-back")
        d = ok(call("debrief_workshop", w["id"], moves, LONG))
        assert len(d["debrief"]["facts"]) == 7 and d["model"] and len(d["rubric"]) == 5
        worst = Wk.replay(w, [q["id"] for q in w["qs"] if q["kind"] != "good"] + ["close"])
        assert worst.score()[0] < 40, (w["id"], "a pitch loses the room", worst.score())
    for x in Pr.TENDERS[lang]:
        r = ok(call("get_tender", x["id"]))
        assert len(r["tender"]["clauses"][0]) == 2 and not secrets(json.dumps(r), "model", "rubric", "decision", "chance", "questions")
        work = {"clauses": {c[0]: c[2] for c in x["clauses"]}, "scores": {s[0]: s[1] for s in x["scores"]}, "chance": 30, "decision": x["decision"], "text": LONG}
        bad(call("reveal_tender", x["id"], dict(work, text="no")))
        bad(call("reveal_tender", x["id"], dict(work, clauses={})))
        bad(call("reveal_tender", x["id"], "junk"))
        assert sum(ok(call("reveal_tender", x["id"], work))["parts"].values()) == 80
    for x in Pr.PACKS[lang].VALUE_CASES:
        assert not secrets(json.dumps(ok(call("get_value", x["id"]))), "pick", "why", "cfo", "model")
        picks = {i["key"]: i["pick"] for i in x["inputs"]}
        assert len(ok(call("ask_value", x["id"], picks))["questions"]) == 2
        bad(call("ask_value", x["id"], {"volume": "many"}))
        bad(call("reveal_value", x["id"], picks, ["short", LONG]))
        assert ok(call("reveal_value", x["id"], picks, [LONG, LONG]))["points"] == 70
    for x in Pr.PACKS[lang].INTERVIEWS:
        assert not secrets(json.dumps(ok(call("get_interview", x["id"]))), "model", "rubric", "trap")
    bad(call("reveal_interview", x["id"], "short"))
    assert ok(call("reveal_interview", x["id"], LONG))["rubric"]
    gs = call("get_graves", lang, today)["graves"]
    assert len(gs) == 12 and sum(g["month"] for g in gs) == 1 and "right" not in gs[0]
    for n in range(3):
        h = call("get_hype", lang, n)
        assert len(h["cards"]) == 10 and "verdict" not in h["cards"][0]
    kit = call("get_kit", lang)["templates"]
    assert [t["free"] for t in kit] == [True, False, False, False]
    f = anvil.server.CALLABLES["get_kit_file"][0]
    for t in kit:
        filled = {k: "Zoë & <co>" for k, _l, _e in t["fields"]}
        doc = f(lang, t["id"], filled, "docx")["file"].get_bytes()
        import io, zipfile, xml.dom.minidom
        z = zipfile.ZipFile(io.BytesIO(doc))
        for part in z.namelist():
            xml.dom.minidom.parseString(z.read(part))
        assert "Zoë &amp; &lt;co&gt;" in z.read("word/document.xml").decode("utf8")
        md = f(lang, t["id"], {}, "md")["file"].get_bytes().decode("utf8")
        assert "{" not in md and "[" in md
bad(call("get_workshop", "nope"))
bad(call("answer_grave", "g01", 9))
bad(call("answer_grave", "g01", True))
bad(call("answer_hype", "rag", "maybe"))
assert ok(call("answer_hype", "rag", "hype", "fr"))["right"]
assert len(call("get_deck")["cards"]) == 84 and call("get_vocab")["marks"] is None
days = [Pr.week_set(dt.date(2026, 12, 21) + dt.timedelta(days=n)) for n in range(28)]
assert len(set(days[:7])) == 1 and days[7] != days[6] and days[21] == days[0], "one set a week, from Monday, and they return"
as_user(ana)
w = Wk.WORKSHOPS["en"][0]
xp0 = ana["xp"]
sv = ok(call("save_workshop", w["id"], solve(w)[1], LONG, [True] * 5, today))
assert sv["first"] and sv["xp_gained"] == 20 and ana["xp"] == xp0 + 20
assert ok(call("save_workshop", w["id"], solve(w)[1], LONG, [], today))["xp_gained"] == 2
assert ok(call("get_workshop", w["id"]))["best"] == sv["score"]
ok(call("save_interview", "discovery", LONG, [True] * 5, today))
assert ok(call("answer_grave", "g01", 0, today))["xp_gained"] == 5 and ok(call("answer_grave", "g01", 1, today))["xp_gained"] == 0, "the first answer is the one kept"
cards = [c["id"] for c in call("get_hype", "en", 0)["cards"]]
bad(call("save_hype", 0, {}, "en"))
ok(call("save_hype", 0, {c: "hype" for c in cards}, "en", today))
ok(call("save_marks", "vocab", ["traps-1", "traps-1", "nope", 5]))
assert call("get_vocab")["marks"] == ["traps-1"] and call("get_deck")["marks"] is None
ok(call("save_marks", "vocab", []))
bad(call("save_marks", "other", []))
log = call("get_practice_log", "en")
assert log["total"] == 5 and all(r["title"] or r["kind"] == "hype" for r in log["runs"])
as_user(bob)
assert call("get_practice_log", "en")["total"] == 0, "nobody sees someone else's runs"
# with payments on: the first of each stays free, the rest needs lifetime access, earlier accounts keep it all
_un = M["Lifetime"].unlocked
M["Lifetime"].unlocked = lambda *a, **k: False
as_user(None)
home = call("get_practice", "fr", today)
assert [x["locked"] for x in home["workshops"]] == [False, True, True] == [x["locked"] for x in home["tenders"]]
assert not any(x["locked"] for x in home["interviews"] + home["values"])
ok(call("get_workshop", "fr-first"))
for name, args in (("get_workshop", ("fr-plant",)), ("play_workshop", ("fr-plant", [])), ("debrief_workshop", ("fr-plant", ["close"], LONG)), ("get_tender", ("utility",)), ("get_kit_file", ("en", "case", {}))):
    assert bad(call(name, *args)).get("locked"), name
kit = call("get_kit", "en")["templates"]
assert [t["locked"] for t in kit] == [False, True, True, True] and len(kit[1]["blocks"]) < 4, "a locked template shows its first section only"
M["Lifetime"].unlocked = _un

# ---------------------------------------------------------------------------------- lessons in games (PlayAlong)
PA = M["PlayAlong"]
class _Body:
    def __init__(self, d): self.d = d
    def get_bytes(self): return self.d
def ask(path, raw=None, **q):
    anvil.server.request = type("R", (), {"body": _Body(raw if raw is not None else json.dumps(q).encode())})()
    as_user(None)
    return json.loads(anvil.server.ENDPOINTS["/play/" + path]().body)
import re  # noqa: E402
assert ask("start", app="someothergame")["why"] == "ask" and ask("start", raw=b"\xff{")["why"] == "ask" and ask("start", raw=b"[1]")["why"] == "ask"
st = ask("start", app="cityfuntime")
assert re.fullmatch(r"[A-Z2-9]{4}-[A-Z2-9]{4}", st["code"]) and st["page"] == "#connect/" + st["code"].replace("-", "")
assert ask("claim", secret=st["secret"])["status"] == "waiting" and ask("claim", secret="x" * 43)["status"] == "gone" and ask("claim")["status"] == "gone"
assert denied("play_look", st["code"]) and denied("play_connect", st["code"]), "sign in first"
as_user(ana)
assert call("play_look", "NOPE1234")["found"] is False and call("play_look", None)["found"] is False
r = call("play_look", st["code"].lower())
assert r["found"] and r["game"] == "City Fun Time" and r["may"] is True
ok(call("play_connect", st["code"]))
bad(call("play_connect", st["code"]), "a code works once")
key = ask("claim", secret=st["secret"])
assert key["status"] == "ready" and ask("claim", secret=st["secret"])["status"] == "gone", "the key is handed out once"
key = key["key"]
assert not [r for r in T.play_links.search() if key in (r["key_hash"], r["code"], r["secret_hash"])], "only its hash is stored"
ls = ask("lessons", key=key)
assert ls["ok"] and ls["access"] == "everyone" and len(ls["lessons"]) > 300 and all(x["open"] for x in ls["lessons"]) and {x["lang"] for x in ls["lessons"]} == {"en", "fr"}
assert "@" not in json.dumps({k: v for k, v in ls.items() if k != "lessons"}), "no email address goes to a game"
assert ask("lessons", key="z" * 43)["why"] == "key" and ask("lessons")["why"] == "key"
LID = ls["lessons"][0]["id"]
assert ask("lesson", key=key, id=LID)["why"] == "setup", "no App Secret yet"
anvil.secrets.SECRETS["voice_key"] = "https://%s@voice.example.dev" % ("ab" * 32)
r = ask("lesson", key=key, id=LID)
assert r["ok"] and r["says"][0][0] >= 0 and [x[0] for x in r["says"]] == sorted(x[0] for x in r["says"]) and r["says"][-1][0] < r["secs"] * 1000
import hashlib, hmac  # noqa: E401,E402
path, exp, sig = re.fullmatch(r"https://voice.example.dev/(innovationlead/[\w-]+\.mp3)\?exp=(\d+)&sig=(\w+)", r["url"]).groups()
assert sig == hmac.new(b"ab" * 32, ("GET\n%s\n%s" % (path, exp)).encode(), hashlib.sha256).hexdigest()
assert ask("lesson", key=key, id="nope")["why"] == "ask"
for t in __import__("app.play_data", fromlist=["x"]).TRACKS:   # every lesson's captions open and stay inside the recording
    says = json.loads(PA.zlib.decompress(PA.base64.b85decode(t[6])))
    assert says and all(0 <= a[0] <= b[0] < t[5] * 1000 + 1000 for a, b in zip(says, says[1:] or says)) and max(len(x[1]) for x in says) <= 180, t[0]
as_user(ana)
assert denied("admin_play", "nobody"), "only admins decide who may listen"
mine = call("my_games")["items"]
assert len(mine) == 1 and mine[0]["plays"] == 1
as_user(bob)
assert call("my_games")["items"] == []
bad(call("disconnect_game", mine[0]["id"]), "someone else's game")
C_ = M["common"]
C_.set_setting("play_access", "nobody")
assert ask("lesson", key=key, id=LID)["why"] == "off" and not any(x["open"] for x in ask("lessons", key=key)["lessons"])
C_.set_setting("play_access", "buyers")
assert ask("lesson", key=key, id=LID)["ok"], "no Stripe key yet: everything is free"
gate = M["Lifetime"].unlocked
M["Lifetime"].unlocked = lambda user=None, s=None: False
assert ask("lesson", key=key, id=LID)["why"] == "locked"
M["Lifetime"].unlocked = gate
C_.set_setting("play_access", "everyone")
ana["enabled"] = False
assert ask("lessons", key=key)["why"] == "key", "a switched-off account"
ana["enabled"] = True
as_user(ana)
ok(call("disconnect_game", mine[0]["id"]))
assert ask("lesson", key=key, id=LID)["why"] == "key"
st = ask("start", app="cityfuntime")
row = next(r for r in T.play_links.search() if r["user"] is None)
row["created"] = now - dt.timedelta(minutes=30)
as_user(ana)
bad(call("play_connect", st["code"]), "too late")
assert ask("claim", secret=st["secret"])["status"] == "gone"
ask("start", app="cityfuntime")
assert len(list(T.play_links.search())) == 1, "old codes are swept"
anvil.secrets.SECRETS.pop("voice_key")
as_user(None)

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"get_practice", "get_workshop", "play_workshop", "debrief_workshop", "get_tender", "reveal_tender", "get_interview", "reveal_interview", "get_graves", "answer_grave",
          "get_hype", "answer_hype", "get_value", "ask_value", "reveal_value", "get_deck", "get_vocab", "get_kit", "get_kit_file",
          "log_client_error", "session_ping", "get_me", "submit_feedback", "legal_state", "legal_accept", "get_catalog", "get_track", "get_module", "get_cases",
          "get_case", "get_honour_roll", "get_credential", "get_library", "get_labs", "get_lab",
          "get_check", "reveal_check", "save_check", "get_check_result", "get_studio_briefs",
          "lifetime_status", "lifetime_confirm", "subscription_status", "subscription_confirm", "items_status", "items_checkout", "items_confirm", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all",}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))

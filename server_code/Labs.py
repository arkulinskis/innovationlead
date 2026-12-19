"""Labs: hands-on simulators that run in the browser (theme/assets/px-labs.js). The server lists them and records runs.

A lab run is saved when the learner reaches the lab's goal (the engine decides; score 0-100). The first completed run
of each lab gives LAB_XP. Labs work for visitors too; only members' runs are saved.
"""
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K
from . import Learning as L

LAB_XP = 15

LABS = [
    {"id": "roi", "module": "value-money", "fig": "value-money", "minutes": 10,
     "en": ("NPV, IRR and payback", "A claims-automation initiative with a one-time cost, a run cost and benefits that ramp up. Find the case a CFO would sign: discount it, risk-adjust it, test its sensitivity.",
            "NPV above zero with benefits risk-adjusted by at least 20%, and payback under 24 months."),
     "fr": ("VAN, TRI et délai de récupération", "Une initiative d'automatisation des réclamations : un coût initial, des coûts d'exploitation et des bénéfices qui montent en puissance. Trouvez le dossier qu'un VP Finances signerait.",
            "Une VAN positive avec des bénéfices réduits d'au moins 20 % pour le risque, et une récupération en moins de 24 mois.")},
    {"id": "rfp", "module": "deal-rfp", "fig": "deal-rfp", "minutes": 12,
     "en": ("RFP decomposer", "A regional insurer's RFP for a claims platform. Tag every requirement, set the evaluation weights the grid hints at, and score the bid or no-bid factors.",
            "Tag at least 10 of 12 requirements right, set the weights within tolerance and make the right bid call."),
     "fr": ("Décortiquer un appel d'offres", "L'appel d'offres d'un assureur régional pour une plateforme de réclamations. Classez chaque exigence, fixez les pondérations de la grille et décidez : soumissionner ou non.",
            "Au moins 10 exigences sur 12 bien classées, des pondérations justes et la bonne décision de soumission.")},
    {"id": "triage", "module": "ai-usecase", "fig": "ai-usecase", "minutes": 10,
     "en": ("AI use-case triage", "Eight AI ideas from a distributor's leadership offsite. Score value, feasibility, data readiness and risk, then choose the two to pursue first.",
            "Pick the two use cases that are truly valuable, feasible, data-ready and safe enough."),
     "fr": ("Trier les cas d'usage d'IA", "Huit idées d'IA sorties du lac-à-l'épaule d'un distributeur. Évaluez la valeur, la faisabilité, la maturité des données et le risque, puis choisissez les deux premières.",
            "Choisir les deux cas d'usage vraiment payants, faisables, aux données prêtes et au risque acceptable.")},
    {"id": "readiness", "module": "data-ready", "fig": "data-ready", "minutes": 10,
     "en": ("AI-readiness score", "Read the evidence from a two-week discovery at a manufacturer and rate data, platform, skills, governance and culture. Then choose the first two moves.",
            "Rate at least 4 of 5 dimensions within one point of the evidence and choose the right first two moves."),
     "fr": ("Indice de maturité IA", "Lisez les constats de deux semaines de diagnostic chez un manufacturier et notez données, plateforme, compétences, gouvernance et culture. Puis choisissez les deux premiers gestes.",
            "Au moins 4 dimensions sur 5 à un point près des constats, et les deux bons premiers gestes.")},
    {"id": "sevenr", "module": "mod-7r", "fig": "mod-7r", "minutes": 10,
     "en": ("7R picker", "Eight applications in a legacy estate: age, value, condition, licences, dependencies. Choose retire, retain, rehost, relocate, replatform, repurchase or refactor for each.",
            "At least 6 of 8 defensible choices, with a migration plan that holds together."),
     "fr": ("Choisir parmi les 7 R", "Huit applications d'un parc patrimonial : âge, valeur, état, licences, dépendances. Pour chacune : retirer, conserver, réhéberger, relocaliser, replateformer, racheter ou refactoriser.",
            "Au moins 6 choix défendables sur 8, avec un plan de migration cohérent.")},
    {"id": "stake", "module": "exec-politics", "fig": "exec-politics", "minutes": 10,
     "en": ("Stakeholder map", "Eight people around a client's AI programme, from the CFO to a union representative. Place each on the power and interest grid and choose how to work with them.",
            "Place at least 6 of 8 in the right quadrant and get the two key moves right."),
     "fr": ("Carte des parties prenantes", "Huit personnes autour du programme d'IA d'un client, du VP Finances au représentant syndical. Placez chacune sur la grille pouvoir et intérêt et choisissez comment travailler avec elle.",
            "Au moins 6 personnes sur 8 dans le bon quadrant et les deux gestes clés justes.")},
]
LAB_BY_ID = {x["id"]: x for x in LABS}


def lab_public(x, lang="en"):
    lang = K.clean_lang(lang)
    mid = ("fr-" if lang == "fr" else "") + x["module"]
    m = K.MODULES.get(mid)
    title, blurb, goal = x[lang]
    return {"id": x["id"], "title": title, "blurb": blurb, "goal": goal, "minutes": x["minutes"], "lang": lang,
            "fig": ("fr-" if lang == "fr" else "") + x["fig"], "module": mid,
            "module_title": m["title"] if m else "", "track": m["track"] if m else "",
            "track_title": K.TRACK_BY_ID[m["track"]]["title"] if m else ""}


@anvil.server.callable
def get_labs(lang="en"):
    me = C.me()
    best = {}
    if me is not None:
        for r in app_tables.lab_runs.search(user=me):
            best[r["lab"]] = max(best.get(r["lab"], 0), int(r["score"] or 0))
    out = []
    for x in LABS:
        d = lab_public(x, lang)
        d["best"] = best.get(x["id"]) if me is not None else None
        out.append(d)
    return {"labs": out, "signed_in": me is not None}


@anvil.server.callable
def get_lab(lab_id, lang="en"):
    x = LAB_BY_ID.get(lab_id)
    if x is None:
        return C.fail("That lab doesn't exist.")
    me = C.me()
    d = lab_public(x, lang)
    d["best"] = None
    if me is not None:
        scores = [int(r["score"] or 0) for r in app_tables.lab_runs.search(user=me, lab=lab_id)]
        d["best"] = max(scores) if scores else None
    others = [lab_public(y, lang) for y in LABS if y["id"] != lab_id]
    return C.ok(lab=d, others=others, signed_in=me is not None)


@anvil.server.callable(require_user=True)
def save_lab_run(lab_id, score, detail=None, client_day=None):
    me = C.require_user()
    if lab_id not in LAB_BY_ID:
        return C.fail("That lab doesn't exist.")
    try:
        score = max(0, min(100, int(score)))
    except (TypeError, ValueError):
        return C.fail("The lab score must be a number.")
    if C.rate_limited("lab", 60, 3600):
        return C.fail("That's a lot of lab runs in one hour. Take a short break.")
    clean: dict = {}
    if isinstance(detail, dict):
        for k, v in list(detail.items())[:12]:
            if isinstance(v, (int, float, bool)):
                clean[str(k)[:40]] = v
            elif isinstance(v, str):
                clean[str(k)[:40]] = v[:200]
    first = len(app_tables.lab_runs.search(user=me, lab=lab_id)) == 0
    app_tables.lab_runs.add_row(user=me, lab=lab_id, score=score, detail=clean, created=C.now(), is_demo=False)
    gained = LAB_XP if first else 2
    L.add_xp(me, gained, L.today(client_day))
    return C.ok(first=first, xp_gained=gained, xp=me["xp"])

"""Red Pen: rule-based margin notes on the four documents a strategy and innovation lead writes (the Clinic, #studio).

Pure Python with no imports (no re), so the SAME rules run in the browser under Skulpt (instant notes; "My own" mode
never calls the server) and on the server (Studio.save_studio_doc rescores what it stores). No AI: every note is a rule
with a reason and a source. Keep it Skulpt-safe: no re, no str.isalnum on accented text (_norm folds accents itself),
no comprehension variables named like module-level names.

    KINDS                        "case" | "rfp" | "onepager" | "agenda" (all field-based: {field: text})
    fields(kind, lang)           [{"key", "label", "hint", "size": "sm"|"md"|"lg"}] in field order, for the editors
    field_keys(kind)             the field keys in order
    kind_title(kind, lang)       "Business case" / "Dossier d'affaires" ...; kind_blurb(kind, lang) one line about it
    blank(kind)                  an empty doc {field: ""}
    clean(kind, doc)             the doc trimmed to the known fields and lengths (server and client both use it)
    grade(kind, doc, lang)       {"score": 0-100, "grade": "A".."D", "notes": [note], "fixes", "improves"}
                                 note = {"id", "level": "fix"|"improve"|"good", "field", "field_label", "title", "text",
                                         "why", "source": {"label", "url"}, "module": module id or None}
    passing(result)              A or B
    to_markdown(kind, title, doc, result, brief=None, lang="en")   the doc + its notes as Markdown (download, print)

lang is "en" (English class) or "fr" (French class, Québec French, "vous"): it picks labels, messages and module links
("fr-" + id). Both buzzword lists are always checked (French writing borrows English); Québec anglicisms are gentle
notes in French only. Scoring: a fix costs 16, an improve 7; A >= 85, B >= 70, C >= 50, else D; an empty doc is 0.
"""

KINDS = ["case", "rfp", "onepager", "agenda"]
FIELD_MAX = 1500
LEVEL_COST = {"fix": 16, "improve": 7, "good": 0}

KIND_TITLE = {
    "case": ("Business case", "Dossier d'affaires"),
    "rfp": ("RFP response outline", "Plan de réponse à l'appel d'offres"),
    "onepager": ("Executive one-pager", "Note d'une page pour la direction"),
    "agenda": ("Workshop agenda", "Ordre du jour d'atelier"),
}
KIND_BLURB = {
    "case": ("Headline, baseline, options with do nothing, costs, benefits, payback in months, risks and the ask.",
             "Titre, situation de départ, options avec le statu quo, coûts, bénéfices, récupération en mois, risques et demande."),
    "rfp": ("Their need, win themes tied to their scoring, a sized solution, phases, a named team, a price, assumptions.",
            "Leur besoin, thèmes gagnants liés à la grille, solution chiffrée, phases, équipe nommée, prix, hypothèses."),
    "onepager": ("The answer first, then context, options, recommendation, numbers, risks and the decision needed.",
                 "La réponse d'abord, puis contexte, options, recommandation, chiffres, risques et décision demandée."),
    "agenda": ("A decision as the objective, artefacts as outcomes, prework, time-boxed blocks, roles and follow-up.",
               "Une décision comme objectif, des livrables, de la préparation, des blocs minutés, des rôles et un suivi."),
}

# (key, size, (label en, label fr), (hint en, hint fr))
FIELDS = {
    "case": [
        ("headline", "sm", ("Headline: the answer in one line", "Titre : la réponse en une ligne"),
         ("What you propose, what it returns and when it pays back: 'Agent assist cuts 1 minute per call and pays back in 15 months.'",
          "Ce que vous proposez, ce que ça rapporte et quand c'est récupéré : « L'outil retranche 1 minute par appel et se rembourse en 15 mois. »")),
        ("baseline", "md", ("Baseline: today, in numbers", "Situation de départ : aujourd'hui, en chiffres"),
         ("Volumes, time, cost and errors today, and where the numbers come from.",
          "Volumes, temps, coûts et erreurs aujourd'hui, et d'où viennent les chiffres.")),
        ("options", "md", ("Options, including do nothing", "Options, y compris ne rien faire"),
         ("Two or three real choices, lettered, with 'A: do nothing' as the yardstick.",
          "Deux ou trois vrais choix, notés A, B, C, avec « A : ne rien faire » comme point de comparaison.")),
        ("costs", "md", ("Costs: one-time and yearly", "Coûts : ponctuels et annuels"),
         ("Build or implementation cost, then the yearly run cost (licences, people, cloud).",
          "Coût de réalisation ou d'implantation, puis le coût annuel d'exploitation (licences, personnel, infonuagique).")),
        ("benefits", "lg", ("Benefits: in dollars, risk-adjusted", "Bénéfices : en dollars, pondérés selon le risque"),
         ("Turn time saved into dollars, show the arithmetic, and count them at less than 100% until a pilot proves them.",
          "Traduisez le temps gagné en dollars, montrez le calcul et comptez-les à moins de 100 % tant qu'un projet pilote ne les a pas prouvés.")),
        ("payback", "md", ("Payback in months, and NPV", "Délai de récupération en mois, et VAN"),
         ("One-time cost divided by monthly net benefit, and from when you count. Add the NPV when it runs past two years.",
          "Coût ponctuel divisé par le bénéfice net mensuel, et à partir de quand vous comptez. Ajoutez la VAN si ça dépasse deux ans.")),
        ("risks", "md", ("Risks and mitigations", "Risques et mesures d'atténuation"),
         ("Each risk with what you will do about it and how you will see it coming.",
          "Chaque risque avec ce que vous ferez et comment vous le verrez venir.")),
        ("ask", "sm", ("The ask: decision, owner, date", "La demande : décision, responsable, date"),
         ("'Approve $60,000 for a 3-month pilot, owner Janet Morrow, go or stop on April 15.'",
          "« Approuver 60 000 $ pour un pilote de 3 mois, responsable Janet Morrow, décision de poursuivre ou non le 15 avril. »")),
    ],
    "rfp": [
        ("understanding", "md", ("Our understanding of their need", "Notre compréhension du besoin"),
         ("Their goal and their hard problem in their terms, with their numbers. Not the RFP title repeated.",
          "Leur objectif et leur vrai problème, dans leurs mots et avec leurs chiffres. Pas le titre de l'appel d'offres répété.")),
        ("win_themes", "md", ("Win themes", "Thèmes gagnants"),
         ("Two to four reasons to pick you, each tied to a goal they stated or a scoring criterion, each with proof.",
          "Deux à quatre raisons de vous choisir, chacune liée à un objectif qu'ils ont nommé ou à un critère de la grille, avec une preuve.")),
        ("solution", "md", ("Solution", "Solution proposée"),
         ("What you will build or run, sized: how many sites, pages, users, dashboards. Not a list of technologies.",
          "Ce que vous allez bâtir ou exploiter, chiffré : combien de sites, de pages, d'utilisateurs, de tableaux de bord. Pas une liste de technologies.")),
        ("approach", "md", ("Approach and phasing", "Démarche et phases"),
         ("Phases in weeks or months, and a gate the client can check before the next phase.",
          "Des phases en semaines ou en mois, et un jalon que le client peut vérifier avant la phase suivante.")),
        ("team", "sm", ("Team", "Équipe"),
         ("Named leads and the similar work each one has delivered.",
          "Les responsables nommés et le travail semblable que chacun a livré.")),
        ("pricing", "sm", ("Pricing", "Prix"),
         ("A number and a model: fixed price by milestone, a rate, a cap, against their budget ceiling.",
          "Un montant et un mode : prix forfaitaire par jalon, un taux, un plafond, face à leur budget maximal.")),
        ("assumptions", "md", ("Assumptions and exclusions", "Hypothèses et exclusions"),
         ("What you count on from them and by when, what is not included, and what happens if it slips.",
          "Ce que vous attendez d'eux et pour quand, ce qui n'est pas inclus, et ce qui arrive en cas de retard.")),
    ],
    "onepager": [
        ("answer", "sm", ("The answer, first", "La réponse, d'abord"),
         ("The recommendation and its main number in one or two sentences, before any background.",
          "La recommandation et son chiffre clé en une ou deux phrases, avant tout contexte.")),
        ("context", "md", ("Context", "Contexte"),
         ("Only the facts the reader needs to trust the answer: dates, volumes, what changed.",
          "Seulement les faits dont la personne a besoin pour croire la réponse : dates, volumes, ce qui a changé.")),
        ("options", "md", ("Options, including do nothing", "Options, y compris ne rien faire"),
         ("Two or three lettered choices with their price tag, including the status quo.",
          "Deux ou trois choix notés A, B, C avec leur prix, y compris le statu quo.")),
        ("recommendation", "sm", ("Recommendation and owner", "Recommandation et responsable"),
         ("Which option, why, and the named person who owns it.",
          "Quelle option, pourquoi, et la personne nommée qui en est responsable.")),
        ("numbers", "lg", ("The numbers", "Les chiffres"),
         ("Cost, saving, payback in months: the arithmetic a CFO can redo in two minutes.",
          "Coût, économie, récupération en mois : le calcul qu'un chef des finances peut refaire en deux minutes.")),
        ("risks", "md", ("Risks and mitigations", "Risques et mesures d'atténuation"),
         ("The two or three that matter, each with a mitigation.",
          "Les deux ou trois qui comptent, chacun avec une mesure d'atténuation.")),
        ("decision", "sm", ("Decision needed, and by when", "Décision demandée, et pour quand"),
         ("The exact decision, the amount and the date or meeting.",
          "La décision exacte, le montant et la date ou la rencontre.")),
    ],
    "agenda": [
        ("objective", "sm", ("Objective: what this session decides", "Objectif : ce que la séance décide"),
         ("'Decide which three units go first' beats 'explore opportunities'.",
          "« Décider quelles trois unités passent en premier » vaut mieux qu'« explorer des pistes ».")),
        ("outcomes", "md", ("Outcomes: decisions and artefacts", "Résultats : décisions et livrables"),
         ("What exists at the end that did not exist at the start: a ranked list, a signed baseline, named owners.",
          "Ce qui existe à la fin et qui n'existait pas au début : une liste classée, une base de référence signée, des responsables nommés.")),
        ("attendees", "md", ("Attendees and who decides", "Participants et qui décide"),
         ("Names or roles, who decides, and the head count.",
          "Les noms ou les rôles, qui décide, et le nombre de personnes.")),
        ("prework", "md", ("Prework, sent ahead", "Préparation envoyée à l'avance"),
         ("What people read or bring, who sends it and by what date.",
          "Ce que les gens lisent ou apportent, qui l'envoie et pour quelle date.")),
        ("blocks", "lg", ("Time blocks", "Déroulement minuté"),
         ("One block per line with start and end: '9:00 to 9:20 the sponsor states the decision'. They must add up.",
          "Un bloc par ligne avec début et fin : « 9 h à 9 h 20 : la marraine énonce la décision ». Les heures doivent s'enchaîner.")),
        ("roles", "sm", ("Roles: facilitator, note-taker, decision owner", "Rôles : animation, prise de notes, décision"),
         ("Who runs the room, who writes the decisions down, who decides if the room splits.",
          "Qui anime, qui note les décisions, qui tranche si le groupe se divise.")),
        ("followup", "sm", ("Follow-up, with dates", "Suivi, avec dates"),
         ("What is sent after, by whom and by when.", "Ce qui est envoyé après, par qui et pour quand.")),
    ],
}

SRC = {
    "minto": {"label": ("Barbara Minto, The Pyramid Principle", "Barbara Minto, The Pyramid Principle (le principe de la pyramide)"),
              "url": "https://www.barbaraminto.com/"},
    "tei": {"label": ("Forrester, Total Economic Impact (TEI) methodology", "Forrester, méthode Total Economic Impact (TEI)"),
            "url": "https://www.forrester.com/policies/tei/"},
    "greenbook": {"label": ("HM Treasury, The Green Book (options appraisal)", "HM Treasury, The Green Book (analyse des options)"),
                  "url": "https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government"},
    "iso": {"label": ("ISO 31000, Risk management", "ISO 31000, Management du risque"),
            "url": "https://www.iso.org/iso-31000-risk-management.html"},
    "rapid": {"label": ("Bain & Company, RAPID: who decides", "Bain & Company, RAPID : qui décide"),
              "url": "https://www.bain.com/insights/rapid-tool-to-clarify-decision-accountability/"},
    "plain": {"label": ("Government of Canada, Canada.ca Content Style Guide (plain language)",
                        "Gouvernement du Canada, guide de rédaction du contenu de Canada.ca (langage clair)"),
              "url": "https://www.canada.ca/en/treasury-board-secretariat/services/government-communications/canada-content-style-guide.html"},
    "oqlf": {"label": ("Office québécois de la langue française, Banque de dépannage linguistique",
                       "Office québécois de la langue française, Banque de dépannage linguistique"),
             "url": "https://vitrinelinguistique.oqlf.gouv.qc.ca/"},
    "shipley": {"label": ("Shipley Associates, Proposal Guide (win themes, compliance)", "Shipley Associates, Proposal Guide (thèmes gagnants, conformité)"),
                "url": "https://www.shipleywins.com/"},
    "schwarz": {"label": ("Roger Schwarz, How to Design an Agenda for an Effective Meeting (HBR)",
                          "Roger Schwarz, How to Design an Agenda for an Effective Meeting (HBR)"),
                "url": "https://hbr.org/2015/03/how-to-design-an-agenda-for-an-effective-meeting"},
    "kaner": {"label": ("Sam Kaner, Facilitator's Guide to Participatory Decision-Making",
                        "Sam Kaner, Facilitator's Guide to Participatory Decision-Making"),
              "url": "https://www.wiley.com/en-us/Facilitator%27s+Guide+to+Participatory+Decision-Making%2C+3rd+Edition-p-9781118404959"},
}

# The short "why" under a note: (en, fr, source key)
WHY = {
    "pyramid": ("Minto's pyramid: busy readers decide from the first lines, so the answer goes first and the reasons under it.",
                "La pyramide de Minto : une personne occupée décide dès les premières lignes, alors la réponse vient d'abord et les raisons ensuite.", "minto"),
    "baseline": ("Forrester's TEI method starts from today's measured cost: without a baseline, no benefit can be checked.",
                 "La méthode TEI de Forrester part du coût mesuré aujourd'hui : sans situation de départ, aucun bénéfice ne peut être vérifié.", "tei"),
    "donothing": ("The Green Book keeps 'business as usual' on every shortlist: it is the yardstick every other option is measured against.",
                  "Le Green Book garde toujours le statu quo dans la liste : c'est l'étalon de mesure de toutes les autres options.", "greenbook"),
    "money": ("TEI counts cost, benefit and risk in dollars over time, so a CFO can compare this with every other use of the money.",
              "La méthode TEI chiffre coûts, bénéfices et risques en dollars dans le temps, pour qu'un chef des finances compare avec les autres usages de l'argent.", "tei"),
    "riskadj": ("TEI risk-adjusts benefits (counts them at less than 100%) because early estimates run high.",
                "La méthode TEI pondère les bénéfices selon le risque (moins de 100 %) parce que les premières estimations sont optimistes.", "tei"),
    "risk": ("ISO 31000: a risk is only managed when it has a treatment, an owner and a way to watch it.",
             "ISO 31000 : un risque n'est géré que s'il a un traitement, un responsable et une façon de le surveiller.", "iso"),
    "decide": ("Bain's RAPID: decisions stall when nobody is named as the one who decides, and by when.",
               "RAPID de Bain : une décision traîne quand personne n'est nommé pour la prendre, ni pour quand.", "rapid"),
    "plain": ("Plain language: readers trust specific words and numbers, and skim past words any vendor could write.",
              "Langage clair : on fait confiance aux mots précis et aux chiffres, et on saute les mots que n'importe quel fournisseur pourrait écrire.", "plain"),
    "oqlf": ("The OQLF lists the usual French terms for these anglicisms; in a client document they read as more careful.",
             "L'OQLF propose les termes français habituels pour ces anglicismes; dans un document client, ils font plus soigné.", "oqlf"),
    "themes": ("Shipley: evaluators score against their own criteria, so each theme names their goal, your answer and the proof.",
               "Shipley : l'évaluation suit la grille du client, alors chaque thème nomme son objectif, votre réponse et la preuve.", "shipley"),
    "scope": ("Shipley: unstated assumptions become free work or disputes; written ones become change requests.",
              "Shipley : une hypothèse non écrite devient du travail gratuit ou un litige; écrite, elle devient une demande de changement.", "shipley"),
    "timebox": ("Schwarz: an agenda with times and a purpose per block shows whether the plan fits the time you have.",
                "Schwarz : un ordre du jour avec des heures et un but par bloc montre si le plan entre dans le temps disponible.", "schwarz"),
    "outcomes": ("Kaner: a group needs to know what it will decide and how, or the discussion never converges.",
                 "Kaner : un groupe doit savoir ce qu'il va décider et comment, sinon la discussion ne converge jamais.", "kaner"),
    "roles": ("Kaner: the facilitator guards the process, someone records decisions, and the decision rule is set before the debate.",
              "Kaner : l'animation protège le processus, quelqu'un consigne les décisions, et la règle de décision est fixée avant le débat.", "kaner"),
    "prework": ("Schwarz: sending the agenda and the material ahead lets people arrive ready to decide, not to read.",
                "Schwarz : envoyer l'ordre du jour et le matériel à l'avance permet d'arriver prêt à décider, pas à lire.", "schwarz"),
}

# The module that teaches each kind of note (French class: "fr-" + id)
MODULE = {"case": "value-case", "money": "value-money", "rfp": "deal-rfp", "blueprint": "deal-blueprint",
          "onepager": "exec-translate", "agenda": "work-facilitate", "discover": "work-discover"}

# ------------------------------------------------------------------------------------------- word lists
# Phrases are matched as whole words after _norm (lower case, accents folded, punctuation to spaces), so write them
# the way a reader should see them in a note ("best-in-class", "clé en main").
BUZZ_EN = ["leverage", "leveraging", "synergy", "synergies", "best-in-class", "best of breed", "end-to-end", "holistic",
           "robust", "next-gen", "next-generation", "cutting-edge", "state-of-the-art", "world-class", "seamless",
           "seamlessly", "game changer", "game-changing", "paradigm", "disruptive", "revolutionary", "unlock", "empower",
           "transformational", "transforming", "digital transformation", "journey", "data-driven insights",
           "thought leadership", "move the needle", "low-hanging fruit", "circle back", "buy-in", "alignment",
           "ideation", "deep dive", "value-add", "turnkey", "market leader", "industry-leading", "agility",
           "full value", "cloud-first", "embrace", "amazing", "passionate", "shared vision", "mission-critical",
           "frictionless", "supercharge", "customer-centric"]
BUZZ_FR = ["synergie", "synergies", "de bout en bout", "à valeur ajoutée", "clé en main", "holistique", "de calibre mondial",
           "chef de file", "transformation numérique", "virage numérique", "tirer parti", "révolutionnaire", "disruptif",
           "disruptive", "agilité", "vision commune", "vision partagée", "idéation", "pleine valeur", "plein potentiel",
           "incontournable", "sans friction", "passionnée", "passionnés", "passionnées", "nouvelle génération", "propulser",
           "à la fine pointe", "de pointe", "meilleure de sa catégorie", "meilleur de sa catégorie"]
# Fine with a number next to them, empty without one ("innovative", "AI-powered").
PROOF_EN = ["innovative", "AI-powered", "AI-driven", "AI-first", "powered by AI", "AI-enabled", "intelligent automation"]
PROOF_FR = ["innovant", "innovante", "innovants", "innovantes", "novateur", "novatrice", "novateurs", "novatrices",
            "propulsé par l'IA", "alimenté par l'IA", "axé sur l'IA", "piloté par l'IA", "automatisation intelligente"]
# Québec business anglicisms: gentle notes, French class only. (anglicism, the usual French)
ANGLI = [("meeting", "réunion"), ("deadline", "échéance"), ("feedback", "rétroaction"), ("follow-up", "suivi"),
         ("kick-off", "lancement"), ("roadmap", "feuille de route"), ("workshop", "atelier"), ("business case", "dossier d'affaires"),
         ("best practices", "pratiques exemplaires"), ("insights", "constats"), ("deliverables", "livrables"),
         ("cédule", "horaire"), ("céduler", "planifier"), ("canceller", "annuler"), ("prendre action", "agir"),
         ("faire du sens", "avoir du sens"), ("adresser le", "traiter le"), ("adresser la", "traiter la"),
         ("adresser les", "traiter les"), ("en charge de", "responsable de"), ("rencontrer les objectifs", "atteindre les objectifs"),
         ("rencontrer l'objectif", "atteindre l'objectif"), ("à date", "jusqu'ici"), ("corporatif", "d'entreprise"),
         ("corporative", "d'entreprise"), ("ASAP", "dès que possible"), ("call", "appel"), ("update", "mise à jour"),
         ("challenge", "défi"), ("focus", "priorité"), ("timeline", "échéancier"), ("checker", "vérifier"),
         ("booker", "réserver"), ("supporter le", "soutenir le"), ("supporter la", "soutenir la"), ("supporter les", "soutenir les"),
         ("item", "point"), ("items", "points"), ("draft", "ébauche"), ("lead time", "délai"), ("rush", "période de pointe")]
PLACEHOLDER = ["TBD", "TBC", "to be determined", "to be confirmed", "to be discussed", "to be defined", "XX", "XXX",
               "à déterminer", "à confirmer", "à discuter", "à définir", "à venir", "à préciser"]
OVERCLAIM = ["answer anything", "answers anything", "do anything", "handle anything", "any question", "zero risk", "no risk",
             "100% accurate", "risque zéro", "aucun risque", "répondre à tout", "répond à tout", "n'importe quelle question",
             "n'importe quoi"]
DO_NOTHING = ["do nothing", "status quo", "keep today", "keep the current", "keep the existing", "as is", "business as usual",
              "no change", "change nothing", "current process", "today's process", "renew", "stop now", "stop the pilot", "stop",
              "ne rien faire", "statu quo", "ne rien changer", "situation actuelle", "processus actuel", "garder le processus",
              "maintenir", "renouveler", "arrêter", "arrêt", "scénario de référence", "aucun changement", "tel quel",
              "keep", "wait", "defer", "current method", "current system", "garder", "conserver", "attendre", "reporter",
              "méthode actuelle", "façon actuelle", "système actuel", "outil actuel"]
DECIDE_STEMS = ["approv", "decid", "decision", "authoriz", "authoris", "choose", "select", "commit",
                "approuv", "approb", "autoris", "chois", "tranch", "debloqu", "enterin", "valid", "mandat", "greenlight"]
DECIDE_WORDS = ["fund", "funds", "funding", "sign", "signs", "signed", "signature", "sign-off", "release", "go", "yes",
                "financer", "financement", "signer", "signature", "engager", "accorder", "oui"]
NON_ASK = ["discuss", "next steps", "circle back", "align", "alignment", "explore", "touch base", "buy-in", "support for",
           "talk about", "thoughts", "feedback", "discuter", "prochaines étapes", "en parler", "échanger", "faire le point",
           "vos commentaires", "votre appui", "appui pour", "adhésion", "aller de l'avant"]
OWNER_WORDS = ["owner", "owned by", "accountable", "sponsor", "responsable", "porteur", "porteuse", "propriétaire",
               "parrain", "marraine", "imputable"]
MONTHS = ["jan", "january", "feb", "february", "mar", "march", "apr", "april", "may", "jun", "june", "jul", "july", "aug",
          "august", "sep", "sept", "september", "oct", "october", "nov", "november", "dec", "december",
          "janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre", "novembre",
          "decembre"]
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
            "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
DAY_PHRASES = ["end of day", "end of the day", "same day", "tomorrow", "close of business", "next day", "fin de journée",
               "fin de la journée", "même jour", "même journée", "demain", "le lendemain"]
UNIT_NEXT = ["week", "semaine", "day", "jour", "month", "mois", "sprint", "wave", "vague"]
QUARTERS = ["q1", "q2", "q3", "q4", "t1", "t2", "t3", "t4"]
NOT_NAMES = ["the", "a", "an", "this", "that", "these", "our", "we", "if", "each", "every", "option", "options", "phase",
             "wave", "month", "week", "board", "approve", "approval", "owner", "lead", "team", "first", "then", "decision",
             "le", "la", "les", "un", "une", "des", "du", "de", "ce", "cette", "nos", "notre", "nous", "si", "chaque",
             "semaine", "mois", "vague", "conseil", "comite", "approuver", "responsable", "equipe", "puis", "ensuite",
             "finance", "finances", "it", "ti", "ai", "ia", "key", "all", "tous", "toutes"]
MONTH_UNITS = ["month", "months", "mois"]
YEAR_UNITS = ["year", "years", "ans", "annee", "annees"]
TIME_UNITS = MONTH_UNITS + YEAR_UNITS + ["week", "weeks", "semaine", "semaines", "sprint", "sprints", "wave", "waves",
                                        "vague", "vagues", "day", "days", "jour", "jours"]
NPV_WORDS = ["NPV", "net present value", "IRR", "discount rate", "VAN", "valeur actuelle nette", "TRI",
             "taux de rendement interne", "taux d'actualisation"]
RISKADJ = ["risk-adjusted", "counted at", "count them at", "conservative", "haircut", "if", "only if", "worst case",
           "sensitivity", "break-even", "downside", "pondéré", "pondérés", "pondérées", "prudent", "prudente", "compté à",
           "comptés à", "si", "pire cas", "sensibilité", "seuil de rentabilité", "scénario défavorable", "prudence",
           "seulement", "only", "we count", "we assume", "nous retenons", "retenu", "retenus"]
MITIGATE = ["mitigat", "test", "measur", "check", "review", "monitor", "weekly", "monthly", "fallback", "plan b", "pilot",
            "contingen", "train", "alert", "cap", "limit", "escalat", "audit", "report", "sampl", "guard", "approv", "price",
            "attenu", "mesur", "verifi", "revu", "revis", "surveill", "hebdo", "mensuel", "repli", "pilote", "former",
            "formation", "alerte", "plafon", "limite", "rapport", "echantill", "valid", "suivi", "suivr", "budget", "prevoi",
            "prevu", "controle", "garde", "relu", "relec", "relir", "exig", "contrat", "contract", "requir", "insur",
            "assur", "phase", "gate", "jalon", "backup", "secours"]
DENY_RISK = ["minimal", "none", "no risk", "low risk", "negligible", "no major", "market leader", "nothing to worry",
             "minime", "minimes", "aucun", "aucune", "négligeable", "négligeables", "faible risque", "risque faible",
             "peu de risque", "peu de risques", "chef de file", "gérables"]
ONE_TIME = ["one-time", "one-off", "upfront", "up front", "implement", "implementation", "build", "setup", "set up", "capex",
            "migration", "hardware", "training", "ponctuel", "ponctuelle", "ponctuels", "unique", "implantation",
            "mise en place", "développement", "réalisation", "matériel", "formation", "investissement", "démarrage"]
ONE_TIME_STEMS = ["implement", "build", "setup", "capex", "upfront", "implant", "realis", "develop", "migrat", "hardware",
                  "materiel", "train", "format", "invest", "project", "projet", "ponctuel", "demarr"]
RECURRING = ["a year", "per year", "yearly", "annual", "annually", "a month", "per month", "monthly", "licence", "licences",
             "license", "licenses", "run", "running", "subscription", "par année", "par an", "l'an", "annuel", "annuels",
             "annuelle", "annuelles", "annuellement", "mensuel", "mensuels", "mensuelle", "par mois", "exploitation",
             "abonnement", "récurrent", "récurrents"]
TECH_STACK = ["lakehouse", "data mesh", "real-time", "streaming", "microservices", "blockchain", "LLM", "Kubernetes",
              "self-service BI", "machine learning", "ML", "AI", "gen AI", "generative AI", "cloud-native", "data lake",
              "serverless", "API-first", "IA", "IA générative", "maillage de données", "temps réel", "apprentissage automatique",
              "lac de données", "multi-cloud", "multinuage", "hybrid", "hybride", "refactor", "replatform", "lift and shift"]
GENERIC_THEMES = ["innovation", "agility", "agile", "passion", "passionate", "experience", "experienced", "quality",
                  "partnership", "excellence", "leadership", "amazing", "best-in-class", "trusted", "customer-centric",
                  "expertise", "innovant", "innovante", "agilité", "passionnée", "passionnés", "qualité", "partenariat",
                  "expérience", "chef de file", "confiance", "experts", "expert"]
PROOF_THEME = ["in writing", "cites", "cited", "logged", "audited", "reviewed", "reference", "references", "weekly", "monthly",
               "guarantee", "guaranteed", "measured", "par écrit", "cite", "consigné", "journalisé", "audité", "révisé",
               "référence", "références", "hebdomadaire", "mensuel", "garantie", "garanti", "mesuré"]
GATE = ["gate", "milestone", "go/no-go", "go or stop", "exit criteria", "checkpoint", "acceptance", "review at", "sees results",
        "jalon", "point de contrôle", "critère", "critères", "go ou stop", "poursuivre ou", "porte", "revue", "acceptation",
        "point de décision", "decision", "décision", "go/no", "go-no-go", "stop or go"]
PRICE_MODEL = ["fixed", "milestone", "per", "a month", "a year", "rate", "cap", "ceiling", "under the", "time and materials",
               "T&M", "forfait", "forfaitaire", "jalon", "par", "taux", "plafond", "maximal", "sous le", "régie",
               "temps et matériel"]
EXCLUDE = ["no", "not", "out of scope", "outside", "only", "except", "does not", "won't", "will not", "if", "change request",
           "at no cost", "aucun", "aucune", "pas", "hors", "sauf", "seulement", "uniquement", "si", "demande de changement",
           "sans frais", "non inclus", "non incluse", "non compris"]
EXCLUDE_STEMS = ["exclu", "exclud"]
VAGUE_ASSUME = ["everything needed", "everything", "all necessary", "as needed", "will be available", "will provide",
                "tout ce qui", "tout le nécessaire", "au besoin", "sera disponible", "seront disponibles", "fournira tout"]
PROOF_WORDS = ["led", "delivered", "built", "ran", "former", "years", "similar", "references", "reference", "appendix",
               "dirig", "livr", "realis", "ancien", "ans", "semblable", "similaire", "referen", "annexe", "men", "project",
               "projet", "mandat", "one", "two", "three", "four", "five", "deux", "trois", "quatre", "cinq"]
ACTION_VERBS = ["approve", "stop", "move", "migrate", "keep", "buy", "build", "choose", "extend", "invest", "cancel",
                "renew", "retire", "fund", "launch", "hire", "sell", "cut", "replace", "consolidate", "pause",
                "recommend", "proceed", "end", "close", "start", "adopt", "drop", "leave", "automate",
                "approuv", "arret", "migr", "gard", "achet", "bati", "chois", "prolong", "invest", "annul",
                "renouvel", "retir", "financ", "lanc", "embauch", "vend", "redui", "remplac", "consolid", "suspend",
                "recommand", "mettre", "demarr", "adopt", "abandonn", "deplac", "quitt", "conserv", "passer", "reten",
                "automatis"]
CONTEXT_FIRST = ["background", "as you know", "over the past", "we have been", "historically", "for some time", "in recent",
                 "it is well known", "context", "contexte", "comme vous le savez", "depuis plusieurs", "depuis quelques",
                 "historiquement", "au cours des dernières", "il est bien connu", "nous sommes", "depuis un certain"]
OPTION_REF = ["option", "options", "scenario", "scénario", "choice", "choix"]
DECIDE_OBJ = ["decid", "choos", "select", "agree", "approv", "priorit", "rank", "commit", "pick", "confirm", "chois",
              "selection", "conven", "approuv", "classe", "classer", "tranch", "reteni", "retenir", "arret", "entend", "fix"]
FUZZY_OBJ = ["explore", "discuss", "brainstorm", "ideation", "align", "alignment", "share", "learn about", "understand",
             "explorer", "discuter", "remue-méninges", "idéation", "aligner", "alignement", "partager", "échanger",
             "comprendre", "réfléchir", "réflexion"]
ARTEFACTS = ["list", "shortlist", "baseline", "owner", "owners", "decision", "decisions", "plan", "map", "backlog", "signed",
             "ranked", "chosen", "log", "scope", "estimate", "prototype", "budget", "criteria", "matrix", "roadmap", "charter",
             "liste", "base de référence", "responsable", "responsables", "carte", "carnet", "signé", "signée", "classé",
             "classée", "classés", "choisi", "choisis", "choisie", "choisies", "registre", "portée", "estimation", "critères",
             "matrice", "charte", "échéancier", "priorités", "priorité", "feuille de route", "décision", "décisions"]
FEELINGS = ["alignment", "shared vision", "excitement", "buy-in", "engagement", "energy", "awareness", "inspiration",
            "momentum", "alignement", "vision commune", "vision partagée", "enthousiasme", "adhésion", "mobilisation",
            "énergie", "sensibilisation", "élan"]
DECIDER = ["decides", "decide", "decision maker", "decision owner", "final say", "approves", "chair", "décide", "décideur",
           "décideuse", "tranche", "prend la décision", "approuve", "préside", "dernier mot"]
VAGUE_PEOPLE = ["key stakeholders", "stakeholders", "leadership team", "everyone", "the business", "relevant people",
                "parties prenantes", "équipe de direction", "tout le monde", "les gens concernés", "intervenants",
                "la direction", "les gestionnaires"]
NONE_WORDS = ["none", "n/a", "nothing", "no prework", "aucun", "aucune", "rien", "sans objet"]
BREAK_WORDS = ["break", "pause", "lunch", "coffee", "dîner", "café"]
READBACK = ["decision", "decide", "decides", "owners", "owners and dates", "décision", "décide", "responsables", "read back", "readback", "recap", "summary", "summarize", "decisions", "decision log", "confirm", "next steps",
            "wrap", "relecture", "récapitulatif", "récapitulation", "synthèse", "bilan", "relire", "relit", "confirmer",
            "prochaines étapes", "décisions"]
FACILITATOR = ["facilitat", "animat", "anime", "moderat", "host"]
NOTETAKER = ["note-taker", "notetaker", "notes", "scribe", "decision log", "records", "recorder", "minutes",
             "prise de notes", "preneur de notes", "preneuse de notes", "compte rendu", "procès-verbal",
             "registre des décisions", "secrétaire"]
NOTE_STEMS = ["note", "scribe", "consign", "secretar", "secretai", "record", "registre"]
WEAK_FOLLOW = ["circle back", "follow up later", "to be confirmed", "next steps", "we will", "touch base", "revenir",
               "à confirmer", "prochaines étapes", "faire un suivi", "on se reparle"]
SEP_RANGE = ["to", "a", "-", "au", "until", "till", "jusqu a"]
FOLD = {"à": "a", "â": "a", "ä": "a", "á": "a", "ç": "c", "é": "e", "è": "e", "ê": "e", "ë": "e", "î": "i", "ï": "i",
        "í": "i", "ô": "o", "ö": "o", "ó": "o", "ù": "u", "û": "u", "ü": "u", "ú": "u", "ÿ": "y", "ñ": "n", "œ": "oe",
        "æ": "ae"}

# ------------------------------------------------------------------------------------------- messages
# id -> (title en, text en, title fr, text fr). %s / %d placeholders are filled from the note's args.
MSG = {
    "empty": ("Nothing to mark yet", "Start with the field at the top: it carries the answer the reader came for.",
              "Rien à corriger pour l'instant", "Commencez par le champ du haut : il porte la réponse que la personne cherche."),
    "field-empty": ("This section is empty", "'%s' is blank. A reader who reaches it stops trusting the rest.",
                    "Cette section est vide", "« %s » est vide. La personne qui y arrive cesse de faire confiance au reste."),
    "placeholder": ("Placeholders left in", "%s still says TBD or the like. Put your best estimate and say how sure you are.",
                    "Des espaces réservés traînent", "%s contient encore « à déterminer » ou l'équivalent. Donnez votre meilleure estimation et dites à quel point vous en êtes sûr."),
    "buzz-few": ("Buzzwords", "Words with no content: %s. Say what changes, for whom, by how much.",
                 "Mots creux", "Des mots sans contenu : %s. Dites ce qui change, pour qui et de combien."),
    "buzz-many": ("Buzzword soup", "%d words any vendor could write: %s. The reader stops believing the numbers around them.",
                  "Une soupe de mots creux", "%d mots que n'importe quel fournisseur pourrait écrire : %s. On cesse de croire les chiffres qui les entourent."),
    "plain-ok": ("Plain words", "No buzzwords: it reads like someone who knows the numbers.",
                 "Des mots simples", "Aucun mot creux : on sent quelqu'un qui connaît les chiffres."),
    "proof-word": ("A claim without a number", "%s, with no number beside it. Show the measure: how much faster, cheaper or more accurate.",
                   "Une affirmation sans chiffre", "%s, sans chiffre à côté. Montrez la mesure : combien plus vite, moins cher ou plus précis."),
    "angli": ("Anglicisms", "A gentle note: %s. In a client document the French terms read as more careful.",
              "Anglicismes", "Petite note : %s. Dans un document client, les termes français font plus soigné."),
    "overclaim": ("A promise you can't keep", "%s. Promise what you can measure and defend in front of their risk team.",
                  "Une promesse impossible à tenir", "%s. Promettez ce que vous pouvez mesurer et défendre devant leur équipe de gestion des risques."),
    # business case
    "headline-number": ("Headline without a number", "Put the result in the headline: what it saves or earns, and when it pays back.",
                        "Un titre sans chiffre", "Mettez le résultat dans le titre : ce que ça économise ou rapporte, et quand c'est récupéré."),
    "headline-ok": ("The answer in the headline", "A reader who stops after one line still knows what you propose and what it returns.",
                    "La réponse dans le titre", "Une personne qui s'arrête à la première ligne sait déjà ce que vous proposez et ce que ça rapporte."),
    "headline-long": ("Headline is a paragraph", "%d words. Keep it to one sentence the CFO could repeat.",
                      "Un titre qui est un paragraphe", "%d mots. Gardez une phrase que le chef des finances pourrait répéter."),
    "baseline-number": ("No baseline numbers", "Today's volume, time and cost, in numbers. Every benefit later is a difference from this line.",
                        "Aucun chiffre de départ", "Le volume, le temps et le coût d'aujourd'hui, en chiffres. Chaque bénéfice plus loin est un écart par rapport à cette ligne."),
    "baseline-thin": ("A thin baseline", "One number is a start. Add the volume, the unit cost and where the figures come from.",
                      "Une situation de départ mince", "Un chiffre, c'est un début. Ajoutez le volume, le coût unitaire et la provenance des données."),
    "baseline-ok": ("A measured baseline", "Volumes and costs today, so every benefit can be checked against them.",
                    "Une situation de départ mesurée", "Volumes et coûts d'aujourd'hui : chaque bénéfice peut être vérifié."),
    "options-one": ("Only one option", "A single option is a request, not a choice. Give two or three, lettered A, B, C.",
                    "Une seule option", "Une seule option, c'est une demande, pas un choix. Donnez-en deux ou trois, notées A, B, C."),
    "options-nothing": ("No 'do nothing' option", "Show what happens if nobody acts. It is the yardstick for every other option, and sometimes the right answer.",
                        "Pas d'option « ne rien faire »", "Montrez ce qui arrive si personne n'agit. C'est l'étalon de toutes les autres options, et parfois la bonne réponse."),
    "options-price": ("Options without a price tag", "Give each option its cost or saving, so the reader can compare them on one line.",
                      "Des options sans prix", "Donnez à chaque option son coût ou son économie, pour qu'on puisse les comparer d'un coup d'œil."),
    "options-ok": ("Real options, do nothing included", "The reader can see the choice, and what not choosing costs.",
                   "De vraies options, statu quo compris", "On voit le choix, et ce que coûte le fait de ne pas choisir."),
    "costs-number": ("Costs without numbers", "Put the one-time cost and the yearly run cost in dollars, even as a range.",
                     "Des coûts sans chiffres", "Indiquez le coût ponctuel et le coût annuel en dollars, même sous forme de fourchette."),
    "costs-split": ("One-time or yearly?", "Split the cost into one-time (build, implementation, training) and yearly (licences, run). CFOs treat them differently.",
                    "Ponctuel ou annuel?", "Séparez le coût ponctuel (réalisation, implantation, formation) du coût annuel (licences, exploitation). Les finances les traitent différemment."),
    "costs-ok": ("Costs split and counted", "One-time and recurring costs, in dollars.", "Coûts séparés et chiffrés",
                 "Coûts ponctuels et récurrents, en dollars."),
    "benefits-number": ("Benefits without numbers", "'Productivity gains' can't be checked. Show the arithmetic: hours saved x cost per hour.",
                        "Des bénéfices sans chiffres", "Des « gains de productivité » ne se vérifient pas. Montrez le calcul : heures gagnées x coût horaire."),
    "benefits-money": ("Benefits not in dollars", "You count hours or percentages. Turn them into dollars a year so they sit next to the costs.",
                       "Des bénéfices sans dollars", "Vous comptez des heures ou des pourcentages. Traduisez-les en dollars par année pour les mettre à côté des coûts."),
    "benefits-adjust": ("Benefits at 100%", "Nothing is discounted for risk. Count unproven benefits at 50 to 80% until a pilot proves them, or show the downside case.",
                        "Des bénéfices à 100 %", "Rien n'est pondéré selon le risque. Comptez les bénéfices non prouvés à 50 à 80 % jusqu'à ce qu'un pilote les confirme, ou montrez le scénario défavorable."),
    "benefits-ok": ("Benefits in dollars, with the arithmetic", "A CFO can redo the sum and sees you allowed for risk.",
                    "Des bénéfices en dollars, calcul à l'appui", "Un chef des finances peut refaire le calcul et voit que vous avez tenu compte du risque."),
    "payback-number": ("No payback period", "'Very fast' is not a period. Divide the one-time cost by the monthly net benefit and give months.",
                       "Aucun délai de récupération", "« Très rapide » n'est pas un délai. Divisez le coût ponctuel par le bénéfice net mensuel et donnez des mois."),
    "payback-unit": ("Payback in what unit?", "Give the payback in months, and say whether you count from signature or from go-live.",
                     "Récupération en quelle unité?", "Donnez le délai en mois, et précisez s'il part de la signature ou de la mise en service."),
    "payback-npv": ("A long payback without NPV", "Past two years, money later is worth less. Add the NPV at the company's discount rate.",
                    "Une longue récupération sans VAN", "Au-delà de deux ans, l'argent futur vaut moins. Ajoutez la VAN au taux d'actualisation de l'entreprise."),
    "payback-ok": ("Payback in months", "The CFO's first question, answered with a number they can check.",
                   "Récupération en mois", "La première question des finances, avec une réponse vérifiable."),
    "npv-ok": ("NPV shown", "Discounted value over time, the way finance compares projects.",
               "VAN présentée", "La valeur actualisée dans le temps, comme les finances comparent les projets."),
    "risks-deny": ("Risks waved away", "'%s' tells the reader you haven't looked. Name the two or three things that could sink it.",
                   "Des risques balayés", "« %s » laisse croire que vous n'avez pas regardé. Nommez les deux ou trois choses qui pourraient faire échouer le projet."),
    "risks-mitigation": ("Risks without mitigations", "Each risk needs what you'll do about it and how you'll see it coming: a test, a weekly measure, a fallback.",
                         "Des risques sans mesures d'atténuation", "Chaque risque a besoin d'une réponse et d'un signal d'alerte : un test, une mesure hebdomadaire, un plan de repli."),
    "risks-thin": ("A one-line risk", "A label is not a risk. Say what could go wrong, how likely it is, and what you'll do.",
                   "Un risque en une ligne", "Une étiquette n'est pas un risque. Dites ce qui pourrait mal tourner, la probabilité et ce que vous ferez."),
    "risks-ok": ("Risks with mitigations", "Each risk comes with a way to watch it or limit it.",
                 "Des risques avec leurs mesures", "Chaque risque vient avec une façon de le surveiller ou de le limiter."),
    "ask-vague": ("No decision asked for", "'%s' asks for a conversation. Ask for a decision: approve what, for how much.",
                  "Aucune décision demandée", "« %s » demande une conversation. Demandez une décision : approuver quoi, pour combien."),
    "ask-decision": ("No decision asked for", "Say exactly what you want approved: the option, the amount, the scope.",
                     "Aucune décision demandée", "Dites exactement ce que vous voulez faire approuver : l'option, le montant, la portée."),
    "ask-date": ("No date on the decision", "By when, or at which meeting? A decision with no date drifts to the next quarter.",
                 "Aucune date pour la décision", "Pour quand, ou à quelle rencontre? Une décision sans date glisse au trimestre suivant."),
    "ask-owner": ("Nobody owns it", "Name the person accountable after the yes: 'owner Janet Morrow'.",
                  "Personne n'en est responsable", "Nommez la personne responsable après le oui : « responsable : Janet Morrow »."),
    "ask-amount": ("The ask has no amount", "Put the money on the ask: the reader approves dollars, not intentions.",
                   "Une demande sans montant", "Mettez le montant dans la demande : on approuve des dollars, pas des intentions."),
    "ask-ok": ("A clear ask", "A decision, an owner and a date: it can be approved in the meeting.",
               "Une demande claire", "Une décision, un responsable et une date : on peut l'approuver en réunion."),
    # RFP response
    "under-short": ("Understanding in one line", "Repeating the RFP title shows you didn't read it. Name their goal, their hard problem and a number from their document.",
                    "La compréhension en une ligne", "Répéter le titre de l'appel d'offres montre que vous ne l'avez pas lu. Nommez leur objectif, leur vrai problème et un chiffre tiré de leur document."),
    "under-number": ("No numbers from their RFP", "Quote their volumes, sites or budget so evaluators see you read the whole document.",
                     "Aucun chiffre de leur appel d'offres", "Reprenez leurs volumes, leurs sites ou leur budget pour montrer que vous avez tout lu."),
    "under-ok": ("You read their RFP", "Their goal and their numbers, in their terms.", "Vous avez lu leur appel d'offres",
                 "Leur objectif et leurs chiffres, dans leurs mots."),
    "themes-generic": ("Themes any bidder could claim", "%s: every competitor writes these. Tie each theme to a goal they stated or a line of their scoring grid.",
                       "Des thèmes que tout le monde peut revendiquer", "%s : tous les concurrents écrivent ça. Liez chaque thème à un objectif qu'ils ont nommé ou à une ligne de leur grille d'évaluation."),
    "themes-proof": ("Themes without proof", "Each theme needs evidence an evaluator can score: a number, a reference, a commitment in writing.",
                     "Des thèmes sans preuve", "Chaque thème a besoin d'une preuve qu'on peut noter : un chiffre, une référence, un engagement écrit."),
    "themes-count": ("One theme, or a list of words", "Give two to four themes, numbered, each a full sentence about their outcome.",
                     "Un seul thème, ou une liste de mots", "Donnez deux à quatre thèmes numérotés, chacun une phrase complète sur leur résultat."),
    "themes-us": ("Themes about you", "The themes talk about you more than about them. Start each one from their outcome.",
                  "Des thèmes centrés sur vous", "Les thèmes parlent plus de vous que d'eux. Partez chaque fois de leur résultat."),
    "themes-ok": ("Themes tied to their goals, with proof", "Each theme gives an evaluator something to score.",
                  "Des thèmes liés à leurs objectifs, avec preuve", "Chaque thème donne à l'évaluation quelque chose à noter."),
    "solution-stack": ("A technology list, not a solution", "%s. Say what you will build for them and how big it is: sites, users, dashboards.",
                       "Une liste de technologies, pas une solution", "%s. Dites ce que vous allez bâtir pour eux et sa taille : sites, utilisateurs, tableaux de bord."),
    "solution-number": ("The solution isn't sized", "How many sites, pages, users, integrations? Without a size, nobody can check the price.",
                        "Une solution sans envergure", "Combien de sites, de pages, d'utilisateurs, d'intégrations? Sans taille, personne ne peut vérifier le prix."),
    "solution-ok": ("A sized solution", "Concrete scope the evaluators can hold you to.", "Une solution chiffrée",
                    "Une portée concrète, à laquelle on peut vous tenir."),
    "approach-time": ("No timeline", "Give phases in weeks or months. 'Agile with sprints' tells them nothing about when they get value.",
                      "Aucun échéancier", "Donnez des phases en semaines ou en mois. « Agile avec des sprints » ne dit pas quand arrive la valeur."),
    "approach-gate": ("No gate", "Add a checkpoint the client can verify before the next phase starts: a measure, a date, a go or stop.",
                      "Aucun jalon", "Ajoutez un point de contrôle que le client peut vérifier avant la phase suivante : une mesure, une date, un go ou stop."),
    "approach-ok": ("Phased, with a gate", "Dated phases and a checkpoint the client controls.", "Des phases et un jalon",
                    "Des phases datées et un point de contrôle aux mains du client."),
    "team-names": ("Nobody is named", "Evaluators score people, not 'our experts'. Name the lead and the key roles.",
                   "Personne n'est nommé", "On évalue des personnes, pas « nos experts ». Nommez la ou le responsable et les rôles clés."),
    "team-proof": ("Names without a track record", "Give each lead one similar job they delivered, with its size.",
                   "Des noms sans réalisations", "Donnez pour chaque responsable un mandat semblable déjà livré, avec sa taille."),
    "team-ok": ("A named team with relevant work", "The people, and the proof they've done this before.",
                "Une équipe nommée et pertinente", "Les personnes, et la preuve qu'elles l'ont déjà fait."),
    "pricing-number": ("No price", "Price is scored. Give the number and the model, even as a fixed price with options.",
                       "Aucun prix", "Le prix est noté. Donnez le montant et le mode, même un forfait avec options."),
    "pricing-model": ("A number without a model", "Say how it's paid: fixed by milestone, a rate, a monthly fee with a cap.",
                      "Un montant sans mode", "Dites comment c'est payé : forfait par jalon, taux, frais mensuels plafonnés."),
    "pricing-ok": ("A clear price", "Amount and payment model, easy to score.", "Un prix clair", "Montant et mode de paiement, faciles à noter."),
    "assume-vague": ("Assumptions that protect nobody", "'%s' gives you no ground if things slip. Name what you need, from whom and by when.",
                     "Des hypothèses qui ne protègent personne", "« %s » ne vous protège pas en cas de retard. Nommez ce qu'il vous faut, de qui et pour quand."),
    "assume-specific": ("Assumptions without dates", "Each assumption needs a date or a number, or it can't be checked.",
                        "Des hypothèses sans dates", "Chaque hypothèse a besoin d'une date ou d'un chiffre, sinon elle ne se vérifie pas."),
    "assume-exclude": ("No exclusions", "Say what is not included and what happens if an assumption fails. It becomes a change request, not a dispute.",
                       "Aucune exclusion", "Dites ce qui n'est pas inclus et ce qui arrive si une hypothèse tombe. Ça devient une demande de changement, pas un litige."),
    "assume-ok": ("Assumptions and exclusions explicit", "Dated, checkable, and clear about what is out.",
                  "Hypothèses et exclusions explicites", "Datées, vérifiables et claires sur ce qui est exclu."),
    # executive one-pager
    "answer-context": ("Context before the answer", "It opens with background. Put the recommendation in the first sentence; the context goes underneath.",
                       "Le contexte avant la réponse", "Ça commence par le contexte. Mettez la recommandation dans la première phrase; le contexte vient en dessous."),
    "answer-none": ("No answer up front", "The first field should say what to do, with the number that justifies it. This reads like a mood.",
                    "Aucune réponse au début", "Le premier champ doit dire quoi faire, avec le chiffre qui le justifie. Ici, on lit une impression."),
    "answer-number": ("An answer with no number", "Add the one number that carries the decision: the saving, the cost, the months.",
                      "Une réponse sans chiffre", "Ajoutez le chiffre qui porte la décision : l'économie, le coût, les mois."),
    "answer-long": ("The answer runs long", "%d words. One or two sentences; the reasons go below.",
                    "Une réponse trop longue", "%d mots. Une ou deux phrases; les raisons viennent ensuite."),
    "answer-ok": ("Answer first", "The reader knows what to decide before reading anything else.",
                  "La réponse d'abord", "On sait quoi décider avant de lire le reste."),
    "context-number": ("Context without facts", "Give the dates, volumes or amounts that make the answer believable.",
                       "Un contexte sans faits", "Donnez les dates, volumes ou montants qui rendent la réponse crédible."),
    "context-long": ("Context runs long", "%d words. Keep only what the reader needs to trust the answer.",
                     "Un contexte trop long", "%d mots. Gardez seulement ce qu'il faut pour croire la réponse."),
    "context-ok": ("Factual context", "Short, dated and in numbers.", "Un contexte factuel", "Court, daté et chiffré."),
    "reco-option": ("Which option?", "Name the option you recommend (A, B or C) so it links to the numbers.",
                    "Quelle option?", "Nommez l'option recommandée (A, B ou C) pour la relier aux chiffres."),
    "reco-owner": ("No owner", "Who carries it after the yes? Name a person, not a department.",
                   "Aucun responsable", "Qui porte le dossier après le oui? Nommez une personne, pas un service."),
    "reco-ok": ("A recommendation with an owner", "One option, one person accountable.", "Une recommandation avec responsable",
                "Une option, une personne imputable."),
    "numbers-number": ("No numbers in 'The numbers'", "Cost, saving and payback in months: the arithmetic the reader can redo.",
                       "Aucun chiffre dans « Les chiffres »", "Coût, économie et récupération en mois : le calcul que la personne peut refaire."),
    "numbers-thin": ("Too few numbers", "Show the arithmetic: the cost, the saving per year and the payback in months.",
                     "Trop peu de chiffres", "Montrez le calcul : le coût, l'économie annuelle et la récupération en mois."),
    "numbers-ok": ("The arithmetic is there", "Costs, savings and timing a CFO can check in two minutes.",
                   "Le calcul est là", "Coûts, économies et échéances qu'un chef des finances vérifie en deux minutes."),
    "decision-vague": ("No decision asked for", "'%s' isn't a decision. Write the exact decision: approve option C and $1.4M.",
                       "Aucune décision demandée", "« %s » n'est pas une décision. Écrivez la décision exacte : approuver l'option C et 1,4 M$."),
    "decision-verb": ("No decision asked for", "Say what the reader must approve, choose or stop.",
                      "Aucune décision demandée", "Dites ce que la personne doit approuver, choisir ou arrêter."),
    "decision-date": ("No date on the decision", "By which date or meeting? Without it, the one-pager joins the pile.",
                      "Aucune date pour la décision", "Pour quelle date ou quelle rencontre? Sans ça, la note rejoint la pile."),
    "decision-ok": ("A dated decision", "The reader knows what to approve and when.", "Une décision datée",
                    "On sait quoi approuver et pour quand."),
    # workshop agenda
    "obj-fuzzy": ("The objective is a topic, not a result", "'%s' can never be finished. Write the decision the session will make.",
                  "L'objectif est un sujet, pas un résultat", "« %s » ne peut jamais être terminé. Écrivez la décision que la séance va prendre."),
    "obj-decide": ("No decision in the objective", "Start with a verb the group can complete: decide, choose, rank, agree.",
                   "Aucune décision dans l'objectif", "Commencez par un verbe que le groupe peut accomplir : décider, choisir, classer, convenir."),
    "obj-ok": ("An objective you can finish", "The room will know when it's done.", "Un objectif atteignable",
               "Le groupe saura quand c'est terminé."),
    "out-feelings": ("Outcomes are feelings", "%s can't be handed to anyone. List decisions and artefacts: a ranked list, a signed baseline, named owners.",
                     "Des résultats qui sont des émotions", "%s, ça ne se remet à personne. Listez des décisions et des livrables : une liste classée, une base de référence signée, des responsables nommés."),
    "out-none": ("No artefacts", "What will exist at the end that didn't exist at the start? Name the decisions and documents.",
                 "Aucun livrable", "Qu'est-ce qui existera à la fin et qui n'existait pas au début? Nommez les décisions et les documents."),
    "out-one": ("A single outcome", "Add the second thing the session must produce, often the owners or the next date.",
                "Un seul résultat", "Ajoutez la deuxième chose que la séance doit produire, souvent les responsables ou la prochaine date."),
    "out-ok": ("Outcomes you can hand over", "Decisions and artefacts, not feelings.", "Des résultats concrets",
               "Des décisions et des livrables, pas des impressions."),
    "att-vague": ("Who exactly?", "'%s' could be anyone. Name the people or roles, and who decides.",
                  "Qui, exactement?", "« %s » peut désigner n'importe qui. Nommez les personnes ou les rôles, et qui décide."),
    "att-decider": ("Nobody decides", "Say who makes the call if the room doesn't agree.",
                    "Personne ne décide", "Dites qui tranche si le groupe ne s'entend pas."),
    "att-big": ("A crowd, not a workshop", "%d people. Above about 12, few speak; split the group or invite fewer.",
                "Une foule, pas un atelier", "%d personnes. Au-delà d'environ 12, peu de gens parlent; divisez le groupe ou invitez moins de monde."),
    "att-ok": ("The right people, and a decider", "Named roles and someone who makes the call.",
               "Les bonnes personnes, et quelqu'un qui décide", "Des rôles nommés et une personne qui tranche."),
    "pre-none": ("No prework", "People will spend the first hour reading. Send the data or the shortlist ahead.",
                 "Aucune préparation", "Les gens passeront la première heure à lire. Envoyez les données ou la liste à l'avance."),
    "pre-date": ("Prework with no date", "Who sends it and by when? Prework that arrives the night before isn't read.",
                 "Une préparation sans date", "Qui l'envoie et pour quand? Une préparation reçue la veille n'est pas lue."),
    "pre-ok": ("Prework sent ahead, with a date", "People arrive ready to decide.", "Préparation envoyée à l'avance, datée",
               "Les gens arrivent prêts à décider."),
    "blocks-none": ("Blocks without time boxes", "Give each block a start and end time ('9:00 to 9:20') so you can see whether the plan fits.",
                    "Des blocs sans heures", "Donnez à chaque bloc une heure de début et de fin (« 9 h à 9 h 20 ») pour voir si le plan entre dans le temps."),
    "blocks-gap": ("The times don't add up", "%s. Each block should start when the previous one ends.",
                   "Les heures ne s'enchaînent pas", "%s. Chaque bloc devrait commencer quand le précédent se termine."),
    "blocks-back": ("A block ends before it starts", "%s. Check the clock times.", "Un bloc finit avant de commencer",
                    "%s. Vérifiez les heures."),
    "blocks-few": ("Too few blocks", "Break the session into at least three steps: open, work, decide.",
                   "Trop peu de blocs", "Divisez la séance en au moins trois étapes : ouvrir, travailler, décider."),
    "blocks-long": ("A block over an hour", "The longest runs %d minutes. Split it, or attention goes.",
                    "Un bloc de plus d'une heure", "Le plus long dure %d minutes. Divisez-le, sinon l'attention tombe."),
    "blocks-break": ("No break", "%d minutes without a break. Add one around the middle.",
                     "Aucune pause", "%d minutes sans pause. Ajoutez-en une vers le milieu."),
    "blocks-readback": ("No time to confirm decisions", "End with a block that reads the decisions and owners back to the room.",
                        "Pas de temps pour confirmer les décisions", "Terminez par un bloc qui relit les décisions et les responsables devant le groupe."),
    "blocks-ok": ("Time-boxed and adding up", "%s: %d blocks, %d minutes, no gaps.", "Minuté et cohérent",
                  "%s : %d blocs, %d minutes, sans trou."),
    "blocks-ok-dur": ("Time-boxed", "%d blocks, %d minutes in all.", "Minuté", "%d blocs, %d minutes au total."),
    "roles-names": ("Roles without names", "Put a name next to each role; 'our team' means nobody in particular.",
                    "Des rôles sans noms", "Mettez un nom à côté de chaque rôle; « notre équipe », c'est personne en particulier."),
    "roles-facil": ("No facilitator", "Name who runs the room. Without one, the most senior person does, and the rest go quiet.",
                    "Personne n'anime", "Nommez la personne qui anime. Sinon, la plus haut placée le fait et les autres se taisent."),
    "roles-notes": ("Nobody writes the decisions down", "Name a note-taker who keeps the decision log.",
                    "Personne ne note les décisions", "Nommez quelqu'un qui tient le registre des décisions."),
    "roles-decider": ("No decision owner", "Say who decides if the room splits, before the debate starts.",
                      "Personne pour trancher", "Dites qui tranche si le groupe se divise, avant que le débat commence."),
    "roles-ok": ("Roles set", "Facilitator, note-taker and decision owner are named.", "Rôles établis",
                 "Animation, prise de notes et décision sont attribuées."),
    "follow-date": ("Follow-up with no date", "Say what is sent, by whom and by when: 'decision log by 5 p.m. the same day'.",
                    "Un suivi sans date", "Dites ce qui est envoyé, par qui et pour quand : « registre des décisions envoyé avant 17 h le jour même »."),
    "follow-vague": ("A follow-up that promises nothing", "'%s' is not a step. Name the document and the date.",
                     "Un suivi qui ne promet rien", "« %s » n'est pas une étape. Nommez le document et la date."),
    "follow-ok": ("Dated follow-up", "What goes out after, and when.", "Un suivi daté", "Ce qui part ensuite, et quand."),
}


# ------------------------------------------------------------------------------------------- text helpers
def _s(v, limit):
    s = "" if v is None else str(v)
    s = s.replace("\r\n", "\n").strip()
    return s[:limit]


def _norm(text):
    """Lower case, accents folded, everything but a-z 0-9 % $ to spaces, padded: "L'équipe à 15 %" -> ' l equipe a 15 % '."""
    out = []
    for ch in (text or "").lower():
        for c in FOLD.get(ch, ch):
            if ("a" <= c <= "z") or ("0" <= c <= "9") or c == "%" or c == "$":
                out.append(c)
            else:
                out.append(" ")
    return " " + " ".join("".join(out).split()) + " "


def _words(text):
    return _norm(text).split()


def _key(phrase):
    return " " + _norm(phrase).strip() + " "


def _has_phrase(norm, phrases):
    """The phrases found (whole words) in a padded _norm text, in list order, no repeats."""
    found = []
    for ph in phrases:
        k = _key(ph)
        if k.strip() and k in norm and ph not in found:
            found.append(ph)
    return found


def _has_stem(words, stems):
    for w in words:
        for st in stems:
            if w.startswith(st):
                return True
    return False


def _has_digit(text):
    for ch in text or "":
        if "0" <= ch <= "9":
            return True
    return False


def _count_numbers(text):
    """How many separate numbers: '1.9 million calls at 7.5 minutes' -> 2."""
    n, prev = 0, False
    for ch in (text or "") + " ":
        is_d = "0" <= ch <= "9"
        if is_d and not prev:
            n += 1
        prev = is_d or (prev and ch in ".,")
    return n


def _has_money(text):
    t = text or ""
    return "$" in t or "€" in t or bool(_has_phrase(_norm(t), ["dollar", "dollars", "CAD", "USD", "EUR"]))


def _has_date(text):
    """A calendar date, weekday, 'week 6', 'end of day', '5 p.m.', a year or 3/15: something you can hold someone to."""
    w = _words(text)
    norm = " " + " ".join(w) + " "
    if _has_phrase(norm, DAY_PHRASES):
        return True
    for i in range(len(w)):
        x = w[i]
        prev_d = i > 0 and w[i - 1].isdigit()
        next_d = i + 1 < len(w) and w[i + 1].isdigit()
        if x in WEEKDAYS or x in QUARTERS:
            return True
        if x in MONTHS and (next_d or (prev_d and x != "may")):
            return True
        if x in MONTHS and x != "may" and i > 0 and w[i - 1] in ("en", "in", "by", "before", "avant", "ici", "mi", "fin",
                                                                  "early", "late", "end", "debut", "of", "de", "d"):
            return True
        if x.isdigit() and i + 1 < len(w) and w[i + 1] in ("hours", "hour", "heures", "heure", "days", "jours", "h") and \
                i > 0 and w[i - 1] in ("en", "within", "dans", "sous", "under", "in"):
            return True
        if x in UNIT_NEXT and next_d:
            return True
        if x.isdigit() and i + 1 < len(w) and w[i + 1] in ("h", "pm", "am", "p") and i > 0 and \
                w[i - 1] in ("by", "at", "before", "until", "avant", "a", "ici", "vers", "pour"):
            return True
        if x.isdigit() and len(x) == 4 and x.startswith("20"):
            return True
    raw = text or ""
    for i in range(1, len(raw) - 1):
        if raw[i] == "/" and "0" <= raw[i - 1] <= "9" and "0" <= raw[i + 1] <= "9":
            return True
    return False


def _strip_word(tok):
    return tok.strip(".,;:!?()[]\"'«»“”’")


def _is_name_word(tok):
    if len(tok) < 2 or tok[0] == tok[0].lower():  # not isupper(): Skulpt's is ASCII-only, and names can start with É
        return False
    for ch in tok[1:]:
        if ch != ch.upper():
            return True
    return False


def _has_person(text):
    """A 'First Last' pair anywhere: two capitalised words that aren't months, weekdays or sentence openers."""
    toks = []
    for t in (text or "").replace("/", " ").replace("(", " ").split():
        toks.append(_strip_word(t))
    for i in range(len(toks) - 1):
        a, b = toks[i], toks[i + 1]
        if not (_is_name_word(a) and _is_name_word(b)):
            continue
        fa, fb = _norm(a).strip(), _norm(b).strip()
        if fa in NOT_NAMES or fa in MONTHS or fa in WEEKDAYS or fb in MONTHS or fb in WEEKDAYS:
            continue
        return True
    return False


def _has_owner(text):
    return _has_person(text) or bool(_has_phrase(_norm(text), OWNER_WORDS))


def _sentences(text):
    out, cur = [], []
    for ch in (text or "").replace("\n", " . "):
        if ch in ".!?;":
            s = "".join(cur).strip()
            if _words(s) and not (len(_words(s)) == 1 and _words(s)[0].isdigit()):
                out.append(s)
            cur = []
        else:
            cur.append(ch)
    s = "".join(cur).strip()
    if _words(s):
        out.append(s)
    return out


def _list_markers(text):
    """How many '1. ' / '2) ' style markers."""
    raw = " " + (text or "").replace("\n", " ") + " "
    m = 0
    for d in "123456":
        if (" " + d + ". ") in raw or (" " + d + ") ") in raw or (" " + d + " : ") in raw or (" " + d + ": ") in raw:
            m += 1
    return m


def _option_count(text):
    """Options written as 'A: ...', 'B) ...', 'Option 2', '1. ...', or one per line / comma / semicolon / 'or'."""
    raw = " " + (text or "").replace("\n", " ") + " "
    n = 0
    for letter in "ABCDE":
        for mark in (" " + letter + ":", " " + letter + " :", " " + letter + ")", " " + letter + ".", "ption " + letter,
                     "cénario " + letter, "cenario " + letter):
            if mark in raw:
                n += 1
                break
    if n >= 2:
        return n
    m = _list_markers(text)
    if m >= 2:
        return m
    parts = 0
    for line in (text or "").replace(";", "\n").replace(",", "\n").replace(" or ", "\n").replace(" ou ", "\n").split("\n"):
        if _words(line):
            parts += 1
    return max(n, m, parts)


def _quoted(items, n, lang):
    shown = []
    for x in items[:n]:
        shown.append("« " + x + " »" if lang == "fr" else "'" + x + "'")
    if len(shown) <= 1:
        return "".join(shown)
    return ", ".join(shown[:-1]) + (" et " if lang == "fr" else " and ") + shown[-1]


def _first_words(text, n):
    w = (text or "").strip().split()
    s = " ".join(w[:n]).rstrip(".,;:")
    return s + ("..." if len(w) > n else "")


def _first_period_months(words):
    """The first 'N months' / 'N to M months' / 'N years' in words, in months; None if there isn't one."""
    for i in range(len(words)):
        if not words[i].isdigit():
            continue
        j = i + 1
        if j + 1 < len(words) and words[j] in ("to", "a", "or", "ou") and words[j + 1].isdigit():
            j += 2
        if j < len(words) and words[j] in MONTH_UNITS:
            return int(words[i])
        if j < len(words) and words[j] in YEAR_UNITS:
            return int(words[i]) * 12
    return None


# ------------------------------------------------------------------------------------------- docs
def _fields(kind):
    return FIELDS.get(kind) or FIELDS["case"]


def field_keys(kind):
    out = []
    for f in _fields(kind):
        out.append(f[0])
    return out


def fields(kind, lang="en"):
    i = 1 if lang == "fr" else 0
    out = []
    for key, size, label, hint in _fields(kind):
        out.append({"key": key, "size": size, "label": label[i], "hint": hint[i]})
    return out


def kind_title(kind, lang="en"):
    t = KIND_TITLE.get(kind) or KIND_TITLE["case"]
    return t[1] if lang == "fr" else t[0]


def kind_blurb(kind, lang="en"):
    t = KIND_BLURB.get(kind) or KIND_BLURB["case"]
    return t[1] if lang == "fr" else t[0]


def blank(kind):
    out = {}
    for key in field_keys(kind):
        out[key] = ""
    return out


def clean(kind, doc):
    doc = doc if isinstance(doc, dict) else {}
    out = {}
    for key in field_keys(kind):
        out[key] = _s(doc.get(key), FIELD_MAX)
    return out


def _label(kind, field, lang):
    for key, _size, label, _hint in _fields(kind):
        if key == field:
            return label[1] if lang == "fr" else label[0]
    return "Tout le document" if lang == "fr" else "Whole document"


class _Pen:
    """The notes of one grading run."""

    def __init__(self, kind, doc, lang):
        self.kind, self.doc, self.lang = kind, doc, lang
        self.notes = []

    def t(self, field):
        return self.doc.get(field) or ""

    def note(self, nid, level, field, args=(), why=None, module=None):
        m = MSG[nid]
        fr = self.lang == "fr"
        text = m[3] if fr else m[1]
        if args:
            text = text % args
        w = WHY.get(why) if why else None
        src = SRC[w[2]] if w else None
        mod = MODULE.get(module or self.kind)
        if mod and fr:
            mod = "fr-" + mod
        self.notes.append({
            "id": (nid + "-" + field) if nid == "field-empty" else nid,
            "level": level, "field": field, "field_label": _label(self.kind, field, self.lang),
            "title": m[2] if fr else m[0], "text": text,
            "why": (w[1] if fr else w[0]) if w else "",
            "source": {"label": src["label"][1 if fr else 0], "url": src["url"]} if src else None,
            "module": None if level == "good" else mod,
        })


# ------------------------------------------------------------------------------------------- shared rules
def _filled(pen):
    """A fix for every empty field; returns the keys that have text."""
    have = []
    for key in field_keys(pen.kind):
        if _words(pen.t(key)):
            have.append(key)
        else:
            pen.note("field-empty", "fix", key, (_label(pen.kind, key, pen.lang),), "pyramid")
    return have


def _plain(pen):
    """Placeholders, buzzwords (both languages), claims that need a number, overclaims, Québec anglicisms."""
    fr = pen.lang == "fr"
    allnorm = ""
    ph_fields = []
    proofless = []
    for key in field_keys(pen.kind):
        txt = pen.t(key)
        nt = _norm(txt)
        allnorm += nt
        if _has_phrase(nt, PLACEHOLDER):
            ph_fields.append(_label(pen.kind, key, pen.lang))
        if not _has_digit(txt):
            for p in _has_phrase(nt, PROOF_EN + PROOF_FR):
                if p not in proofless:
                    proofless.append(p)
    if ph_fields:
        pen.note("placeholder", "fix", "", (_quoted(ph_fields, 3, pen.lang),), "baseline" if pen.kind == "case" else "plain")
    buzz = _has_phrase(allnorm, BUZZ_EN + BUZZ_FR)
    if len(buzz) >= 3:
        pen.note("buzz-many", "fix", "", (len(buzz), _quoted(buzz, 4, pen.lang)), "plain")
    elif buzz:
        pen.note("buzz-few", "improve", "", (_quoted(buzz, 4, pen.lang),), "plain")
    if proofless:
        pen.note("proof-word", "improve", "", (_quoted(proofless, 3, pen.lang),), "plain")
    over = _has_phrase(allnorm, OVERCLAIM)
    if over:
        pen.note("overclaim", "improve", "", (_quoted(over, 2, pen.lang),), "plain")
    if fr:
        found = []
        for ang, good in ANGLI:
            if _key(ang) in allnorm:
                found.append("%s (%s)" % (ang, good))
        if found:
            pen.note("angli", "improve", "", (", ".join(found[:4]),), "oqlf")
    if not buzz and not proofless and not over and not ph_fields:
        pen.note("plain-ok", "good", "", (), "plain")


def _risks(pen, field):
    txt = pen.t(field)
    w = _words(txt)
    if not w:
        return
    deny = _has_phrase(_norm(txt), DENY_RISK)
    mitig = _has_stem(w, MITIGATE) or ("(" in txt and len(w) >= 8)
    if deny and not mitig:
        pen.note("risks-deny", "fix", field, (_first_words(txt, 6),), "risk")
    elif not mitig:
        pen.note("risks-mitigation", "fix", field, (), "risk")
    elif len(w) < 8:
        pen.note("risks-thin", "improve", field, (), "risk")
    else:
        pen.note("risks-ok", "good", field, (), "risk")


def _decision(pen, field, prefix):
    """The ask (case) or the decision (one-pager): a decision verb and a date; the ask also an owner and an amount."""
    txt = pen.t(field)
    w = _words(txt)
    if not w:
        return
    norm = _norm(txt)
    vague = _has_phrase(norm, NON_ASK)
    verb = _has_stem(w, DECIDE_STEMS) or bool(_has_phrase(norm, DECIDE_WORDS))
    bad = 0
    if vague and not verb:
        pen.note(prefix + "-vague", "fix", field, (_first_words(txt, 6),), "decide")
        bad += 1
    elif not verb:
        pen.note("ask-decision" if prefix == "ask" else "decision-verb", "fix", field, (), "decide")
        bad += 1
    if not _has_date(txt):
        pen.note(prefix + "-date", "fix", field, (), "decide")
        bad += 1
    if prefix == "ask":
        if not _has_owner(txt):
            pen.note("ask-owner", "improve", field, (), "decide")
            bad += 1
        if not _has_digit(txt):
            pen.note("ask-amount", "improve", field, (), "money", "money")
            bad += 1
    if not bad:
        pen.note(prefix + "-ok", "good", field, (), "decide")


def _options(pen, field, need_price):
    o = pen.t(field)
    bad = False
    if _option_count(o) < 2:
        pen.note("options-one", "fix", field, (), "donothing")
        bad = True
    if not _has_phrase(_norm(o), DO_NOTHING):
        pen.note("options-nothing", "fix", field, (), "donothing")
        bad = True
    if need_price and not _has_digit(o):
        pen.note("options-price", "improve", field, (), "money")
        bad = True
    if not bad:
        pen.note("options-ok", "good", field, (), "donothing")


# ------------------------------------------------------------------------------------------- business case
def _case(pen, have):
    if "headline" in have:
        h = pen.t("headline")
        hn = len(_words(h))
        if hn > 35:
            pen.note("headline-long", "improve", "headline", (hn,), "pyramid", "onepager")
        if not _has_digit(h):
            pen.note("headline-number", "fix", "headline", (), "pyramid", "onepager")
        elif hn <= 35:
            pen.note("headline-ok", "good", "headline", (), "pyramid")
    if "baseline" in have:
        n = _count_numbers(pen.t("baseline"))
        if n == 0:
            pen.note("baseline-number", "fix", "baseline", (), "baseline")
        elif n < 2:
            pen.note("baseline-thin", "improve", "baseline", (), "baseline")
        else:
            pen.note("baseline-ok", "good", "baseline", (), "baseline")
    if "options" in have:
        _options(pen, "options", False)
    if "costs" in have:
        c = pen.t("costs")
        cn = _norm(c)
        if not _has_digit(c):
            pen.note("costs-number", "fix", "costs", (), "money", "money")
        elif not (_has_stem(_words(c), ONE_TIME_STEMS) or _has_phrase(cn, ONE_TIME)) or not _has_phrase(cn, RECURRING):
            pen.note("costs-split", "improve", "costs", (), "money", "money")
        else:
            pen.note("costs-ok", "good", "costs", (), "money")
    if "benefits" in have:
        b = pen.t("benefits")
        if not _has_digit(b):
            pen.note("benefits-number", "fix", "benefits", (), "money")
        else:
            ok = True
            if not _has_money(b):
                pen.note("benefits-money", "improve", "benefits", (), "money")
                ok = False
            if not _has_phrase(_norm(b) + _norm(pen.t("payback")) + _norm(pen.t("risks")), RISKADJ):
                pen.note("benefits-adjust", "improve", "benefits", (), "riskadj")
                ok = False
            if ok:
                pen.note("benefits-ok", "good", "benefits", (), "riskadj")
    if "payback" in have:
        p = pen.t("payback")
        npv = _has_phrase(_norm(p) + _norm(pen.t("benefits")) + _norm(pen.t("costs")), NPV_WORDS)
        if not _has_digit(p):
            pen.note("payback-number", "fix", "payback", (), "money", "money")
        elif not _has_phrase(_norm(p), MONTH_UNITS):
            pen.note("payback-unit", "improve", "payback", (), "money", "money")
        else:
            months = _first_period_months(_words(p))
            if months is not None and months > 24 and not npv:
                pen.note("payback-npv", "improve", "payback", (), "money", "money")
            else:
                pen.note("payback-ok", "good", "payback", (), "money")
        if npv:
            pen.note("npv-ok", "good", "payback", (), "money")
    _risks(pen, "risks")
    _decision(pen, "ask", "ask")


# ------------------------------------------------------------------------------------------- RFP response
def _rfp(pen, have):
    if "understanding" in have:
        u = pen.t("understanding")
        if len(_words(u)) < 12:
            pen.note("under-short", "fix", "understanding", (), "themes")
        elif not _has_digit(u):
            pen.note("under-number", "improve", "understanding", (), "themes")
        else:
            pen.note("under-ok", "good", "understanding", (), "themes")
    if "win_themes" in have:
        t = pen.t("win_themes")
        tw = _words(t)
        tn = _norm(t)
        generic = _has_phrase(tn, GENERIC_THEMES)
        count = max(_list_markers(t), len(_sentences(t)))
        bad = False
        if generic and len(tw) < 25:
            pen.note("themes-generic", "fix", "win_themes", (_quoted(generic, 3, pen.lang),), "themes")
            bad = True
        elif count < 2 or len(tw) < 12:
            pen.note("themes-count", "fix", "win_themes", (), "themes")
            bad = True
        if not bad and _count_numbers(t) <= _list_markers(t) and not _has_phrase(tn, PROOF_THEME):
            pen.note("themes-proof", "improve", "win_themes", (), "themes")
            bad = True
        we = len(_has_phrase(tn, ["we", "our", "us", "nous", "notre", "nos"]))
        you = len(_has_phrase(tn, ["you", "your", "their", "they", "them", "vous", "votre", "vos", "leur", "leurs", "ils", "elles"]))
        if not bad and we > you + 1:
            pen.note("themes-us", "improve", "win_themes", (), "themes")
            bad = True
        if not bad:
            pen.note("themes-ok", "good", "win_themes", (), "themes")
    if "solution" in have:
        s = pen.t("solution")
        stack = _has_phrase(_norm(s), TECH_STACK)
        if len(stack) >= 3 and not _has_digit(s):
            pen.note("solution-stack", "fix", "solution", (_quoted(stack, 4, pen.lang),), "plain", "blueprint")
        elif not _has_digit(s):
            pen.note("solution-number", "improve", "solution", (), "scope", "blueprint")
        else:
            pen.note("solution-ok", "good", "solution", (), "scope")
    if "approach" in have:
        a = pen.t("approach")
        if not (_has_digit(a) and _has_phrase(_norm(a), TIME_UNITS)):
            pen.note("approach-time", "fix", "approach", (), "scope", "blueprint")
        elif not _has_phrase(_norm(a), GATE):
            pen.note("approach-gate", "improve", "approach", (), "scope", "blueprint")
        else:
            pen.note("approach-ok", "good", "approach", (), "scope")
    if "team" in have:
        tm = pen.t("team")
        if not _has_person(tm):
            pen.note("team-names", "fix", "team", (), "themes")
        elif not (_has_stem(_words(tm), PROOF_WORDS) or _has_digit(tm)):
            pen.note("team-proof", "improve", "team", (), "themes")
        else:
            pen.note("team-ok", "good", "team", (), "themes")
    if "pricing" in have:
        p = pen.t("pricing")
        if not _has_digit(p):
            pen.note("pricing-number", "fix", "pricing", (), "scope", "blueprint")
        elif not _has_phrase(_norm(p), PRICE_MODEL):
            pen.note("pricing-model", "improve", "pricing", (), "scope", "blueprint")
        else:
            pen.note("pricing-ok", "good", "pricing", (), "scope")
    if "assumptions" in have:
        a = pen.t("assumptions")
        an = _norm(a)
        bad = False
        if not (_has_digit(a) or _has_date(a)):
            if _has_phrase(an, VAGUE_ASSUME):
                pen.note("assume-vague", "fix", "assumptions", (_first_words(a, 7),), "scope")
            else:
                pen.note("assume-specific", "fix", "assumptions", (), "scope")
            bad = True
        if not (_has_phrase(an, EXCLUDE) or _has_stem(_words(a), EXCLUDE_STEMS)):
            pen.note("assume-exclude", "improve", "assumptions", (), "scope")
            bad = True
        if not bad:
            pen.note("assume-ok", "good", "assumptions", (), "scope")


# ------------------------------------------------------------------------------------------- executive one-pager
def _onepager(pen, have):
    if "answer" in have:
        a = pen.t("answer")
        aw = _words(a)
        verb = _has_stem(aw[:14], ACTION_VERBS)
        bad = False
        if _has_phrase(" " + " ".join(aw[:8]) + " ", CONTEXT_FIRST):
            pen.note("answer-context", "fix", "answer", (), "pyramid")
            bad = True
        elif not verb and not _has_digit(a):
            pen.note("answer-none", "fix", "answer", (), "pyramid")
            bad = True
        elif not _has_digit(a):
            pen.note("answer-number", "improve", "answer", (), "pyramid")
            bad = True
        if len(aw) > 45:
            pen.note("answer-long", "improve", "answer", (len(aw),), "pyramid")
            bad = True
        if not bad:
            pen.note("answer-ok", "good", "answer", (), "pyramid")
    if "context" in have:
        c = pen.t("context")
        cw = _words(c)
        if not _has_digit(c):
            pen.note("context-number", "improve", "context", (), "pyramid")
        elif len(cw) > 90:
            pen.note("context-long", "improve", "context", (len(cw),), "pyramid")
        else:
            pen.note("context-ok", "good", "context", (), "pyramid")
    if "options" in have:
        _options(pen, "options", True)
    if "recommendation" in have:
        r = pen.t("recommendation")
        letter = False
        for tok in r.replace(".", " ").replace(",", " ").replace(":", " ").split():
            if tok in ("A", "B", "C", "D"):
                letter = True
        bad = False
        if not _has_owner(r + " " + pen.t("decision")):
            pen.note("reco-owner", "fix", "recommendation", (), "decide")
            bad = True
        if not (letter or _has_phrase(_norm(r), OPTION_REF)):
            pen.note("reco-option", "improve", "recommendation", (), "pyramid")
            bad = True
        if not bad:
            pen.note("reco-ok", "good", "recommendation", (), "decide")
    if "numbers" in have:
        n = _count_numbers(pen.t("numbers"))
        if n == 0:
            pen.note("numbers-number", "fix", "numbers", (), "money", "money")
        elif n < 3:
            pen.note("numbers-thin", "improve", "numbers", (), "money", "money")
        else:
            pen.note("numbers-ok", "good", "numbers", (), "money")
    _risks(pen, "risks")
    _decision(pen, "decision", "decision")


# ------------------------------------------------------------------------------------------- workshop agenda
def _clock_times(text):
    """[[minutes, start, end]] for '9:00', '9h15', '9 h 15', '14 h', '1:30 p.m.' in order of appearance."""
    s = (text or "").lower()
    out = []
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if not ("0" <= ch <= "9") or (i > 0 and (("0" <= s[i - 1] <= "9") or s[i - 1] in ":.,$")):
            i += 1
            continue
        j = i
        while j < n and "0" <= s[j] <= "9":
            j += 1
        if j - i > 2:  # 3+ digits: not an hour
            i = j
            continue
        hour = int(s[i:j])
        minute, end = None, j
        if j < n and s[j] == ":" and s[j + 1:j + 3].isdigit():
            minute, end = int(s[j + 1:j + 3]), j + 3
        else:
            k = j
            while k < n and s[k] == " ":
                k += 1
            if k < n and s[k] == "h" and (k + 1 >= n or not s[k + 1].isalpha()):
                k2 = k + 1
                while k2 < n and s[k2] == " ":
                    k2 += 1
                if s[k2:k2 + 2].isdigit() and (k2 + 2 >= n or not ("0" <= s[k2 + 2] <= "9")):
                    minute, end = int(s[k2:k2 + 2]), k2 + 2
                else:
                    minute, end = 0, k + 1
        if minute is None or hour > 23 or minute > 59:
            i = j
            continue
        k = end
        while k < n and s[k] == " ":
            k += 1
        tail = s[k:k + 4]
        if tail.startswith("p.m") or tail.startswith("pm"):
            if hour < 12:
                hour += 12
            end = k + (4 if tail.startswith("p.m.") else 3 if tail.startswith("p.m") else 2)
        elif tail.startswith("a.m") or tail.startswith("am"):
            if hour == 12:
                hour = 0
            end = k + (4 if tail.startswith("a.m.") else 3 if tail.startswith("a.m") else 2)
        out.append([hour * 60 + minute, i, end])
        i = end
    prev = None
    for t in out:  # afternoon written without p.m.: '12:30 to 1:00' -> 13:00
        if prev is not None and t[0] + 6 * 60 <= prev and t[0] < 12 * 60:
            t[0] += 12 * 60
        prev = t[0]
    return out


def _fmt_clock(m, lang):
    h, mm = (m // 60) % 24, m % 60
    if lang == "fr":
        return ("%d h %02d" % (h, mm)) if mm else ("%d h" % h)
    return "%d:%02d" % (h, mm)


def _blocks(text):
    """(ranges [(start, end)], single start times, durations '20 min') from the blocks field."""
    times = _clock_times(text)
    s = (text or "").lower()
    ranges, singles = [], []
    k = 0
    while k < len(times):
        if k + 1 < len(times):
            between = s[times[k][2]:times[k + 1][1]].strip()
            if between in ("-", "–", "—") or _norm(between).strip() in SEP_RANGE:
                ranges.append((times[k][0], times[k + 1][0]))
                k += 2
                continue
        singles.append(times[k][0])
        k += 1
    w = _words(text)
    durs = []
    for i in range(len(w) - 1):
        if w[i].isdigit() and w[i + 1] in ("min", "mins", "minute", "minutes"):
            durs.append(int(w[i]))
    return ranges, singles, durs


def _agenda_blocks(pen):
    lang = pen.lang
    to = " à " if lang == "fr" else " to "
    ranges, singles, durs = _blocks(pen.t("blocks"))
    bn = _norm(pen.t("blocks"))
    times = _clock_times(pen.t("blocks"))
    if times:
        last = _norm(pen.t("blocks")[times[-1][2]:])
    else:
        sents = _sentences(pen.t("blocks"))
        last = _norm(sents[-1] if sents else "")
    if not ranges and len(singles) < 2 and not durs:
        pen.note("blocks-none", "fix", "blocks", (), "timebox")
        return
    bad = False
    lengths = []
    span = ""
    if ranges:
        for i in range(len(ranges)):
            st, en = ranges[i]
            if en <= st:
                pen.note("blocks-back", "fix", "blocks", (_fmt_clock(st, lang) + to + _fmt_clock(en, lang),), "timebox")
                bad = True
                break
            lengths.append(en - st)
            if i + 1 < len(ranges) and ranges[i + 1][0] != en:
                nxt = _fmt_clock(ranges[i + 1][0], lang)
                if lang == "fr":
                    detail = "Un bloc finit à %s et le suivant commence à %s" % (_fmt_clock(en, lang), nxt)
                else:
                    detail = "One block ends at %s and the next starts at %s" % (_fmt_clock(en, lang), nxt)
                pen.note("blocks-gap", "fix", "blocks", (detail,), "timebox")
                bad = True
                break
        count = len(ranges)
        total = ranges[-1][1] - ranges[0][0]
        span = _fmt_clock(ranges[0][0], lang) + to + _fmt_clock(ranges[-1][1], lang)
    elif len(singles) >= 2:
        for i in range(len(singles) - 1):
            lengths.append(singles[i + 1] - singles[i])
        if min(lengths) <= 0:
            shown = []
            for x in singles[:4]:
                shown.append(_fmt_clock(x, lang))
            pen.note("blocks-back", "fix", "blocks", (", ".join(shown),), "timebox")
            bad = True
        count = len(singles)
        total = singles[-1] - singles[0]
        span = _fmt_clock(singles[0], lang) + to + _fmt_clock(singles[-1], lang)
    else:
        lengths = list(durs)
        count = len(durs)
        total = sum(durs)
    if count < 3:
        pen.note("blocks-few", "improve", "blocks", (), "timebox")
        bad = True
    longest = max(lengths) if lengths else 0
    if longest > 60:
        pen.note("blocks-long", "improve", "blocks", (longest,), "timebox")
        bad = True
    if total >= 150 and not _has_phrase(bn, BREAK_WORDS):
        pen.note("blocks-break", "improve", "blocks", (total,), "timebox")
        bad = True
    if not _has_phrase(last, READBACK):
        pen.note("blocks-readback", "improve", "blocks", (), "outcomes")
        bad = True
    if not bad:
        if span:
            pen.note("blocks-ok", "good", "blocks", (span, count, total), "timebox")
        else:
            pen.note("blocks-ok-dur", "good", "blocks", (count, total), "timebox")


def _agenda(pen, have):
    if "objective" in have:
        o = pen.t("objective")
        if not _has_stem(_words(o), DECIDE_OBJ):
            if _has_phrase(_norm(o), FUZZY_OBJ):
                pen.note("obj-fuzzy", "fix", "objective", (_first_words(o, 6),), "outcomes", "discover")
            else:
                pen.note("obj-decide", "fix", "objective", (), "outcomes", "discover")
        else:
            pen.note("obj-ok", "good", "objective", (), "outcomes")
    if "outcomes" in have:
        t = pen.t("outcomes")
        tn = _norm(t)
        arts = _has_phrase(tn, ARTEFACTS)
        feel = _has_phrase(tn, FEELINGS)
        if not arts and feel:
            q = _quoted(feel, 2, pen.lang)
            pen.note("out-feelings", "fix", "outcomes", (q[0].upper() + q[1:] if pen.lang != "fr" else q,), "outcomes", "discover")
        elif not arts:
            pen.note("out-none", "fix", "outcomes", (), "outcomes", "discover")
        elif len(arts) < 2 and _list_markers(t) < 2:
            pen.note("out-one", "improve", "outcomes", (), "outcomes", "discover")
        else:
            pen.note("out-ok", "good", "outcomes", (), "outcomes")
    if "attendees" in have:
        a = pen.t("attendees")
        aw = _words(a)
        an = _norm(a)
        rn = _norm(pen.t("roles"))
        decider = _has_phrase(an + rn, DECIDER) or _has_stem(_words(pen.t("roles")), ["decid", "decision"])
        size = None
        for i in range(len(aw) - 1):
            if aw[i].isdigit() and aw[i + 1] in ("people", "persons", "participants", "personnes", "attendees"):
                size = int(aw[i])
        if len(aw) < 6 and (_has_phrase(an, VAGUE_PEOPLE) or not _has_person(a)):
            pen.note("att-vague", "fix", "attendees", (_first_words(a, 5),), "roles")
        elif not decider:
            pen.note("att-decider", "improve", "attendees", (), "decide")
        elif size is not None and size > 12:
            pen.note("att-big", "improve", "attendees", (size,), "roles")
        else:
            pen.note("att-ok", "good", "attendees", (), "roles")
    if "prework" in have:
        p = pen.t("prework")
        if len(_words(p)) <= 3 and _has_phrase(_norm(p), NONE_WORDS):
            pen.note("pre-none", "fix", "prework", (), "prework", "discover")
        elif not _has_date(p):
            pen.note("pre-date", "improve", "prework", (), "prework", "discover")
        else:
            pen.note("pre-ok", "good", "prework", (), "prework")
    if "blocks" in have:
        _agenda_blocks(pen)
    if "roles" in have:
        r = pen.t("roles")
        rw = _words(r)
        rn = _norm(r)
        bad = False
        if not _has_person(r):
            pen.note("roles-names", "fix", "roles", (), "roles")
            bad = True
        if not _has_stem(rw, FACILITATOR):
            pen.note("roles-facil", "fix", "roles", (), "roles")
            bad = True
        if not (_has_phrase(rn, NOTETAKER) or _has_stem(rw, NOTE_STEMS)):
            pen.note("roles-notes", "improve", "roles", (), "roles")
            bad = True
        if not (_has_phrase(rn + _norm(pen.t("attendees")), DECIDER) or _has_stem(rw, ["decid", "decision"])):
            pen.note("roles-decider", "improve", "roles", (), "decide")
            bad = True
        if not bad:
            pen.note("roles-ok", "good", "roles", (), "roles")
    if "followup" in have:
        f = pen.t("followup")
        if _has_date(f):
            pen.note("follow-ok", "good", "followup", (), "outcomes")
        elif _has_phrase(_norm(f), WEAK_FOLLOW) and len(_words(f)) < 10:
            pen.note("follow-vague", "fix", "followup", (_first_words(f, 6),), "outcomes")
        else:
            pen.note("follow-date", "fix", "followup", (), "outcomes")


# ------------------------------------------------------------------------------------------- grade
RULES = {"case": _case, "rfp": _rfp, "onepager": _onepager, "agenda": _agenda}


def grade(kind, doc, lang="en"):
    kind = kind if kind in RULES else "case"
    lang = "fr" if lang == "fr" else "en"
    doc = clean(kind, doc)
    pen = _Pen(kind, doc, lang)
    filled = 0
    for key in field_keys(kind):
        if _words(doc.get(key)):
            filled += 1
    if filled == 0:
        pen.note("empty", "fix", "", (), "pyramid")
        return {"score": 0, "grade": "D", "notes": pen.notes, "fixes": 1, "improves": 0}
    have = _filled(pen)
    RULES[kind](pen, have)
    _plain(pen)
    score = 100
    fixes, improves = 0, 0
    for nt in pen.notes:
        score -= LEVEL_COST[nt["level"]]
        if nt["level"] == "fix":
            fixes += 1
        elif nt["level"] == "improve":
            improves += 1
    score = max(0, min(100, score))
    letter = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 50 else "D"
    order = {"fix": 0, "improve": 1, "good": 2}
    pos = {}
    keys = field_keys(kind)
    for i in range(len(keys)):
        pos[keys[i]] = i
    notes = sorted(pen.notes, key=lambda x: (order[x["level"]], pos.get(x["field"], 99)))
    return {"score": score, "grade": letter, "notes": notes, "fixes": fixes, "improves": improves}


def passing(result):
    return result.get("grade") in ("A", "B")


# ------------------------------------------------------------------------------------------- markdown
def to_markdown(kind, title, doc, result, brief=None, lang="en"):
    fr = lang == "fr"
    doc = clean(kind, doc)
    out = ["# " + (title or kind_title(kind, lang)), ""]
    if brief:
        out += ["> " + brief, ""]
    for f in fields(kind, lang):
        out += ["## " + f["label"], "", doc.get(f["key"]) or ("(vide)" if fr else "(empty)"), ""]
    if result:
        if fr:
            out += ["---", "", "## Correction : %s (%d/100)" % (result["grade"], result["score"]), ""]
        else:
            out += ["---", "", "## Red pen: %s (%d/100)" % (result["grade"], result["score"]), ""]
        tags = {"fix": ("À CORRIGER", "FIX"), "improve": ("à améliorer", "improve"), "good": ("bien", "good")}
        for nt in result["notes"]:
            tag = tags[nt["level"]][0 if fr else 1]
            line = ("- [%s] **%s** (%s) : %s" if fr else "- [%s] **%s** (%s): %s") % (tag, nt["title"], nt["field_label"], nt["text"])
            if nt.get("why"):
                line += " " + nt["why"]
            if nt.get("source"):
                line += (" Source : [%s](%s)" if fr else " Source: [%s](%s)") % (nt["source"]["label"], nt["source"]["url"])
            out.append(line)
        out += ["", ("Corrigé par la Clinique d'Innovation Lead (règles fixes, sans IA) : " if fr else
                     "Marked by Innovation Lead's Clinic (rule-based, no AI): ") + "https://innovationlead.yourupskill.com/#studio"]
    return "\n".join(out) + "\n"

# Innovation Lead: content brief (for the writers)

Innovation Lead is a free, deeply researched training + certification site (Dec 2026) for people moving into a
**Strategy and Innovation Lead** role at an AI, data and custom-software consultancy: the person who sits between the
client's executives and the delivery teams. In practice the role mixes three jobs: an enterprise **pre-sales solution
architect** (win the deal: RFPs, blueprints, estimates, PoC scoping), a **strategy consultant** (no-fluff business cases,
EBITDA and payback, phased roadmaps) and a **forward-deployed engineer (FDE)** (sit with the client, know what is feasible
before delivery gets involved, hand over something buildable). The reader does not write production code but needs deep
architectural fluency in applied and agentic AI, data and BI, and software and cloud modernization, plus executive
presence: explaining tech to a CEO, CFO and COO while staying credible with CTOs, CIOs and engineers, reading client
politics and running discovery workshops.

Audience, all at once: pre-sales and solution architects moving up, consultants and product managers moving into
client-facing strategy, engineers becoming forward-deployed, and new hires in exactly this role who start in 30 days.
Promise: **fast by default, deep by choice.** Every module has three layers:

1. **Essentials** (about 10 minutes): 5 to 7 must-know ideas, one worked example with numbers, 3 judgement drills.
   Someone who only reads the Essentials of all 32 modules (about 6 hours) should be able to hold their own in week one.
2. **Go deeper**: the full briefing, frameworks, maths, do/don't habits, 6 recall cards, a written challenge.
3. **Expert notes**: where practitioners disagree, what most people get wrong, what changes with AI, and the sources.

## Two classes, not one course translated

There is an **English class** and a **French class (Québec French)**. They share the skeleton (8 programs x 4 modules,
same topics, ids differ only by the `fr-` prefix) but are written separately, natively, for their audience:

- **English class:** North American and global enterprise context. Plain, confident, practical American English
  (Canadian facts welcome). Examples and cases: Canada, the US, the UK, Europe, global.
- **French class:** written in natural **Québec French** for professionals in Montréal and Québec City, not France
  French and not a translation of the English text. Québec first: Québec institutions, laws and examples (Loi 25 /
  Loi sur la protection des renseignements personnels dans le secteur privé, the Commission d'accès à l'information,
  SEAO, the Loi sur les contrats des organismes publics and the Autorité des marchés publics, the Ministère de la
  Cybersécurité et du Numérique, Investissement Québec, Mila, Québec's public-sector IT projects, Québec companies and
  regions) and Canadian federal context. Use the vocabulary Québec professionals use and the OQLF recommends:
  courriel, infonuagique (or "le nuage"), appel d'offres, appel d'intérêt, devis, soumission, preuve de concept (PoC),
  projet pilote, dossier d'affaires, feuille de route, partie prenante, comité directeur, vulgariser, atelier de
  cocréation, mise en production, livrable, gestion du changement, gouvernance des données, intelligence d'affaires
  (BI), entrepôt de données, lac de données. Keep English terms that Québec professionals really use in meetings when
  they are the norm (PoC, RFP in a private-sector context; EBITDA is "BAIIA" in Québec finance: give both the first
  time), and explain them. Use "vous". Fictional companies in challenges are Québec or Canadian (Laval, Lévis,
  Sherbrooke, Saguenay, Trois-Rivières, Gatineau, Rimouski, Montréal, Québec) with plain, believable French names.
- The French class is a different class: different drills, different challenge situations, different worked examples,
  Québec-first cases. Never translate an English module.

## Facts must be source-checked

Use WebSearch / web-fetch to confirm every number, date, name, law, threshold and quote. Prefer primary sources:
the original author or book page, the original research report, regulator, court or tribunal decisions, auditor
general reports, official government pages (canada.ca, quebec.ca, seao.gouv.qc.ca, amp.quebec, cai.gouv.qc.ca,
legisquebec.gouv.qc.ca, laws-lois.justice.gc.ca), standards bodies (ISO, NIST), company filings and press releases.
For the French class, prefer French-language primary sources (Vérificateur général du Québec, Commission Gallant
reports, CAI, legisquebec) when they exist. Where sources disagree say "about" / "environ" or "reported" / "selon",
or leave the detail out. Never invent a statistic or a quote. Analyst research (Gartner, McKinsey, BCG, Forrester,
MIT) is fine when you name who published it, when, and what it measured; famous stats with no traceable origin: say so
or drop them. If a page can't be read (Reddit, Medium, paywalled), don't cite it. AI facts move fast: date them
("as of December 2026"). Do not name any real consultancy as the reader's employer, and do not write about any
specific firm's internal practices: fictional firms only in challenges, drills and examples. Real companies appear in
case files and briefings as public examples.

**House style (both languages):** NO em dashes or en dashes anywhere (use commas, colons, parentheses, or "to" / "à"
for ranges). No buzzwords (EN: streamline, empower, supercharge, unlock, elevate, seamless, cutting-edge,
game-changer, revolutionize, synergy, "leverage" as a verb; FR: synergie, révolutionner, disruptif, "à valeur
ajoutée" as filler). No emoji. No HTML or markdown inside strings. ASCII straight quotes (') and ("); in French you
may also use « guillemets ». No curly quotes.
Money EN: "$40,000", "$1.2M", "CAD 300,000", "EUR 300,000". Money FR: "40 000 $", "1,2 M$", "300 000 EUR".

## Files

One program per file, plain Python data, no imports, exporting `PACK` and `FIGS`:
`server_code/content_en_<prog>.py` and `server_code/content_fr_<prog>.py` (prog = role, deal, value, ai, data, mod,
exec, work). Write the file with the Write tool (UTF-8). When done, run
`python -I tools/content_check.py server_code/<your file>` from the app folder
(`C:\Users\arkvi\Documents\CLAUDE\innovationlead`) and fix everything it reports (if the checker isn't there yet,
wait a few minutes and try again). Don't run any other tool in the app (no check.py, assets.py, ui_test.py) and don't
edit files that aren't yours.

```python
"""Program N, <Title> (track id "xxx", <English|French> class). Facts checked Dec 2026 against the linked sources."""

PACK = {
    "track": {
        "id": "deal", "lang": "en", "code": "DEL", "order": 2, "title": "Enterprise Deals and RFPs",
        "role": "Who it is for, <= 70 chars",
        "credential": "Certificate in Enterprise Deals and RFPs", "fig": "deal",
        "blurb": "One or two sentences (<= 40 words; FR <= 48): what this program makes you able to do, with a point of view.",
        "outcomes": ["4 outcomes, each <= 16 words (FR <= 20), starting with a verb"],
    },
    "modules": [ ...exactly 4 modules, ids as assigned below, in order... ],
    "capstone": {challenge dict, id "cap-<track id>", fig "<track id>"},
    "check": [ ...exactly 5 program-check questions... ],
    "gap": { one extra question for the landing page's "Where are my gaps?" quiz },
}

FIGS = { "<name>": {"cap": "caption <= 70 chars", "n": [[id, x, y, w, "label", kind], ...], "e": [[from, to, dashed], ...]}, ... }
```

French track: `"lang": "fr"`, credential like "Certificat en ...".

### Module dict (exactly these keys)

**Essentials layer**
- `id`: as assigned. `title`: <= 48 chars (FR <= 56). `fig`: the module id (a FIGS key you define).
- `lab`: only where assigned below (a lab id), otherwise leave the key out.
- `summary`: 1 to 2 sentences, <= 45 words (FR <= 55).
- `essentials`: 5 to 7 strings, each 12 to 40 words (FR 12 to 48): the ideas a newcomer must hold after 10 minutes.
  Each is a complete, specific statement (a rule, a number, a distinction, a question to ask), not a heading.
- `example`: `{"title": <= 48 chars, "text": 80 to 170 words (FR 90 to 200)}`: one worked example with real arithmetic
  or a concrete before/after, using a fictional client.
- `calls`: exactly 3 tuples `(statement, is_sound, why)`: "Sound call or trap?" (FR: "Bon réflexe ou piège?")
  judgement calls. `statement` is a realistic thing a strategy lead, pre-sales architect or the team says or does in
  first person, <= 35 words (FR <= 42). `is_sound` True = a strong strategy and innovation lead would do this, False =
  a trap. `why` <= 30 words (FR <= 36). At least one True and one False per module; make them non-obvious.

**Go deeper layer**
- `minutes`: 14 to 25 (time for the deep layer).
- `briefing`: 4 to 6 paragraphs, together 450 to 800 words (FR 500 to 900). Dense, specific, current (2024 to 2026
  developments where they matter), names frameworks, authors, research, laws and numbers with their source. Must not
  repeat the essentials word for word: go deeper (the method, the maths, the edge cases).
- `do`: 4 strings, `dont`: 4 strings (each <= 22 words, FR <= 26; a habit; `dont` phrased as the mistake:
  EN "Treating ... as ...", FR free phrasing of the mistake, e.g. "Confondre ... et ...", "Promettre ... avant ...").
- `cards`: exactly 6 tuples `(question, answer, note)`: recall flashcards. Answer <= 35 words (FR <= 42), note "" or a
  short source hint (<= 12 words). Mix definitions, numbers, "what would you do first", and named-framework recall.
- `challenge`: `{"id": "ch-<module id>", "title": <= 32 chars (FR <= 40), catchy, "fig": "<module id>",
  "situation": 60 to 120 words (FR 70 to 140) with concrete numbers and a fictional client, "ask": one sentence,
  "model": 110 to 220 words (FR 120 to 250), the answer a seasoned strategy and innovation lead would sign (concrete
  steps, numbers, what to say to whom), "rubric": exactly 5 criteria (<= 14 words each, FR <= 17, each checkable)}`.

**Expert notes layer**
- `expert`: 2 to 3 paragraphs, together 150 to 320 words (FR 170 to 370): the senior take. Where practitioners
  disagree, what most people get wrong, what changes with AI, what a CFO or CTO will push back on.
- `sources`: 2 to 4 tuples `(label, url)`, real https URLs you opened, label says who/what/year.

The capstone has the same shape as a challenge but spans the whole program (situation 90 to 150 words, FR 100 to 170;
model 160 to 260, FR 180 to 300).

### Program check (`check`, exactly 5) and the gap question (`gap`, exactly 1)

The program check lets a learner decide in 3 minutes whether to take the program: 5/5 = skip it, 3 to 4 = review the
modules they missed, 0 to 2 = take it. So the questions must test judgement a practitioner has and a newcomer lacks,
never definitions or trivia. Each question:
`{"module": "<module id it tests>", "q": scenario + question, 20 to 50 words (FR 20 to 60), "options": exactly 4
strings each <= 24 words (FR <= 28), "answer": index 0 to 3 of the best option, "why": <= 40 words (FR <= 48)}`.
The 5 questions cover all 4 modules (one module twice). All four options must be plausible (the wrong ones are what a
smart newcomer would pick); vary the position of the right answer (not always the same index); options similar in
length. Example: "The CFO asks for the payback of a 12-week PoC before approving it. What do you answer?"
`gap` has the same shape (module = any module of the program) and is NOT one of the five: it is the one question that
best reveals whether someone has this program's skill, used on the landing page.

### FIGS (line diagrams drawn in the page headers)

One per module (key = module id) and one per track (key = track id). Nodes on a 400 x 225 grid:
`[id, x, y, w, label, kind]`, every box is 26 px high, x >= 6, x + w <= 394, y between 10 and 190. Label fits:
`len(label) * 6.3 + 12 <= w` (a 110-wide box holds about 15 characters). kind: `""` plain, `"b"` brand (the good
move), `"a"` accent (the risk, the gate, the decision), `"g"` ghost (context/data). 4 to 7 nodes, 3 to 7 edges
`[from, to, 0|1]` (1 = dashed). Boxes must not overlap (leave >= 10 px between them). Left-to-right or top-down flow.
French labels are longer: use short words or abbreviations Québec readers know.

## Program and module ids (fixed; titles are suggestions you may sharpen)

French ids = `fr-` + the English id (track `fr-deal`, module `fr-deal-rfp`, challenge `ch-fr-deal-rfp`, capstone
`cap-fr-deal`, figs keyed by the French ids). French codes are in brackets. Labs are the same for both classes (the
lab screens are bilingual).

| prog | track id | code [FR] | order | title (EN / FR suggestion) | modules (id: topic) |
|---|---|---|---|---|---|
| role | role | ROL [FRO] | 1 | The Role and the Firm / Le rôle et la firme | role-toolkit: the whole job in one sitting (strategy and innovation lead vs pre-sales engineer vs solution architect vs management consultant vs forward-deployed engineer as Palantir popularized it and AI labs and startups now hire for it; the three hats: win, shape, hand over; the vocabulary: RFI, RFP, SOW, MSA, PoC, pilot, MVP, T&M, fixed price, utilization, ACV; the weekly rhythm; the senior critique) · role-firm: how an AI, data and software services firm makes money (billable utilization, rate cards, blended rate, gross margin per engagement, time and materials vs fixed price vs outcome-based, the cost of pre-sales, bench, practice areas, accelerators and IP, the 2024 to 2026 pressure of AI on billable hours) · role-lifecycle: the engagement lifecycle (lead, qualification, discovery, solutioning, proposal, PoC, SOW and contract, delivery, value review, expansion; who owns each gate; land and expand in services; account planning) · role-90: your first 90 days (Michael Watkins' The First 90 Days, building credibility with sales and delivery teams, learning the offering and reference cases, early wins, choosing pursuits, the personal operating system) |
| deal | deal | DEL [FAO] | 2 | Enterprise Deals and RFPs / Grands comptes et appels d'offres | deal-rfp: taking apart an RFP or RFI (bid/no-bid criteria and scoring, reading the evaluation grid, compliance matrix, hidden requirements, questions period, win themes, the cost of bidding, why incumbents win) [lab: rfp] · deal-public: public-sector procurement (Canada: CanadaBuys, Public Services and Procurement Canada, trade agreements CFTA, CETA, CUSMA thresholds; Québec: SEAO, Loi sur les contrats des organismes publics, Autorité des marchés publics, quality-price evaluation, minimum-quality thresholds; US/EU basics; lowest price vs best value; debriefs and complaints) · deal-blueprint: the solution blueprint and estimate from scratch (context and capability maps, target architecture views, assumptions and exclusions, phasing; estimation: analogous, parametric, three-point / PERT, the cone of uncertainty, contingency; staffing plan and pricing; how blueprints go wrong) · deal-poc: long enterprise cycles and PoC scoping (multi-stakeholder buying groups, legacy modernization deals, PoC vs pilot vs MVP, hypotheses and measurable success criteria, exit gates, paid vs free PoCs, "pilot purgatory" with sourced data on how many AI pilots reach production, data access and security reviews up front) |
| value | value | VAL [FVA] | 3 | Business Cases and Financial Value / Dossiers d'affaires et valeur financière | value-money: finance for the strategy lead (P&L, EBITDA and what it excludes, opex vs capex and why CFOs care, cash vs accounting, NPV, IRR, payback, discount rate / WACC, cost of capital) [lab: roi] · value-case: the no-fluff business case (baseline first, benefit types: cost, revenue, risk, capital; risk-adjusting benefits, ramp-up curves, total cost of ownership, sensitivity and break-even, Forrester's Total Economic Impact method, why vendor ROI decks fail CFO review) · value-roadmap: from IT shopping list to a phased roadmap (capability mapping, sequencing by value and dependency, foundations vs quick wins, Now/Next/Later, portfolio prioritization methods such as WSJF and value-vs-effort, funding in stages with gates) · value-realize: value realization (benefits owners and KPIs, measurement plans set before go-live, post-implementation reviews, why benefits leak, benefits-realization research, renewing and expanding on proven value) |
| ai | ai | AIX [FIA] | 4 | Applied and Agentic AI: Hype vs Impact / IA appliquée et agentique : mode ou impact | ai-kinds: predictive ML vs generative AI vs agents (what each is good at and bad at, data each needs, accuracy and error costs, cost per task, when a rules engine or plain software wins) · ai-agents: agentic workflows (tool use, autonomy levels, human in the loop, orchestration, evals, failure modes such as compounding errors and prompt injection, cost and latency; what "agentic" means in late 2026 vs the marketing) · ai-usecase: use-case triage and the path to production (value x feasibility x risk, data prerequisites, build vs buy vs partner, sourced research on AI pilots that never reach production, adoption and change, measuring value) [lab: triage] · ai-risk: organizational pitfalls and AI governance (change management, shadow AI, AI policies, NIST AI RMF, ISO/IEC 42001, EU AI Act timeline as of Dec 2026, Canada's situation after AIDA, Québec Loi 25 rules on automated decisions, the Air Canada chatbot tribunal decision, responsible AI in practice) |
| data | data | DAT [FDO] | 5 | Data and BI Foundations / Fondations de données et BI | data-ready: is the client ready for AI? (data maturity models, an AI-readiness assessment: data, platforms, skills, governance, culture; what "AI-ready data" means per use case; quick diagnostics in a two-week discovery) [lab: readiness] · data-stack: modern data foundations (warehouse vs lake vs lakehouse, ELT, streaming, data mesh and data products and their critics, semantic layer, vector stores for RAG, build on what exists vs replatform) · data-gov: governance, quality and privacy (ownership and stewardship, data quality dimensions, master data, catalogs and lineage, DAMA-DMBOK; privacy law: Québec Loi 25, PIPEDA, GDPR touch points; data residency and sovereignty for Canadian clients) · data-bi: BI modernization (from report factory to self-serve, semantic models, metrics layers, dashboard sprawl, migrating legacy BI, decision-centric dashboards, BI as the first win before AI) |
| mod | mod | MOD [FMO] | 6 | Software and Cloud Modernization / Modernisation logicielle et infonuagique | mod-legacy: the legacy estate (technical debt, mainframes and COBOL, application portfolio assessment, the TIME model tolerate/invest/migrate/eliminate, decommissioning and its savings, risk of doing nothing) · mod-7r: cloud migration strategies (the 7 Rs as AWS describes them: retire, retain, rehost, relocate, replatform, repurchase, refactor; TCO, FinOps, landing zones, egress and lock-in, repatriation debates) [lab: sevenr] · mod-patterns: modernization patterns (strangler fig after Martin Fowler, anti-corruption layer, incremental vs big-bang, integration: APIs, events, iPaaS, data migration and cutover, parallel runs) · mod-arch: enterprise architecture for the strategy lead (capability maps, TOGAF-light, build vs buy vs SaaS, platform choices, security by design, sovereignty, AI-assisted code modernization claims vs reality as of Dec 2026) |
| exec | exec | EXE [FDI] | 7 | Executive Translation and Politics / Vulgarisation et dynamiques politiques | exec-translate: explaining tech to executives (Barbara Minto's Pyramid Principle, SCQA, the one-page brief, analogies that hold, numbers over adjectives, staying credible with engineers) · exec-cxo: what each executive cares about (CEO, CFO, COO, CIO, CTO, CISO, CHRO, business unit heads; their metrics and fears; tailoring one message five ways) · exec-politics: reading client politics (stakeholder maps: power/interest after Mendelow, influence vs authority, competing departmental priorities, champions, blockers, coalitions, the HiPPO, building consensus without picking sides) [lab: stake] · exec-steer: steering committees and hard conversations (governance, delivering bad news early, escalation paths, decision logs, saying no to scope, managing a sponsor who leaves) |
| work | work | WRK [FAT] | 8 | Workshops and Forward-Deployed Delivery / Ateliers et accompagnement terrain | work-discover: discovery and co-creation workshops (objectives and outputs first, current/future state, jobs to be done, design thinking, event storming, value stream mapping, prework, executive vision workshops) · work-facilitate: facilitation craft (Sam Kaner's diamond of participatory decision-making, Liberating Structures such as 1-2-4-All, dot voting and its biases, handling the HiPPO and the silent room, remote and hybrid workshops, turning output into decisions) · work-handoff: handing over to delivery (SOW, assumptions and exclusions, RACI, the "sold vs buildable" gap, change requests vs scope creep, embedding as a forward-deployed engineer: working on the client's data and systems, access, security reviews) · work-loop: from field to offering (spotting repeatable patterns, accelerators and reusable assets, productizing services, references and case studies, feeding client lessons back to practice leads, measuring your own impact) |

Labs exist (do not write them, just reference by id): `roi` (NPV, IRR and payback of an initiative with sensitivity
sliders), `rfp` (break an RFP into must-haves, scoring weights and a bid/no-bid score), `triage` (score AI use cases on
value, feasibility, data readiness and risk), `readiness` (an AI-readiness score across data, platform, skills,
governance and culture), `sevenr` (pick one of the 7 Rs for each application in a small portfolio), `stake` (place
stakeholders on a power/interest map and pick the move for each).

## Case files and Library (separate writers)

`server_code/content_en_cases.py` / `content_fr_cases.py`: `CASES = [...]`, each
`{"id", "company", "year", "role" (the topic tag, <= 24 chars), "tone" (exemplary | cautionary | mixed), "title"
(<= 40 chars, FR <= 48), "summary" (<= 45 words, FR <= 55), "story": [3 to 4 paragraphs, 250 to 450 words together,
FR 280 to 520], "lesson" (<= 50 words, FR <= 60), "modules": [1 to 3 module ids of the same class this case
illustrates], "sources": [2 to 4 (label, url)]}`. Ids: English plain lowercase (`phoenix`), French `fr-` + name
(`fr-saaqclic`). Keep claims modest and sourced. Program writers do not reference cases; the case writer links each
case to modules with `modules`.

`server_code/content_en_library.py` / `content_fr_library.py`: `RESOURCES = [(id, title, by, kind, cost, url, tracks,
why), ...]`, 50 to 70 resources, kind guide | paper | course | book | video | tool | standard, cost free | paid,
tracks = track ids of that class plus "start" for the 6 to 8 start-here picks, why <= 40 words (FR <= 48). Ids:
English plain, French `fr-` + name. Official pages only (publisher, author, regulator, the tool's site); never copies
of paid books. French library: French-language resources first (Québec government, CAI, AMP, OQLF, HEC Montréal,
Université Laval, Mila, IVADO, CRIM, Conseil de l'innovation du Québec, Scale AI), then the essential English classics
with a French note on why.

## Client Day, the interview and the clinics (separate writers)

`server_code/content_en_days.py` / `content_fr_days.py`, exporting `DAYS` and `BRIEFS`.

`DAYS = [...]`: exactly 4 formats: 3 client engagements and 1 interview. Each format
`{"id", "title" (<= 32 chars), "client" (<= 90 chars: the fictional client and the engagement), "blurb" (<= 40 words),
"rounds": [...]}`. Ids EN: `insurer`, `factory`, `city`, `interview`; FR: `fr-` + a name of your choice and
`fr-interview`. Engagement formats have exactly 7 rounds in this order (kind):
`rfp` (the RFP or request lands), `bid` (bid or no bid), `workshop` (the discovery workshop), `cfo` (the CFO's payback
question), `cto` (the CTO's objection), `poc` (scope the PoC), `steer` (the steering committee).
The interview format has exactly 6 rounds with kinds `story`, `blueprint`, `case`, `explain`, `conflict`, `plan`
(tell me about a deal you shaped; whiteboard a solution blueprint; build the business case aloud; explain agents to
our CFO; a workshop went sideways; your 30-60-90 days).
Each round: `{"kind", "title" (<= 36 chars), "minutes" (5 to 15), "persona" (fictional name), "persona_role"
(<= 60 chars), "line" (what they say to you, 12 to 45 words, in quotes-free plain text), "situation" (50 to 110 words:
what is on the table, with numbers), "ask" (one sentence), "model" (100 to 190 words: the answer a seasoned strategy
and innovation lead would give, concrete), "rubric": exactly 5 checkable criteria (<= 14 words, FR <= 17), "module":
the module id (same class) that teaches this round}`. The 7 rounds of one engagement tell one continuous story (same
client, numbers carried forward). Make the 3 engagements different industries and technologies (EN: an insurer's
claims AI, a manufacturer's data platform and predictive maintenance, a city's legacy permit system modernization;
FR: three Québec clients of your choice, e.g. a cooperative, a manufacturer in Beauce, a public body through SEAO).

`BRIEFS = [...]`: exactly 8 clinic briefs, two per kind. Kinds and their fields (each field is a string):
- `case` (the business case): headline, baseline, options, costs, benefits, payback, risks, ask
- `rfp` (the RFP response outline): understanding, win_themes, solution, approach, team, pricing, assumptions
- `onepager` (the executive one-pager): answer, context, options, recommendation, numbers, risks, decision
- `agenda` (the workshop agenda): objective, outcomes, attendees, prework, blocks, roles, followup
Each brief `{"id", "kind", "module" (module id that teaches it), "title" (<= 32 chars), "situation" (60 to 130 words,
a fictional client with numbers), "ask" (one sentence), "start": {fields: a weak first draft written by a well-meaning
newcomer: vague, no numbers, jargon, feature lists, no clear ask, some fields 1 short line}, "model": {fields: the
strong version: specific numbers, plain words, baseline and payback in months, named owners, a clear decision asked
for by a date, for agendas time boxes in minutes like "9:00 to 9:20 ..."}}`. Field texts: start 3 to 30 words each,
model 10 to 80 words each (blocks/numbers may be longer, up to 120). Ids EN plain, FR `fr-` + name.

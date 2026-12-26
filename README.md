# Innovation Lead

**Innovation Lead** is a free, source-checked training and certification site for people moving into a **strategy and
innovation lead**, enterprise pre-sales, solution architect or **forward-deployed engineer** role at a firm that sells
AI, data and software work to enterprises and the public sector. It covers four pillars of the job: enterprise deals
and RFPs, business value and financial modeling, tech breadth ("hype vs impact" in applied and agentic AI, data and BI,
software and cloud modernization), and executive presence, politics and workshops.

It is built to be **fast by default and deep by choice**: every module has three layers (Essentials in about 10
minutes, Go deeper, Expert notes), a 5-question **gap quiz** tells anyone where to start, and each program has a
5-question **program check** (5/5 opens its final exam straight away).

There are **two separate classes**, English and Québec French, written for their clients rather than translated: own
modules, case files, Client Day scenarios, Clinic briefs, Library, progress, plans and certificates. Look: "Strategy
room" (pale wall grey and graphite with one sticky-note amber). Built on [Anvil](https://anvil.works) as native Anvil
Forms (Python + HTML templates, a layout, custom components, RepeatingPanels).

- **App repo:** github.com/arkulinskis/innovationlead (branch `master`). Anvil pulls `master`.
- **Live:** https://innovation.yourupskill.com (part of the YourUpskill academy, hub alias `/innovation`).
- **Siblings:** Dealcraft (the engine was ported from it), QA Mastery, Product Expert, AI Expert.
- **No employer is named** anywhere in the course: it is a public course for the role, not for one firm.

## What it does

**Practice desk (`#practice`, both classes, no account needed).** Everything works the same way: answer first, then compare.
Workshop simulator (`#workshop/<id>`, `server_code/Workshop.py` replays the moves, `Components/Room` draws the people in 3D),
tenders (`#tender`), value lab (`#value`, sums in `client_code/valuemodel.py`, shared with the server), question deck (`#deck`),
template kit (`#kit`, Word files made by `kitfile.py`), hype or real (`#hype`), vocabulary (`#vocab`), pitch recorder (`#pitch`, stays on
the device), interview questions (`#interview`) and the pilot graveyard (`#graveyard`). Words live in `content_en_*`/`content_fr_*`,
`content_hype.py`, `content_deck.py`, `content_vocab.py` and `content_kit.py`; model answers leave the server only after an answer is handed in.
What lifetime access adds is set in `lifetime_config.py`; everything is open until the Stripe key exists.

**For everyone (no account needed):**
- **Landing page** (`#landing`, Persuade): the hero is the **workshop room** (`Components/Room`), an example three moves in where the
  visitor asks the next questions. Below it, the **strategy wall** (`Components/StrategyWall`, `PX.wall`):
  eight sticky notes from a fictional insurer's IT shopping list sort themselves into Now / Next / Later, two wishes get
  parked ("Agents for everything", "A brand new CRM") and the 3-year value counts up; each note links to its module.
  Then the three layers, practice tools, "order-taker vs lead", the programs, the two classes, labs, case files, a
  sample certificate with lookup, the Honour Roll and an FAQ. Copy is in both languages (`.en-only` / `.fr-only`).
- **Where are my gaps?** (`#check`): 5 multiple-choice calls, one per area of the job (deals, value, tech, people,
  field). Each choice is recorded on the server before the answer and the why are revealed. The result (`#check/r/<code>`)
  maps strong areas to program checks and gaps to programs, with a shareable link (no names).
- **Program checks** (`#check/<track>`): 5 questions over the program's 4 modules. 5/5 = skip it (the exam opens,
  `Curriculum.tested_out`), 3-4 = review the named modules, 0-2 = take the program.
- **Programs** (`#tracks`, `#tracks/<id>`), 8 per class x 4 modules + a capstone (French ids = `fr-` + English id):
  1. *The Role and the Firm* (ROL / FRO): the whole job vs pre-sales, SA, consultant and FDE; how services firms make
     money; the engagement lifecycle; the first 90 days.
  2. *Enterprise Deals and RFPs* (DEL / FAO): bid/no-bid and scoring grids [lab rfp]; public procurement (federal,
     Québec SEAO, CanadaBuys); the solution blueprint and estimation; PoC scoping and exit gates.
  3. *Business Value and Financial Modeling* (VAL / FVA): ROI, NPV, IRR, payback [lab roi]; the business case a CFO
     signs; IT shopping list to phased roadmap; value realization.
  4. *Applied and Agentic AI: Hype vs Impact* (AIX / FIA): predictive vs generative vs agents; agentic workflows;
     use-case triage [lab triage]; risk and governance (NIST AI RMF, ISO/IEC 42001, EU AI Act, Loi 25 art. 12.1).
  5. *Data and BI Foundations* (DAT / FDO): AI readiness [lab readiness]; the modern data stack; governance and
     residency; BI modernization.
  6. *Software and Cloud Modernization* (MOD / FMO): legacy; the 7 Rs [lab sevenr]; patterns (strangler fig, ACL);
     architecture, TCO and FinOps.
  7. *Executive Translation and Politics* (EXE / FDI): business-tech translation; CFO/COO/CTO framing; stakeholder
     maps and politics [lab stake]; steering committees.
  8. *Workshops and Forward-Deployed Delivery* (WRK / FAT): discovery workshops; facilitation; handoff to delivery;
     the field-to-offering loop.
  The Role and the Firm + any four other certificates of the same class earns **Certified Innovation Lead**
  (`fellow`, CIL; French `fr-fellow`, CIF).
- **Modules** (`#module/<id>[/ess|deep|expert]`): three layer tabs. *Essentials*: 5-7 numbered ideas (sticky-note
  numbers), a worked example, three "sound call or trap?" cards (`Items/CallCard`). *Go deeper*: briefing, Do / Avoid,
  case files. *Expert notes*: expert paragraphs, sources, further reading. The last layer opened is remembered.
- **Labs** (`#labs`, `#labs/<id>`, `theme/assets/px-labs.js`, bilingual: `PX.lab(el, id, onDone, lang)`): payback/NPV/IRR
  with sensitivity (roi), RFP decomposer with bid gauge (rfp), AI use-case triage scatter (triage), AI-readiness radar
  (readiness), 7R picker with wave plan (sevenr), stakeholder power/interest map (stake). Tests: `node tools/labs_test.js`.
- **Case files** (`#cases`): about 18-24 sourced cases per class (French: SAAQclic, the Gallant commission, Desjardins,
  SAGIR, Phénix, Element AI, Air Canada's chatbot...).
- **The Library** (`#library`): 50-70 resources per class, filtered by program.
- **The Clinic** (`#studio`): rule-based, sourced margin notes (`client_code/redpen.py`, no AI) on a business case, an
  RFP response outline, an executive one-pager or a workshop agenda. Practice briefs per class; "My own" stays on the device.
- **Verify** (`#verify/<code>`) and **certificates** (`#certificate/<code>`), codes `ILC-<PROGRAM>-<YEAR>-<6>`.

**For members:** dashboard per class (rank Analyst to Innovation Lead, streak, due reviews, next step, plan, last gap
quiz and Client Day); spaced-repetition review; challenges with model answers and rubrics; final exams; credentials;
**study plans** per class (`#plan`): background + pace (*one week*: Essentials only, day by day; *30 days*: Essentials,
then depth and exams for 3 focus programs from the gap quiz; *full depth*, week by week) + hours; **Client Day**
(`#loop`): one engagement in 7 timed rounds (RFP lands, bid/no-bid, discovery workshop, CFO payback, CTO objection, PoC
scope, steering committee) in three client formats, or the 6-round interview; verdicts from "Signed and funded" to
"Lost to no decision".

**The two classes:** `state.lang()` (stored as `il_lang`), the EN/FR switch in the header (`router.switch_lang` opens
the same page in the other class), `#fr` / `#en` links. Server calls pass the class. The interface chrome is translated
by `theme/assets/il-lang.js` from the dictionary `il-fr.js`, generated by `tools/build_lang.py` from `tools/lang/*.json`;
`python -I tools/lang_scan.py` lists strings still missing French. Content is never machine-translated.

**For admins:** overview, users, feedback, credentials (revoke), demo data, status report (English only).

Feedback: Prepsto link `__PREPSTO_CODE__` ("Submit feedback" in the footer).

## Setting it up in Anvil (once)

1. Anvil editor: **Create app → Clone from GitHub**, paste `https://github.com/arkulinskis/innovationlead`.
2. Check the **Users** service (email + password, Continue with Google, sign-up on).
3. Accept the **Schema Mismatch** alert with **"The schema of the source code is correct"**.
4. **App Secrets**: create `admin_emails` = your email (never written in the code). Run it, sign in with **Continue with
   Google** using that email (it becomes the admin), then **Publish**.
5. Admin status report (users, rows, errors): `/_/api/admin/status` while signed in as an admin.

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Stripe Payment Links](https://stripe.com/payments/payment-links) | Outside web service | A ready-made Stripe checkout page for one product or price, shared as a link. |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Familjen Grotesk, Instrument Sans, JetBrains Mono |

**Built into the browser:** localStorage, Clipboard.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Email, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz), Anvil Media.

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/innovationlead/SKILL.md`. In short:

```
python tools/check.py                    # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/content_check.py server_code/content_*.py   # content files against tools/CONTENT_BRIEF.md
python -I tools/build_figs.py            # module diagrams -> theme/assets/bd-figs.js (then python tools/assets.py)
python -I tools/lang_scan.py             # interface strings still missing French
python -I tools/build_lang.py            # tools/lang/*.json -> theme/assets/il-fr.js (then python tools/assets.py)
node tools/labs_test.js                  # the six labs' models
python -I tools/ui_test.py               # the real app in the Anvil App Server (Docker) driven by headless Chrome
git push origin master                   # deploy
```

## Project layout

```
client_code/    startup.py, router.py (classes: twin, switch_lang), state.py (lang, t), px.py, redpen.py, auth.py, legal.py;
                Layouts/Shell, Pages/*, Components/* (StrategyWall, LabStage, Drill, Hero...), Items/*, Dialogs/*
server_code/    content_{en,fr}_{role,deal,value,ai,data,mod,exec,work}.py (programs), content_{en,fr}_cases.py,
                content_{en,fr}_library.py, content_{en,fr}_days.py (Client Day formats + Clinic briefs),
                Curriculum, Learning, Exams, Credentials, Check, Studio, Loops, Plan, Labs, DemoData, Accounts, Admin, ...
theme/assets/   app.css, px-kit.js (diagrams, strategy wall, seal, certificate), px-labs.js + il-labs.css, il-studio.css,
                bd-figs.js (generated), il-lang.js + il-fr.js (generated), app-kit.js, theme.css (spinner), icons
tools/          check.py, content_check.py, CONTENT_BRIEF.md, build_figs.py, lang_scan.py, build_lang.py, lang/*.json,
                labs_test.js, assets.py, ui_test.py + ui/, live/drive.mjs, testing/
```

"""Client Day, the interview and the clinics (English class). Every client, person and number is fictional.

DAYS: three seven-round client engagements (an insurer's claims AI, a manufacturer's data platform and predictive
maintenance, a city's legacy permit system) and one six-round interview loop modelled on the public guidance for
pre-sales, solution architect and forward-deployed interviews (decomposition cases, whiteboard blueprints, explain it
simply, behavioural stories). BRIEFS: eight clinic briefs, two each of case, rfp, onepager and agenda.
"""

DAYS = [
    {
        "id": "insurer",
        "title": "The insurer's claims AI",
        "client": "Northgate Mutual, an Ontario car and home insurer, wants AI to speed up auto claims intake",
        "blurb": "One deal from RFP to steering committee: a mid-size insurer, 62,000 auto claims a year, a cautious CFO, a "
                 "CTO who worries about data residency and a sponsor who leaves halfway.",
        "rounds": [
            {
                "kind": "rfp", "title": "The RFP lands", "minutes": 10,
                "persona": "Dana Whitcombe", "persona_role": "Your account executive",
                "line": "Northgate just sent us their claims AI RFP. Forty pages, nine vendors invited, due in three weeks. "
                        "Can you tell me by tomorrow what they really want?",
                "situation": "Northgate Mutual handles 62,000 auto claims a year with 140 adjusters. The RFP asks for "
                             "document extraction and triage at first notice of loss. The evaluation grid gives 35% to "
                             "solution fit, 25% to price, 20% to team, 10% to security and 10% to references. One line on "
                             "page 31 says all claims data, including injury medical notes, must stay in Canada. Their "
                             "current claims system is an on-premise package upgraded in 2014. The questions period closes "
                             "in 8 days.",
                "ask": "What do you tell Dana Northgate really wants, and what do you do in the next 8 days?",
                "model": "Read the grid before the scope. Price is only 25%, so they are buying confidence: fit, team and "
                         "proof weigh 65%. The real problem is adjuster time, not technology: if 140 adjusters lose hours "
                         "keying documents, the win theme is hours given back per simple claim. The hidden requirements "
                         "are on page 31 and in the 2014 system: Canadian data residency for health information and "
                         "integration without rewriting their claims package. I would build a compliance matrix today, "
                         "line by line, and flag the 6 items we can only partly meet. Then I would use the questions period "
                         "for three questions: how many claims are simple and fully documented, does the claims system "
                         "expose an API, and who will sit on the evaluation panel. I would ask Dana for one call with the "
                         "VP Claims before the window closes. My note to Dana: we bid only if we can answer residency and "
                         "integration in writing, because those are pass or fail even if the grid hides them.",
                "rubric": ["Reads the evaluation weights and says what they reveal",
                           "Names the data residency line as a hidden requirement",
                           "Builds a compliance matrix before writing the solution",
                           "Uses the questions period with specific questions",
                           "Frames the win theme as adjuster hours, not technology"],
                "module": "deal-rfp",
            },
            {
                "kind": "bid", "title": "Bid or no bid", "minutes": 8,
                "persona": "Marcus Ferreira", "persona_role": "Practice lead, AI and data",
                "line": "Bidding this costs us about $60,000 in people time. The incumbent built their portal. Give me a "
                        "bid or no bid and your reasons in five minutes.",
                "situation": "You learned three things in the questions period: 58% of claims are simple and fully "
                             "documented, the claims system has a REST API added in 2021, and the incumbent web agency has "
                             "never delivered AI. The VP Claims, Helen Osei, took your call and said her adjusters spend "
                             "about 1.5 hours per simple claim keying documents. Your firm has one reference: a document "
                             "extraction project at a Manitoba credit union. The contract is worth about $1.4M to build "
                             "plus $420,000 a year to run.",
                "ask": "Do you bid, and how do you justify the $60,000 to Marcus?",
                "model": "Bid. Score it on five criteria. Do we know the buyer: yes, Helen took a call and gave us a "
                         "number. Is there a real pain with a budget: 58% of 62,000 claims is about 36,000 simple claims, "
                         "and 1.5 hours each is 54,000 adjuster hours a year. Can we meet the pass or fail items: the API "
                         "exists and Canadian hosting is available from the major cloud providers. Can we win against the "
                         "incumbent: they hold the relationship but have no AI reference, and price is only 25% of the "
                         "score. Is it worth it: $60,000 to pursue a $1.4M build plus $420,000 a year is about 3% of the "
                         "first two years of revenue, inside our usual 5% limit. The weak spot is one reference, so I "
                         "would ask the credit union to take a call from Northgate and bring their lead engineer onto our "
                         "team. I also set a stop rule: if we cannot get a second meeting with Helen before submission, we "
                         "withdraw and save the remaining $40,000.",
                "rubric": ["Gives a clear bid decision in the first sentence",
                           "Scores the deal on explicit criteria, not gut feel",
                           "Turns the 58% and 1.5 hours into annual hours",
                           "Compares pursuit cost with deal value as a ratio",
                           "Sets a stop rule to limit sunk cost"],
                "module": "role-lifecycle",
            },
            {
                "kind": "workshop", "title": "The discovery workshop", "minutes": 12,
                "persona": "Helen Osei", "persona_role": "VP Claims, Northgate Mutual",
                "line": "We shortlisted you. I have my claims managers, two adjusters and someone from IT for half a day. "
                        "What do you want from us?",
                "situation": "You won a place on the shortlist of three. Helen gives you a half-day workshop with 9 "
                             "people: 3 claims managers, 2 adjusters, the IT integration lead, a privacy officer, a "
                             "fraud analyst and herself. The final presentation is in 3 weeks. You need a baseline you can "
                             "defend in front of the CFO, a clear view of which claims to automate first, and the data you "
                             "will need for a proof of concept. Nobody has measured handling time per claim type.",
                "ask": "Design the half day and say what you will walk out with.",
                "model": "I send prework a week ahead: a one-page survey asking each adjuster to log 10 recent claims "
                         "with type, documents and minutes spent, plus a request to IT for 12 months of claim volumes "
                         "by type. The half day: 9:00 to 9:20 Helen frames the goal and what she will decide. 9:20 to "
                         "10:30 we map today's intake from first call to file assigned, with the adjusters drawing it, "
                         "and mark where time goes. 10:45 to 11:30 we size the pile: volumes by claim type against the "
                         "prework timings. 11:30 to 12:15 the privacy officer and IT lead walk us through data rules and "
                         "the API, while the managers vote on which claim types to start with. 12:15 to 12:30 I read back "
                         "decisions and owners. I walk out with three things: a baseline of minutes per simple claim "
                         "signed off by Helen, a first scope of two claim types, and a named owner for data access with "
                         "a date for a sample of 2,000 anonymised historical claims.",
                "rubric": ["Sends prework that produces real timing data",
                           "Has the front-line adjusters map the current process",
                           "Time boxes every block in minutes",
                           "Brings privacy and IT into the room on purpose",
                           "Leaves with a signed baseline, scope and data owner"],
                "module": "work-discover",
            },
            {
                "kind": "cfo", "title": "The CFO's payback question", "minutes": 12,
                "persona": "Graham Lindqvist", "persona_role": "CFO, Northgate Mutual",
                "line": "Saving adjuster hours is nice but I don't pay salaries in hours. When do I get my $1.4M back, "
                        "and what am I actually saving in cash?",
                "situation": "The workshop baseline is 1.5 hours of keying per simple claim on about 36,000 simple claims "
                             "a year. An adjuster costs $95,000 a year fully loaded. Northgate loses about 17 adjusters a "
                             "year to retirement and turnover and backfills them all. The build costs $1.4M over 6 months; "
                             "licences, cloud and support cost $420,000 a year. The fraud analyst estimates duplicate and "
                             "inflated repair invoices at 0.4% of the $180M paid yearly on simple claims. Graham uses a 9% "
                             "discount rate.",
                "ask": "Give Graham the cash savings, the payback month and a three-year NPV.",
                "model": "Graham is right: hours are not cash until you stop hiring. The cash comes from two lines. "
                         "First, not backfilling 12 of the 17 adjusters who leave each year: 12 x $95,000 = $1.14M a year, "
                         "with no layoffs. Second, invoice leakage: 0.4% of $180M is $720,000, and I count only half, "
                         "$360,000, because we have not tested it yet. Gross $1.5M, minus $420,000 run cost, gives $1.08M "
                         "net a year, $90,000 a month. Build takes months 1 to 6. In months 7 to 12 we run at half "
                         "benefit, $45,000 a month, so year 1 recovers $270,000. The remaining $1.13M takes 12.6 months at "
                         "$90,000, so payback lands around month 25. Cash flows: year 1 minus $1.13M, years 2 and 3 plus "
                         "$1.08M each. At 9%, NPV is about $0.7M over three years. If leakage turns out to be zero, "
                         "payback moves to about month 30. The decision for Graham: approve hiring discipline in claims "
                         "as part of the case, or the savings never reach the P&L.",
                "rubric": ["Separates capacity from cash savings explicitly",
                           "Risk-adjusts the untested benefit and says why",
                           "Includes run costs and a ramp in the payback",
                           "States payback month and NPV with the arithmetic shown",
                           "Asks the CFO for the decision that makes savings real"],
                "module": "value-money",
            },
            {
                "kind": "cto", "title": "The CTO's objection", "minutes": 12,
                "persona": "Priya Raman", "persona_role": "CTO, Northgate Mutual",
                "line": "Injury claims carry medical notes. I will not send those to a model hosted in the US, and I need "
                        "proof it reads our documents correctly, including the ones in French.",
                "situation": "About 18% of Northgate's claims come from its Québec book and arrive in French, many with "
                             "handwritten clinic forms. Priya's security team runs a 10-week vendor security review. The "
                             "claims system's API allows reads and writes to claim notes. Your proposed design calls a "
                             "large language model for extraction and a smaller classifier for triage. She wants a written "
                             "answer before the steering committee approves a proof of concept.",
                "ask": "Answer Priya's residency, accuracy and security concerns in a way she can sign.",
                "model": "On residency: every component runs in a Canadian cloud region, the model included, and we get "
                         "the provider's written confirmation that prompts and outputs are not stored outside Canada or "
                         "used for training. Medical notes are redacted to the fields we need before any model sees them. "
                         "On accuracy: no claim about accuracy until we measure it on her documents. We build a test set "
                         "of 2,000 historical claims, including 360 French ones, labelled by her adjusters on 12 key "
                         "fields. The target is 95% field accuracy; anything below a confidence threshold goes to a human, "
                         "and we report English and French results separately. On security: we start her 10-week review "
                         "now, in parallel with contracting, not after. Phase 1 only reads from the claims system and "
                         "writes suggestions into a review queue, never straight into the claim, so a wrong answer costs "
                         "an adjuster a minute, not a wrong payment. I would ask Priya to name one security architect to "
                         "approve the design before the PoC starts.",
                "rubric": ["Keeps all processing, model included, in a Canadian region",
                           "Commits to measuring accuracy on the client's own documents",
                           "Reports French and English accuracy separately",
                           "Starts the security review in parallel, not after",
                           "Limits phase 1 to read access and human review"],
                "module": "data-gov",
            },
            {
                "kind": "poc", "title": "Scope the PoC", "minutes": 10,
                "persona": "Helen Osei", "persona_role": "VP Claims, Northgate Mutual",
                "line": "The committee will fund a proof of concept, but they have seen pilots that never end. Tell me "
                        "what we get, when, and how we will know it worked.",
                "situation": "The committee offers $180,000 and 10 weeks. Priya's conditions stand: Canadian hosting, "
                             "2,000 labelled claims, read-only access. Graham wants to see the numbers behind the $1.08M "
                             "case. Helen can free two senior adjusters for 4 hours a week. Your delivery team asks for 14 "
                             "weeks. The $180,000 is credited against the build if Northgate goes ahead.",
                "ask": "Write the PoC scope with hypotheses, success criteria and an exit gate.",
                "model": "Ten weeks, paid, two claim types: windshield and minor collision. Weeks 1 to 2: access, "
                         "labelling of the 2,000 claims by the two seniors, Canadian environment live. Weeks 3 to 6: "
                         "extraction and triage built and tested offline. Weeks 7 to 10: shadow mode on 300 live claims, "
                         "adjusters see suggestions but decide themselves. Three hypotheses with thresholds set now: "
                         "field accuracy of at least 95% on 12 fields, overall and in French; triage agreement with "
                         "senior adjusters of at least 85%; keying time cut from 1.5 hours to under 0.5 hours on shadow "
                         "claims. Run cost below $1.50 per claim. Out of scope: payments, fraud scoring, integration "
                         "writes. The gate on week 10: Helen, Priya and Graham meet for 45 minutes; if all four "
                         "thresholds pass, we go to build; if one fails, we fix or stop, no extension without a new "
                         "decision. To fit 10 weeks I cut the scope, not the measurement, and tell delivery so today.",
                "rubric": ["Limits scope to named claim types and a fixed duration",
                           "Sets numeric success thresholds before work starts",
                           "Runs shadow mode on live claims, not only offline tests",
                           "Lists what is out of scope",
                           "Defines a dated go, fix or stop gate with named deciders"],
                "module": "deal-poc",
            },
            {
                "kind": "steer", "title": "The steering committee", "minutes": 12,
                "persona": "Graham Lindqvist", "persona_role": "CFO, now chairing the steering committee",
                "line": "Helen leaves at the end of the month and I am chairing this now. The summary says mostly green. "
                        "Tell me what mostly means.",
                "situation": "PoC results: English field accuracy 96%, triage agreement 88%, keying time down to 0.4 "
                             "hours, cost $1.10 per claim. French handwritten clinic forms reached only 81% accuracy. "
                             "French claims are 18% of volume. Helen, the sponsor, has accepted a job elsewhere. Fixing "
                             "French handwriting would add about 8 weeks and $150,000. Without it, benefits fall about "
                             "15%, which moves payback from month 25 to about month 29.",
                "ask": "Deliver the bad news and get a decision from Graham today.",
                "model": "Mostly means three thresholds passed and one failed. English documents hit 96%, triage 88%, "
                         "keying time fell from 1.5 hours to 0.4, at $1.10 a claim. French handwritten forms reached 81%, "
                         "below the 95% we agreed. That is 18% of volume. Two options. Option A: go to build on English "
                         "and typed French now, route handwritten French to adjusters as today. Benefits drop about 15%: "
                         "net falls from $90,000 to about $71,000 a month and payback moves from month 25 to month 29. "
                         "Option B: delay build 8 weeks and spend $150,000 to fix handwriting, with no guarantee it "
                         "reaches 95%. I recommend A, with handwriting tested again in 6 months as a separate decision. "
                         "Second issue: the case needs an owner inside Claims after Helen leaves. I ask you to name the "
                         "new sponsor by Friday and to record both decisions in the log today. I will brief the new "
                         "sponsor myself next week.",
                "rubric": ["Says plainly which threshold failed and by how much",
                           "Restates the payback impact with new numbers",
                           "Offers two options with cost and delay",
                           "Makes one recommendation and keeps the other as a later decision",
                           "Asks for a named new sponsor by a date"],
                "module": "exec-steer",
            },
        ],
    },
    {
        "id": "factory",
        "title": "The factory's data platform",
        "client": "Brantwell Components, an Ontario and Ohio auto parts maker, wants predictive maintenance",
        "blurb": "A manufacturer asks for AI that predicts press failures. You find a data problem first. Seven rounds: an "
                 "RFI, a hard bid call, a plant-floor workshop, capex versus opex, an OT security objection and a sponsor "
                 "who retires.",
        "rounds": [
            {
                "kind": "rfp", "title": "The RFI arrives", "minutes": 10,
                "persona": "Tom Kowalczyk", "persona_role": "Your account executive",
                "line": "Brantwell sent an RFI for predictive maintenance with AI. Short document, no budget stated. Is "
                        "this real or are they shopping for ideas?",
                "situation": "Brantwell stamps and machines parts for car makers in three plants: Windsor and Kitchener in "
                             "Ontario, Toledo in Ohio. The 6-page RFI asks for an AI solution to predict failures on 46 "
                             "stamping presses and says unplanned downtime cost them about $17M last year. It asks "
                             "vendors to describe their approach, data needs and two references. Responses are due in 15 "
                             "days and four vendors are invited to present. The RFI was signed by the COO, Lorraine "
                             "Batiste.",
                "ask": "Tell Tom whether this is real and how you answer an RFI that has no budget.",
                "model": "It is real enough to answer: a COO signed it and they quoted a cost of downtime, which means "
                         "someone has already built the pain into a number. But an RFI is a request to learn, so the goal "
                         "is to shape the RFP that follows, not to price. I would check the $17M: 46 presses, and if a "
                         "press line costs about $9,000 an hour in lost contribution, $17M means roughly 1,900 unplanned "
                         "hours a year. That gives us a hypothesis to test, not a promise. Our answer stays short: our "
                         "approach in phases, starting with a two-week data assessment, because predictive maintenance "
                         "fails without failure history; the data we need, listed plainly (sensor history, work orders, "
                         "failure codes); two references with numbers. I would ask Tom to get us 30 minutes with the "
                         "maintenance director before the deadline, because if the RFP is written around our phase 1, we "
                         "start ahead.",
                "rubric": ["Treats the RFI as a chance to shape the RFP",
                           "Checks the stated downtime cost with simple arithmetic",
                           "Puts a data assessment ahead of model building",
                           "Lists the data needed in plain words",
                           "Asks for access to the maintenance director before the deadline"],
                "module": "deal-rfp",
            },
            {
                "kind": "bid", "title": "Bid or no bid on the RFP", "minutes": 8,
                "persona": "Marcus Ferreira", "persona_role": "Practice lead, AI and data",
                "line": "The RFP came back and it reads like our RFI answer. But they want a fixed price for the whole "
                        "thing, platform and models. Do we bid?",
                "situation": "The RFP asks for a fixed price covering a data platform for three plants, sensor retrofits "
                             "on Toledo's presses, and predictive models in production within 9 months. Your RFI meeting "
                             "with maintenance showed only Kitchener historizes sensor data; Windsor keeps 30 days; Toledo "
                             "has no sensors on 30 of its presses. Work orders have no failure code on about 40% of "
                             "records. Your firm's fixed-price projects over $1M lost margin twice last year. The likely "
                             "value is $1.9M.",
                "ask": "Bid, no bid, or bid differently, and why?",
                "model": "Bid differently. The need is real and the RFP follows our thinking, so walking away hands it to "
                         "a competitor who will promise models in 9 months on data that does not exist. But a fixed price "
                         "on everything is a trap: we cannot price models when 40% of work orders lack failure codes and "
                         "Toledo has no sensors on 30 presses. I would bid a fixed price for what we can estimate, the "
                         "platform and the data assessment, about $1.1M, and time and materials with a cap for the "
                         "models, with a gate after the assessment. The sensor retrofit goes to a specialist partner on "
                         "their price. In the response I say why, in one page: fixed price for the known, a capped budget "
                         "for the unknown, and a decision point where Brantwell can stop. Before we submit, I ask "
                         "procurement in the questions window whether a variant bid is allowed; if it is not and they "
                         "insist on one fixed price, we price the risk at 25% contingency or decline.",
                "rubric": ["Recommends a bid structure, not just yes or no",
                           "Links the pricing risk to the specific data gaps",
                           "Splits fixed price for the known from capped T&M",
                           "Checks with procurement that a variant bid is allowed",
                           "States the fallback if variants are refused"],
                "module": "deal-blueprint",
            },
            {
                "kind": "workshop", "title": "The plant-floor workshop", "minutes": 12,
                "persona": "Andre Mbeki", "persona_role": "Maintenance director, Brantwell Components",
                "line": "My people fix presses, they don't sit in workshops. You get two hours at Kitchener between "
                        "shifts. Make it worth their time.",
                "situation": "You won with the phased bid. The first job is a two-week data and readiness assessment. "
                             "Andre gives you two hours at Kitchener with 4 maintenance technicians, a reliability "
                             "engineer, the plant's OT network engineer and the IT data lead. Kitchener has 3 years of "
                             "sensor history on 16 presses and 41 recorded major failures in that time. You need to know "
                             "whether there is enough signal to predict anything.",
                "ask": "Plan the two hours and say what would make you stop the AI part.",
                "model": "No slides. We meet at a press. 14:00 to 14:20: Andre states the goal, fewer surprise "
                         "stoppages, and I explain what a model needs: a failure, and data from the days before it. "
                         "14:20 to 15:00: the technicians walk us through the last 10 major failures from memory and "
                         "the work orders, and we mark which ones gave warnings (noise, heat, pressure drift) and how "
                         "early. 15:00 to 15:40: the reliability engineer and IT lead check whether those warnings show "
                         "in the sensor history. 15:40 to 16:00: we agree on the failure modes worth predicting and who "
                         "cleans up failure codes. My stop rule, said out loud: 41 failures over 16 presses is thin. If "
                         "fewer than about 20 share a failure mode with visible warning signs, we do not build a "
                         "predictive model yet; we build condition alerts with fixed thresholds and fix the work-order "
                         "data for a year. That is still worth money and it is honest.",
                "rubric": ["Runs the session at the press with the technicians",
                           "Uses real past failures to test for warning signals",
                           "Time boxes the two hours",
                           "States a stop rule tied to the count of labelled failures",
                           "Offers a simpler alternative if the data is too thin"],
                "module": "data-ready",
            },
            {
                "kind": "cfo", "title": "Capex, opex and payback", "minutes": 12,
                "persona": "Sunil Varma", "persona_role": "CFO, Brantwell Components",
                "line": "I see a platform, sensors and models. Which of this is capex, which is opex, and when does "
                        "the plant see the money?",
                "situation": "The assessment found enough signal for hydraulic and bearing failures, which cause about "
                             "half of unplanned downtime. Costs: data platform build $1.1M plus $260,000 a year in cloud "
                             "and support; Toledo sensor retrofit $380,000; models $450,000. Downtime is 1,900 hours a "
                             "year at $9,000 an hour. The reliability engineer expects a 15% cut in unplanned downtime "
                             "once models run on all plants. Maintenance overtime is $800,000 a year. Brantwell can "
                             "capitalize hardware and some build labour.",
                "ask": "Give Sunil the capex and opex split, the risk-adjusted benefit and the payback month.",
                "model": "Split first. Capex: Toledo sensors, $380,000, plus the part of build labour your auditors "
                         "allow to capitalize; opex: cloud and support, $260,000 a year, and any SaaS. Total one-time "
                         "spend $1.93M. Benefit: 15% of 1,900 hours is 285 hours x $9,000 = $2.57M a year. I count 60% "
                         "of it, $1.54M, because the models are not proven across three plants. Add 25% off overtime, "
                         "$200,000. Minus $260,000 run cost: net $1.48M a year, about $123,000 a month. Timing: platform "
                         "months 1 to 6, models live at Kitchener month 9, all plants month 12. Months 10 to 12 at half "
                         "rate bring about $185,000. The remaining $1.75M takes about 14 months at full rate, so payback "
                         "lands near month 26. If the 15% cut proves to be 10%, payback moves to about month 35. I would "
                         "ask Sunil to fund in two stages: platform and Kitchener now, $1.3M, other plants after the "
                         "month 12 results.",
                "rubric": ["Separates capex from opex with amounts",
                           "Shows downtime hours times hourly cost",
                           "Applies a stated risk adjustment to unproven benefit",
                           "Gives a payback month with ramp timing and a downside case",
                           "Proposes staged funding with a gate"],
                "module": "value-case",
            },
            {
                "kind": "cto", "title": "The OT security objection", "minutes": 12,
                "persona": "Karen Liu", "persona_role": "VP Engineering and OT, Brantwell Components",
                "line": "Our press controllers have never touched the internet and they never will. You want to pipe "
                        "plant data to a cloud. Convince me this won't stop a line.",
                "situation": "Brantwell's plant networks are segmented from the office network, following the layered "
                             "Purdue model, and a customer audit last year referenced the IEC 62443 standard. Press "
                             "controllers feed a plant historian at each site. Karen also worries about cloud egress costs "
                             "and lock-in: the proposal stores raw sensor data at one-second resolution, about 2 TB a "
                             "month across three plants. A ransomware attack shut a competitor's plant for 9 days last "
                             "year.",
                "ask": "Answer Karen on safety, security and total cost.",
                "model": "Agree with the principle: nothing in the cloud ever talks to a press controller. Data moves one "
                         "way. We read from each plant's historian, not the controllers, through an edge gateway in the "
                         "plant's demilitarized zone that only sends outbound; if she wants, a hardware one-way gateway "
                         "makes return traffic physically impossible. No write path exists in phase 1 or 2: models send "
                         "alerts to the maintenance team's screens, people decide. That design goes through her team's "
                         "62443 review before anything is installed. On cost: we do not need one-second raw data in the "
                         "cloud. The edge gateway sends one-minute aggregates plus raw windows around events, which cuts "
                         "volume from about 2 TB to under 100 GB a month, and the raw data stays in the plant historian. "
                         "On lock-in: data lands in open file formats in Brantwell's own cloud account, so a change of "
                         "vendor means moving models, not data. I would ask Karen to co-sign the architecture before the "
                         "Kitchener start.",
                "rubric": ["Rules out any write path to press controllers",
                           "Reads from the historian through a one-way edge gateway",
                           "Submits the design to the client's OT security review",
                           "Reduces data volume to control cloud cost",
                           "Keeps data in open formats in the client's account"],
                "module": "mod-arch",
            },
            {
                "kind": "poc", "title": "Scope the Kitchener pilot", "minutes": 10,
                "persona": "Andre Mbeki", "persona_role": "Maintenance director, Brantwell Components",
                "line": "If this thing sends my techs ten false alarms a week they will ignore it by March. What exactly "
                        "will you prove at Kitchener?",
                "situation": "Stage one is funded: platform plus a Kitchener pilot on 8 transfer presses, 12 weeks. "
                             "Those 8 presses had 23 of the 41 major failures in 3 years, mostly hydraulic. Andre's team "
                             "can act on an alert if it comes at least 5 days ahead. Each avoided failure saves about 14 "
                             "hours of downtime, so about $126,000. His technicians currently do monthly manual "
                             "inspections.",
                "ask": "Define the pilot's hypotheses, success thresholds and the alarm budget.",
                "model": "Twelve weeks, 8 presses, hydraulic and bearing failures only. Weeks 1 to 4: train on 3 years of "
                         "history and back-test on the last 9 months, which the model never saw. Weeks 5 to 12: live "
                         "alerts to two named technicians, who log every alert as true, false or unclear. Success, "
                         "agreed with Andre now: in the back-test, the model flags at least 60% of failures 5 or more "
                         "days ahead; live, no more than 2 false alarms per press per month, so at most about 16 a month "
                         "for the pilot; technicians rate at least 70% of alerts as worth a look. With 23 failures in 3 "
                         "years, we may see only 2 or 3 real failures live, so the back-test carries the statistical "
                         "weight and the live phase tests trust and workload. Out of scope: other plants, automatic work "
                         "orders. Gate at week 12 with Andre, Sunil and Karen: one avoided failure pays about $126,000, "
                         "so go to Windsor if thresholds pass.",
                "rubric": ["Fixes presses, failure modes and duration",
                           "Back-tests on held-out history before going live",
                           "Sets a false alarm budget per press per month",
                           "Admits the small failure sample and what it means",
                           "Ties the gate to named deciders and the next plant"],
                "module": "ai-usecase",
            },
            {
                "kind": "steer", "title": "New COO, new priorities", "minutes": 12,
                "persona": "Victor Hale", "persona_role": "New COO, Brantwell Components",
                "line": "Lorraine retired and I inherited this. I have to cut 30% from every program this year. Why "
                        "should this one survive, and which part goes?",
                "situation": "Kitchener pilot results: back-test caught 15 of 23 failures (65%) at least 5 days ahead; "
                             "live, 1.4 false alarms per press per month; one real hydraulic failure caught 8 days ahead, "
                             "about $126,000 saved. Remaining plan: Windsor and Toledo, $630,000 including the $380,000 Toledo sensors. "
                             "The Toledo plant manager has delayed data access for 7 weeks, citing union consultation on "
                             "monitoring. Victor's 30% cut on the remaining $630,000 is about $189,000.",
                "ask": "Recommend what to cut and secure Victor's support.",
                "model": "Start with what he needs: a 30% cut, with proof the rest is worth keeping. The pilot passed: 65% "
                         "of failures flagged 5 days ahead, 1.4 false alarms per press per month against a limit of 2, and "
                         "one caught failure already paid back about $126,000. My recommendation: cut Toledo from this "
                         "year, which saves the $380,000 retrofit and more than meets the 30%. Toledo is also where we "
                         "are blocked: data access is 7 weeks late pending union consultation, and pushing it now would "
                         "cost trust for little gain. Keep Windsor, which has sensors and a willing plant manager. That "
                         "moves full payback from about month 26 to about month 31, and I would show him the revised "
                         "curve. Then two asks: confirm himself as sponsor in writing, since this program has had no "
                         "sponsor for a month, and let HR lead the Toledo consultation so we return next year with access "
                         "agreed. I log the scope cut and the new sponsor today.",
                "rubric": ["Opens with the new sponsor's constraint, not the project history",
                           "Summarizes pilot results against agreed thresholds",
                           "Recommends a specific cut that meets the target",
                           "Restates payback after the cut",
                           "Asks the new COO to confirm sponsorship in writing"],
                "module": "exec-politics",
            },
        ],
    },
    {
        "id": "city",
        "title": "The city's permit system",
        "client": "City of Cedar Ridge, Washington, replacing its 1997 mainframe permit system",
        "blurb": "Public procurement, a best-value score, a mainframe nobody wants to touch, a finance director who "
                 "thinks in ten-year horizons, and a migration that hits old data. Seven rounds with a public client.",
        "rounds": [
            {
                "kind": "rfp", "title": "The public RFP", "minutes": 10,
                "persona": "Nadia Price", "persona_role": "Your public-sector account lead",
                "line": "Cedar Ridge posted the permit modernization RFP. It is public, best value, 70 technical and 30 "
                        "price. Tell me what is pass or fail before we spend a dollar.",
                "situation": "Cedar Ridge, population 310,000, issues about 11,500 building permits a year on a COBOL "
                             "system running on the county's shared mainframe since 1997. Median time to issue a "
                             "residential permit is 74 days and the backlog is 2,300. The RFP has 9 mandatory "
                             "requirements, a technical minimum of 70% to reach price opening, a written questions period "
                             "of 10 days and no contact with city staff outside it. It allows a configured SaaS platform "
                             "or custom build.",
                "ask": "What are the pass or fail items and how do you use the questions period?",
                "model": "In public procurement the mandatories and the technical minimum decide before price does. "
                         "Any missed mandatory and we are out, however good the solution. So first I list the 9 "
                         "mandatories in a compliance matrix and mark who signs each one, including insurance levels, "
                         "accessibility conformance for the public portal and data hosting in the US. Second, the 70% "
                         "technical minimum: we must score high on the technical 70 points to have our price opened, so "
                         "the response is written to the scoring grid, heading by heading. Third, the rule on contact: "
                         "no calls to city staff, and Nadia's team needs to hear that too, because one breach can "
                         "disqualify us. In the questions period I ask in writing: how permit fees post to the county's "
                         "financial system today, how many years of history must be migrated, and whether phased "
                         "go-live by permit type is acceptable. Every bidder sees the answers, so I ask neutral questions "
                         "that still shape the scope.",
                "rubric": ["Lists mandatories in a compliance matrix with owners",
                           "Explains the technical minimum before price opening",
                           "Warns the team about the no-contact rule",
                           "Asks written questions on fees, history and phasing",
                           "Remembers answers are shared with every bidder"],
                "module": "deal-public",
            },
            {
                "kind": "bid", "title": "Bid as prime or partner", "minutes": 8,
                "persona": "Marcus Ferreira", "persona_role": "Practice lead, software modernization",
                "line": "We are not a permitting software company. A SaaS vendor wants us as their integration partner. "
                        "Do we bid alone, with them, or not at all?",
                "situation": "The questions period confirmed 15 years of permit history must be migrated, fees post to "
                             "the county financial system through a nightly mainframe batch, and phased go-live is "
                             "welcome. The SaaS vendor has 40 US city customers and a standard permitting product, but no "
                             "mainframe integration experience. Your firm has done three mainframe integrations for public "
                             "bodies. Building permits custom would cost about twice the SaaS route. Pursuit cost is "
                             "about $45,000.",
                "ask": "Recommend a bid structure and explain it to Marcus in under five minutes.",
                "model": "Bid, as prime contractor with the SaaS vendor as subcontractor. Building custom permitting "
                         "software at twice the cost would lose on price and the city would carry the maintenance. The "
                         "SaaS product covers the permit workflow most cities share; the hard part of this RFP is "
                         "everything around it: mainframe integration, fee posting, 15 years of data and a phased "
                         "cutover. That is our strength, with three public mainframe references. As prime we own the "
                         "city relationship and the integration risk, which is where projects like this fail. Conditions "
                         "before we commit: the vendor signs a teaming agreement with fixed licence prices for 5 years, "
                         "their product meets all 9 mandatories, and they accept our cutover plan. The $45,000 pursuit "
                         "is justified if each partner's role is clear in the response, because evaluators score a team "
                         "that knows who does what. If the vendor will not fix licence prices, we do not bid: we would "
                         "carry price risk we cannot control.",
                "rubric": ["Chooses a structure and states the prime contractor",
                           "Rejects custom build with a cost reason",
                           "Places the firm's value in integration and migration",
                           "Sets conditions for the teaming agreement",
                           "Names the condition that would stop the bid"],
                "module": "deal-rfp",
            },
            {
                "kind": "workshop", "title": "The workshop that splits", "minutes": 12,
                "persona": "Rosa Delgado", "persona_role": "Permit center manager, City of Cedar Ridge",
                "line": "My plan reviewers want every form online. Inspections wants nothing changed until their tablets "
                        "work. IT wants nothing near the mainframe. Good luck with Tuesday.",
                "situation": "You won the contract. The kickoff workshop is a full morning with 14 people: permit "
                             "technicians, plan reviewers, two inspectors, IT, the county mainframe team and the deputy "
                             "city manager, Owen Brooks, who sponsors the project. The first go-live must be chosen: there "
                             "are 38 permit types; residential decks, fences and re-roofs make up about 1,900 permits a "
                             "year with simple rules. Inspections and IT have opposite fears.",
                "ask": "Run the workshop so it ends with an agreed first release, not a list of complaints.",
                "model": "I open by naming the decision: by noon we choose the first permit types for go-live and what "
                         "they need from IT and inspections. Owen states the goal and leaves the room until 11:30, so "
                         "staff speak freely. 9:00 to 9:40, 1-2-4-All on one question: what would make the first "
                         "release safe for your team? Everyone writes alone first, so the loudest voice does not set the "
                         "list. 9:40 to 10:30: we score the 38 permit types on volume and rule complexity on the wall; "
                         "decks, fences and re-roofs come out top on simplicity. 10:45 to 11:30: inspectors and IT each "
                         "state their minimum condition. Inspectors keep paper for phase 1. IT gets read-only mainframe "
                         "access and fees through the existing batch. 11:30 to 12:00: Owen returns, hears the proposal "
                         "and decides. I send the decision log with owners by 3 p.m.",
                "rubric": ["States the decision the workshop must produce up front",
                           "Uses a structure where everyone writes before speaking",
                           "Scores options visibly on agreed criteria",
                           "Turns each group's fear into a stated minimum condition",
                           "Gets the sponsor's decision and sends a log the same day"],
                "module": "work-facilitate",
            },
            {
                "kind": "cfo", "title": "The ten-year question", "minutes": 12,
                "persona": "Martin Okafor", "persona_role": "Finance director, City of Cedar Ridge",
                "line": "Council will ask me why we spend $2.4M when the old system still issues permits. And a payback "
                        "over four years needs a better story than faster permits.",
                "situation": "Implementation: $2.4M over 9 months. SaaS licences: 48 staff users at $9,000 a year plus a "
                             "$48,000 public portal, $480,000 a year. The permit system's share of the county mainframe "
                             "charge is $620,000 a year, which ends at decommissioning. Paper, printing and courier cost "
                             "$90,000 a year. Five permit technician vacancies would no longer need filling, about $88,000 "
                             "each loaded. Two contract COBOL programmers bill $210 an hour; both plan to retire by 2028. "
                             "The city discounts at 4%.",
                "ask": "Give Martin the net savings, the payback and a ten-year NPV he can present to council.",
                "model": "Net savings first. Mainframe share ends: $620,000. Paper and courier: $90,000. Five vacancies "
                         "not refilled: 5 x $88,000 = $440,000. Total $1.15M a year, minus $480,000 in licences: $670,000 "
                         "net, about $56,000 a month. Payback: $2.4M divided by $56,000 is about 43 months after go-live, "
                         "so roughly month 52 from contract. That is long, and I would say so. Over ten years, at 4%, "
                         "nine years of $670,000 starting after year one are worth about $4.8M today, so NPV is about "
                         "$2.4M. The stronger council argument is the risk of doing nothing. The only two people who can "
                         "change the COBOL code retire by 2028, and a failure in fee posting stops permit revenue. Fixing "
                         "that later, in a hurry, costs more than $2.4M. I would show council three lines: what we save "
                         "each year, what it costs over ten years, and what happens in 2028 if we wait. Martin's "
                         "decision is to fund it from the capital plan rather than the operating budget.",
                "rubric": ["Lists each savings line with its amount",
                           "Nets licence costs out of the savings",
                           "Gives payback from go-live and from contract",
                           "Calculates a ten-year NPV at the city's rate",
                           "Frames the risk of doing nothing with a date"],
                "module": "value-case",
            },
            {
                "kind": "cto", "title": "The mainframe objection", "minutes": 12,
                "persona": "Gary Lindholm", "persona_role": "County mainframe systems manager",
                "line": "Parcel, tax and fees all live on my mainframe in VSAM files with no APIs. You want real-time "
                        "integration? Nobody writes to my files except the batch jobs.",
                "situation": "The new permit platform needs parcel and owner data at application time, and fees must post "
                             "to the county financial system, which runs on the same mainframe. Today a nightly batch "
                             "posts fees. The county mainframe team is three people and changes go through a monthly "
                             "release window. The SaaS vendor's default design calls the mainframe in real time. Gary "
                             "controls the access, and a project in 2019 broke tax billing for two days.",
                "ask": "Propose an integration design Gary will accept.",
                "model": "Gary is right to protect the batch jobs, and the design should not need him to change them in "
                         "phase 1. Parcel and owner data: a nightly extract the mainframe already knows how to produce, "
                         "loaded into a small read store in the cloud, so the permit platform reads that and never calls "
                         "the mainframe. Parcel data changes rarely, so a day's lag is acceptable; I would check that "
                         "with Rosa. Fees: the platform writes payments to a file in exactly the format of today's fee "
                         "batch, and Gary's existing job picks it up. Between the SaaS platform and the county we place "
                         "a thin translation layer we own, an anti-corruption layer, so mainframe formats never leak "
                         "into the new system and the mainframe can be retired later without touching the platform. "
                         "We run old and new fee posting in parallel for 4 weeks and reconcile daily to the cent. I ask "
                         "Gary for two hours a week of one person's time, inside his monthly release window.",
                "rubric": ["Avoids changes to mainframe batch jobs in phase 1",
                           "Uses a nightly extract and read store for parcel data",
                           "Reuses the existing fee batch file format",
                           "Introduces an anti-corruption layer for later retirement",
                           "Plans a parallel run with daily reconciliation"],
                "module": "mod-patterns",
            },
            {
                "kind": "poc", "title": "Scope the first release", "minutes": 10,
                "persona": "Owen Brooks", "persona_role": "Deputy city manager and project sponsor",
                "line": "Council wants to see something real before the summer building season. What can residents use "
                        "by May, and how will I know it worked?",
                "situation": "It is January. The first release covers decks, fences and re-roofs, about 1,900 permits a "
                             "year, with a median issue time today of 21 days for these types. About 160 of them arrive "
                             "each month in season. The integration design is agreed. Rosa can assign 2 technicians to "
                             "test. Council meets on June 10.",
                "ask": "Define the first release, its measures and the decision on June 10.",
                "model": "First release, live on May 1: residents apply and pay online for decks, fences and re-roofs, "
                         "with parcel lookup from the nightly extract and fees through the existing batch. Inspections "
                         "stay on paper. Weeks 1 to 8: configuration and integration; weeks 9 to 12: Rosa's two "
                         "technicians test 50 past applications end to end; weeks 13 to 16: parallel fee posting. "
                         "Measures, baseline stated: median issue time for these types falls from 21 days to 5 or fewer; "
                         "at least 60% of applications arrive online by the end of May; zero unreconciled fee "
                         "differences in 4 weeks of parallel run; fewer than 5% of applications need a phone call to "
                         "fix. For council on June 10, Owen presents five weeks of real data, about 200 permits, and asks "
                         "for one decision: go ahead with the next 12 permit types in the fall. If fee reconciliation "
                         "fails, May 1 slips; we do not go live with money that does not balance.",
                "rubric": ["Fixes the permit types and a go-live date",
                           "Keeps inspections out of the first release",
                           "States baselines and numeric targets",
                           "Makes fee reconciliation a hard go-live condition",
                           "Prepares one decision for the June council meeting"],
                "module": "deal-poc",
            },
            {
                "kind": "steer", "title": "The migration slips", "minutes": 12,
                "persona": "Martin Okafor", "persona_role": "Finance director, acting sponsor",
                "line": "Owen left for the county last week and I am sponsoring this until council names someone. I "
                        "hear the migration is in trouble. How much trouble?",
                "situation": "The first release went live and met its targets: median issue time 4 days, 68% online, fees "
                             "reconciled. The full migration of 15 years of history has hit a problem: the county "
                             "renumbered parcels in 2009, and 18% of records before 2009, about 21,000, do not match "
                             "current parcels. Matching them by hand takes about 10 weeks of two people, $95,000. The "
                             "mainframe decommissioning date, which ends the $620,000 charge, depends on finishing "
                             "migration.",
                "ask": "Give Martin the bad news and options that protect the savings.",
                "model": "Start with the facts. The first release works: 4 days median against 21, 68% online, fees "
                         "balanced. The migration is the problem: about 21,000 permits from before 2009 do not match "
                         "current parcel numbers because of the county's renumbering. Fixing them by hand costs 10 weeks "
                         "and $95,000, and every month the mainframe stays on costs about $52,000 of the $620,000 annual "
                         "charge. Three options. A: match all 21,000 by hand, finish 10 weeks late, $95,000 plus about "
                         "$120,000 of extra mainframe months. B: migrate the records since 2009 and keep the older ones "
                         "in a read-only archive staff can search, on time, about $30,000 for the archive. C: try "
                         "automatic matching on addresses first, 3 weeks, then decide. I recommend B: staff look up "
                         "pre-2009 permits about 40 times a month, and an archive serves that. I ask Martin to approve B "
                         "today and to ask council to confirm a permanent sponsor at its next meeting.",
                "rubric": ["Opens with what worked and then the problem, plainly",
                           "Quantifies delay cost using the mainframe charge",
                           "Offers at least three options with costs",
                           "Recommends one option with a usage reason",
                           "Asks for a decision today and a permanent sponsor"],
                "module": "exec-steer",
            },
        ],
    },
    {
        "id": "interview",
        "title": "The interview loop",
        "client": "Halyard Digital, an AI and data consultancy, hiring a Strategy and Innovation Lead",
        "blurb": "Six rounds modelled on real consultancy and AI firm loops: a deal story, a whiteboard blueprint, a "
                 "business case aloud, agents explained to a CFO, a workshop gone wrong and your first 90 days.",
        "rounds": [
            {
                "kind": "story", "title": "Tell me about a deal you shaped", "minutes": 10,
                "persona": "Elena Sorensen", "persona_role": "Partner, Halyard Digital",
                "line": "Pick one deal you shaped from the first conversation. What did the client think they needed, "
                        "what did you change, and what happened?",
                "situation": "This is the opening behavioural round. Elena interviews for judgement and for numbers: she "
                             "wants a deal where you changed the scope, not one where you wrote a good proposal. She will "
                             "interrupt to ask what you personally did and what the result was in money or time. Think of "
                             "a real deal; the model answer uses an example of a regional food distributor that asked "
                             "for a chatbot.",
                "ask": "Tell the story in about three minutes, with your own role and the outcome.",
                "model": "A food distributor with 1,200 trade customers asked us for a customer service chatbot, about a "
                         "$300,000 request. In discovery I pulled 3 months of contact logs and found 46% of calls were "
                         "one question: where is my order. A chatbot would answer it, but the root cause was that "
                         "delivery times lived only in the drivers' handheld system. I proposed a smaller first phase: "
                         "push delivery windows from the routing system to customers by text message, $90,000, eight "
                         "weeks, with the chatbot as phase 2 only if calls stayed high. My part was the discovery "
                         "analysis, the reframed proposal and convincing our account lead that a smaller first deal "
                         "would grow. Where-is-my-order calls fell 38% in three months, which freed about 2 agents. The "
                         "client then bought a $420,000 phase 2 for order changes. What I would do differently: involve "
                         "their IT team in week one, because integration access cost us three weeks.",
                "rubric": ["Contrasts what the client asked for with what they needed",
                           "Uses evidence from discovery with a number",
                           "Separates own contribution from the team's",
                           "States the outcome in money or time",
                           "Names one thing they would do differently"],
                "module": "role-toolkit",
            },
            {
                "kind": "blueprint", "title": "Whiteboard a solution", "minutes": 15,
                "persona": "Jamal Whitaker", "persona_role": "Principal architect, Halyard Digital",
                "line": "A grocery chain with 85 stores wants an AI assistant for store managers. Here is the "
                        "whiteboard. Ask me what you need, then draw it.",
                "situation": "Jamal plays the client and answers questions. If asked: store managers search a 600-page "
                             "operations manual, HR policies and weekly promotions; the chain runs Microsoft 365, a "
                             "store-level sales data warehouse and a separate HR system; managers use tablets; policies "
                             "differ for union and non-union stores. They want answers like how do I handle a recall or "
                             "what were my top lines last week. Budget and timing are not fixed.",
                "ask": "Ask your discovery questions, then draw and explain the blueprint.",
                "model": "First, questions: what are the top 20 questions managers ask today and who answers them, how "
                         "current are the documents, which data can a manager see, and what does a wrong answer cost, "
                         "for example on a food recall. Then the blueprint, left to right. Sources: manual, HR policies, "
                         "promotions, the sales warehouse. Two paths. Documents go through ingestion and chunking into "
                         "a search index that keeps the store type and document date as metadata, so union stores get "
                         "union rules. Sales questions go to a small set of approved queries on the warehouse, not "
                         "free-form SQL. A model sits in the middle and answers with citations, using the manager's "
                         "existing Microsoft sign-in and store permissions. Around it: an evaluation set of 200 real "
                         "questions with expected answers, logging, and a rule that recalls and safety always link to "
                         "the source page and a phone number. Phasing: documents only in 10 stores first, sales "
                         "questions second, after the evaluation passes 90%.",
                "rubric": ["Asks discovery questions before drawing",
                           "Separates document answers from data queries",
                           "Handles permissions and union rules explicitly",
                           "Includes an evaluation set and logging",
                           "Proposes phasing with a measurable gate"],
                "module": "deal-blueprint",
            },
            {
                "kind": "case", "title": "Build the business case aloud", "minutes": 15,
                "persona": "Claire Bouchard", "persona_role": "Director, strategy practice, Halyard Digital",
                "line": "A logistics firm processes 480,000 supplier invoices a year by hand. They ask if AI extraction is "
                        "worth it. Walk me through the case, out loud, with numbers.",
                "situation": "If asked, Claire gives: each invoice costs about $4.10 to process today, mostly clerk time; "
                             "30 clerks; error rate 2.5%, with each error costing about $40 to fix; the vendor quotes "
                             "$350,000 to implement and $0.25 per invoice to run; the client expects 80% of invoices to "
                             "go straight through, the rest checked by a person at about half today's cost. Clerk "
                             "turnover is 20% a year.",
                "ask": "Structure the case, do the arithmetic aloud and give a recommendation.",
                "model": "Structure: baseline, new cost, savings, one-time cost, payback, risks. Baseline: 480,000 x $4.10 "
                         "= about $1.97M a year, plus errors: 2.5% is 12,000 errors x $40 = $480,000. New cost: run fee "
                         "480,000 x $0.25 = $120,000. The 20% that need a person, 96,000 invoices, at half today's cost, "
                         "$2.05, is about $197,000. Straight-through invoices still need oversight; I would add one clerk "
                         "role, call it $60,000. New processing cost about $377,000 against $1.97M: savings about $1.59M. "
                         "If errors halve, add $240,000. I would not count the error saving until measured, so call it "
                         "$1.59M. But savings are only cash if clerk headcount falls; at 20% turnover, 6 clerks leave a "
                         "year, so the full saving arrives over about 2 to 3 years. Even at half, $800,000 a year, the "
                         "$350,000 pays back in about 5 to 6 months. Recommendation: go, with a 6-week test on 5,000 "
                         "invoices to confirm the 80% straight-through rate, the assumption that drives everything.",
                "rubric": ["States the case structure before calculating",
                           "Computes the baseline cost correctly",
                           "Includes run cost and human review of exceptions",
                           "Explains how capacity turns into cash over time",
                           "Names the critical assumption and how to test it"],
                "module": "value-case",
            },
            {
                "kind": "explain", "title": "Explain agents to our CFO", "minutes": 8,
                "persona": "Robert Nakamura", "persona_role": "CFO of a client, playing himself in the interview",
                "line": "Everyone tells me agents are the next thing. In two minutes and without jargon, what is an AI "
                        "agent and why should I care, or not?",
                "situation": "Halyard asks a client CFO to sit in on final rounds. Robert runs finance for a 3,000-person "
                             "distributor. He has approved one AI project, a forecasting tool, and found the vendor "
                             "promises too optimistic. He wants a plain explanation, one example from finance, the risk "
                             "and what it costs. He will stop you if you use a word he does not know.",
                "ask": "Explain agents to Robert in about two minutes.",
                "model": "A chatbot answers a question. An agent is given a goal and is allowed to take a few steps "
                         "on its own to reach it: look something up, use a system, check the result, and hand it back. "
                         "Think of a junior analyst who can use three of your systems but must ask before anything "
                         "important. In finance, a sensible first agent matches supplier invoices to purchase orders "
                         "and receipts, chases missing documents by email, and leaves a prepared file for a person to "
                         "approve. Why care: that work is repetitive and rule-heavy, and agents now do a good share of "
                         "it. Why be careful: every step can go wrong, and errors add up across steps, so the agent "
                         "never pays anyone on its own. What it costs: the model fees are usually small, often cents per "
                         "task; the real cost is connecting systems, testing on your own data and the controls. My "
                         "advice: start with one process where you can count errors before and after, and expect a "
                         "pilot to tell you the true number.",
                "rubric": ["Defines an agent in one plain sentence",
                           "Uses an analogy a CFO already understands",
                           "Gives one concrete finance example",
                           "Names compounding errors and a human approval point",
                           "Says where the real cost lies"],
                "module": "exec-translate",
            },
            {
                "kind": "conflict", "title": "A workshop went sideways", "minutes": 10,
                "persona": "Elena Sorensen", "persona_role": "Partner, Halyard Digital",
                "line": "Tell me about a workshop that went badly. Not a small hiccup, a real one. What did you do in the "
                        "room and after?",
                "situation": "Elena is testing composure and facilitation. She wants a real moment where control slipped: "
                             "a senior person took over, two departments fought, or the room went silent. She will ask "
                             "what you said word for word and what changed afterwards. The model answer uses a hospital "
                             "scheduling workshop where the VP of Operations and the IT director clashed in front of 12 "
                             "people.",
                "ask": "Tell the story, including what you said and what you changed afterwards.",
                "model": "At a hospital network, I ran a scheduling discovery workshop with 12 people. Forty minutes in, "
                         "the VP of Operations said IT had blocked every improvement for five years, and the IT director "
                         "answered that Operations never gave requirements. The room went quiet. I called a 10-minute "
                         "break, which bought time. With both of them, separately, I asked the same question: what would "
                         "you need to see by noon to call this morning useful? Their answers overlapped: a short list of "
                         "fixes with owners. After the break I said: we have two views on why things stalled, both "
                         "recorded, and we will not settle that today; today we pick three fixes and who owns each. I "
                         "switched to silent writing so everyone, not just those two, contributed. We left with three "
                         "fixes. Afterwards I met both together for 30 minutes and agreed a joint owner model. What I "
                         "changed for good: I now interview senior attendees one to one before any workshop.",
                "rubric": ["Describes a real conflict with specifics",
                           "Explains an in-room action and its reason",
                           "Quotes or paraphrases what they actually said",
                           "Shows how the session still produced decisions",
                           "Names a lasting change in their practice"],
                "module": "work-facilitate",
            },
            {
                "kind": "plan", "title": "Your first 90 days", "minutes": 10,
                "persona": "Claire Bouchard", "persona_role": "Director, strategy practice, Halyard Digital",
                "line": "Say we hire you. Sales wants you on deals in week one, delivery wants you to learn our methods. "
                        "What do your first 30, 60 and 90 days look like?",
                "situation": "Halyard has 220 people, three practices (AI, data, software modernization), 14 open "
                             "pursuits and a win rate of about 30% on proposals. The last person in the role left after 8 "
                             "months; sales said they were too slow, delivery said they sold things nobody could build. "
                             "Claire wants a plan with measurable outcomes and wants to know how you will earn both teams' "
                             "trust.",
                "ask": "Lay out your 30, 60 and 90 day plan with measurable goals.",
                "model": "Days 1 to 30, learn and be useful: meet the 3 practice leads and the top 5 account leads one to "
                         "one, read the last 10 won and 10 lost proposals, and sit on 3 live pursuits as the second "
                         "voice, not the lead. Deliverable: a one-page note on why we win and lose, shared with sales and "
                         "delivery together. Days 31 to 60, early wins: own 2 pursuits end to end, with a delivery lead "
                         "co-signing every estimate, which answers the last person's problem directly. Build a reusable "
                         "discovery kit from what I saw in the won deals. Days 61 to 90, set my measures: win rate on my "
                         "pursuits, days from first meeting to proposal, and estimate accuracy on anything that reaches "
                         "delivery. Target: help move the win rate from 30% toward 35% over two quarters, and no deal I "
                         "shape starts delivery with an unresolved scope gap. I would ask Claire to review the plan with "
                         "me at day 30 and day 90.",
                "rubric": ["Splits the plan into three dated phases",
                           "Builds trust with both sales and delivery explicitly",
                           "Addresses the predecessor's failure directly",
                           "Sets measurable goals, including win rate",
                           "Asks for scheduled check-ins with the manager"],
                "module": "role-90",
            },
        ],
    },
]


BRIEFS = [
    {
        "id": "contactcentre", "kind": "case", "module": "value-case", "title": "Agent assist for the call centre",
        "situation": "Pinecrest Telecom, a fictional regional carrier in Nova Scotia, runs a call centre with 220 agents "
                     "handling 1.9 million calls a year. Average handle time is 7.5 minutes and an agent costs $58,000 a "
                     "year fully loaded. A vendor offers real-time agent assist (suggested answers and automatic call "
                     "notes) for $380,000 to implement and $95 per agent per month. Agent turnover is 35% a year. A "
                     "junior analyst drafted the business case for the COO, Janet Morrow.",
        "ask": "Rewrite the business case so Janet can approve or reject it in one meeting.",
        "start": {
            "headline": "Transforming our customer experience with next-generation AI.",
            "baseline": "Calls take too long.",
            "options": "Implement the vendor's AI-powered agent assist platform.",
            "costs": "Reasonable implementation fee and monthly licences.",
            "benefits": "Huge productivity gains, happier customers, better agent experience and data-driven insights.",
            "payback": "Very fast, probably within the year.",
            "risks": "Minimal, the vendor is a market leader.",
            "ask": "Let's discuss next steps.",
        },
        "model": {
            "headline": "Agent assist can cut handle time by about 1 minute per call and pay back in about 15 months.",
            "baseline": "1.9 million calls a year at 7.5 minutes each, handled by 220 agents at $58,000 a year loaded. "
                        "Note-taking after calls is about 1.5 minutes of that time, measured on 400 calls in November.",
            "options": "A: do nothing. B: automatic call notes only, about 0.8 minutes saved per call. C: notes plus "
                       "suggested answers, about 1 minute saved per call, the vendor's full product.",
            "costs": "Option C: $380,000 to implement, plus $95 x 220 agents x 12 = $250,800 a year in licences. "
                     "Training: 2 hours per agent, about $14,000.",
            "benefits": "1 minute on 1.9 million calls is about 31,700 hours, about 19 agents' worth of time at 1,650 "
                        "hours each. At 35% turnover, 77 agents leave a year, so we hire 19 fewer with no layoffs: "
                        "19 x $58,000 = $1.1M a year. Net of licences: about $850,000. Counted at 60% until the pilot "
                        "proves it: $510,000.",
            "payback": "One-time cost $394,000. At $510,000 net a year, about $42,500 a month, payback is about 9 to 10 "
                       "months after full rollout, about month 15 from signature including a 3-month pilot and 2-month "
                       "rollout.",
            "risks": "Agents may ignore suggestions (adoption measured weekly); summaries may miss details (supervisors "
                     "check 50 calls a week); savings only reach the budget if workforce planning cuts hiring.",
            "ask": "Approve a 3-month pilot with 30 agents for $60,000, owner Janet Morrow, with a go or stop decision on "
                   "April 15 based on handle time and note accuracy.",
        },
    },
    {
        "id": "apinvoices", "kind": "case", "module": "value-money", "title": "Invoice automation",
        "situation": "Harborline Supply, a fictional industrial distributor in Ohio, processes 260,000 supplier invoices a "
                     "year with 14 accounts payable clerks at $62,000 each loaded. It misses about $310,000 a year in "
                     "early-payment discounts because invoices are approved late. An automation project would cost "
                     "$420,000 to build and $110,000 a year to run. The controller, Ben Ashworth, asked for a business "
                     "case for the CFO. His first draft is below.",
        "ask": "Rewrite the case so the CFO sees cash, payback and the decision needed.",
        "start": {
            "headline": "AP digital transformation initiative.",
            "baseline": "Manual processes are inefficient and error-prone.",
            "options": "Best-of-breed intelligent automation with OCR, ML and workflow.",
            "costs": "TBD pending vendor discussions.",
            "benefits": "Efficiency, visibility, compliance and a modern finance function.",
            "payback": "Strong ROI expected.",
            "risks": "Change management and user resistance.",
            "ask": "Approval to proceed.",
        },
        "model": {
            "headline": "Invoice automation returns about $400,000 a year in net cash and pays back in about 13 months.",
            "baseline": "260,000 invoices a year, 14 clerks at $62,000 loaded ($868,000). Average approval takes 19 days, "
                        "so we miss 2% discounts worth about $310,000 a year.",
            "options": "A: keep today's process. B: automate extraction only, save clerk time. C: extraction plus "
                       "approval routing, which also captures discounts. We recommend C.",
            "costs": "$420,000 to build over 5 months, $110,000 a year to run.",
            "benefits": "Approval time down to 6 days captures about 70% of missed discounts: $217,000. Clerk time down "
                        "about 40%; with 3 clerks leaving a year, not refilling 4 over 18 months saves $248,000. "
                        "Late-payment fees avoided: $45,000. Total about $510,000 a year before run cost; "
                        "net about $400,000.",
            "payback": "$420,000 divided by about $33,000 net a month is about 13 months from go-live, month 18 from "
                       "signature. If clerk savings slip, discounts and fees alone net about $152,000 a year and "
                       "payback stretches to about 33 months.",
            "risks": "Suppliers send poor-quality scans (test on 3,000 real invoices first); approvers still delay "
                     "(approval time reported weekly to the CFO); headcount savings depend on not refilling roles.",
            "ask": "Approve $420,000 at the March 3 finance committee, owner Ben Ashworth, with discounts captured "
                   "reported monthly from go-live.",
        },
    },
    {
        "id": "healthdata", "kind": "rfp", "module": "deal-rfp", "title": "A health agency data platform",
        "situation": "A fictional provincial health agency in Manitoba issued an RFP for a data platform joining "
                     "emergency department wait times from 18 hospitals into daily dashboards. Scoring: 40% approach, "
                     "25% team, 20% price, 15% privacy and security. The budget ceiling is CAD 2.2M over 2 years. Data "
                     "must stay in Canada. The agency's last dashboard project was abandoned in 2023 after hospitals "
                     "stopped sending data. A new bid writer drafted the response outline.",
        "ask": "Rewrite the outline so it scores on every section and shows you understand why the last project failed.",
        "start": {
            "understanding": "The agency wants a modern data platform.",
            "win_themes": "Innovation, agility, best-in-class technology and a passionate team.",
            "solution": "A cloud lakehouse with AI, real-time streaming, data mesh and self-service BI.",
            "approach": "Agile methodology with sprints.",
            "team": "Our experienced consultants.",
            "pricing": "Competitive pricing to be discussed.",
            "assumptions": "The client will provide everything needed.",
        },
        "model": {
            "understanding": "The agency needs daily ED wait times from 18 hospitals that managers trust. The 2023 project "
                             "failed because hospitals stopped sending data, so the hard problem is hospital "
                             "participation and data quality, not the dashboard.",
            "win_themes": "1. Hospitals keep sending data because it costs them nothing extra: we read from their "
                          "existing ED systems. 2. Wait times match each hospital's own numbers within 2%. 3. All data "
                          "and backups stay in Canada, confirmed in writing.",
            "solution": "Nightly feeds from each hospital's ED system into a warehouse in a Canadian cloud region, a "
                        "shared definition of wait time agreed with hospitals, and 6 dashboards. No AI in phase 1.",
            "approach": "Months 1 to 3: wave 1, 3 hospitals, agree definitions with their ED managers. Months 4 "
                        "to 12: the other 15 hospitals in 5 waves of 3. Month 6 gate: daily feeds from 9 hospitals with 98% "
                        "completeness.",
            "team": "Lead: Sara Gill, led a 22-site data project for a Saskatchewan health region. Hospital liaison: "
                    "Dr. Tom Reyes, former ED manager. 6 engineers; résumés in Appendix C.",
            "pricing": "Fixed price CAD 1.86M over 2 years, paid by milestone: 10% at each of 6 wave go-lives, 20% at month "
                       "12, 20% at month 24. CAD 340,000 under the ceiling, held as optional analytics work.",
            "assumptions": "Each hospital names one data contact by week 4; the agency signs data-sharing agreements "
                           "before each wave; if a hospital misses its wave by 6 weeks, it moves to the next wave at no "
                           "cost.",
        },
    },
    {
        "id": "creditunion", "kind": "rfp", "module": "deal-blueprint", "title": "A member service AI assistant",
        "situation": "Fraser Valley Credit Union, a fictional BC credit union with 140,000 members, issued an RFP for an AI "
                     "assistant on its website and app to answer member questions (fees, card freezes, mortgage "
                     "renewals). Its contact centre takes 52,000 calls a month. Scoring: 35% solution, 25% risk and "
                     "compliance, 25% price, 15% references. The board is nervous after a public chatbot error at "
                     "another lender. The team's first outline is below.",
        "ask": "Rewrite the outline so a cautious board sees a controlled, measurable plan.",
        "start": {
            "understanding": "The credit union wants a chatbot.",
            "win_themes": "Generative AI leadership and an amazing member experience.",
            "solution": "A state-of-the-art LLM that can answer anything 24/7.",
            "approach": "Fast deployment in 6 weeks.",
            "team": "Experts in AI.",
            "pricing": "Per conversation pricing.",
            "assumptions": "Data access will be available.",
        },
        "model": {
            "understanding": "Fraser Valley wants fewer routine calls without risking wrong answers about money. Of "
                             "52,000 calls a month, about 40% are routine questions with a single right answer in "
                             "published policy.",
            "win_themes": "1. The assistant only answers from approved, dated policy pages and cites them. 2. Anything "
                          "about a member's own account or advice goes to a person. 3. Every answer is logged and "
                          "reviewed weekly by compliance.",
            "solution": "A retrieval assistant over 180 approved policy pages, card freeze through the existing app "
                        "function, a hand-off to an agent with the conversation attached, and a test set of 500 real "
                        "member questions.",
            "approach": "Weeks 1 to 6: build and test until 95% of the 500 test answers are correct. Weeks 7 to 12: "
                        "staff only. Weeks 13 to 20: 10% of members, then all. Board sees results at week 12.",
            "team": "Lead: Amira Haddad, delivered a policy assistant for an Alberta insurer. Compliance adviser: Neil "
                    "Ford, former credit union risk officer. 4 engineers.",
            "pricing": "Build CAD 290,000 fixed. Run CAD 7,500 a month including model fees up to 60,000 "
                       "conversations, then CAD 0.09 per conversation.",
            "assumptions": "Compliance approves the 180 pages by week 3; the credit union keeps pages current; the "
                           "assistant gives no financial advice. If 20% of routine calls move online, that is about "
                           "4,200 fewer calls a month.",
        },
    },
    {
        "id": "cloudmove", "kind": "onepager", "module": "exec-translate", "title": "Leave the data centre or not",
        "situation": "Maplewood Home, a fictional furniture retailer with 64 stores in Ontario and Québec, has a data "
                     "centre lease that ends in 14 months. Renewing for 5 years costs $1.9M in lease ($380,000 a year) plus $450,000 of hardware. "
                     "Moving 120 applications to the cloud costs about $1.6M one-time and $780,000 a year. Today the data "
                     "centre costs $1.15M a year to run, lease included. The CEO, Louise Gagnon, wants one page before the board meeting "
                     "on March 20. The IT manager's draft is below.",
        "ask": "Rewrite the one-pager so Louise can make the call and defend it to the board.",
        "start": {
            "answer": "Cloud is the future and we should embrace it.",
            "context": "Our infrastructure is ageing and our competitors are moving to hyperscalers.",
            "options": "Lift and shift, replatform, refactor, hybrid, multi-cloud.",
            "recommendation": "Go cloud-first, starting with a lift and shift.",
            "numbers": "Significant savings expected.",
            "risks": "Some risks but manageable.",
            "decision": "Get board buy-in on the strategy.",
        },
        "model": {
            "answer": "Move to the cloud over 14 months, retire 30 old applications, and keep the data centre on a "
                      "1-year bridge lease only if migration slips.",
            "context": "The data centre lease ends in 14 months. Renewing locks us in for 5 years and needs $450,000 of "
                       "new hardware. We run 120 applications; 30 have fewer than 10 users.",
            "options": "A: renew 5 years, about $1.15M a year to run including the lease, plus $450,000 hardware now. B: move to cloud, "
                       "$1.6M one-time, $780,000 a year. C: move 90 apps, retire 30, about $1.4M one-time, $690,000 a "
                       "year.",
            "recommendation": "Option C. It avoids the hardware refresh and a 5-year lock-in. Owner: Paul Tremblay, IT "
                              "director, with a monthly report to the CFO.",
            "numbers": "C saves $1.15M minus $690,000 = $460,000 a year in running cost, plus $450,000 hardware avoided "
                       "now. One-time $1.4M minus $450,000 = $950,000 net, recovered in about 25 months from the move. "
                       "Five-year saving about $1.35M.",
            "risks": "Cloud bills grow without control (monthly budget alerts and a named owner); migration slips past 14 "
                     "months (a 1-year bridge lease is priced at $420,000); 2 store systems need vendor upgrades first.",
            "decision": "Approve option C and $1.4M at the March 20 board meeting so the bridge lease decision can wait "
                        "until month 9.",
        },
    },
    {
        "id": "stoppilot", "kind": "onepager", "module": "exec-steer", "title": "Stop the pilot or extend it",
        "situation": "Westbrook Logistics, a fictional trucking firm in Alberta, ran a 4-month AI route pilot on 60 of its "
                     "400 trucks at a cost of $240,000. The goal was 6% less fuel. The result was 2.1% less fuel, worth "
                     "about $95,000 a year on the 60 trucks. Drivers overrode 30% of suggested routes. The vendor wants "
                     "a 6-month extension for $180,000. The COO, Daniel Pryce, asked the project lead for a one-pager "
                     "before Friday's meeting. Her draft is below.",
        "ask": "Rewrite the one-pager so Daniel gets an honest answer and a clear decision.",
        "start": {
            "answer": "The pilot showed promising early results.",
            "context": "We have been on a journey with AI routing.",
            "options": "Continue to iterate.",
            "recommendation": "Extend the pilot to realise full value.",
            "numbers": "Fuel savings achieved.",
            "risks": "Driver adoption and change fatigue.",
            "decision": "Support for next phase.",
        },
        "model": {
            "answer": "Stop the pilot as designed. It saved 2.1% fuel against a 6% target, and the extension would not "
                      "pay back.",
            "context": "60 of 400 trucks, 4 months, $240,000. Fuel down 2.1%, worth about $95,000 a year on those trucks. "
                       "Drivers overrode 30% of routes, mostly because the tool ignored loading dock hours.",
            "options": "A: extend 6 months for $180,000, as the vendor asks. B: stop now. C: stop, then a 6-week test of "
                       "dock-hour data with 15 trucks for $30,000, before any new commitment.",
            "recommendation": "Option C. If fixing dock hours halves overrides, savings could reach about 4%, which "
                              "would justify a fleet decision. Owner: Maria Lopez, project lead.",
            "numbers": "At 2.1%, the fleet of 400 saves about $630,000 a year, but rollout and licences cost about "
                       "$700,000 a year, so it loses money. At 4%, savings are about $1.2M a year against $700,000 in "
                       "costs, about $500,000 net.",
            "risks": "Dock-hour data may be incomplete for 20% of customers; the vendor may not adapt the product; drivers "
                     "may keep overriding.",
            "decision": "Approve option C and $30,000 on Friday; Maria reports override and fuel results to Daniel by "
                        "the end of week 6, with a go or stop on the fleet.",
        },
    },
    {
        "id": "hospitalsched", "kind": "agenda", "module": "work-discover", "title": "Discovery for nurse scheduling",
        "situation": "St. Brendan's Health, a fictional three-hospital network in Massachusetts, spends $14M a year on "
                     "agency nurses and overtime to fill shift gaps. Schedules are built by 22 unit managers in "
                     "spreadsheets. The VP of Nursing, Carol Jensen, has agreed to a 3-hour discovery workshop to decide "
                     "whether a scheduling tool with demand forecasting is worth a business case. A junior consultant "
                     "drafted the agenda.",
        "ask": "Rewrite the agenda so the 3 hours produce a baseline, a scope and owners.",
        "start": {
            "objective": "Explore AI opportunities in workforce management.",
            "outcomes": "Alignment and shared vision.",
            "attendees": "Key stakeholders from across the business.",
            "prework": "None needed, we will present.",
            "blocks": "Intro, presentation of AI capabilities, brainstorming, open discussion, wrap-up.",
            "roles": "Our team will facilitate.",
            "followup": "We will circle back.",
        },
        "model": {
            "objective": "Decide by the end of the session whether shift-gap costs justify a scheduling business case, "
                         "and which units to start with.",
            "outcomes": "1. A baseline of agency and overtime spend by unit, signed by Carol. 2. The three units with the "
                        "largest gaps chosen for analysis. 3. A named owner for scheduling data access.",
            "attendees": "Carol Jensen (decides), 4 unit managers with the largest agency spend, the staffing office "
                         "lead, a nurse union representative, HR analytics lead, IT integration lead. 9 people.",
            "prework": "Finance sends agency and overtime spend by unit for 12 months by March 3. Each unit manager "
                       "brings 4 recent weekly schedules and logs the hours spent building them.",
            "blocks": "9:00 to 9:15 Carol states the goal and the decision. 9:15 to 10:00 unit managers walk through how "
                      "a schedule is built and where gaps appear. 10:00 to 10:40 review the spend data together, rank "
                      "units by gap cost. 10:40 to 10:50 break. 10:50 to 11:30 union and HR: rules any tool must "
                      "respect. 11:30 to 11:50 choose three units, name the data owner. 11:50 to 12:00 read back "
                      "decisions.",
            "roles": "Facilitator: Laura Chen. Note-taker and decision log: Sam Ortiz. Timekeeper: Laura. Carol decides "
                     "if the room splits.",
            "followup": "Decision log sent by 5 p.m. the same day. Data for the three units by March 17. Business case "
                        "draft to Carol by April 7.",
        },
    },
    {
        "id": "aivision", "kind": "agenda", "module": "work-facilitate", "title": "Executive AI priorities session",
        "situation": "Lakeshore Life, a fictional life insurer in Toronto with 2,600 staff, has 37 AI ideas collected from "
                     "departments and a budget of $3M for the year. The CEO, Michael Abara, wants a half-day session with "
                     "his 8 direct reports to pick no more than 4 to fund. Two executives already favour their own "
                     "projects. The innovation team drafted the agenda.",
        "ask": "Rewrite the agenda so 8 executives leave with 4 funded priorities and owners.",
        "start": {
            "objective": "Ideation session on AI-driven innovation.",
            "outcomes": "Excitement and a roadmap.",
            "attendees": "The whole leadership team.",
            "prework": "Read the 37 ideas.",
            "blocks": "Keynote on AI trends, idea pitches, dot voting, lunch.",
            "roles": "To be decided on the day.",
            "followup": "Next steps to be confirmed.",
        },
        "model": {
            "objective": "Choose up to 4 AI initiatives to fund from the $3M budget, each with an executive owner and a "
                         "first measure.",
            "outcomes": "1. A ranked shortlist of 4, with budget per initiative adding up to $3M or less. 2. One owner per "
                        "initiative. 3. Ideas not chosen recorded with the reason.",
            "attendees": "Michael Abara (decides), the 8 direct reports including the CFO, CRO and CIO. Facilitator and "
                         "analyst from the innovation team. 11 people.",
            "prework": "The innovation team scores all 37 ideas on value, feasibility, data readiness and risk and sends a "
                       "two-page shortlist of 10 by May 5. Each executive marks their top 3 privately before the session.",
            "blocks": "9:00 to 9:15 Michael states the budget and rules: 4 maximum, owners required. 9:15 to 10:00 review "
                      "the 10 scored ideas, questions only. 10:00 to 10:30 each executive writes their top 4 alone, then "
                      "pairs compare. 10:30 to 10:45 break. 10:45 to 11:45 discuss the 6 ideas with the most votes; the "
                      "CFO checks costs against $3M. 11:45 to 12:15 Michael decides 4 and names owners. 12:15 to 12:30 "
                      "read back.",
            "roles": "Facilitator: Priya Shah, who keeps pitches out of the room. Analyst: Ken Moore, runs the scores and "
                     "budget sheet. Decision maker: Michael.",
            "followup": "Decisions sent by end of day. Each owner sends a one-page plan with a 90-day measure by June 2. "
                        "First progress review at the July executive meeting.",
        },
    },
]

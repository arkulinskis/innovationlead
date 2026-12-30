"""RFP practice desk (English class): fictional tenders to read, score and decide on. Every buyer and number is invented.

clauses: (id, the clause, how to read it: ok | ask | stop, why). scores: the model score 0-5 per factor (Practice.FACTORS)
with a reason. bid = {hours, rate, value, margin %, chance: the model's win probability %}. decision = go | cond | no.
Procurement rules differ by country and buyer: the notes teach how to read, they are not legal advice.
"""

TENDERS = [
    {
        "id": "museum", "title": "A visitor assistant for a museum", "buyer": "The fictional National Museum of the Prairies, Regina",
        "module": "deal-rfp",
        "summary": ["The museum wants an assistant on its website and at four kiosks, in English and French, answering questions about tickets, access and exhibits. It has about 300 pages of "
                    "content, last reviewed 18 months ago.",
                    "The RFP came out on a Friday. Your firm hadn't heard of it. A partner knows a member of the board."],
        "facts": [("Budget", "$420,000 for year one, stated in the RFP"), ("Closes", "in 24 days"), ("Contract", "One year, with two optional years"),
                  ("Scoring", "Approach 40, team 25, price 20, references 15")],
        "firm": "You have delivered two assistants of this kind, one of them bilingual, for a transit agency. The lead from that project is free in five weeks. You have no museum client.",
        "clauses": [
            ("lang", "Answers must be equally good in English and French. The buyer will test both.", "ok", "Clear, testable and something you have done. It also hurts bidders who treat French as a translation job. Use it."),
            ("content", "The supplier is responsible for the accuracy of all answers.", "ask", "The museum's own pages are 18 months old. Ask who reviews the content and who owns an answer that repeats an outdated page."),
            ("ref", "Three references from cultural institutions in the last five years.", "ask", "You have none. Ask whether comparable public services count. If the answer is no, 15 points and perhaps your compliance are gone."),
            ("hours", "Support response within four business hours.", "ok", "Normal for this size. Price it."),
            ("accept", "Final payment when visitor satisfaction reaches 90%.", "ask", "There is no baseline and you don't control the exhibits. Propose an acceptance test on answer quality instead."),
            ("start", "Work begins six weeks after closing.", "ok", "Your lead is free in five. It's tight and it works."),
        ],
        "scores": [("access", 2, "Nobody spoke to the buyer before the RFP. A board contact is not access, and using it during the tender may break the contact rules."),
                   ("fit", 4, "Two similar assistants, one bilingual, for a public body."),
                   ("rivals", 3, "No sign of an incumbent. A stated budget and open criteria suggest a real competition."),
                   ("team", 4, "The right lead is available in time."),
                   ("money", 3, "Modest, and the margin holds only if content ownership is settled."),
                   ("risk", 3, "Two clauses move risk onto you. Both can be fixed with a question.")],
        "bid": {"hours": 160, "rate": 130, "value": 420000, "margin": 32, "chance": 30},
        "decision": "cond",
        "model": "Bid, on one condition. We're a real fit: two similar assistants, one of them bilingual, and the right person is free in time. At a 30% chance the bid is worth about "
                 "$40,320 in expected margin against $20,800 of effort. The condition is the reference rule. If comparable public services don't count, we lose 15 points or we're not compliant at all, "
                 "and we stop. So we send three questions tomorrow and cap the effort at 30 hours until the answers arrive. We do not call the board member: during a tender the only "
                 "channel is the named contact.",
        "questions": ["Do references from public services with a comparable visitor assistant meet the reference requirement?",
                      "Who at the museum reviews and approves content, and how often?",
                      "Would the museum accept an answer-quality test, defined together in month one, in place of the satisfaction target?"],
        "rubric": ["Decides clearly, and names the condition that would change the decision", "Spots that the reference rule could end the bid",
                   "Weighs the expected margin against the cost of bidding", "Limits the effort until the answers arrive", "Stays inside the contact rules"],
    },
    {
        "id": "utility", "title": "A data platform with a name on it", "buyer": "Northfield Power, a fictional electricity distributor in Ontario",
        "module": "deal-public",
        "summary": ["Northfield wants to replace its reporting database with a cloud data platform and move 140 reports. The RFP is 96 pages long and very precise about connectors, file formats and the name of a "
                    "migration method.",
                    "The current integrator has been there for nine years. Northfield invited five firms. Your account manager says it's \"a door we've been trying to open for years\"."],
        "facts": [("Budget", "Not stated. Market estimate: $1.8M"), ("Closes", "in 12 days, over a holiday week"), ("Contract", "18 months, fixed price"),
                  ("Scoring", "Price 60, compliance 30, approach 10")],
        "firm": "You know this kind of platform well. Your two data architects are booked for four months. You have never worked for a utility.",
        "clauses": [
            ("method", "The supplier must use the \"PowerLift\" migration method or equivalent.", "ask", "PowerLift belongs to the current integrator. Ask what would be judged equivalent, and by whom. The answer tells you if this is open."),
            ("cert", "Two named architects must each have 10 years of experience in electricity metering data.", "stop", "It describes two specific people. You have nobody who meets it, and a mandatory requirement can't be argued."),
            ("fixed", "Fixed price, with no change in price for any reason, including new requirements.", "stop", "An 18-month build with unlimited scope at a fixed price. On its own it's a reason to walk away or to demand a cap."),
            ("report", "All 140 reports migrated as they are.", "ask", "Usually a third or so of old reports have no readers. Ask for the usage data: it changes the size of the job."),
            ("data", "All data stays in Canada.", "ok", "Common, and easy to meet with Canadian cloud regions."),
            ("ip", "Northfield owns the deliverables; the supplier keeps its existing tools.", "ok", "Fair and standard."),
        ],
        "scores": [("access", 1, "Invited, but nobody has met the buyer. The invitation may only be there to have five bids."),
                   ("fit", 3, "The technology is yours, the sector isn't."),
                   ("rivals", 1, "A nine-year incumbent whose own method is written into the requirements."),
                   ("team", 0, "Both architects are booked, and nobody has the ten years in metering."),
                   ("money", 2, "Price is 60 points. Whoever wins has probably cut the margin."),
                   ("risk", 1, "Fixed price with open scope for 18 months.")],
        "bid": {"hours": 420, "rate": 130, "value": 1800000, "margin": 22, "chance": 5},
        "decision": "no",
        "model": "No bid. The requirements describe the current integrator: its method by name, and two architects with ten years in metering data. We have neither, and our two architects are booked for four "
                 "months. At a 5% chance, the expected margin is about $19,800 against $54,600 of effort, and winning a fixed price with open scope could cost more than losing. We answer within a day, politely: "
                 "we thank Northfield, say which two requirements we can't meet, and ask for thirty minutes in the new year about what they'll need after this contract. That conversation opens the door our account "
                 "manager wants, and a losing bid doesn't.",
        "questions": ["Which other migration methods would be accepted as equivalent, and who decides?",
                      "Can you share how often each of the 140 reports was opened in the last year?"],
        "rubric": ["Says no clearly, without \"maybe if\"", "Points to the requirement written around the incumbent", "Notices that the people aren't available",
                   "Does the arithmetic: expected margin against the cost of the bid", "Proposes something that keeps the relationship alive"],
    },
    {
        "id": "clinic", "title": "Shorter waits at twelve clinics", "buyer": "Lakeside Health Network, a fictional group of clinics in Ontario",
        "module": "deal-poc",
        "summary": ["Lakeside wants to cut missed appointments, now 14%, with predictions and reminders. The operations director called you in the spring; you spent two hours with her schedulers. The RFP repeats "
                    "some of what they told you, and it was sent to three firms.",
                    "It asks for a 12-week pilot in two clinics, then a decision on the other ten."],
        "facts": [("Budget", "$180,000 for the pilot, up to $900,000 after it"), ("Closes", "in 30 days"), ("Contract", "Pilot, then an option at the client's choice"),
                  ("Scoring", "Approach 45, team 30, price 25")],
        "firm": "You have a scheduling reference in dental care. A data scientist and a change lead are free. Your security review for health data expired two months ago.",
        "clauses": [
            ("privacy", "A privacy impact assessment must be completed before any patient data is used.", "ok", "Right and expected in health care. Put it in weeks one to three of the plan."),
            ("cert", "The supplier must hold a current security attestation for health data on the day of signature.", "ask", "Yours has expired. You can renew it if there's time. Ask whether proof that a renewal is under way counts at closing."),
            ("gate", "The client decides on the ten other clinics on the basis of the pilot's results.", "ask", "Good for both sides, if the test is written down. Ask which number decides, who judges it and when."),
            ("staff", "Schedulers will be available two hours a week.", "ask", "The pilot depends on them. Two hours is thin. Ask for a named person per clinic."),
            ("free", "The supplier may propose additional services at no cost.", "ok", "An invitation to give work away. You can ignore it. It isn't scored."),
            ("exit", "Either party may end the pilot with 15 days' notice.", "ok", "Reasonable for a 12-week pilot. Make sure that finished work is paid."),
        ],
        "scores": [("access", 5, "You met the operations director and her schedulers before the RFP was written."),
                   ("fit", 4, "Scheduling is known ground, health is close to it."),
                   ("rivals", 4, "Three firms invited, and you've already seen the work."),
                   ("team", 4, "Two key people are free. Security renewal is the gap."),
                   ("money", 4, "Small now, with a real follow-on if the gate is clear."),
                   ("risk", 3, "Health data and an expired attestation: known, and manageable if you start today.")],
        "bid": {"hours": 180, "rate": 130, "value": 180000, "margin": 30, "chance": 50},
        "decision": "go",
        "model": "Bid, and start today. We know the people and the problem from the spring, two of the right staff are free, and only three firms were invited. On the pilot alone the expected margin at 50% is about "
                 "$27,000 against $23,400 of effort, so it barely pays for itself. The reason to bid is the second step of up to $900,000, and that depends on the gate being written down. Two things decide whether we win: "
                 "the security attestation, which we renew this week, and the pass mark for the pilot, which we propose ourselves: missed appointments from 14% to 11% in both clinics by week 12, judged by the "
                 "operations director. If security can't confirm a date by Friday, we tell the client before they find out.",
        "questions": ["Which result, measured how and judged by whom, leads to the extension to the other ten clinics?",
                      "Is proof of a renewal in progress acceptable for the security attestation at closing?",
                      "Can each pilot clinic name one scheduler as our contact for the 12 weeks?"],
        "rubric": ["Says yes, and why this one deserves the hours", "Sees that the pilot alone hardly pays and that the value lies in the next step",
                   "Deals with the expired attestation at once", "Proposes a pass mark for the pilot, with a number and a judge", "Tells the client the bad news early"],
    },
]

"""Short practice (English class): ten interview scenarios, the pilot graveyard and the value lab. All fictional.

INTERVIEWS: who asks, the question, what they are really testing, a rubric, a model answer, the module behind it.
GRAVES: twelve pilots that failed, one per calendar month; `ask` = four questions, `right` = the one that would have saved it.
VALUE_CASES: messy numbers from several people; each assumption has sources to choose from, the model's pick and a CFO question.
"""

INTERVIEWS = [
    {"id": "discovery", "title": "Your first hour with a client", "who": "Hiring manager", "module": "work-discover",
     "q": "A distributor tells you they want \"AI for customer service\". You have one hour with them on Thursday. Walk me through that hour.",
     "tests": "Do you look for the problem before you offer an answer?",
     "rubric": ["Prepares: who will be there and what is already known", "Asks for one real, recent case", "Finds a number to measure against",
                "Asks who decides and who could say no", "Ends with a next step, a person and a date"],
     "model": "Before Thursday I'd ask who will be in the room and for ten recent customer requests. I'd open by saying what I want to leave with: the cause, a number and a next step. Then I'd "
              "take one real request from last week and follow it from start to finish with the person who handled it. I'd ask what it costs and where that shows in their figures, and what "
              "they tried before. In the last fifteen minutes I'd read back what I heard, ask who signs and who might object, and agree on one small step. I wouldn't show a product.",
     "trap": "Listing tools or architectures. They asked about an hour, not a platform."},
    {"id": "demo", "title": "\"Just show me the product\"", "who": "Sales director, playing the client", "module": "role-lifecycle",
     "q": "I'm the client. I've got twenty minutes and I don't want questions. Just show me the product.",
     "tests": "Can you stay useful under pressure without giving in or lecturing?",
     "rubric": ["Accepts the time limit", "Asks for one thing that makes the demo relevant", "Shows something short and tied to that",
                "Checks the reaction instead of talking on", "Gets a next step"],
     "model": "Happy to. So that the twenty minutes are about you: which task would you most like to see disappear? Supplier invoices, good. I'll show exactly that for six minutes and skip the rest. "
              "Here's an invoice that matches, and here's one that doesn't. How often do you get the second kind? About one in five: then that is the part worth testing. I'd suggest we take fifty "
              "of your own invoices next week and see how many it gets right. Who has them?",
     "trap": "Refusing (\"we always start with discovery\") or running the full standard demo."},
    {"id": "technical", "title": "Explain it to the finance director", "who": "Solution architect on the panel", "module": "exec-translate",
     "q": "Explain retrieval-augmented generation to a finance director in under a minute. Then tell me when you wouldn't use it.",
     "tests": "Can you be simple and right at the same time?",
     "rubric": ["Uses no jargon in the first half", "Gives a correct picture: look it up first, then answer", "Says that it can still be wrong",
                "Links it to a cost or a risk the director cares about", "Names a case where something simpler wins"],
     "model": "It's an open-book exam. Before answering, the assistant looks up the relevant pages in your own documents and writes its answer from them, with the page shown. That makes answers easier to check, "
              "and you update a document instead of a model. It can still pick the wrong page or misread it, so a person checks anything that commits money. I wouldn't use it when the answer is a number in a "
              "database, because a report does that exactly, or when there are twenty questions that never change. A good FAQ page is cheaper.",
     "trap": "Saying that it removes errors. It reduces some of them."},
    {"id": "objection", "title": "\"We tried AI. It failed.\"", "who": "The client's IT director", "module": "exec-politics",
     "q": "We did a chatbot two years ago. It embarrassed us and we switched it off. Why would I go through that again?",
     "tests": "Do you defend the technology, or get curious?",
     "rubric": ["Acknowledges it without arguing", "Asks what happened, specifically", "Doesn't blame the previous supplier", "Says what would be different, in a way that can be checked",
                "Offers a small step with a stop rule"],
     "model": "You might be right not to. What did it get wrong, and who noticed first? So it answered from old pages, and customers noticed. Then I wouldn't start with customers at all. I'd start with ten of your own "
              "agents, on one topic whose pages you trust, and we'd write down today what makes us stop: more than two wrong answers in fifty, for example. If it doesn't pass in four weeks we stop, and you've "
              "spent little. If it does, you decide what comes next. Would the person who switched it off join us? They know the most.",
     "trap": "\"The technology has improved a lot since then.\" True, and no reason to trust you."},
    {"id": "numbers", "title": "A number on the spot", "who": "Finance partner", "module": "value-money",
     "q": "A client has 40 people who each spend an hour a day copying data between two systems. Is a $200,000 project worth it? Think out loud.",
     "tests": "Do you structure an estimate, and do you doubt it?",
     "rubric": ["States the assumptions out loud", "Gets the arithmetic roughly right", "Takes something off for adoption and for time that can't be recovered", "Gives payback in months",
                "Says what to check first"],
     "model": "Forty people, one hour, about 220 days: 8,800 hours a year. At, say, $45 an hour with benefits, that's $396,000. I wouldn't promise that. Perhaps 80% of the copying really goes away, and only half of "
              "the freed time turns into money the company can see. That leaves about $158,000 a year. With $20,000 a year to run it, it's $138,000, so $200,000 is back in roughly 17 months. Reasonable, not "
              "spectacular. Before saying yes I'd measure the hour for one week, because everything rests on it, and I'd ask what the time will be used for.",
     "trap": "Announcing $396,000 in savings."},
    {"id": "nobid", "title": "The deal you'd refuse", "who": "Practice lead", "module": "deal-rfp",
     "q": "Your account manager wants to answer a tender you think you can't win. What do you do?",
     "tests": "Can you say no with evidence and stay on good terms?",
     "rubric": ["Uses criteria, not a feeling", "Puts a number on the cost of bidding", "Listens to what the account manager is really after", "Makes a clear recommendation",
                "Offers another way to reach the client"],
     "model": "I'd ask for twenty minutes and score it together: did we speak to the client before it came out, do we meet every mandatory requirement, who's there already, who would do the work, is there a margin? If we "
              "land at a 5% chance and the bid costs 400 hours, I'd say so: that's ten weeks of one person for a long shot. Then I'd ask what they were hoping for. Often it's a first meeting. We can get that with "
              "a polite no-bid letter and a request to talk about what comes after this contract. If they know something I don't, I change my mind.",
     "trap": "\"I'd escalate it.\" Try to solve it with the person first."},
    {"id": "wrong", "title": "You promised too much", "who": "Delivery director", "module": "work-handoff",
     "q": "You told a client that an integration would take two weeks. Delivery now says eight. The client finds out tomorrow. What happens today?",
     "tests": "Honesty, speed and ownership.",
     "rubric": ["Tells the client today, by phone", "Owns the mistake without naming a colleague", "Brings options, each with a consequence", "Checks the facts with delivery first",
                "Says what will change next time"],
     "model": "First, thirty minutes with delivery to understand why it's eight and what could be done in two. Then I call the client today, before tomorrow's meeting: I said two weeks, that was wrong, it's eight, and here's "
              "why. I bring two options: a manual file transfer in two weeks so the pilot starts on time, with the full integration later, or we move the start. I recommend the first and I put it in writing. "
              "Afterwards I change how I estimate: no date leaves my mouth before delivery has seen the interface.",
     "trap": "\"I'd ask the team if they can do it faster.\" That's how the next promise gets broken."},
    {"id": "sceptic", "title": "The person with folded arms", "who": "Workshop facilitator on the panel", "module": "work-facilitate",
     "q": "In your workshop a senior employee says: \"This is about cutting jobs, isn't it?\" The room goes silent. What do you say?",
     "tests": "Do you calm the room with the truth?",
     "rubric": ["Doesn't brush the question aside", "Says what is known and what isn't", "Doesn't promise what isn't theirs to promise", "Lets the sponsor answer their part", "Gives the person a real role in the work"],
     "model": "Thank you for saying it, you're probably not the only one thinking it. What I know: we're here because files wait eleven days, and nobody has asked me to look at jobs. What I don't know is what the company "
              "decides later, so I won't promise it for them. Dana, would you like to answer that part? Then, to the person: you know these files better than anyone here. Would you pick the first case we look at, and tell "
              "us when we get it wrong? I'll write the concern on the wall so that we come back to it at the end.",
     "trap": "\"No, no, AI just frees you up for higher-value work.\" Everyone has heard it."},
    {"id": "pilot", "title": "Will this pilot end?", "who": "Head of innovation at a client", "module": "deal-poc",
     "q": "We've got eleven AI pilots and nothing in production. You're proposing a twelfth. Convince me.",
     "tests": "Do you design for a decision?",
     "rubric": ["Agrees that the number is a problem", "Defines a pass mark before starting", "Names who decides, and when", "Mentions what production needs: data, security, an owner, a budget",
                "Is ready to propose no new pilot"],
     "model": "I might not. Give me an hour with the eleven first: which one has an owner in operations and a number that moved? If there is one, let's finish it rather than start mine. If we do start mine, four things "
              "are on paper beforehand: the measure and the pass mark, the person who decides, the date, and the budget for production if it passes. Security and IT see it in week one, not in week ten. If it "
              "misses the mark we close it in a one-page note, and you have ten.",
     "trap": "Explaining why your pilot is different because the technology is better."},
    {"id": "why", "title": "Why this job?", "who": "Partner, last round", "module": "role-toolkit",
     "q": "You could be an engineer, or a salesperson. Why do you want to stand in between?",
     "tests": "Do you know what the job is really like?",
     "rubric": ["Describes the job concretely", "Gives one true story from their own work", "Is honest about something they still need to learn", "Mentions both the client and delivery", "Asks a good question back"],
     "model": "Because the part I like best is the hour when a vague request becomes something a team can build. Last year a colleague asked me for a dashboard. After three questions it turned out that she needed one alert, and "
              "we built it in two days. I want to do that with clients, and be around when it's delivered, to see whether I was right. What I have to learn is the commercial side: I've never negotiated a contract. "
              "How do people here learn that, and how soon would I be in the room?",
     "trap": "\"I love technology and I love people.\" So does everyone in the waiting room."},
]

GRAVES = [
    {"id": "g01", "name": "Penny, the invoice reader", "client": "a fictional building supplies wholesaler", "lived": "9 weeks", "module": "deal-poc",
     "story": "Penny read invoices with 96% accuracy and everyone applauded the demo. Nobody had asked what happened to the other 4%. It turned out that finding them took a clerk as long as reading all of them had before. "
              "The team went back to typing, and Penny was switched off during an update.",
     "ask": ["What accuracy does the model reach on our test set?", "What does a person do when it's wrong, and how will they know?", "Can we get a faster model?", "Which invoices are in colour?"], "right": 1,
     "why": "A result of 96% is only useful if the 4% can be spotted. Ask for a confidence signal and design the path for exceptions before you celebrate the average."},
    {"id": "g02", "name": "Atlas, the route planner", "client": "a fictional bakery delivery firm", "lived": "5 weeks", "module": "work-discover",
     "story": "Atlas drew routes that were 11% shorter. Drivers ignored them. The short routes reached the schools at the moment when the parents' cars blocked every gate, which every driver knew and no one had asked about.",
     "ask": ["How do drivers choose their route today, and why?", "How many kilometres can we save?", "Which map provider is cheapest?", "Can Atlas also do the pick-ups?"], "right": 0,
     "why": "People who ignore a tool usually have a reason. One morning in the passenger seat would have shown it."},
    {"id": "g03", "name": "Sage, the HR assistant", "client": "a fictional hotel group", "lived": "3 days", "module": "data-gov",
     "story": "Sage answered questions on holidays and policies from the shared drive. On day three a receptionist asked about \"changes in the kitchen\" and Sage summarised a confidential restructuring plan, complete with names. "
              "The folder had been open to everyone since 2019. Nobody had looked, until something did.",
     "ask": ["Will staff like the tone of the answers?", "How many documents can it read?", "Who can open these files today, and should they?", "Can it write job offers?"], "right": 2,
     "why": "An assistant makes every forgotten permission visible at once. Review access before you connect the documents, not after."},
    {"id": "g04", "name": "Echo, the call summariser", "client": "a fictional telephone company", "lived": "7 months", "module": "value-realize",
     "story": "Echo saved two minutes on each call. After seven months the finance director asked where the money was. The calls were shorter, the queue was shorter, and the number of agents and the overtime were exactly the same. "
              "Nobody had decided what to do with the two minutes. The licence wasn't renewed.",
     "ask": ["How good are the summaries?", "If it works, what will we do with the time, and who decides?", "Could we save three minutes?", "Does it work in Spanish?"], "right": 1,
     "why": "Time saved isn't money until somebody changes a plan: fewer overtime hours, more calls answered, one hire fewer. Decide before the pilot."},
    {"id": "g05", "name": "Falcon, the fraud hunter", "client": "a fictional online insurer", "lived": "6 weeks", "module": "ai-usecase",
     "story": "Falcon flagged 900 claims a week as suspicious. The team could investigate 60. The other 840 waited, honest customers complained, and the best investigator resigned. The model was judged a technical success.",
     "ask": ["How many alerts can the team handle in a week?", "Which algorithm does it use?", "Can it learn in real time?", "How much fraud is there in the industry?"], "right": 0,
     "why": "The right number of alerts is set by the people who act on them. Rank by value and send 60, not 900."},
    {"id": "g06", "name": "Merlin, the forecaster", "client": "a fictional garden centre chain", "lived": "one spring", "module": "data-ready",
     "story": "Merlin was trained on three years of sales and forecast a quiet May. The three years included two with closed shops and one with a roof repair. The shelves were empty by the tenth of May.",
     "ask": ["Can the forecast be daily?", "How many products does it cover?", "Which cloud does it run on?", "What was unusual in the years we're learning from?"], "right": 3,
     "why": "Data records what happened, not why. Ten minutes with somebody who worked there in those years beats a week of tuning."},
    {"id": "g07", "name": "Nova, the website assistant", "client": "a fictional furniture retailer", "lived": "11 weeks", "module": "ai-risk",
     "story": "Nova offered a customer free delivery, for life. It was a friendly sentence and a promise in the company's name. The lawyers took a week to settle one sofa, and the board took five minutes to end Nova.",
     "ask": ["What is it never allowed to promise, and what stops it?", "Can we give it more personality?", "How many chats can it handle?", "Should it have a face?"], "right": 0,
     "why": "The company answers for what its assistant says. Prices, refunds and promises need fixed text or a person, plus a test that tries to break the rule."},
    {"id": "g08", "name": "Bridge, the integration", "client": "a fictional clinic network", "lived": "4 months, all of it waiting", "module": "deal-blueprint",
     "story": "The pilot was planned for eight weeks. The first six went to getting access to the appointment system, whose supplier answered by letter and charged for each question. Nobody had spoken to that supplier before signing.",
     "ask": ["Is the interface modern?", "Can we work with test data for ever?", "Who controls the systems we need, and what have they agreed to?", "Could we do it in six weeks?"], "right": 2,
     "why": "A plan that depends on a third party needs their yes, in writing, with a date. Ask before the price is set."},
    {"id": "g09", "name": "Compass, the sales coach", "client": "a fictional software reseller", "lived": "2 months", "module": "exec-politics",
     "story": "Compass gave the sales team tips after every call. On day one the team heard that managers would also see the scores. Calls moved to private phones. The dashboard was very clean, and quite empty.",
     "ask": ["How accurate is the scoring?", "What will this be used for that people haven't been told?", "Can we add a leaderboard?", "Does it connect to the CRM?"], "right": 1,
     "why": "Trust is a design decision. Say who sees what, and mean it, before the first recording."},
    {"id": "g10", "name": "Atom, the lab helper", "client": "a fictional paint manufacturer", "lived": "until the sponsor left", "module": "exec-steer",
     "story": "Atom worked. Two chemists used it every day. Then its sponsor took a job in another city, the budget came up for review, and no one at the table could say what Atom was. It was cut in under a minute, politely.",
     "ask": ["Who else, besides the sponsor, would fight to keep it?", "How many chemists are there in the industry?", "Can we rename it?", "What does the next version do?"], "right": 0,
     "why": "One sponsor is a single point of failure. By week four a second person in operations should be able to explain it without you."},
    {"id": "g11", "name": "Iris, the quality camera", "client": "a fictional bottling plant", "lived": "one summer", "module": "ai-kinds",
     "story": "Iris spotted scratched bottles perfectly all winter. In June the sun came through the west window at four in the afternoon and every bottle was scratched. In July they bought a curtain. By then the plant had gone back to people.",
     "ask": ["How many megapixels does the camera have?", "Can it read labels as well?", "Is the model our own?", "When and where will conditions differ from the test?"], "right": 3,
     "why": "Test through a full cycle: every shift, each season, the worst light. A curtain costs $40 if you think of it in March."},
    {"id": "g12", "name": "Santa, the gift finder", "client": "a fictional toy shop chain", "lived": "none, promised for December and delivered in January", "module": "role-lifecycle",
     "story": "The gift finder was charming, tested and ready on 9 January. The shop's systems are frozen from 1 November to 5 January every year. It's on the first page of the IT calendar, which no one on the project had asked to see.",
     "ask": ["Will children like it?", "Which dates can't move, and which ones are closed?", "Can it wrap presents?", "Should we launch in all the shops?"], "right": 1,
     "why": "Ask for the freeze dates in the first meeting and plan backwards from them."},
]

VALUE_CASES = [
    {"id": "notes", "title": "Inspection reports at Ridgeway", "client": "Ridgeway Inspections, a fictional building inspection firm", "module": "value-case",
     "situation": "Inspectors dictate notes on site and type the report in the evening. The COO wants an assistant that drafts the report. You have three emails, a call and a spreadsheet, and they don't agree. Build the case, and defend every number.",
     "unit": "reports",
     "inputs": [
         {"key": "volume", "label": "Reports a year", "sources": [("COO, on the phone", "\"We do about 15,000 a year.\"", 15000), ("Billing system", "11,840 invoiced reports in the last 12 months", 11840), ("Website", "\"Over 20,000 inspections a year\"", 20000)],
          "pick": 11840, "why": "Billing counts what really happened. The website and the COO are rounding up, with pride.", "cfo": "Your volume is lower than what the COO says. Why should I believe yours?"},
         {"key": "minutes", "label": "Minutes saved per report", "sources": [("Vendor", "\"Customers save up to 45 minutes.\"", 45), ("Your timing of 12 reports", "32 minutes of typing now, 14 with a draft to correct: 18 saved", 18), ("Lead inspector", "\"Half an hour, easily.\"", 30)],
          "pick": 18, "why": "Twelve timed reports beat an \"up to\" and a guess, and the correction time is already included. It's still a small sample: say so.", "cfo": "You timed twelve reports. What if the real figure is ten minutes?"},
         {"key": "rate", "label": "Cost of an hour ($)", "sources": [("Job advert", "$38 an hour", 38), ("Payroll, with benefits and taxes", "$51 an hour", 51), ("Price list", "$120 an hour charged to clients", 120)],
          "pick": 51, "why": "Use what the hour costs the company. The advert leaves out benefits, and the client price only counts if each freed hour is really sold.", "cfo": "Why not the $120 that we charge?"},
         {"key": "adoption", "label": "Reports that will use it (%)", "sources": [("Vendor", "\"Everyone loves it: 100%\"", 100), ("Last tool rolled out here", "Two thirds used it after six months", 65), ("Your guess", "\"Most people, say 85%\"", 85)],
          "pick": 65, "why": "The best predictor of adoption in this company is the last adoption in this company.", "cfo": "What will you do to do better than the last tool?"},
         {"key": "cash", "label": "Freed time that becomes money (%)", "sources": [("Nobody mentioned it", "All of it, by default", 100), ("Payroll", "40% of report typing is paid as overtime", 40), ("Pessimist in finance", "None: people just go home earlier", 0)],
          "pick": 40, "why": "Overtime is a line that goes down. The rest is real for people's evenings, so describe it, but don't add it up.", "cfo": "Show me the line in my budget that goes down."},
         {"key": "oneoff", "label": "One-time cost ($)", "sources": [("Vendor quote", "$18,000 for set-up", 18000), ("Quote plus your own list", "$18,000, plus templates, training and two weeks of testing: $41,000", 41000)],
          "pick": 41000, "why": "The quote covers the vendor's work. The client's own hours are a cost too.", "cfo": "Is there anything else that isn't in here?"},
         {"key": "run", "label": "Yearly cost to run ($)", "sources": [("Vendor quote", "$14,400 in licences", 14400), ("Licences plus support", "$14,400, plus a day a month to maintain templates: $20,000", 20000)],
          "pick": 20000, "why": "Templates go out of date. Someone will look after them, and that someone costs money.", "cfo": "What happens to this price in year two?"},
     ],
     "model": "I would present $47,000 a year in overtime we no longer pay, less $20,000 to run it: about $27,000 a year, so $41,000 comes back in roughly 18 months. The case stands on minutes saved and on "
              "overtime. At 12 minutes instead of 18, payback goes past three years, so I'd time a hundred reports before we sign. What I leave out of the total, and say aloud: inspectors get part of their evening back."},
    {"id": "emails", "title": "Customer emails at Cedarline", "client": "Cedarline Water, a fictional water utility in Ontario", "module": "value-money",
     "situation": "Cedarline answers customers' emails by hand. A manager heard that \"AI can handle 80% of them\". The numbers come from a monthly report, a supplier and people who are tired of email. Build the case, and defend every number.",
     "unit": "emails",
     "inputs": [
         {"key": "volume", "label": "Emails a year", "sources": [("Monthly report", "6,300 emails in October, times 12: 75,600", 75600), ("Mailbox count, last 12 months", "58,900. October was the month of the billing error.", 58900), ("Supervisor", "\"It feels like 100,000.\"", 100000)],
          "pick": 58900, "why": "One bad month times twelve is not a year. Always ask what was special about the month in the report.", "cfo": "Why isn't your figure the one in our monthly report?"},
         {"key": "minutes", "label": "Minutes saved per email", "sources": [("Supplier", "\"9 minutes: the whole email\"", 9), ("Test on 200 old emails", "4 minutes on average: drafts for simple ones, nothing for the rest", 4), ("Team lead", "\"Maybe 5 or 6\"", 6)],
          "pick": 4, "why": "Two hundred old emails is a decent test and it includes the ones the tool can't help with.", "cfo": "Were those 200 emails typical?"},
         {"key": "rate", "label": "Cost of an hour ($)", "sources": [("Union scale", "$34 an hour", 34), ("Finance, fully loaded", "$47 an hour", 47)],
          "pick": 47, "why": "Benefits and employer contributions are part of what an hour costs.", "cfo": "Does that include overhead we'd pay anyway?"},
         {"key": "adoption", "label": "Emails where the draft is used (%)", "sources": [("The article", "\"80% of emails handled by AI\"", 80), ("Same test, agents' choice", "Agents kept the draft for 55% of emails", 55), ("Already inside the 4 minutes", "That average includes emails with no usable draft: 100", 100)],
          "pick": 100, "why": "Careful: the 4 minutes were already averaged over all emails, those without a usable draft included. Applying 55% on top counts the same loss twice. Use 100 here, or measure minutes only on the drafts that were kept.",
          "cfo": "Haven't you taken this off twice?"},
         {"key": "cash", "label": "Freed time that becomes money (%)", "sources": [("By default", "All of it", 100), ("HR plan", "Two of eleven agents retire in June and won't be replaced: about 70% of the time", 70), ("Union", "None without an agreement", 0)],
          "pick": 70, "why": "Retirements that aren't replaced are a real saving nobody loses a job over. It depends on HR confirming the plan.", "cfo": "What if we decide to replace the two people after all?"},
         {"key": "oneoff", "label": "One-time cost ($)", "sources": [("Supplier", "$25,000", 25000), ("With integration, privacy assessment and training", "$68,000", 68000)],
          "pick": 68000, "why": "A public utility will need the privacy work whether or not the supplier mentions it.", "cfo": "Is the privacy assessment in there?"},
         {"key": "run", "label": "Yearly cost to run ($)", "sources": [("Supplier, first-year price", "$12,000", 12000), ("List price from year two, plus monitoring", "$30,000", 30000)],
          "pick": 30000, "why": "Use the price you'll pay for most of the contract, not the discount that starts it.", "cfo": "What does it cost if volume doubles?"},
     ],
     "model": "On 58,900 emails at 4 minutes each we free about 3,927 hours, worth $185,000. Only 70% of that shows up in the budget, through two retirements that aren't replaced: $129,000 a year. After $30,000 to run it, that's "
              "about $99,000 a year against $68,000 up front, so payback in about eight months. It all rests on HR confirming the two retirements, and I'd get that in writing before the steering committee. "
              "I would not repeat the 80%: in our test, agents kept the draft for 55% of emails."},
]

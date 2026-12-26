"""French business vocabulary (Québec): term, a sentence to say in a meeting, and the word that tempts an English speaker.

(category, English, French, sentence, tempting word to avoid or "", English note, French note, OQLF page or "")
An OQLF link is given only for pages opened on 2026-12-26; the other rows are ordinary usage and carry no link.
"""
V = "https://vitrinelinguistique.oqlf.gouv.qc.ca/"
G = V + "fiche-gdt/fiche/"
A = V + "les-emprunts-a-langlais/"
READ = "2026-12-26"

CATS = [("traps", "Words that sound right and aren't", "Les mots qui sonnent juste et ne le sont pas"),
        ("meeting", "In the meeting", "En réunion"), ("money", "Money and value", "Argent et valeur"),
        ("project", "Projects and pilots", "Projets et pilotes"), ("deal", "Tenders and contracts", "Appels d'offres et contrats"),
        ("tech", "Data and AI", "Données et IA")]


def _s(n, kind, slug):
    return "%s%d/les-emprunts-a-langlais/%s/%s" % (V, n, kind, slug)


TERMS = [
    # ---- traps
    ("traps", "to address a problem", "traiter un problème, régler un problème", "On va traiter ce problème avant la mise en service.", "adresser un problème",
     "In French you \"adresse\" a letter to someone. A problem gets dealt with or settled.", "On adresse une lettre à quelqu'un. Un problème, on le traite ou on le règle.",
     _s(21459, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-adresser")),
    ("traps", "eventually", "à terme, tôt ou tard, finalement", "À terme, l'équipe pourra s'en occuper sans nous.", "éventuellement",
     "\"Éventuellement\" means possibly. \"On le fera éventuellement\" tells the client maybe.", "« Éventuellement » veut dire « peut-être ». Le client entend une possibilité, pas une promesse.",
     _s(21885, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-eventuellement")),
    ("traps", "an opportunity", "une occasion, une possibilité", "C'est une bonne occasion de simplifier le processus.", "une opportunité",
     "The Office advises against \"opportunité\" for a chance to do something. For business, say \"une occasion d'affaires\".", "Pour une chance à saisir, dites « occasion ». En affaires : « une occasion d'affaires ».",
     _s(23526, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-opportunite")),
    ("traps", "it makes sense", "ça a du sens, c'est logique", "Commencer par un seul service, ça a du sens.", "ça fait du sens",
     "A word-for-word copy of \"make sense\". Very common, and easy to fix.", "Calque de « to make sense ». Très répandu, et facile à corriger.",
     _s(23499, "emprunts-syntaxiques", "lemprunt-deconseille-faire-du-sens")),
    ("traps", "to meet a target, to meet a deadline", "atteindre un objectif, respecter une échéance", "Pour respecter l'échéance, il nous faut les données lundi.", "rencontrer un objectif",
     "You can \"rencontrer\" a person. You reach a target and respect a deadline.", "On rencontre une personne. On atteint un objectif et on respecte une échéance.",
     _s(22330, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-rencontrer")),
    ("traps", "to take for granted", "tenir pour acquis", "Il ne faut pas tenir l'appui des TI pour acquis.", "prendre pour acquis",
     "Only the verb changes: tenir.", "Seul le verbe change : tenir.",
     _s(21073, "emprunts-syntaxiques", "lemprunt-deconseille-prendre-pour-acquis")),
    ("traps", "to put the emphasis on", "mettre l'accent sur, insister sur", "J'aimerais mettre l'accent sur le délai de réponse.", "mettre l'emphase sur",
     "\"Emphase\" is a pompous way of speaking.", "L'emphase, c'est un ton exagéré.",
     _s(21884, "emprunts-syntaxiques", "lemprunt-deconseille-mettre-lemphase-sur")),
    ("traps", "to focus on", "se concentrer sur", "Concentrons-nous sur deux irritants aujourd'hui.", "focusser sur",
     "\"Se concentrer sur\" always works.", "« Se concentrer sur » convient toujours.",
     _s(23566, "emprunts-hybrides", "lemprunt-deconseille-focusser")),
    ("traps", "to initiate a project", "lancer un projet, amorcer une démarche", "On propose de lancer le projet en février.", "initier un projet",
     "You can \"initier\" a person to something. A project is launched.", "On initie quelqu'un à une pratique. Un projet, on le lance.",
     _s(21521, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-initier")),
    ("traps", "to support, support", "soutenir, le soutien", "Qui offrira le soutien aux utilisateurs après le pilote?", "supporter, le support",
     "\"Supporter\" someone can mean putting up with them.", "« Supporter » quelqu'un, c'est parfois l'endurer.",
     _s(22531, "emprunts-semantiques", "emploi-deconseille-des-emprunts-supporter-et-support")),
    ("traps", "a challenge", "un défi, une difficulté", "Le défi, c'est la qualité des données.", "un challenge",
     "\"Défi\" is shorter and everyone uses it.", "« Défi » est plus court, et tout le monde l'emploie.",
     _s(23511, "emprunts-integraux", "lemprunt-deconseille-challenge")),
    ("traps", "to impact", "avoir un effet sur, toucher", "Ce changement va toucher trois services.", "impacter",
     "Say what is touched, and how.", "Dites ce qui est touché, et de quelle façon.",
     _s(23313, "emprunts-hybrides", "lemprunt-deconseille-impacter")),
    ("traps", "to work in silos", "travailler en vase clos", "Les deux équipes travaillent en vase clos.", "travailler en silo",
     "A French \"silo\" holds grain.", "Dans un silo, on met du grain.",
     _s(24836, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-silo")),
    ("traps", "versus, compared with", "par rapport à, comparativement à", "Le délai a baissé par rapport à l'an dernier.", "versus",
     "In a sentence, use \"par rapport à\" or \"ou\".", "Dans une phrase, employez « par rapport à » ou « ou ».",
     _s(23684, "emprunts-integraux", "emplois-deconseilles-de-versus")),
    ("traps", "an alternative, another option", "une autre solution, une solution de rechange", "J'ai une autre solution à vous proposer.", "une alternative",
     "In French \"une alternative\" is the choice between two things, not one more option.", "Une alternative, c'est un choix entre deux possibilités, pas une option de plus.",
     _s(21127, "emprunts-semantiques", "emploi-deconseille-de-lemprunt-alternative")),
    ("traps", "timing", "le moment, le moment choisi", "Le moment est bien choisi : le budget se décide en mars.", "le timing",
     "\"Le bon moment\" says it.", "« Le bon moment » suffit.",
     _s(23561, "emprunts-integraux", "lemprunt-deconseille-timing")),
    # ---- meeting
    ("meeting", "a stakeholder", "une partie prenante", "Quelles parties prenantes faut-il inviter?", "",
     "Feminine, even when it's a man.", "Au féminin, même pour un homme.", G + "8376872/partie-prenante"),
    ("meeting", "an elevator pitch", "un argumentaire éclair", "Votre argumentaire éclair doit tenir en trente secondes.", "un elevator pitch",
     "\"Un argumentaire\" on its own is a sales pitch.", "« Un argumentaire » tout court, c'est le discours de vente.", G + "26506453/argumentaire-eclair"),
    ("meeting", "the agenda", "l'ordre du jour", "Il y a trois points à l'ordre du jour.", "l'agenda",
     "\"Un agenda\" is the diary you write appointments in.", "L'agenda, c'est là où on note ses rendez-vous.", ""),
    ("meeting", "a workshop", "un atelier", "L'atelier dure trois heures, avec une pause.", "un workshop", "\"Animer un atelier\" is to run one.", "On « anime » un atelier.", ""),
    ("meeting", "a follow-up", "un suivi", "Je vous envoie le suivi avant demain midi.", "un follow-up", "\"Faire le suivi\" is the verb form.", "On « fait le suivi ».", ""),
    ("meeting", "the minutes", "le compte rendu", "Le compte rendu tient sur une page.", "les minutes", "\"Les minutes\" of a meeting are the formal legal record.", "« Les minutes » visent plutôt un acte officiel.", ""),
    ("meeting", "a pain point", "un irritant, un problème concret", "Quel est votre plus gros irritant en ce moment?", "un point de douleur", "\"Irritant\" is everyday Québec business French.", "« Irritant » est courant au Québec.", ""),
    ("meeting", "to sum up", "pour résumer", "Pour résumer, vous perdez deux jours par dossier.", "", "Say it, then stop and let them correct you.", "Dites-le, puis laissez-les vous corriger.", ""),
    ("meeting", "Did I understand correctly?", "Est-ce que j'ai bien compris?", "Le dossier attend une signature. Est-ce que j'ai bien compris?", "", "The most useful sentence in this list.", "La phrase la plus utile de cette liste.", ""),
    ("meeting", "the next step", "la prochaine étape", "La prochaine étape : une heure avec les TI, jeudi.", "", "Always with a date and a name.", "Toujours avec une date et un nom.", ""),
    # ---- money
    ("money", "a business case", "une analyse de rentabilité, un dossier de décision", "L'analyse de rentabilité doit passer aux finances.", "un cas d'affaires",
     "Many clients say \"dossier d'affaires\". The Office accepts it only in part and prefers the two on the left.", "Beaucoup disent « dossier d'affaires ». L'Office préfère « analyse de rentabilité » ou « dossier de décision ».", G + "505928/analyse-de-rentabilite"),
    ("money", "return on investment, ROI", "le rendement du capital investi (RCI)", "Quel rendement du capital investi attendez-vous?", "le retour sur investissement",
     "Write RCI, not ROI. People will still say \"retour sur investissement\".", "On écrit RCI. Vous entendrez quand même « retour sur investissement ».", G + "8351484/rendement-du-capital-investi"),
    ("money", "the break-even point", "le seuil de rentabilité", "On atteint le seuil de rentabilité au neuvième mois.", "", "\"Atteindre\" goes with it.", "On « atteint » un seuil.", G + "500951/seuil-de-rentabilite"),
    ("money", "the payback period", "le délai de récupération", "Le délai de récupération est de quatorze mois.", "", "In months, most of the time.", "En mois, la plupart du temps.", ""),
    ("money", "a budget line", "un poste budgétaire", "Sur quel poste budgétaire est-ce prévu?", "un item budgétaire", "\"Un poste\" is also a job, so the adjective matters.", "« Poste » veut aussi dire « emploi » : gardez l'adjectif.", ""),
    ("money", "savings", "des économies", "Ces économies sortent-elles vraiment du budget?", "des sauvetages, des épargnes", "\"L'épargne\" is money put aside at the bank.", "L'épargne, c'est l'argent mis de côté.", ""),
    ("money", "time saved", "du temps gagné, des heures libérées", "Que ferez-vous des heures libérées?", "du temps sauvé", "In French you save lives. You gain time.", "On sauve des vies. On gagne du temps.", ""),
    ("money", "a quote", "une soumission, un devis", "On vous envoie la soumission vendredi.", "une quotation", "\"Une citation\" is a quote from a book.", "« Une citation » vient d'un livre.", ""),
    ("money", "the fees", "les honoraires", "Les honoraires sont fixes pour cette étape.", "les fees", "For professional work. \"Les frais\" are expenses.", "Pour le travail professionnel. Les frais, ce sont les dépenses.", ""),
    ("money", "running costs", "les coûts d'exploitation", "Les coûts d'exploitation commencent la deuxième année.", "les coûts d'opération", "\"Exploitation\" has no bad meaning here.", "Le mot « exploitation » n'a rien de négatif ici.", ""),
    # ---- project
    ("project", "a proof of concept", "une validation de principe, une preuve de concept", "La validation de principe répond à une seule question.", "",
     "Both are accepted by the Office.", "L'Office accepte les deux.", G + "8350279/validation-de-principe"),
    ("project", "a deliverable", "un livrable", "Le premier livrable est attendu le 15.", "", "Masculine.", "Au masculin.", G + "26540542/livrable"),
    ("project", "a milestone", "un jalon", "On se revoit au deuxième jalon.", "un milestone", "\"Une étape jalon\" exists too.", "On dit aussi « étape jalon ».", G + "3292484/jalon"),
    ("project", "a roadmap", "une feuille de route", "La feuille de route couvre douze mois.", "un roadmap", "Feminine.", "Au féminin.", G + "8366051/feuille-de-route"),
    ("project", "a schedule", "un échéancier, un calendrier", "L'échéancier tient compte des vacances.", "une cédule", "\"Échéancier\" lists the dates things are due.", "L'échéancier donne les dates où chaque chose est due.", G + "8376532/echeancier"),
    ("project", "a project lead", "un porteur de projet, une porteuse de projet", "Qui est la porteuse de projet chez vous?", "", "The person who carries it inside, not the project manager.", "La personne qui défend le projet à l'interne, pas la chefferie de projet.", G + "8351022/porteur-de-projet"),
    ("project", "a pilot", "un projet pilote", "Le projet pilote dure huit semaines.", "un pilote", "Two words, no hyphen.", "Deux mots, sans trait d'union.", ""),
    ("project", "the scope", "la portée du projet", "Ça sort de la portée du projet.", "le scope", "A polite way to refuse an extra.", "Une façon polie de refuser un ajout.", ""),
    ("project", "to go live", "mettre en service", "La mise en service est prévue le 3 mars.", "aller live", "The noun is \"la mise en service\".", "Le nom : « la mise en service ».", ""),
    ("project", "change management", "la gestion du changement", "Qui s'occupe de la gestion du changement?", "", "Ask it early. It's often nobody.", "Posez la question tôt. C'est souvent personne.", ""),
    ("project", "the go/no-go decision", "la décision d'aller de l'avant ou non", "La décision d'aller de l'avant se prend le 12.", "le go/no-go", "\"Aller de l'avant\" is the phrase to keep.", "« Aller de l'avant » est l'expression à retenir.", ""),
    # ---- deal
    ("deal", "a request for proposals, RFP", "un appel d'offres, une demande de propositions", "L'appel d'offres ferme jeudi à 14 h.", "un RFP", "\"DP\" is the usual short form of the second one.", "On abrège « demande de propositions » en DP.", ""),
    ("deal", "to bid", "soumissionner", "On a décidé de ne pas soumissionner.", "bidder", "The bidder is \"le soumissionnaire\".", "Celui qui dépose est le soumissionnaire.", ""),
    ("deal", "a requirement", "une exigence", "Cette exigence est-elle éliminatoire?", "un requis", "\"Éliminatoire\" means pass or fail.", "« Éliminatoire » : sans elle, l'offre est rejetée.", ""),
    ("deal", "the statement of work", "l'énoncé des travaux", "L'énoncé des travaux est en annexe.", "", "\"Le devis\" is also heard in public tenders.", "Dans le public, on entend aussi « le devis ».", ""),
    ("deal", "a penalty", "une pénalité", "La pénalité est plafonnée à dix pour cent.", "", "Always ask for the cap: \"le plafond\".", "Demandez toujours le plafond.", ""),
    ("deal", "to sign off on", "approuver, donner son aval", "Qui donne son aval pour les finances?", "signer off", "\"Donner son aval\" is formal and very clear.", "« Donner son aval » est soutenu et très clair.", ""),
    # ---- tech
    ("tech", "cloud computing", "l'infonuagique, le nuage", "Les données restent dans un nuage au Québec.", "le cloud", "\"L'infonuagique\" is the field. \"Le nuage\" is where the data sits.", "L'infonuagique, c'est le domaine. Le nuage, c'est l'endroit.", G + "26501384/infonuagique"),
    ("tech", "business intelligence", "l'informatique décisionnelle", "L'équipe d'informatique décisionnelle produit le tableau de bord.", "l'intelligence d'affaires", "You will still hear \"BI\" in many offices.", "Vous entendrez souvent « BI » au bureau.", G + "8375422/informatique-decisionnelle"),
    ("tech", "a dashboard", "un tableau de bord", "Le tableau de bord se met à jour chaque nuit.", "un dashboard", "The plural is \"tableaux de bord\".", "Au pluriel : des tableaux de bord.", ""),
    ("tech", "machine learning", "l'apprentissage automatique", "C'est de l'apprentissage automatique, pas une règle fixe.", "", "\"L'apprentissage profond\" is deep learning.", "L'apprentissage profond en est une branche.", ""),
    ("tech", "a chatbot", "un robot conversationnel, un agent conversationnel", "Le robot conversationnel répond en deux langues.", "un chatbot", "\"Agent\" here isn't an employee.", "Ici, « agent » ne désigne pas une personne.", ""),
    ("tech", "the training data", "les données d'entraînement", "D'où viennent les données d'entraînement?", "", "Mind the accent: entraînement.", "Attention à l'accent circonflexe.", ""),
    ("tech", "personal information", "les renseignements personnels", "Y a-t-il des renseignements personnels dans ces fichiers?", "les informations personnelles", "The words used in Québec's own laws.", "C'est l'expression des lois québécoises.", ""),
    ("tech", "a privacy impact assessment", "une évaluation des facteurs relatifs à la vie privée (ÉFVP)", "L'ÉFVP doit commencer avant le projet pilote.", "", "Say the four letters: É, F, V, P.", "On dit les quatre lettres : É, F, V, P.", ""),
]


def terms():
    out = []
    counts = {}
    for cat, en, fr, ex, avoid, note_en, note_fr, url in TERMS:
        counts[cat] = counts.get(cat, 0) + 1
        out.append({"id": "%s-%d" % (cat, counts[cat]), "cat": cat, "en": en, "fr": fr, "ex": ex, "avoid": avoid,
                    "note_en": note_en, "note_fr": note_fr, "url": url})
    return out

"""Comptoir des appels d'offres (classe française, Québec) : mandats fictifs à lire, à noter et à trancher.
Même forme que content_en_tenders.py, avec des clients et des règles d'ici. De l'information, pas un avis juridique."""

TENDERS = [
    {
        "id": "fr-museum", "title": "Répondre aux citoyens, en français d'abord", "buyer": "La Ville de Rive-Claire, une municipalité fictive de 95 000 habitants",
        "module": "fr-deal-rfp",
        "summary": ["La Ville veut un assistant en ligne qui répond aux questions sur les collectes, les permis et les loisirs. Elle a 400 pages de contenu, dont une partie date de l'ancienne administration.",
                    "L'avis est paru au SEAO un vendredi. Votre firme n'en avait jamais entendu parler. Un de vos associés a joué au hockey avec le directeur général."],
        "facts": [("Budget", "380 000 $ pour la première année, indiqué dans l'appel d'offres"), ("Fermeture", "dans 26 jours"), ("Contrat", "Un an, plus deux années en option"),
                  ("Pondération", "Approche 40, équipe 25, prix 20, expérience 15")],
        "firm": "Vous avez livré deux assistants du même genre, dont un en français pour une société de transport. La chargée de projet se libère dans cinq semaines. Vous n'avez aucun client municipal.",
        "clauses": [
            ("lang", "Les réponses doivent être en français d'abord, et de même qualité en anglais là où la loi le permet.", "ok", "Clair, vérifiable et déjà fait. C'est un avantage sur les firmes qui livrent une traduction. Servez-vous-en."),
            ("contenu", "Le prestataire est responsable de l'exactitude de toutes les réponses.", "ask", "Une partie des pages est périmée. Demandez qui révise le contenu et qui répond d'une page que l'assistant cite correctement mais qui est fausse."),
            ("exp", "Trois mandats municipaux semblables au cours des cinq dernières années.", "ask", "Vous n'en avez aucun. Demandez si un organisme public comparable est accepté. Si c'est non, vous n'êtes peut-être même pas admissible."),
            ("delai", "Soutien : une réponse en quatre heures ouvrables.", "ok", "Normal pour cette taille de mandat. Il suffit de le chiffrer."),
            ("paiement", "Dernier versement quand 90 % des citoyens se disent satisfaits.", "ask", "Aucune mesure de départ, et vous ne ramassez pas les bacs. Proposez plutôt un test sur la qualité des réponses."),
            ("addenda", "Le soumissionnaire doit tenir compte de tous les addendas publiés au SEAO.", "ok", "C'est la règle du jeu. Nommez quelqu'un qui surveille l'avis chaque matin jusqu'à la fermeture."),
        ],
        "scores": [("access", 2, "Personne n'a parlé au client avant l'avis. Une amitié de hockey n'est pas un accès, et s'en servir pendant l'appel d'offres peut vous faire exclure."),
                   ("fit", 4, "Deux mandats semblables, dont un en français pour un organisme public."),
                   ("rivals", 3, "Aucun signe d'un titulaire. Un budget affiché et des critères ouverts annoncent une vraie concurrence."),
                   ("team", 4, "La bonne personne se libère à temps."),
                   ("money", 3, "Modeste. La marge tient si la responsabilité du contenu est réglée."),
                   ("risk", 3, "Deux clauses vous transfèrent un risque. Une question suffit pour chacune.")],
        "bid": {"hours": 160, "rate": 135, "value": 380000, "margin": 32, "chance": 30},
        "decision": "cond",
        "model": "On y va, à une condition. Le mandat nous ressemble : deux assistants livrés, dont un en français, et la bonne chargée de projet libre à temps. Avec 30 % de chances, la marge espérée est "
                 "d'environ 36 480 $ pour 21 600 $ d'effort. La condition, c'est l'exigence des trois mandats municipaux. Si un organisme public comparable n'est pas accepté, nous ne sommes peut-être pas "
                 "admissibles, et on arrête là. On pose donc trois questions dès demain par la voie prévue et on se limite à 30 heures d'ici les réponses. Et personne n'appelle le directeur général : pendant "
                 "l'appel d'offres, on parle seulement à la personne désignée.",
        "questions": ["Un assistant livré à un organisme public comparable répond-il à l'exigence d'expérience municipale?",
                      "Qui, à la Ville, révise et approuve le contenu, et à quelle fréquence?",
                      "La Ville accepterait-elle un test de qualité des réponses, défini ensemble le premier mois, à la place de la cible de satisfaction?"],
        "rubric": ["Tranche clairement et nomme la condition qui changerait la décision", "Voit que l'exigence d'expérience peut mettre fin à tout",
                   "Compare la marge espérée au coût de la réponse", "Plafonne l'effort en attendant les réponses", "Respecte la règle de la personne désignée"],
    },
    {
        "id": "fr-utility", "title": "Un devis qui a déjà un nom", "buyer": "Transport Laurentien, un transporteur fictif de Terrebonne (appel de propositions privé)",
        "module": "fr-deal-public",
        "summary": ["Transport Laurentien veut remplacer sa répartition de camions par une plateforme avec optimisation des routes. Le devis compte 88 pages et nomme les écrans un par un.",
                    "L'éditeur du système actuel est là depuis onze ans. Cinq firmes sont invitées. Votre vice-présidente aux ventes veut « montrer qu'on existe »."],
        "facts": [("Budget", "Non précisé. Estimation du marché : 1,6 M$"), ("Fermeture", "dans 11 jours, en pleine semaine de relâche"), ("Contrat", "18 mois, prix forfaitaire"),
                  ("Pondération", "Prix 60, conformité 30, approche 10")],
        "firm": "L'optimisation, c'est votre force. Vos deux spécialistes sont pris jusqu'à l'été. Vous n'avez jamais travaillé en transport.",
        "clauses": [
            ("methode", "Le fournisseur doit utiliser la méthode « RouteXpert » ou l'équivalent.", "ask", "RouteXpert appartient à l'éditeur en place. Demandez ce qui serait jugé équivalent, et par qui. La réponse vous dira si la porte est ouverte."),
            ("pers", "Deux ressources nommées doivent avoir chacune 10 ans d'expérience en répartition de camions.", "stop", "On décrit deux personnes précises. Vous n'avez personne qui y répond, et une exigence obligatoire ne se négocie pas."),
            ("forfait", "Prix forfaitaire, sans ajustement pour quelque raison que ce soit, y compris de nouvelles demandes.", "stop", "Dix-huit mois, portée ouverte, prix fermé. À elle seule, cette clause suffit pour se retirer ou exiger un plafond."),
            ("ecrans", "Les 62 écrans actuels doivent être reproduits tels quels.", "ask", "Bien des écrans ne servent plus. Demandez les données d'utilisation : la taille du mandat en dépend."),
            ("donnees", "Les données restent au Québec.", "ok", "Fréquent, et facile à respecter avec une région infonuagique québécoise."),
            ("prop", "Le client est propriétaire des livrables; le fournisseur garde ses outils existants.", "ok", "Équitable et courant."),
        ],
        "scores": [("access", 1, "Invités, mais jamais rencontrés. On cherche peut-être seulement une cinquième soumission."),
                   ("fit", 3, "La technique est la vôtre, le secteur ne l'est pas."),
                   ("rivals", 1, "Un titulaire de onze ans, dont la méthode est écrite dans le devis."),
                   ("team", 0, "Les deux spécialistes sont pris, et personne n'a dix ans de répartition."),
                   ("money", 2, "Le prix compte pour 60 points : le gagnant aura sans doute sacrifié sa marge."),
                   ("risk", 1, "Un forfait à portée ouverte pendant 18 mois.")],
        "bid": {"hours": 400, "rate": 135, "value": 1600000, "margin": 22, "chance": 5},
        "decision": "no",
        "model": "On n'y va pas. Le devis décrit l'éditeur en place : sa méthode par son nom, et deux personnes avec dix ans de répartition. Nous n'avons ni l'un ni l'autre, et nos spécialistes sont pris jusqu'à "
                 "l'été. À 5 % de chances, la marge espérée est d'environ 17 600 $ pour 54 000 $ d'effort, et gagner ce forfait pourrait coûter plus cher que le perdre. On répond d'ici demain, poliment : on "
                 "remercie, on nomme les deux exigences qu'on ne peut pas satisfaire et on demande trente minutes en avril sur ce qui viendra après. C'est cette rencontre-là qui montre qu'on existe, pas une "
                 "cinquième soumission.",
        "questions": ["Quelles autres méthodes seraient jugées équivalentes, et par qui?",
                      "Pouvez-vous nous transmettre le nombre d'utilisations de chacun des 62 écrans dans la dernière année?"],
        "rubric": ["Dit non clairement, sans « peut-être si »", "Relève l'exigence taillée pour le titulaire", "Constate que les ressources ne sont pas disponibles",
                   "Fait le calcul : marge espérée contre coût de la réponse", "Propose un geste qui garde la relation vivante"],
    },
    {
        "id": "fr-clinic", "title": "Moins de places vides au CPE", "buyer": "Le Regroupement des CPE du Saint-Maurice, un réseau fictif de 14 installations",
        "module": "fr-deal-poc",
        "summary": ["Le Regroupement veut prévoir les absences pour offrir les places libres d'une journée aux familles en attente. La directrice des opérations vous a appelés au printemps; vous avez passé "
                    "deux heures avec les personnes qui font les horaires. L'appel de propositions reprend une partie de ce qu'elles vous ont dit. Trois firmes l'ont reçu.",
                    "On demande un pilote de 12 semaines dans deux installations, puis une décision pour les douze autres."],
        "facts": [("Budget", "150 000 $ pour le pilote, jusqu'à 700 000 $ ensuite"), ("Fermeture", "dans 30 jours"), ("Contrat", "Pilote, puis option au choix du client"),
                  ("Pondération", "Approche 45, équipe 30, prix 25")],
        "firm": "Vous avez une référence en gestion d'horaires dans un réseau de cliniques dentaires. Une scientifique des données et un conseiller en gestion du changement sont libres. Votre attestation de sécurité est expirée depuis deux mois.",
        "clauses": [
            ("efvp", "Une évaluation des facteurs relatifs à la vie privée doit précéder toute utilisation de données d'enfants.", "ok", "Normal et sain. Placez-la dans les semaines 1 à 3 de votre plan."),
            ("attest", "Le fournisseur doit détenir une attestation de sécurité valide à la signature.", "ask", "La vôtre est expirée. Demandez si la preuve d'un renouvellement en cours suffit à la fermeture, et lancez-le aujourd'hui."),
            ("porte", "Le client décide des douze autres installations selon les résultats du pilote.", "ask", "Bon pour tout le monde, si le test est écrit. Demandez quel chiffre décide, qui le juge et quand."),
            ("equipe", "Le personnel des horaires sera disponible deux heures par semaine.", "ask", "Tout le pilote repose sur lui. Demandez une personne nommée dans chaque installation."),
            ("gratuit", "Le fournisseur peut proposer des services additionnels sans frais.", "ok", "Une invitation à donner du travail. Ce n'est pas noté : vous pouvez passer votre tour."),
            ("sortie", "Chaque partie peut mettre fin au pilote avec un préavis de 15 jours.", "ok", "Raisonnable pour 12 semaines. Vérifiez que le travail terminé est payé."),
        ],
        "scores": [("access", 5, "Vous avez rencontré la directrice et l'équipe des horaires avant la rédaction."),
                   ("fit", 4, "Les horaires, vous connaissez. Le milieu de la garde s'apprend."),
                   ("rivals", 4, "Trois firmes invitées, et vous avez déjà vu le travail."),
                   ("team", 4, "Deux personnes clés libres. Il manque l'attestation."),
                   ("money", 4, "Petit au départ, avec une vraie suite si le test est clair."),
                   ("risk", 3, "Des données d'enfants et une attestation expirée : connu, et gérable si on commence aujourd'hui.")],
        "bid": {"hours": 165, "rate": 135, "value": 150000, "margin": 31, "chance": 50},
        "decision": "go",
        "model": "On y va, et on commence aujourd'hui. On connaît les gens et le problème depuis le printemps, deux bonnes personnes sont libres et trois firmes seulement sont invitées. Pour le pilote seul, la marge "
                 "espérée à 50 % est d'environ 23 250 $ pour 22 275 $ d'effort : on couvre à peine nos frais. L'intérêt, c'est la suite, jusqu'à 700 000 $, et elle dépend d'un test écrit noir sur blanc. "
                 "Deux choses décident de tout : l'attestation de sécurité, qu'on renouvelle cette semaine, et la cible du pilote, qu'on propose nous-mêmes : la moitié des places libérées offertes avant 7 h dans "
                 "les deux installations à la semaine 12, jugée par la directrice des opérations. Si on n'a pas de date pour l'attestation vendredi, on l'annonce au client avant qu'il le découvre.",
        "questions": ["Quel résultat, mesuré comment et jugé par qui, mène aux douze autres installations?",
                      "La preuve d'un renouvellement en cours suffit-elle pour l'attestation de sécurité à la fermeture?",
                      "Chaque installation pilote peut-elle nommer une personne responsable des horaires pour les 12 semaines?"],
        "rubric": ["Dit oui, et pourquoi ce mandat mérite les heures", "Voit que le pilote seul couvre à peine les frais et que la valeur est dans la suite",
                   "Règle tout de suite la question de l'attestation", "Propose une cible pour le pilote, avec un chiffre et un juge", "Annonce tôt la mauvaise nouvelle au client"],
    },
]

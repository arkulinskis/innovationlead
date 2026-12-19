"""Journée client, entrevue et cliniques (classe française, Québec). Clients, personnes et chiffres fictifs.

DAYS: 3 mandats simulés (7 rondes chacun) + 1 entrevue (6 rondes).
BRIEFS: 8 cliniques d'écriture (2 par type: case, rfp, onepager, agenda).
"""

DAYS = [
    # ------------------------------------------------------------------
    # 1. Coopérative financière: IA au service des membres
    # ------------------------------------------------------------------
    {
        "id": "fr-cooperative",
        "title": "La coopérative et ses membres",
        "client": "Coopérative financière Laurentia (Trois-Rivières): IA pour le centre de contact membres",
        "blurb": "Une coopérative de 610 000 membres veut un agent conversationnel en six mois. Vous partez de l'appel "
                 "de propositions et menez le dossier jusqu'au comité directeur, chiffres et Loi 25 à l'appui.",
        "rounds": [
            {
                "kind": "rfp",
                "title": "L'appel de propositions arrive",
                "minutes": 10,
                "persona": "Isabelle Gagnon",
                "persona_role": "Directrice de l'approvisionnement, Laurentia",
                "line": "Vous êtes quatre firmes invitées. Les questions ferment dans huit jours, les propositions dans "
                        "trois semaines. Le conseil veut un agent conversationnel pour les membres en production d'ici "
                        "six mois.",
                "situation": "Laurentia regroupe 38 caisses et 610 000 membres. Son centre de contact de Trois-Rivières "
                             "compte 260 conseillers et reçoit 1,8 million d'appels par année, d'une durée moyenne de "
                             "7 min 30 s. L'appel de propositions privé de 41 pages annonce un budget indicatif de "
                             "1,5 M$ sur 18 mois. Grille: compréhension 25, solution 30, équipe 20, prix 25. Une ligne "
                             "en annexe C exige un hébergement au Canada. Rien n'est dit sur l'évaluation des facteurs "
                             "relatifs à la vie privée ni sur la qualité des 4 200 fiches de procédures internes.",
                "ask": "Que faites-vous dans les 48 premières heures?",
                "model": "Je bâtis d'abord la matrice de conformité: chaque exigence de l'appel, sa page, notre réponse "
                         "et un responsable. Ensuite je lis la grille comme un évaluateur: la solution vaut 30 points, "
                         "le prix 25, donc on ne gagnera pas en étant les moins chers. Je repère trois exigences cachées. "
                         "Un, un agent qui répond aux membres utilise des renseignements personnels: une EFVP est "
                         "obligatoire en vertu de la Loi 25 et prendra des semaines. Deux, un agent ne sera pas meilleur "
                         "que les 4 200 fiches qui l'alimentent. Trois, « au Canada » n'est peut-être pas ce que veut le "
                         "VP TI, qui pense plutôt au Québec. Avant la fermeture des questions, j'envoie à Mme Gagnon "
                         "quatre questions écrites: la date de mise à jour des fiches, la résidence exigée, qui pilote "
                         "l'EFVP, et si une première phase interne pour les conseillers serait recevable. Je réserve "
                         "aussi une heure avec notre VP ventes pour la décision d'y aller ou non, avec le coût de la "
                         "réponse chiffré.",
                "rubric": [
                    "Monte une matrice de conformité avec un responsable par exigence",
                    "Lit la grille de pondération et en tire une conséquence pour la stratégie",
                    "Nomme l'EFVP de la Loi 25 comme exigence cachée",
                    "Pose des questions écrites précises avant la date limite",
                    "Prépare une décision d'y aller ou non chiffrée",
                ],
                "module": "fr-deal-rfp",
            },
            {
                "kind": "bid",
                "title": "On y va ou pas?",
                "minutes": 10,
                "persona": "Marc-André Tremblay",
                "persona_role": "VP ventes de votre firme",
                "line": "Le titulaire gère déjà leur CRM depuis sept ans. On a une seule référence en services "
                        "financiers. Dis-moi franchement si on dépense nos heures là-dessus ou pas.",
                "situation": "Répondre coûtera environ 180 heures de prévente à un coût interne de 175 $ l'heure, soit "
                             "31 500 $. Le mandat de 1,5 M$ rapporterait une marge brute d'environ 38 %, soit 570 000 $. "
                             "Vous estimez vos chances à 30 % si vous répondez tel quel, parce que le titulaire connaît "
                             "les systèmes. Les réponses aux questions sont arrivées: les fiches ont été révisées en 2021 "
                             "pour la dernière fois, et une phase interne pour les conseillers serait « considérée ». Votre "
                             "équipe a livré un assistant pour conseillers chez un assureur de Québec l'an dernier.",
                "ask": "Recommandez-vous d'y aller, et à quelles conditions?",
                "model": "J'y vais, mais pas avec la proposition que le client a écrite. Le calcul de base tient: 30 % "
                         "de 570 000 $ donne une valeur espérée de 171 000 $ pour un coût de réponse de 31 500 $. Ce "
                         "qui me fait passer à oui, c'est la réponse sur la phase interne. Le titulaire va promettre "
                         "l'agent pour les membres en six mois sur des fiches de 2021. Nous, on propose d'abord un "
                         "assistant pour les 260 conseillers, avec un humain entre l'IA et le membre, puis l'agent "
                         "membre en phase 2 quand les fiches et les mesures le permettent. C'est notre thème gagnant: "
                         "moins de risque pour la réputation d'une coopérative. Ça monte nos chances autour de 40 %. "
                         "Trois conditions: notre client assureur accepte de servir de référence d'ici vendredi, un "
                         "associé signe la proposition, et on plafonne la prévente à 200 heures. Si la référence "
                         "refuse, je recommande de ne pas répondre et d'écrire à Mme Gagnon pour rester sur sa liste.",
                "rubric": [
                    "Calcule la valeur espérée et la compare au coût de réponse",
                    "Propose un angle distinct de celui du titulaire",
                    "Relie le thème gagnant à un risque réel du client",
                    "Fixe des conditions vérifiables et un plafond d'heures",
                    "Prévoit quoi faire si une condition tombe",
                ],
                "module": "fr-role-firm",
            },
            {
                "kind": "workshop",
                "title": "L'atelier de découverte",
                "minutes": 12,
                "persona": "Sophie Bélanger",
                "persona_role": "VP Expérience membre, marraine du projet",
                "line": "Le conseil a déjà vu une démo d'agent conversationnel chez une banque. Je veux qu'on sorte de "
                        "l'atelier avec la liste des fonctions de notre agent membre.",
                "situation": "Vous avez été retenus. L'atelier de trois heures réunit neuf personnes, dont Nathalie Roy, "
                             "directrice du centre de contact, deux conseillers et un représentant syndical. Nathalie a "
                             "apporté une mesure: un conseiller passe en moyenne 2 min 10 s par appel à chercher une "
                             "procédure, et environ 30 % des fiches sont périmées. Les notes après appel prennent 50 s. "
                             "Le représentant syndical demande si l'IA servira à mesurer les conseillers. Sophie veut "
                             "parler des fonctions de l'agent membre dès la première heure.",
                "ask": "Comment menez-vous l'atelier pour qu'il produise une décision utile?",
                "model": "J'ouvre en rappelant l'objectif écrit dans l'invitation: choisir les deux premiers cas d'usage "
                         "et leur mesure de départ, pas une liste de fonctions. Je propose à Sophie un marché: la "
                         "dernière heure portera sur l'agent membre, après qu'on ait vu le travail réel. Première heure, "
                         "on suit un appel type de bout en bout avec les deux conseillers: on minute chaque étape au "
                         "tableau. Les 2 min 10 s de recherche et les 50 s de notes sortent comme les deux plus gros "
                         "postes. Deuxième heure, je fais voter les cas d'usage avec la méthode 1-2-4-Tous pour que les "
                         "conseillers parlent avant les cadres. Je réponds au syndicat sur-le-champ: les données de "
                         "l'assistant ne serviront pas à l'évaluation individuelle, et je l'inscris au compte rendu. "
                         "Troisième heure, on dresse les conditions pour l'agent membre: fiches à jour, taux de bonnes "
                         "réponses mesuré. Sophie repart avec une feuille de route en deux temps, pas un refus.",
                "rubric": [
                    "Rappelle un objectif de décision plutôt qu'une liste de fonctions",
                    "Mesure le travail réel avant de parler de solution",
                    "Fait parler les conseillers avant les cadres",
                    "Répond à la question syndicale et la consigne par écrit",
                    "Donne à la marraine un chemin vers son agent membre",
                ],
                "module": "fr-work-discover",
            },
            {
                "kind": "cfo",
                "title": "La question du VP Finances",
                "minutes": 12,
                "persona": "Jean-François Lavoie",
                "persona_role": "VP Finances, Laurentia",
                "line": "Vous me demandez 1,1 M$ pour un assistant. En combien de mois je le récupère, et qu'est-ce que "
                        "ça fait à notre BAIIA l'an prochain?",
                "situation": "La phase 1 (assistant pour conseillers) coûte 1,1 M$ à bâtir. L'exploitation coûte "
                             "14 000 $ par mois en infonuagique et en modèles, plus un demi-poste de soutien à "
                             "60 000 $ par année. Un conseiller coûte 38 $ l'heure tout compris. Le PoC chez votre "
                             "client assureur a montré 50 s gagnées sur la recherche pour les appels qui en ont "
                             "besoin (environ 60 % des appels) et 40 s gagnées sur les notes grâce au résumé "
                             "automatique. Laurentia prévoit embaucher 18 conseillers l'an prochain pour absorber la "
                             "croissance des appels.",
                "ask": "Quelle réponse chiffrée donnez-vous au VP Finances?",
                "model": "Recherche: 60 % de 1,8 million d'appels, soit 1 080 000 appels, fois 50 s, donne 15 000 "
                         "heures. Notes: 1,8 million fois 40 s, 20 000 heures. Total 35 000 heures, fois 38 $, "
                         "1 330 000 $ par année à pleine adoption. Je n'en retiens que 60 %, soit 798 000 $, parce "
                         "qu'une partie du temps libéré ne se convertit pas en argent. Coût d'exploitation: 168 000 $ "
                         "plus 60 000 $, donc 228 000 $. Gain net: 570 000 $ par année. Délai de récupération: "
                         "1 100 000 divisé par 570 000, environ 23 mois après la montée en charge. Sur le BAIIA (le "
                         "EBITDA), l'effet récurrent est de plus 570 000 $; la première année, la part du 1,1 M$ que "
                         "vos auditeurs ne laisseront pas capitaliser passe en charge et le BAIIA baisse. Le gain "
                         "devient de l'argent réel d'une seule façon: les 21 000 heures retenues correspondent à "
                         "environ 11 postes, pris sur les 18 embauches prévues. Je propose donc d'inscrire l'économie comme "
                         "embauches évitées, avec Nathalie Roy comme responsable de la mesure.",
                "rubric": [
                    "Montre le calcul des heures étape par étape",
                    "Applique un facteur de réalisation et le justifie",
                    "Calcule le délai de récupération en mois",
                    "Distingue l'effet sur le BAIIA la première année et ensuite",
                    "Relie le gain à une dépense réelle évitée avec un responsable",
                ],
                "module": "fr-value-money",
            },
            {
                "kind": "cto",
                "title": "L'objection du VP TI",
                "minutes": 12,
                "persona": "Daniel Côté",
                "persona_role": "VP Technologies de l'information, Laurentia",
                "line": "Les données de nos membres ne sortent pas du Québec. Votre modèle de langage tourne où? Et "
                        "notre système bancaire a 25 ans: il ne parle qu'en fichiers de nuit.",
                "situation": "Le système bancaire central est un progiciel patrimonial qui produit des extraits la "
                             "nuit et n'offre que quelques services en lecture. Les 4 200 fiches de procédures sont "
                             "dans un intranet sans renseignements personnels. Les résumés d'appel, eux, en "
                             "contiendraient: noms, numéros de compte, situations financières. Le fournisseur de modèle "
                             "proposé offre un hébergement dans une région infonuagique canadienne. Daniel Côté a déjà "
                             "bloqué deux projets l'an dernier pour des questions de sécurité.",
                "ask": "Comment répondez-vous à son objection sans perdre le projet ni sa confiance?",
                "model": "Je lui donne raison sur le principe et je découpe le risque. Un: la recherche dans les fiches "
                         "ne touche aucun renseignement personnel; elle peut démarrer tout de suite. Deux: pour les "
                         "résumés, on exige un modèle hébergé dans une région située au Québec, sans conservation des "
                         "requêtes par le fournisseur ni entraînement sur vos données, inscrit au contrat. On masque les "
                         "numéros de compte avant l'envoi au modèle. Si un traitement devait sortir du Québec, la Loi 25 "
                         "exige une EFVP avant la communication; on la fait de toute façon pour le projet, avec votre "
                         "responsable de la protection des renseignements personnels, dès la semaine 1. Trois: on ne "
                         "touche pas au système bancaire en écriture. L'assistant lit les services existants en lecture "
                         "seule; le reste attend les extraits de nuit. Quatre: avant la mise en production, un test "
                         "d'intrusion incluant l'injection de requêtes, et le rapport SOC 2 type II du fournisseur remis "
                         "à votre équipe. Je lui demande de nommer la personne de son équipe qui signera chaque point.",
                "rubric": [
                    "Sépare les flux avec et sans renseignements personnels",
                    "Précise la résidence au Québec et l'absence d'entraînement au contrat",
                    "Prévoit l'EFVP de la Loi 25 dès le début",
                    "Limite l'intégration patrimoniale à la lecture seule",
                    "Propose des contrôles de sécurité vérifiables et un signataire TI",
                ],
                "module": "fr-data-gov",
            },
            {
                "kind": "poc",
                "title": "Cadrer le PoC",
                "minutes": 10,
                "persona": "Nathalie Roy",
                "persona_role": "Directrice du centre de contact, Laurentia",
                "line": "Je vous prête des conseillers, mais pas pour un projet pilote qui ne finit jamais. Dites-moi ce "
                        "qu'on mesure, combien de temps, et quand on arrête.",
                "situation": "Budget de la preuve de concept: 180 000 $ à prix fixe, déduit de la phase 1 si elle "
                             "est approuvée. Vous avez accès aux fiches dès maintenant; les résumés attendent l'EFVP "
                             "prévue en semaine 3. Le centre a quatre équipes de 65 conseillers. Base mesurée: 2 min "
                             "10 s de recherche, 50 s de notes par appel. Le comité directeur se réunit dans 11 "
                             "semaines.",
                "ask": "Quel PoC proposez-vous, avec quels critères de sortie?",
                "model": "Dix semaines, 40 conseillers volontaires d'une équipe, et 40 d'une autre équipe comme groupe "
                         "témoin. Semaines 1 à 3: on bâtit la recherche et un jeu de 300 questions réelles avec les "
                         "réponses validées par deux chefs d'équipe. Semaines 4 à 10: utilisation réelle; résumés "
                         "activés seulement après l'EFVP signée. Quatre critères fixés aujourd'hui, par écrit. "
                         "Recherche: de 2 min 10 s à 1 min 20 s ou moins. Résumés acceptés sans modification: 70 % ou "
                         "plus. Bonnes réponses sur les 300 questions: 95 % ou plus. Incidents de renseignements "
                         "personnels: zéro. Règle de sortie: les quatre atteints, on passe à 120 conseillers; deux ou "
                         "trois, on corrige pendant au plus quatre semaines; moins de deux, on arrête et je vous remets "
                         "le rapport. Responsables: vous pour la mesure du temps, Daniel Côté pour l'EFVP, moi pour le "
                         "jeu de questions. Résultats au comité directeur à la semaine 11.",
                "rubric": [
                    "Fixe une durée et un groupe témoin",
                    "Donne des critères chiffrés reliés à la base mesurée",
                    "Prévoit un critère sur les renseignements personnels",
                    "Écrit la règle d'arrêt avant de commencer",
                    "Nomme un responsable par critère",
                ],
                "module": "fr-deal-poc",
            },
            {
                "kind": "steer",
                "title": "Le comité directeur",
                "minutes": 15,
                "persona": "Louise Gauthier",
                "persona_role": "Présidente et chef de la direction, Laurentia",
                "line": "Sophie m'a dit que le pilote va bien. Le conseil attend l'agent pour les membres au printemps. "
                        "On peut l'annoncer à l'assemblée générale?",
                "situation": "Résultats de la semaine 10: recherche ramenée à 1 min 35 s (cible 1 min 20 s), résumés "
                             "acceptés à 78 % (cible 70 %), bonnes réponses à 93,5 % (cible 95 %), zéro incident. Les "
                             "erreurs viennent presque toutes des fiches périmées. Sophie Bélanger veut annoncer "
                             "l'agent membre. Jean-François Lavoie a votre calcul de 23 mois en main. Avec 35 s gagnées "
                             "au lieu de 50, le gain recalculé baisse.",
                "ask": "Que dites-vous à la présidente devant le comité?",
                "model": "Je donne la réponse en premier: pas d'annonce de l'agent membre au printemps. Deux critères "
                         "sur quatre sont atteints, deux sont manqués, et la cause est connue: les fiches. À 93,5 %, "
                         "un agent qui répond seul aux membres se tromperait environ une fois sur 15. Pour une "
                         "coopérative, c'est un risque de réputation. Ensuite le recalcul, pour que M. Lavoie l'entende "
                         "de moi: avec 35 s, la recherche rapporte 10 500 heures au lieu de 15 000; le total à 60 % "
                         "donne environ 695 000 $, moins 228 000 $, soit 467 000 $ net, et une récupération en environ "
                         "28 mois au lieu de 23. Ma recommandation: six semaines pour réviser les 1 260 fiches "
                         "périmées, responsable Nathalie Roy, puis 120 conseillers. Le comité revoit les chiffres le "
                         "15 avril. Ce que vous pouvez annoncer à l'assemblée: vos conseillers ont un assistant, "
                         "l'agent membre suivra quand il atteindra 95 %. Je demande la décision aujourd'hui et je "
                         "l'inscris au registre des décisions.",
                "rubric": [
                    "Donne la mauvaise nouvelle en premier, sans détour",
                    "Explique la cause des écarts avec les chiffres",
                    "Recalcule le délai de récupération devant le VP Finances",
                    "Propose une option avec responsable et date",
                    "Offre à la présidente un message public honnête",
                ],
                "module": "fr-exec-steer",
            },
        ],
    },
    # ------------------------------------------------------------------
    # 2. Fabricant beauceron: plateforme de données et maintenance prédictive
    # ------------------------------------------------------------------
    {
        "id": "fr-beauce",
        "title": "L'usine de Saint-Georges",
        "client": "Métal Chaudière (Saint-Georges, Beauce): données d'usine et maintenance prédictive",
        "blurb": "Un fabricant beauceron, acheté par un groupe ontarien, veut prédire les pannes de ses centres "
                 "d'usinage. Vous naviguez entre l'usine qui travaille en français et le siège social qui décide en "
                 "anglais.",
        "rounds": [
            {
                "kind": "rfp",
                "title": "Un courriel de trois pages",
                "minutes": 8,
                "persona": "Guy Poulin",
                "persona_role": "Directeur général de l'usine, Métal Chaudière",
                "line": "On veut une plateforme de données et de l'IA pour la maintenance prédictive. Budget autour "
                        "de 600 000 $. J'ai besoin d'une proposition dans dix jours, en français, et Mississauga la "
                        "veut en anglais.",
                "situation": "Métal Chaudière emploie 420 personnes dans deux usines (Saint-Georges et Sainte-Marie) "
                             "et appartient depuis 2023 à Hartwell Industrial Group, un groupe de Mississauga. La "
                             "demande tient en trois pages: plateforme de données, tableaux de bord, maintenance "
                             "prédictive sur 14 centres d'usinage CNC. Aucun chiffre sur les arrêts, aucune mention "
                             "des systèmes en place. Deux autres firmes et un vendeur de capteurs ont reçu le même "
                             "courriel.",
                "ask": "Que faites-vous avant d'écrire une seule ligne de proposition?",
                "model": "J'appelle M. Poulin le jour même plutôt que de répondre par écrit. Trois questions: combien "
                         "d'heures d'arrêt non planifié par année et ce que coûte une heure; qui signe au-dessus de "
                         "250 000 $, lui ou Hartwell; quelles données existent déjà (GMAO, ERP, capteurs). Je demande "
                         "à visiter l'usine de Saint-Georges cette semaine avec le contremaître de maintenance, parce "
                         "qu'une demande de trois pages cache presque toujours un problème plus étroit que « une "
                         "plateforme ». Je lui propose ensuite deux choses: une proposition en français avec un résumé "
                         "d'une page en anglais pour le siège, rédigé par nous et non traduit à la machine; et, si les "
                         "données sont minces, un diagnostic payant de trois semaines à 45 000 $ avant le gros "
                         "montant. Je note qui chez Hartwell doit être dans la boucle, parce que c'est là que la "
                         "décision finale se prendra.",
                "rubric": [
                    "Appelle le client au lieu de répondre directement par écrit",
                    "Demande le coût d'une heure d'arrêt et le volume d'arrêts",
                    "Identifie qui signe réellement la dépense",
                    "Prévoit le français pour l'usine et l'anglais pour le siège",
                    "Propose un diagnostic payant si les données sont minces",
                ],
                "module": "fr-role-lifecycle",
            },
            {
                "kind": "bid",
                "title": "Contre un PoC gratuit",
                "minutes": 10,
                "persona": "Marie-Ève Drouin",
                "persona_role": "Associée responsable du secteur manufacturier, votre firme",
                "line": "Le vendeur de capteurs offre un PoC gratuit de huit semaines. On ne peut pas battre gratuit. "
                        "Est-ce qu'on se retire ou est-ce qu'on fait pareil?",
                "situation": "Après la visite, vous savez ceci: 6,5 % des heures machines sont perdues en arrêts non "
                             "planifiés; 45 % de ces arrêts viennent des broches et des axes; une heure d'arrêt coûte "
                             "environ 900 $ de marge. La GMAO contient quatre ans de bons de travail. Seulement 6 des "
                             "14 machines ont des capteurs de vibration. Le vendeur de capteurs propose son PoC gratuit "
                             "s'il installe ses capteurs sur toutes les machines. Votre coût de réponse serait de "
                             "22 000 $.",
                "ask": "Que recommandez-vous à l'associée?",
                "model": "On répond, mais on ne fait pas un PoC gratuit. Un PoC gratuit n'engage personne chez le "
                         "client: pas de responsable, pas de critère, et il mène à l'achat de capteurs, pas à une "
                         "décision sur la maintenance. Notre angle: le client possède déjà quatre ans de bons de "
                         "travail et six machines instrumentées. On peut tester la prédiction sur l'historique avant "
                         "d'acheter un seul capteur. Je chiffre l'enjeu pour M. Poulin: 14 machines, environ 4 000 "
                         "heures chacune, 56 000 heures; 6,5 % donne 3 640 heures d'arrêt, dont 45 %, soit 1 638 "
                         "heures, sur les broches et les axes, à 900 $: 1,47 M$ par année. Je propose un PoC payant "
                         "de 95 000 $, déductible du mandat, avec un critère de sortie écrit. Le coût de réponse de "
                         "22 000 $ se justifie si on garde l'effort sous 120 heures. Je préviens l'associée: si "
                         "Hartwell impose le vendeur de capteurs, on se positionne pour la plateforme et on lui "
                         "laisse le matériel.",
                "rubric": [
                    "Explique pourquoi un PoC gratuit n'engage pas le client",
                    "Chiffre le coût annuel des arrêts à partir des données de visite",
                    "Propose un angle qui utilise les données existantes",
                    "Fixe un prix de PoC et un plafond d'effort",
                    "Prévoit une position de repli face au vendeur de capteurs",
                ],
                "module": "fr-deal-rfp",
            },
            {
                "kind": "workshop",
                "title": "Le contremaître sceptique",
                "minutes": 12,
                "persona": "Réjean Veilleux",
                "persona_role": "Contremaître de la maintenance, usine de Saint-Georges",
                "line": "Ça fait 30 ans que j'entends mes broches. Votre IA va me dire ce que je sais déjà, ou bien "
                        "me réveiller la nuit pour rien.",
                "situation": "Atelier de diagnostic de données sur le plancher de l'usine, avec Réjean, deux "
                             "techniciens, le responsable de l'ERP et l'analyste de production. La GMAO contient 5 900 "
                             "bons de travail sur quatre ans, mais 40 % n'ont pas de code de défaillance. Les capteurs "
                             "des 6 machines instrumentées enregistrent aux 10 minutes. Il y a eu 9 réparations de "
                             "broche d'urgence l'an dernier, à environ 38 000 $ chacune, contre 22 000 $ pour une "
                             "réparation planifiée.",
                "ask": "Comment évaluez-vous la préparation des données tout en gagnant Réjean?",
                "model": "Je commence par lui demander comment il sait qu'une broche va lâcher. Il parle de bruit, de "
                         "chaleur et de finition de pièce: ce sont nos premières hypothèses de variables, et je le "
                         "lui dis. Ensuite on passe les données en revue ensemble, par critère. Historique: 5 900 "
                         "bons, mais 40 % sans code, donc on demande à Réjean et aux techniciens de recoder les 180 "
                         "bons liés aux broches; deux après-midis. Fréquence: une mesure aux 10 minutes est trop lente "
                         "pour la vibration d'une broche; il faut au moins une mesure par minute sur les machines du "
                         "PoC. Couverture: 6 machines sur 14. Lien entre systèmes: le numéro de machine de la GMAO ne "
                         "correspond pas à celui de l'ERP, une table de correspondance suffit. Sur la nuit, je prends "
                         "un engagement: aucune alerte ne réveille personne pendant le PoC, les alertes arrivent au "
                         "quart de jour et Réjean décide. Je conclus avec un verdict: prêt pour un test sur l'historique, "
                         "pas encore pour une alerte en continu.",
                "rubric": [
                    "Transforme le savoir du contremaître en hypothèses de variables",
                    "Évalue l'historique, la fréquence, la couverture et les liens",
                    "Propose une correction précise des codes manquants",
                    "Prend un engagement concret sur les alertes de nuit",
                    "Conclut avec un verdict clair sur la préparation",
                ],
                "module": "fr-data-ready",
            },
            {
                "kind": "cfo",
                "title": "La VP Finances du groupe",
                "minutes": 12,
                "persona": "Karen Mitchell",
                "persona_role": "VP Finances, Hartwell Industrial Group (Mississauga)",
                "line": "Je lis votre résumé en anglais. Donnez-moi le délai de récupération et l'effet sur le BAIIA de "
                        "l'usine. Et je veux le scénario pessimiste, pas seulement le vôtre.",
                "situation": "La réunion se tient en anglais sur Teams; Guy Poulin écoute depuis Saint-Georges. "
                             "Proposition: 610 000 $ d'investissement (plateforme 340 000 $, capteurs sur 8 machines à "
                             "9 000 $ chacune, soit 72 000 $, modèles et intégration 198 000 $). Exploitation: "
                             "96 000 $ par année. Enjeu: 1 638 heures d'arrêt sur les broches et les axes à 900 $. "
                             "Hypothèse de base: 30 % de ces heures évitées. En plus, 5 des 9 réparations d'urgence "
                             "deviendraient planifiées.",
                "ask": "Que lui répondez-vous, chiffres à l'appui?",
                "model": "Je réponds en anglais, avec les mêmes chiffres que dans la version française. Scénario de "
                         "base: 30 % de 1 638 heures, environ 491 heures, à 900 $, donne 442 000 $. Les cinq "
                         "réparations planifiées au lieu d'urgentes économisent 16 000 $ chacune, 80 000 $. Total "
                         "522 000 $, moins 96 000 $ d'exploitation: 426 000 $ net par année. Délai de récupération: "
                         "610 000 divisé par 426 000, environ 17 mois. Scénario pessimiste: 20 % évités, 328 heures, "
                         "295 000 $, plus 80 000 $, moins 96 000 $, soit 279 000 $ net et environ 26 mois. Effet sur "
                         "le BAIIA de l'usine: plus 426 000 $ par année dans le scénario de base, puisque la marge "
                         "récupérée et les réparations sont des postes d'exploitation. Les capteurs de 72 000 $ sont "
                         "une immobilisation amortie; la part de la plateforme que vous capitaliserez dépend de vos "
                         "règles comptables. J'ajoute un point qu'elle n'a pas demandé: si votre plateforme de données "
                         "de groupe peut recevoir les données, les 340 000 $ baissent beaucoup.",
                "rubric": [
                    "Répond dans la langue de la VP avec les mêmes chiffres",
                    "Montre le calcul du gain annuel étape par étape",
                    "Donne un délai de récupération en mois pour deux scénarios",
                    "Distingue l'effet sur le BAIIA et les immobilisations",
                    "Signale une piste réelle de réduction du coût",
                ],
                "module": "fr-value-case",
            },
            {
                "kind": "cto",
                "title": "Le réseau d'usine",
                "minutes": 12,
                "persona": "Patrick O'Neill",
                "persona_role": "Directeur des TI du groupe, Hartwell (Toronto)",
                "line": "Pas question d'une nouvelle plateforme en Beauce: on a notre plateforme de groupe. Et personne "
                        "ne branche une machine CNC sur Internet. Nos assureurs nous surveillent.",
                "situation": "Hartwell exploite une plateforme de données de groupe dans une région infonuagique "
                             "canadienne. Les 14 machines de Saint-Georges sont sur un réseau d'usine non segmenté. Huit "
                             "contrôleurs datent de 2009 et ne parlent aucun protocole ouvert; les six plus récents "
                             "offrent OPC UA. L'an dernier, une usine du groupe en Ohio a été arrêtée deux jours par un "
                             "rançongiciel. Steve Lessard, le seul technicien TI de l'usine, est dans la réunion.",
                "ask": "Comment répondez-vous à l'objection du directeur TI?",
                "model": "Il a raison sur les deux points, et sa plateforme nous fait économiser. Premier point: on "
                         "abandonne la plateforme locale. Les données vont dans la plateforme du groupe, dans un espace "
                         "dédié à l'usine. Le poste de 340 000 $ devient environ 150 000 $ d'ingestion et de modèles de "
                         "données; l'investissement passe de 610 000 $ à environ 420 000 $, et la récupération de 17 "
                         "à environ 12 mois. Deuxième point: aucune machine ne touche Internet. On segmente d'abord le "
                         "réseau d'usine en zones, selon l'approche de la norme IEC 62443. Une passerelle en périphérie "
                         "dans une zone démilitarisée lit les six contrôleurs OPC UA et les capteurs ajoutés sur les "
                         "anciens; les données sortent dans un seul sens, sans connexion entrante. Les huit contrôleurs "
                         "de 2009 ne sont pas modifiés: on mesure par capteurs externes. Steve Lessard est le "
                         "responsable local, avec un test d'intrusion avant la mise en service. Je demande à M. O'Neill "
                         "de valider le schéma de zones d'ici deux semaines.",
                "rubric": [
                    "Accepte la plateforme de groupe et recalcule le coût",
                    "Met à jour le délai de récupération avec le nouveau montant",
                    "Propose une segmentation du réseau d'usine",
                    "Prévoit un flux sortant seulement, sans connexion entrante",
                    "Traite les contrôleurs anciens sans les modifier",
                ],
                "module": "fr-mod-arch",
            },
            {
                "kind": "poc",
                "title": "Des pannes trop rares",
                "minutes": 12,
                "persona": "Guy Poulin",
                "persona_role": "Directeur général de l'usine, Métal Chaudière",
                "line": "Douze semaines sur quatre machines, c'est correct. Mais si aucune broche ne lâche pendant le "
                        "PoC, comment on saura si votre modèle marche?",
                "situation": "Il y a eu 9 réparations de broche d'urgence l'an dernier sur 14 machines. Sur 4 machines "
                             "pendant 12 semaines, on peut espérer environ une panne. Les 6 machines instrumentées ont "
                             "quatre ans de données de vibration, mais seulement à une mesure aux 10 minutes. Les bons "
                             "de travail sur les broches ont été recodés par l'équipe de Réjean. Le budget du PoC est de "
                             "95 000 $.",
                "ask": "Comment cadrez-vous le PoC pour qu'il prouve quelque chose malgré la rareté des pannes?",
                "model": "M. Poulin a mis le doigt sur le vrai problème: un PoC en direct seul ne prouve rien avec une "
                         "panne attendue. Je le cadre en deux volets. Volet 1, semaines 1 à 6: test sur l'historique. "
                         "On entraîne le modèle sur les deux premières années des 6 machines instrumentées et on le "
                         "teste sur les deux dernières, qui contiennent 11 défaillances de broche recodées, urgentes "
                         "ou non; si le signal existe aux 10 minutes, il sera meilleur à la minute. Critère: détecter "
                         "au moins 6 des 11 avec au moins 7 jours d'avance. Volet 2, semaines 4 à 12: en direct sur "
                         "les 4 machines qui ont eu le plus d'arrêts, capteurs à une mesure par minute. Critère: au "
                         "plus 2 fausses alarmes par machine par mois, et chaque alerte traitée dans la GMAO par "
                         "l'équipe de Réjean en moins de 24 heures. Une panne attrapée en direct est un bonus, pas un "
                         "critère. Règle de sortie: les deux volets réussis, on passe aux 14 machines; le volet 1 "
                         "échoue, on arrête et vous avez dépensé 95 000 $ au lieu de 420 000 $.",
                "rubric": [
                    "Reconnaît que les pannes rares rendent un test en direct insuffisant",
                    "Prévoit un test sur l'historique séparé dans le temps",
                    "Fixe des critères chiffrés de détection et de fausses alarmes",
                    "Mesure l'usage réel des alertes par l'équipe de maintenance",
                    "Écrit une règle de sortie avec le montant en jeu",
                ],
                "module": "fr-deal-poc",
            },
            {
                "kind": "steer",
                "title": "Le siège veut tout, l'usine rien",
                "minutes": 15,
                "persona": "David Chen",
                "persona_role": "Chef de l'exploitation, Hartwell Industrial Group",
                "line": "Vos résultats sont bons. Je veux la solution dans nos neuf usines d'ici l'automne. Guy, je ne "
                        "comprends pas pourquoi tu freines.",
                "situation": "Comité directeur bilingue: Guy Poulin et Réjean Veilleux à Saint-Georges, David Chen et "
                             "Karen Mitchell à Mississauga. Volet 1: 7 défaillances sur 11 détectées, avec 9 jours "
                             "d'avance en médiane. Volet 2: une vraie panne évitée (14 heures d'arrêt, 12 600 $), mais "
                             "3,1 fausses alarmes par machine par mois contre une cible de 2. L'équipe de Réjean a "
                             "ignoré les premières alertes. Guy Poulin veut arrêter avant que ses techniciens décrochent.",
                "ask": "Comment menez-vous cette conversation entre le siège et l'usine?",
                "model": "Je parle aux deux en même temps, en résumant chaque point dans les deux langues. D'abord les "
                         "faits: le modèle détecte (7 sur 11, 9 jours d'avance), mais il alarme trop (3,1 contre 2). "
                         "Ensuite je nomme ce que chacun protège: M. Chen veut le gain dans neuf usines, M. Poulin "
                         "protège la confiance de son équipe, sans laquelle aucune alerte ne sera traitée. Les deux ont "
                         "raison. Recommandation: huit semaines de réglage à Saint-Georges, avec Réjean qui classe "
                         "chaque alerte; cible de 2 fausses alarmes. Si elle est atteinte, déploiement aux 14 machines, "
                         "puis à Sainte-Marie, puis aux autres usines une à la fois, chacune avec son propre "
                         "contremaître responsable. Déployer neuf usines avec un modèle qui crie au loup, c'est "
                         "risquer que les neuf équipes l'ignorent. Je demande à M. Chen une décision aujourd'hui sur "
                         "les huit semaines et une revue le 12 mars, et j'envoie le registre de décision en français "
                         "et en anglais d'ici demain.",
                "rubric": [
                    "Présente les mêmes faits aux deux parties dans les deux langues",
                    "Nomme l'intérêt légitime de chaque partie",
                    "Propose une séquence de déploiement avec des conditions",
                    "Explique le risque d'un déploiement trop rapide en termes simples",
                    "Obtient une décision datée et un registre bilingue",
                ],
                "module": "fr-exec-politics",
            },
        ],
    },
    # ------------------------------------------------------------------
    # 3. Organisme public: modernisation par appel d'offres sur le SEAO
    # ------------------------------------------------------------------
    {
        "id": "fr-organisme",
        "title": "L'appel d'offres sur le SEAO",
        "client": "Office des permis agricoles du Québec (fictif): refonte d'un système de permis en COBOL",
        "blurb": "Un organisme public remplace un système de 1998 par appel d'offres public au SEAO, évalué selon "
                 "la qualité et le prix. Vous suivez les règles, puis vous livrez sans cacher les retards.",
        "rounds": [
            {
                "kind": "rfp",
                "title": "L'avis au SEAO",
                "minutes": 12,
                "persona": "Josée Lapointe",
                "persona_role": "Responsable de l'appel d'offres, Office des permis agricoles",
                "line": "Toute question passe par moi, par écrit, d'ici le 14. Personne de votre firme ne doit "
                        "communiquer avec les directions. Les addendas seront publiés au SEAO.",
                "situation": "L'Office délivre 38 000 permis par année avec SIPA, un système COBOL de 1998 sur "
                             "ordinateur central (1,1 million de lignes). Deux programmeurs COBOL prendront leur "
                             "retraite d'ici 18 mois. L'appel d'offres de services professionnels, valeur estimée "
                             "4,8 M$ sur trois ans, utilise l'évaluation de la qualité avec un seuil minimal de 70 "
                             "points et le prix ajusté le plus bas. Le devis de 62 pages exige un remplacement complet "
                             "en 24 mois, avec bascule unique.",
                "ask": "Comment lisez-vous cet appel d'offres et que faites-vous d'ici le 14?",
                "model": "Je respecte d'abord la règle: une seule personne chez nous écrit à Mme Lapointe, et personne "
                         "n'appelle les directions, ce qui pourrait nous disqualifier. Je bâtis la matrice de "
                         "conformité: exigences d'admissibilité (attestation de Revenu Québec, autorisation de "
                         "l'Autorité des marchés publics si le seuil en vigueur l'exige), puis exigences de qualité. "
                         "Le seuil de 70 points est éliminatoire: sous 70, notre prix n'est même pas considéré. Je "
                         "lis chaque critère de qualité et je relève ce qui est noté: la méthode de migration, "
                         "l'expérience comparable et le plan de relève COBOL. Puis le risque principal: une bascule "
                         "unique d'un système de 26 ans en 24 mois. J'envoie trois questions écrites: les volumes de "
                         "données à migrer, la possibilité d'une mise en service par type de permis plutôt qu'en une "
                         "fois, et le niveau de documentation de SIPA. Je surveille le SEAO chaque jour pour les "
                         "addendas, car une réponse publiée s'applique à tous.",
                "rubric": [
                    "Respecte le point de contact unique et écrit ses questions",
                    "Vérifie les exigences d'admissibilité, dont Revenu Québec et l'AMP",
                    "Traite le seuil de 70 points comme éliminatoire",
                    "Nomme le risque de la bascule unique",
                    "Suit les addendas publiés au SEAO",
                ],
                "module": "fr-deal-public",
            },
            {
                "kind": "bid",
                "title": "Le titulaire depuis 12 ans",
                "minutes": 10,
                "persona": "Stéphane Morin",
                "persona_role": "Directeur, secteur public, votre firme",
                "line": "Le titulaire maintient SIPA depuis 12 ans. L'addenda 2 dit que la bascule par type de permis "
                        "est acceptée. Ça vaut 67 000 $ de prévente ou pas?",
                "situation": "Répondre exigera environ 420 heures à 160 $, soit 67 200 $. Le mandat de 4,8 M$ "
                             "laisserait une marge brute de 30 %, soit 1,44 M$. Vous avez livré deux refontes "
                             "comparables dans le secteur public québécois, dont une avec migration COBOL. Le "
                             "titulaire connaît le code mais n'a jamais fait de refonte. Le prix ajusté récompense la "
                             "qualité jusqu'à un certain point, selon le paramètre K fixé à 25 % dans les documents.",
                "ask": "Quelle est votre recommandation, et sur quoi misez-vous?",
                "model": "Oui, à condition de gagner sur la qualité. Avec 25 % de probabilité, la valeur espérée est "
                         "de 360 000 $, pour 67 200 $ de coût: le calcul tient. Le prix ajusté veut dire qu'une note "
                         "de qualité nettement plus haute peut compenser un prix plus élevé, dans la limite fixée par "
                         "le paramètre K. Donc on ne casse pas les prix: on investit dans la note. Nos trois atouts "
                         "notés: deux refontes comparables avec des références d'organismes publics; une méthode de "
                         "migration par type de permis, maintenant permise par l'addenda 2, qui réduit le risque de "
                         "bascule; et un plan de relève COBOL qui ne dépend pas du titulaire. Le titulaire a "
                         "l'avantage de la connaissance du code; on le neutralise en proposant une rétro-ingénierie "
                         "du code COBOL pendant les huit premières semaines. Je demande un rédacteur principal, un "
                         "architecte à 50 % pendant trois semaines, et une relecture contre la grille par quelqu'un "
                         "qui n'a pas écrit la soumission.",
                "rubric": [
                    "Calcule la valeur espérée contre le coût de soumission",
                    "Explique le prix ajusté sans promettre un calcul inventé",
                    "Mise sur les critères de qualité notés",
                    "Utilise l'addenda pour réduire le risque de bascule",
                    "Prévoit une relecture indépendante contre la grille",
                ],
                "module": "fr-deal-public",
            },
            {
                "kind": "workshop",
                "title": "Quatorze permis à la fois",
                "minutes": 12,
                "persona": "Hélène Fortin",
                "persona_role": "Directrice générale adjointe aux services, l'Office",
                "line": "On a gagné du temps avec la bascule par type de permis, mais mes directeurs veulent tous être "
                        "dans la première vague. Faites-les s'entendre, moi je n'y arrive pas.",
                "situation": "Votre firme a obtenu le contrat. L'atelier de démarrage réunit sept directeurs: permis, "
                             "inspection, subventions, juridique, finances, TI et service à la clientèle. SIPA gère 14 "
                             "types de permis; trois représentent 80 % du volume, dont le permis d'exploitation "
                             "(35 %). Le directeur des subventions est le plus haut gradé et parle le premier. Le "
                             "devis prévoit trois vagues sur 24 mois.",
                "ask": "Comment animez-vous l'atelier pour obtenir une séquence acceptée par tous?",
                "model": "Je ne fais pas voter les directeurs sur leur propre permis: tout le monde voterait pour soi. "
                         "J'affiche d'abord des critères, que le groupe valide en 15 minutes: volume, risque légal, "
                         "dépendances techniques et complexité des règles. Chaque directeur note en silence les 14 "
                         "permis sur une fiche, avant toute discussion, pour que le directeur des subventions ne donne "
                         "pas le ton. On met les notes au mur, puis on discute seulement des écarts. Le permis "
                         "d'exploitation sort premier presque à coup sûr: 35 % du volume, règles stables, peu de "
                         "liens. Pour ceux qui se sentent oubliés, je donne une date ferme de vague, pas une promesse "
                         "vague, et je montre qu'un permis de la vague 2 profite de ce que la vague 1 aura construit. "
                         "Mme Fortin tranche les égalités, en direct, et j'inscris la décision et ses raisons au "
                         "compte rendu envoyé le lendemain.",
                "rubric": [
                    "Fait valider des critères avant de parler des permis",
                    "Utilise une notation silencieuse pour contrer le plus haut gradé",
                    "Discute les écarts plutôt que de refaire tout le débat",
                    "Donne une date de vague à chaque directeur",
                    "Fait trancher la marraine et consigne la décision",
                ],
                "module": "fr-work-facilitate",
            },
            {
                "kind": "cfo",
                "title": "Le budget d'un organisme public",
                "minutes": 12,
                "persona": "Martin Bouchard",
                "persona_role": "Directeur des ressources financières, l'Office",
                "line": "On n'a pas de BAIIA ici, on a des crédits. Montrez-moi quand l'Office récupère les 4,8 M$ et "
                        "ce qu'il en coûte de ne rien faire.",
                "situation": "Coûts actuels: hébergement de l'ordinateur central 1,2 M$ par année, contrat de "
                             "maintenance COBOL 640 000 $ par année. Coût cible: 520 000 $ par année "
                             "(infonuagique et soutien). Le contrat de 4,8 M$ s'étale sur trois ans. L'ordinateur "
                             "central ne peut être arrêté qu'après la dernière vague, au mois 24. Si les deux "
                             "programmeurs partent, un soutien d'urgence coûterait environ 1 800 $ par jour.",
                "ask": "Quelle réponse chiffrée donnez-vous au directeur des finances?",
                "model": "Il a raison: le BAIIA est un indicateur d'entreprise. Pour l'Office, l'équivalent est l'écart "
                         "de dépenses de fonctionnement d'une année à l'autre. Économie annuelle une fois l'ordinateur "
                         "central arrêté: 1 200 000 $ plus 640 000 $, moins 520 000 $, soit 1 320 000 $ par année. "
                         "Délai de récupération: 4 800 000 divisé par 1 320 000, environ 44 mois après l'arrêt, donc "
                         "environ 68 mois à partir du début du contrat. C'est long, et je le dis. Deux leviers. Un, "
                         "négocier avec l'hébergeur une réduction de capacité après la vague 1, puisque 35 % du volume "
                         "aura quitté SIPA. Deux, le coût de l'inaction: sans relève, un soutien d'urgence à 1 800 $ "
                         "par jour pendant 220 jours donne environ 400 000 $ par année, en plus des 1,84 M$ actuels, "
                         "avec le risque qu'un permis ne puisse plus être délivré. Je recommande de présenter les "
                         "deux chiffres côte à côte au comité, et de faire valider l'hypothèse de 220 jours par la "
                         "direction des TI.",
                "rubric": [
                    "Explique pourquoi le BAIIA ne s'applique pas et propose l'équivalent",
                    "Calcule l'économie annuelle nette",
                    "Donne le délai de récupération en mois en tenant compte du mois 24",
                    "Chiffre le coût de l'inaction",
                    "Propose un levier pour raccourcir la récupération",
                ],
                "module": "fr-value-money",
            },
            {
                "kind": "cto",
                "title": "Deux systèmes, deux fois le risque",
                "minutes": 12,
                "persona": "Nadia Benali",
                "persona_role": "Directrice des TI et cheffe de la sécurité de l'information",
                "line": "Votre migration par vagues veut dire deux systèmes en parallèle pendant 18 mois, deux fois "
                        "la surface d'attaque, et des données en double. Convainquez-moi que c'est mieux qu'une bascule.",
                "situation": "SIPA contient 26 ans de dossiers, dont des renseignements personnels sur 64 000 "
                             "producteurs. La nouvelle solution doit utiliser des services infonuagiques autorisés pour "
                             "le gouvernement du Québec. Une EFVP est requise pour la refonte, en vertu de la Loi sur "
                             "l'accès, modifiée par la Loi 25. SIPA échange des fichiers de nuit avec le système "
                             "financier gouvernemental. Le permis d'exploitation part en vague 1.",
                "ask": "Comment répondez-vous à son objection technique?",
                "model": "Je reconnais le coût réel: deux systèmes, c'est plus de surface et un risque de données "
                         "incohérentes. Je le compare au risque d'une bascule unique sur 26 ans de données, sans "
                         "retour possible. Puis je montre comment on le contrôle. Un: un seul système fait foi par "
                         "type de permis à un moment donné; pendant la vague 1, le nouveau système est la source pour "
                         "le permis d'exploitation, SIPA pour les 13 autres. Deux: une couche anticorruption traduit "
                         "les échanges entre les deux, dans un seul sens par type de données, pour que le modèle de "
                         "SIPA ne contamine pas le nouveau. Trois: le fichier vers le système financier reste produit "
                         "à un seul endroit, avec un rapprochement quotidien automatique des montants. Quatre: la "
                         "nouvelle solution n'utilise que des services infonuagiques autorisés, l'EFVP est signée "
                         "avant la migration des données réelles, et chaque vague ferme les accès qu'elle n'utilise "
                         "plus. Je propose que son équipe approuve le schéma de flux avant la semaine 6 et qu'un "
                         "test d'intrusion précède chaque vague.",
                "rubric": [
                    "Reconnaît le coût réel de la coexistence",
                    "Compare au risque d'une bascule unique sans retour",
                    "Définit une source qui fait foi par type de permis",
                    "Utilise une couche anticorruption et un rapprochement quotidien",
                    "Lie EFVP, services autorisés et tests à chaque vague",
                ],
                "module": "fr-mod-patterns",
            },
            {
                "kind": "poc",
                "title": "La vague 1 comme preuve",
                "minutes": 10,
                "persona": "Hélène Fortin",
                "persona_role": "Directrice générale adjointe aux services, l'Office",
                "line": "Le conseil d'administration veut une preuve que la nouvelle plateforme fonctionne avant de "
                        "continuer. Je ne peux pas ajouter un PoC au contrat. Que proposez-vous?",
                "situation": "Le contrat ne prévoit pas de preuve de concept distincte. La vague 1 (permis "
                             "d'exploitation, 35 % du volume, environ 13 300 permis par année) est prévue sur 16 "
                             "semaines. Le délai moyen de traitement actuel est de 19 jours. Toute modification au "
                             "contrat doit rester accessoire et ne pas changer sa nature, selon la Loi sur les "
                             "contrats des organismes publics.",
                "ask": "Comment transformez-vous la vague 1 en preuve sans modifier le contrat?",
                "model": "On ne change pas le contrat: on change la façon de mesurer la vague 1. Pendant les quatre "
                         "dernières semaines, on fait une exploitation en parallèle sur 200 demandes réelles de permis "
                         "d'exploitation, traitées dans les deux systèmes. Critères fixés maintenant et annoncés au "
                         "conseil: zéro écart sur les montants de droits perçus; zéro dossier perdu ou incomplet après "
                         "migration; délai de traitement moyen de 19 jours ramené à 10 jours ou moins sur ces 200 "
                         "demandes; EFVP signée avant d'utiliser les données réelles. Si un critère échoue, la mise en "
                         "service attend et la vague 2 ne commence pas. C'est le point d'arrêt que veut le conseil, "
                         "et il est déjà dans le contrat. Responsables: Mme Fortin pour le délai, la direction des "
                         "finances pour les montants, Nadia Benali pour l'EFVP. Je fais valider par le contentieux "
                         "qu'aucune de ces mesures ne modifie le contrat.",
                "rubric": [
                    "Utilise une phase prévue au contrat plutôt qu'un ajout",
                    "Prévoit une exploitation en parallèle sur des demandes réelles",
                    "Fixe des critères chiffrés, dont les montants et le délai",
                    "Fait de l'échec un point d'arrêt avant la vague 2",
                    "Fait valider la conformité contractuelle par le contentieux",
                ],
                "module": "fr-deal-poc",
            },
            {
                "kind": "steer",
                "title": "Cinq semaines de retard",
                "minutes": 15,
                "persona": "Pierre Lachance",
                "persona_role": "Président-directeur général, l'Office",
                "line": "Le Vérificateur général fait sa tournée cet automne. Je préférerais qu'on présente la vague 1 "
                        "comme livrée à temps et qu'on rattrape le retard en vague 2.",
                "situation": "La vague 1 a cinq semaines de retard: 18 % des dossiers historiques ont des adresses "
                             "invalides et la migration a dû être reprise. L'exploitation en parallèle a donné zéro "
                             "écart sur les montants et un délai moyen de 11 jours (cible 10). On a dépensé 1,9 M$ sur "
                             "4,8 M$, contre 1,6 M$ prévu à cette date. Les vagues 2 et 3 contiennent encore plus de "
                             "dossiers anciens.",
                "ask": "Que répondez-vous au PDG devant le comité directeur?",
                "model": "Je lui réponds que je ne peux pas présenter la vague 1 comme livrée à temps, et que ce serait "
                         "le pire moment pour le faire: le retard est documenté dans nos rapports d'avancement, et un "
                         "vérificateur le trouvera. Je présente les faits: cinq semaines de retard, 300 000 $ "
                         "au-dessus du prévu à date, cause connue (18 % d'adresses invalides). Les résultats sont "
                         "bons: zéro écart sur les montants, 11 jours au lieu de 19. Puis le vrai risque: les vagues 2 "
                         "et 3 ont plus de dossiers anciens, donc rattraper le retard est improbable. Trois options. "
                         "Un, nettoyer les adresses de toutes les vagues maintenant, 6 semaines et 180 000 $, prise "
                         "sur la réserve pour imprévus. Deux, garder le plan et accepter un retard probable de 10 "
                         "semaines ou plus. Trois, retirer un permis peu utilisé de la vague 3. Je recommande l'option "
                         "un. Je demande une décision aujourd'hui, inscrite au registre, et je propose que vous "
                         "présentiez vous-même le retard et sa correction au Vérificateur: c'est votre meilleure "
                         "position.",
                "rubric": [
                    "Refuse clairement de maquiller le retard et dit pourquoi",
                    "Présente retard, dépassement et cause avec des chiffres",
                    "Signale le risque pour les vagues suivantes",
                    "Offre des options chiffrées et une recommandation",
                    "Obtient une décision consignée et protège le PDG",
                ],
                "module": "fr-exec-steer",
            },
        ],
    },
    # ------------------------------------------------------------------
    # 4. L'entrevue
    # ------------------------------------------------------------------
    {
        "id": "fr-interview",
        "title": "L'entrevue",
        "client": "Firme montréalaise d'IA et de données (180 personnes): poste de leader innovation",
        "blurb": "Six questions que posent vraiment les firmes québécoises pour un poste de leader stratégie et "
                 "innovation: un mandat façonné, une architecture au tableau, un dossier d'affaires à voix haute, et "
                 "votre plan de 90 jours.",
        "rounds": [
            {
                "kind": "story",
                "title": "Un mandat que vous avez façonné",
                "minutes": 10,
                "persona": "Catherine Lefebvre",
                "persona_role": "Associée, croissance et clients",
                "line": "Parlez-moi d'un mandat que vous avez façonné du début à la fin. Pas l'équipe: vous. Qu'est-ce "
                        "que vous avez changé dans la demande du client?",
                "situation": "Premier entretien d'une heure. L'associée a votre CV: sept ans en prévente et en "
                             "architecture de solutions, dont trois dans une firme de services en TI à Québec. Elle "
                             "cherche trois choses: si vous savez requalifier une demande, si vous parlez d'argent "
                             "et si vous restez honnête sur ce qui a mal tourné. Elle vous coupera après deux minutes "
                             "si vous restez dans les généralités.",
                "ask": "Racontez votre mandat de façon structurée en trois minutes.",
                "model": "Je prends la structure situation, ce que j'ai fait, résultat, ce que j'en ai appris. Une "
                         "société de transport de Lévis demandait un tableau de bord de ponctualité, budget 250 000 $. "
                         "Lors de la découverte, j'ai vu que 70 % des retards venaient de trois lignes et d'un "
                         "problème de répartition, pas d'un manque de rapports. J'ai proposé au directeur des "
                         "opérations de réduire le tableau de bord à 90 000 $ et de financer une analyse de la "
                         "répartition de 60 000 $. On a perdu 100 000 $ de revenus sur papier. Résultat: les retards "
                         "sur les trois lignes ont baissé de 22 % en six mois, et le client nous a confié l'année "
                         "suivante un mandat de 600 000 $ en optimisation. Ce qui a mal tourné: j'ai sous-estimé "
                         "l'intégration avec le système de répartition de trois semaines, parce que je n'avais pas "
                         "parlé à leur équipe TI avant l'estimation. Depuis, je n'estime plus sans une heure avec "
                         "l'équipe technique du client.",
                "rubric": [
                    "Utilise une structure claire et tient en trois minutes",
                    "Montre ce qu'il a changé dans la demande initiale",
                    "Donne des chiffres de budget et de résultat",
                    "Admet une erreur précise avec sa cause",
                    "Tire une habitude concrète de l'erreur",
                ],
                "module": "fr-role-lifecycle",
            },
            {
                "kind": "blueprint",
                "title": "Au tableau blanc",
                "minutes": 15,
                "persona": "Olivier Nguyen",
                "persona_role": "Architecte principal",
                "line": "Un détaillant de Sherbrooke, 85 magasins, veut prévoir la demande par magasin et par produit. "
                        "Dessinez-moi l'architecture cible. On fait cette partie en anglais, le client a un siège à "
                        "Toronto.",
                "situation": "Le détaillant a un ERP sur site, un système de caisses qui envoie les ventes chaque nuit, "
                             "un entrepôt de données vieillissant et une équipe BI de quatre personnes. 22 000 produits "
                             "actifs. Les ruptures de stock coûtent environ 3 % des ventes selon le client. L'architecte "
                             "veut voir votre raisonnement, vos hypothèses et vos exclusions, pas une liste de produits "
                             "de fournisseurs. Vous avez 15 minutes et un tableau blanc.",
                "ask": "Comment structurez-vous votre dessin et vos explications?",
                "model": "Je fais la partie en anglais sans hésiter, puis je dessine de gauche à droite. Avant le "
                         "dessin, deux questions: quelle décision la prévision doit nourrir (les commandes aux "
                         "fournisseurs ou le réapprovisionnement des magasins) et à quelle fréquence. Je pose comme "
                         "hypothèse le réapprovisionnement hebdomadaire. Sources: ventes de nuit, ERP pour les stocks "
                         "et les promotions, calendrier et météo. Ensuite une couche d'ingestion vers une plateforme "
                         "de données infonuagique, plutôt que de prolonger l'entrepôt vieillissant; je garde l'ERP où "
                         "il est. Une couche de données préparées par magasin et produit, un modèle de prévision par "
                         "famille de produits plutôt que 22 000 modèles, et un retour des prévisions vers l'ERP pour "
                         "les commandes. L'équipe BI garde ses rapports, branchés sur la nouvelle couche. J'écris mes "
                         "exclusions au tableau: pas d'optimisation des prix, pas de temps réel. Et le phasage: 10 "
                         "magasins et 2 familles d'abord, mesure des ruptures contre 10 magasins témoins.",
                "rubric": [
                    "Passe à l'anglais sans perdre la structure",
                    "Clarifie la décision servie avant de dessiner",
                    "Écrit des hypothèses et des exclusions explicites",
                    "Réutilise l'existant quand c'est justifié",
                    "Propose un phasage mesurable avec groupe témoin",
                ],
                "module": "fr-deal-blueprint",
            },
            {
                "kind": "case",
                "title": "Le dossier d'affaires à voix haute",
                "minutes": 12,
                "persona": "Olivier Nguyen",
                "persona_role": "Architecte principal",
                "line": "Restons sur le détaillant. Le chef de la direction financière vous donne cinq minutes. "
                        "Bâtissez le dossier d'affaires à voix haute, avec vos hypothèses.",
                "situation": "Ventes annuelles: 620 M$. Ruptures: environ 3 % des ventes selon le client. Marge brute "
                             "moyenne: 32 %. Coût de la solution: 1,4 M$ à bâtir, 260 000 $ par année à exploiter. "
                             "Vous n'avez pas de mesure indépendante des ruptures. L'intervieweur veut voir si vous "
                             "partez d'une base, si vous ajustez au risque et si vous dites ce que vous ne savez pas.",
                "ask": "Construisez le dossier d'affaires chiffré en cinq minutes.",
                "model": "Je pars de la base et je dis qu'elle n'est pas mesurée: 3 % de 620 M$, c'est 18,6 M$ de "
                         "ventes perdues par année, selon le client. Toutes ces ventes ne sont pas perdues: une partie "
                         "des clients achète un autre produit. J'en retiens la moitié comme vraiment perdue, 9,3 M$. "
                         "Si la prévision réduit les ruptures de 20 %, on récupère 1,86 M$ de ventes, et à 32 % de "
                         "marge brute, environ 595 000 $ de marge. Moins 260 000 $ d'exploitation: 335 000 $ net par "
                         "année. Récupération: 1,4 M$ divisé par 335 000 $, environ 50 mois. C'est trop long, et je "
                         "le dis. Deux leviers: commencer par les 2 familles qui concentrent le plus de ruptures, ce "
                         "qui réduit le coût de départ, et ajouter la baisse des stocks excédentaires, que je n'ai pas "
                         "comptée. Ma première action: mesurer les ruptures réelles sur 10 magasins pendant quatre "
                         "semaines, parce que tout le dossier repose sur ce 3 %.",
                "rubric": [
                    "Part d'une base et dit si elle est mesurée",
                    "Distingue les ventes perdues des ventes reportées",
                    "Calcule la marge et non le chiffre d'affaires",
                    "Donne un délai de récupération et le juge honnêtement",
                    "Propose de mesurer l'hypothèse la plus fragile",
                ],
                "module": "fr-value-case",
            },
            {
                "kind": "explain",
                "title": "Expliquez les agents à notre VP",
                "minutes": 8,
                "persona": "Mélanie Ouellet",
                "persona_role": "VP Finances de la firme, jouant une cliente",
                "line": "Tout le monde me parle d'agents d'IA. Expliquez-moi ce que c'est, en quoi c'est différent "
                        "d'un robot conversationnel, et pourquoi je devrais m'en méfier. Deux minutes.",
                "situation": "La VP Finances joue une cheffe des finances d'une entreprise de distribution de Laval. "
                             "Elle n'a pas de formation technique et déteste le jargon. Elle a lu qu'un agent pouvait "
                             "remplacer son équipe des comptes fournisseurs (12 personnes, environ 4 000 factures par "
                             "mois). Le comité d'embauche veut voir si vous vulgarisez sans exagérer ni effrayer.",
                "ask": "Comment expliquez-vous les agents en deux minutes?",
                "model": "Un robot conversationnel répond à une question. Un agent reçoit un objectif et fait plusieurs "
                         "actions pour l'atteindre: il lit une facture, la compare au bon de commande dans votre "
                         "système, demande une précision au fournisseur, puis prépare le paiement. La différence, "
                         "c'est qu'il agit dans vos systèmes. C'est utile pour vos 4 000 factures, dont la plupart "
                         "sont routinières. La méfiance tient en trois points. Un, les erreurs s'enchaînent: si "
                         "chaque étape est juste à 95 %, quatre étapes de suite le sont à environ 81 %. Deux, un "
                         "agent qui peut payer peut mal payer; on garde donc une approbation humaine au-dessus d'un "
                         "montant, par exemple 5 000 $. Trois, quelqu'un peut glisser des instructions dans une "
                         "facture pour le tromper. Donc il ne remplace pas votre équipe de 12: il traite les factures "
                         "simples, et votre équipe traite les exceptions et approuve. On le mesure sur un mois de "
                         "factures avant de lui confier quoi que ce soit.",
                "rubric": [
                    "Distingue agent et robot conversationnel en une phrase",
                    "Utilise l'exemple concret de la cliente",
                    "Chiffre l'enchaînement des erreurs",
                    "Nomme l'approbation humaine et l'injection d'instructions",
                    "Corrige l'idée du remplacement sans effrayer",
                ],
                "module": "fr-ai-agents",
            },
            {
                "kind": "conflict",
                "title": "L'atelier qui a déraillé",
                "minutes": 10,
                "persona": "Karim Haddad",
                "persona_role": "Directeur de la livraison",
                "line": "Racontez-moi un atelier qui a déraillé. Qu'est-ce qui s'est passé, qu'avez-vous fait sur le "
                        "moment, et qu'est-ce que vous faites différemment depuis?",
                "situation": "Le directeur de la livraison a vu trop de leaders de l'innovation promettre en atelier "
                             "ce que ses équipes ne pouvaient pas livrer. Il cherche quelqu'un qui garde le contrôle "
                             "d'une salle sans écraser personne, et qui ne vend pas ce qui n'est pas faisable. Il "
                             "posera des questions de relance sur les détails.",
                "ask": "Racontez un atelier qui a déraillé et ce que vous en avez tiré.",
                "model": "Un atelier de priorisation chez un manufacturier de Drummondville, 12 personnes. Après "
                         "30 minutes, le vice-président des opérations a déclaré que le seul projet qui comptait était "
                         "un jumeau numérique de l'usine, et la salle s'est tue. Sur le moment, j'ai noté son idée au "
                         "tableau, puis j'ai proposé une notation silencieuse de tous les projets selon les critères "
                         "convenus en ouverture. Son jumeau numérique est sorti cinquième sur huit, surtout à cause "
                         "des données. Mon erreur: j'avais validé les critères avec lui avant l'atelier, mais pas le "
                         "déroulement; il s'est senti piégé. J'ai pris 20 minutes avec lui à la pause pour lui "
                         "montrer qu'un projet de données mesurées serait la fondation de son jumeau. Il a présenté "
                         "lui-même la séquence en fin d'atelier. Depuis, je rencontre la personne la plus haut "
                         "placée 30 minutes avant chaque atelier, je lui montre le déroulement et je lui donne un rôle.",
                "rubric": [
                    "Décrit un moment précis et non une généralité",
                    "Explique l'action prise sur le moment",
                    "Reconnaît sa propre part de responsabilité",
                    "Préserve la relation avec la personne dominante",
                    "Nomme une pratique concrète adoptée depuis",
                ],
                "module": "fr-work-facilitate",
            },
            {
                "kind": "plan",
                "title": "Vos 30, 60, 90 jours",
                "minutes": 10,
                "persona": "Catherine Lefebvre",
                "persona_role": "Associée, croissance et clients",
                "line": "Supposons que vous commencez le 4 janvier. Qu'est-ce que vous aurez fait à 30, 60 et 90 jours, "
                        "et comment je saurai que l'embauche était bonne?",
                "situation": "La firme a 180 personnes, trois pôles (IA, données, modernisation), environ 40 "
                             "occasions actives dans le pipeline, et un taux de succès sur appels d'offres d'environ "
                             "25 %. Elle n'a pas de bibliothèque de références à jour. Vous relèverez de l'associée "
                             "et travaillerez avec six directeurs de comptes et trois directeurs de pratique.",
                "ask": "Présentez votre plan de 90 jours avec des résultats vérifiables.",
                "model": "Jours 1 à 30: apprendre. Je rencontre les six directeurs de comptes et les trois directeurs "
                         "de pratique, j'assiste à deux ateliers clients comme observateur, et je lis les cinq "
                         "dernières propositions gagnées et les cinq perdues avec leurs comptes rendus de "
                         "débreffage. Livrable: une page sur pourquoi on gagne et pourquoi on perd. Jours 31 à 60: "
                         "contribuer. Je prends deux occasions en cours comme responsable de la solution, dont une "
                         "réponse à un appel d'offres public, et je bâtis avec les pratiques 10 fiches de référence "
                         "à jour, en français et en anglais. Jours 61 à 90: une première victoire mesurable. Je "
                         "propose une grille commune d'y aller ou non pour les 40 occasions, je l'applique avec les "
                         "directeurs de comptes, et je présente le résultat. Vous saurez que l'embauche était bonne "
                         "si, à 90 jours, deux propositions portent ma signature, les 10 références existent, et les "
                         "directeurs de comptes me demandent dans leurs rencontres clients sans que vous le leur "
                         "imposiez. À un an, je vise un taux de succès de 30 %.",
                "rubric": [
                    "Sépare clairement apprendre, contribuer et livrer",
                    "Nomme les personnes à rencontrer et les documents à lire",
                    "Prend des occasions réelles avant le jour 60",
                    "Donne des résultats vérifiables à 90 jours",
                    "Fixe un objectif chiffré à un an",
                ],
                "module": "fr-role-90",
            },
        ],
    },
]


BRIEFS = [
    # ---------------- case ----------------
    {
        "id": "fr-repartition",
        "kind": "case",
        "module": "fr-value-case",
        "title": "La répartition des camions",
        "situation": "Transport Rivard, un transporteur fictif de Drummondville, exploite 120 camions et livre des "
                     "épiceries dans le Centre-du-Québec. Les répartiteurs bâtissent les tournées à la main chaque "
                     "soir. Les camions roulent environ 14 millions de kilomètres par année, à un coût de 1,10 $ du "
                     "kilomètre (carburant, entretien, chauffeur). Un logiciel d'optimisation des tournées coûterait "
                     "240 000 $ à implanter et 90 000 $ par année. Un projet pilote chez un transporteur comparable a "
                     "réduit les kilomètres de 6 %. Un analyste junior a rédigé le dossier d'affaires pour le "
                     "propriétaire, Luc Rivard.",
        "ask": "Réécrivez le dossier d'affaires pour que Luc Rivard puisse décider en une lecture.",
        "start": {
            "headline": "Transformation numérique de la répartition grâce à l'IA",
            "baseline": "Les tournées actuelles ne sont pas optimales.",
            "options": "Une solution best-in-class d'optimisation par IA.",
            "costs": "Investissement raisonnable selon le fournisseur.",
            "benefits": "Gains d'efficience importants, meilleure expérience client, plus d'agilité et un ROI rapide.",
            "payback": "Rapide, selon le fournisseur.",
            "risks": "Gestion du changement à prévoir.",
            "ask": "Aller de l'avant avec le projet.",
        },
        "model": {
            "headline": "Réduire nos kilomètres de 4 % paierait le logiciel de tournées en environ 6 mois.",
            "baseline": "14 millions de km par année à 1,10 $ du km, soit 15,4 M$ de coûts de route. Tournées "
                        "bâties à la main par 3 répartiteurs, environ 2 heures par soir.",
            "options": "1. Garder la méthode actuelle. 2. Logiciel d'optimisation des tournées, implanté en 12 "
                       "semaines. 3. Former les répartiteurs à des règles de tournée simples, sans logiciel.",
            "costs": "Option 2: 240 000 $ d'implantation et 90 000 $ par année (licences et soutien). Option 3: "
                     "environ 15 000 $ de formation.",
            "benefits": "Le pilote comparable a donné 6 %. Nous retenons 4 % par prudence: 560 000 km de moins, "
                        "soit environ 616 000 $ par année. Moins 90 000 $ d'exploitation: 526 000 $ net par année.",
            "payback": "240 000 $ divisé par 526 000 $, environ 5,5 mois après la mise en service. À 2 % seulement, "
                       "gain net de 218 000 $ et récupération en environ 13 mois.",
            "risks": "Les répartiteurs ignorent les tournées proposées: Julie Paré, cheffe de la répartition, valide "
                     "chaque semaine les écarts. Données d'adresses incomplètes: nettoyage de 2 semaines avant le "
                     "départ.",
            "ask": "Approuver l'option 2 d'ici le 30 janvier, avec un essai de 8 semaines sur 30 camions avant le "
                   "déploiement aux 120. Responsable du résultat: Julie Paré.",
        },
    },
    {
        "id": "fr-reclamations",
        "kind": "case",
        "module": "fr-value-case",
        "title": "Les réclamations agricoles",
        "situation": "Mutuelle Bas-Saint-Laurent, un assureur agricole fictif de Rimouski, reçoit 26 000 "
                     "réclamations par année. Chaque dossier demande en moyenne 35 minutes de saisie et de "
                     "vérification de documents (photos, factures, rapports d'expert). Un expert en sinistres coûte "
                     "52 $ l'heure tout compris. Une solution d'extraction de documents par IA, testée sur 500 "
                     "dossiers, a réduit le temps de saisie à 14 minutes, avec 8 % des dossiers renvoyés à un humain. "
                     "Coût: 310 000 $ à implanter, 70 000 $ par année. Un consultant a écrit le dossier pour la "
                     "direction générale.",
        "ask": "Réécrivez le dossier d'affaires avec une base, un délai de récupération et une décision claire.",
        "start": {
            "headline": "L'IA générative au service des réclamations",
            "baseline": "Processus manuel et lourd.",
            "options": "Plateforme d'IA de pointe avec OCR, NLP et agents intelligents.",
            "costs": "À confirmer avec le fournisseur.",
            "benefits": "Productivité accrue, satisfaction des membres, avantage concurrentiel, données mieux "
                        "exploitées.",
            "payback": "ROI attendu très intéressant.",
            "risks": "Aucun risque majeur identifié.",
            "ask": "Nous recommandons de démarrer.",
        },
        "model": {
            "headline": "L'extraction de documents libère environ 7 100 heures d'experts par année et se rembourse "
                        "en environ 12 mois.",
            "baseline": "26 000 réclamations par année à 35 minutes de saisie, soit environ 15 200 heures d'experts "
                        "en sinistres, à 52 $ l'heure: 790 000 $ par année.",
            "options": "1. Statu quo. 2. Extraction par IA avec vérification humaine des dossiers douteux. 3. "
                       "Formulaire de réclamation en ligne structuré, sans IA, pour réduire la saisie.",
            "costs": "Option 2: 310 000 $ d'implantation, 70 000 $ par année. Option 3: environ 120 000 $, mais "
                     "elle ne traite pas les photos ni les rapports d'expert.",
            "benefits": "Test sur 500 dossiers: 35 à 14 minutes. Avec 8 % des dossiers repris à la main, gain "
                        "réaliste d'environ 19 minutes par dossier: 8 400 heures. Nous en retenons 85 %, environ "
                        "7 100 heures, soit environ 369 000 $. Net: 299 000 $ par année.",
            "payback": "310 000 $ divisé par 299 000 $, environ 12 mois. Le gain devient réel si les heures servent "
                       "à absorber la hausse prévue des sinistres sans embaucher 4 experts.",
            "risks": "Erreur d'extraction sur un montant: vérification humaine obligatoire au-dessus de 10 000 $. "
                     "Renseignements personnels des membres: EFVP selon la Loi 25 avant la production, responsable "
                     "Marc Ouellet.",
            "ask": "Approuver l'option 2 au comité de direction du 18 février, avec une revue des heures réelles à "
                   "6 mois. Responsable des gains: Chantal Pelletier, directrice des sinistres.",
        },
    },
    # ---------------- rfp ----------------
    {
        "id": "fr-centre-services",
        "kind": "rfp",
        "module": "fr-deal-public",
        "title": "Le centre de services scolaire",
        "situation": "Le Centre de services scolaire des Deux-Rivières (fictif), 31 écoles et 24 000 élèves, publie "
                     "au SEAO un appel d'offres pour une plateforme d'intelligence d'affaires: suivi de la réussite, "
                     "absences et ressources. Valeur estimée: 1,2 M$ sur trois ans. Évaluation qualité-prix avec un "
                     "seuil de 70 points. Grille: compréhension 20, expérience 25, solution 30, équipe 25. Les "
                     "données des élèves sont sensibles. Le centre utilise aujourd'hui 140 rapports Excel produits à "
                     "la main. Un collègue a rédigé le plan de réponse.",
        "ask": "Réécrivez le plan de réponse pour qu'il gagne des points sur chaque critère de la grille.",
        "start": {
            "understanding": "Le client veut moderniser sa BI.",
            "win_themes": "Nous sommes des leaders du data et de l'IA, avec une approche agile et innovante.",
            "solution": "Une plateforme moderne avec dashboards, IA prédictive, data lake et self-service.",
            "approach": "Approche agile en sprints.",
            "team": "Une équipe senior expérimentée.",
            "pricing": "Un prix très compétitif.",
            "assumptions": "Le client fournira les données.",
        },
        "model": {
            "understanding": "Le centre produit 140 rapports Excel à la main pour 31 écoles. Les directions reçoivent "
                             "les absences avec deux semaines de retard. Le besoin réel: des données de réussite à "
                             "jour chaque semaine, protégées, que les directions consultent sans aide.",
            "win_themes": "1. Les directions voient leurs élèves à risque chaque lundi. 2. Les données des élèves "
                          "restent au Québec, avec EFVP faite avant la production. 3. Les 140 rapports remplacés en "
                          "trois vagues, sans interruption pour les écoles.",
            "solution": "Entrepôt de données alimenté chaque nuit par les systèmes existants, un modèle sémantique "
                        "commun, 12 tableaux de bord qui remplacent 140 rapports. Pas de prédiction de décrochage en "
                        "phase 1: elle attend la gouvernance des données.",
            "approach": "Vague 1, mois 1 à 5: absences et réussite pour 5 écoles pilotes. Vague 2, mois 6 à 10: les "
                        "31 écoles. Vague 3, mois 11 à 14: ressources et finances. Comité de suivi mensuel.",
            "team": "Directrice de projet: Annie Boucher, deux plateformes de BI livrées en éducation au Québec. "
                    "Architecte de données: Louis Gingras. Conseillère en protection des renseignements "
                    "personnels: Valérie Simard. CV et références en annexe.",
            "pricing": "Prix forfaitaire par vague: 380 000 $, 340 000 $ et 260 000 $, soit 980 000 $. Soutien: "
                       "70 000 $ par année.",
            "assumptions": "Accès aux extractions du système de gestion des élèves d'ici la semaine 3. Un répondant "
                           "par école pilote, 2 heures par semaine. Exclusions: prédiction du décrochage, "
                           "migration des archives antérieures à 2019.",
        },
    },
    {
        "id": "fr-pharmacies",
        "kind": "rfp",
        "module": "fr-deal-rfp",
        "title": "La prévision des pharmacies",
        "situation": "Groupe Bérubé, une bannière fictive de 64 pharmacies au Québec, lance un appel de "
                     "propositions privé pour prévoir la demande en médicaments en vente libre et en produits de "
                     "santé. Les ruptures coûtent environ 2,5 % des ventes de ces rayons (410 M$ par année); les "
                     "surplus de produits périmés environ 1,8 M$. Le siège est à Québec, le centre de distribution à "
                     "Lévis. Budget indiqué: 700 000 $. Trois firmes invitées. Une analyste a préparé le plan de "
                     "réponse.",
        "ask": "Réécrivez le plan de réponse pour qu'il parle du problème du client plutôt que de votre firme.",
        "start": {
            "understanding": "Groupe Bérubé veut faire de la prévision de la demande avec l'IA.",
            "win_themes": "Expertise, innovation, partenariat, qualité.",
            "solution": "Machine learning de pointe, MLOps, cloud, dashboards temps réel.",
            "approach": "Discovery, design, build, run.",
            "team": "Nos meilleurs data scientists.",
            "pricing": "Selon le budget.",
            "assumptions": "Hypothèses à discuter ensemble.",
        },
        "model": {
            "understanding": "Les ruptures coûtent environ 10 M$ de ventes par année (2,5 % de 410 M$) et les "
                             "produits périmés 1,8 M$. Les deux viennent d'une même cause: des commandes du centre "
                             "de Lévis basées sur les ventes passées, pas sur la saison ni les promotions.",
            "win_themes": "1. Moins de ruptures et moins de périmés à la fois, mesurés séparément. 2. Les "
                          "pharmaciens propriétaires gardent la main sur les commandes. 3. Résultats mesurés sur 10 "
                          "pharmacies avant d'engager les 64.",
            "solution": "Prévision hebdomadaire par pharmacie et par famille de produits, nourrie par les ventes, "
                        "les promotions, la saison et les épisodes de grippe publics. Les prévisions alimentent les "
                        "suggestions de commande du centre de Lévis.",
            "approach": "Semaines 1 à 4: données et mesure de base. Semaines 5 à 14: 10 pharmacies pilotes contre "
                        "10 témoins. Décision de déploiement à la semaine 15. Déploiement aux 64 en 12 semaines.",
            "team": "Responsable de mandat: Simon Lacroix, trois projets de prévision en commerce de détail. "
                    "Scientifique de données principale: Amélie Rioux. Chef de projet au centre de Lévis: "
                    "Francis Côté.",
            "pricing": "Phase pilote à prix fixe: 210 000 $. Déploiement: 380 000 $. Exploitation: 8 000 $ par "
                       "mois. Total la première année: 686 000 $, sous le budget de 700 000 $.",
            "assumptions": "Deux ans d'historique de ventes par pharmacie disponibles à la semaine 2. Le calendrier "
                           "des promotions fourni 6 semaines d'avance. Exclusions: médicaments sur ordonnance, "
                           "prix.",
        },
    },
    # ---------------- onepager ----------------
    {
        "id": "fr-licences-ia",
        "kind": "onepager",
        "module": "fr-exec-translate",
        "title": "Licences pour tous ou un cas?",
        "situation": "Laiterie du Fjord, une entreprise fictive de Saguenay de 540 employés, dont 160 employés de "
                     "bureau. Le directeur général, Benoît Tremblay, a reçu une offre: un assistant d'IA générique "
                     "pour les 160 employés de bureau à 42 $ par mois chacun, soit environ 80 600 $ par année. Le "
                     "service à la clientèle (14 personnes) traite 2 300 courriels de commandes et de plaintes par "
                     "mois, à 9 minutes en moyenne. Un assistant ciblé pour ces courriels coûterait 45 000 $ à "
                     "implanter et 12 000 $ par année. Le DG demande une page.",
        "ask": "Réécrivez la note d'une page pour que le DG décide cette semaine.",
        "start": {
            "answer": "L'IA est incontournable et il faut prendre le virage.",
            "context": "Le marché évolue rapidement et nos compétiteurs adoptent l'IA.",
            "options": "Plusieurs options sont possibles.",
            "recommendation": "Adopter l'IA de façon holistique dans toute l'organisation.",
            "numbers": "Des coûts somme toute raisonnables.",
            "risks": "Résistance au changement.",
            "decision": "À discuter lors d'une prochaine rencontre.",
        },
        "model": {
            "answer": "Commencez par le service à la clientèle: un gain mesurable d'environ 1 650 heures par année pour "
                      "57 000 $ la première année, plutôt que 80 600 $ par année sans mesure.",
            "context": "Le service à la clientèle traite 2 300 courriels par mois à 9 minutes chacun, soit environ "
                       "4 100 heures par année. C'est le seul endroit où le volume et le temps sont déjà mesurés.",
            "options": "1. Licences pour les 160 employés de bureau: 80 600 $ par année, gain difficile à mesurer. "
                       "2. Assistant ciblé pour les courriels: 45 000 $ puis 12 000 $ par année. 3. Attendre six mois.",
            "recommendation": "Option 2. Ensuite, 20 licences génériques pour un essai de trois mois dans les "
                              "services qui en font la demande, avec un sondage sur le temps gagné.",
            "numbers": "Si l'assistant ramène 9 minutes à 5, on gagne 4 minutes sur 2 300 courriels par mois, soit "
                       "environ 1 840 heures par année. À 90 %, environ 1 650 heures, environ 53 000 $ à 32 $ "
                       "l'heure. Net de 12 000 $ d'exploitation: 41 000 $. Récupération de l'implantation: environ "
                       "13 mois.",
            "risks": "Réponse erronée à un client: chaque réponse est relue avant l'envoi pendant les trois "
                     "premiers mois. Données de clients: hébergement au Canada exigé au contrat.",
            "decision": "Approuver l'option 2 d'ici le vendredi 23 janvier. Responsable: Mélissa Gagnon, cheffe du "
                        "service à la clientèle. Bilan au comité de direction le 15 mai.",
        },
    },
    {
        "id": "fr-centre-donnees",
        "kind": "onepager",
        "module": "fr-exec-cxo",
        "title": "Renouveler le bail ou migrer?",
        "situation": "Assurances Bellerive, un assureur fictif de Québec, loue un espace dans un centre de données "
                     "de Québec. Le bail de 5 ans arrive à échéance dans 10 mois: renouvellement à 1,05 M$ par "
                     "année, plus 1,6 M$ de remplacement de serveurs. Une migration infonuagique de 60 % des "
                     "applications coûterait 2,2 M$ sur 14 mois, puis environ 450 000 $ par année; 15 applications "
                     "anciennes resteraient dans un espace réduit à environ 150 000 $ par année. Le propriétaire "
                     "offre aussi un bail court de 2 ans à 1,15 M$ par année. Le président, Charles Bellerive, veut une page avant le "
                     "conseil.",
        "ask": "Réécrivez la note pour le président, qui n'est pas technicien, avec une décision claire.",
        "start": {
            "answer": "Le cloud est l'avenir.",
            "context": "Notre infra est legacy et le move to cloud est une best practice.",
            "options": "Lift and shift, refactor, hybride.",
            "recommendation": "Approche cloud-first hybride avec une landing zone.",
            "numbers": "Économies potentielles importantes.",
            "risks": "Quelques risques techniques.",
            "decision": "Valider l'orientation proposée ensemble.",
        },
        "model": {
            "answer": "Renouvelez le bail pour 2 ans seulement et migrez 60 % des applications pendant ce temps: "
                      "coût comparable sur 5 ans, sans 1,6 M$ de serveurs neufs, puis 450 000 $ de moins par année.",
            "context": "Le bail arrive à échéance dans 10 mois. Un renouvellement complet nous engage 5 ans de plus "
                       "et exige de remplacer des serveurs pour 1,6 M$.",
            "options": "1. Renouveler 5 ans: 1,05 M$ par année plus 1,6 M$ de serveurs. 2. Tout migrer en 10 mois: "
                       "trop risqué pour 15 applications anciennes. 3. Bail court de 2 ans à 1,15 M$ par année et "
                       "migration de 60 % des applications en 14 mois.",
            "recommendation": "Option 3. Les 15 applications anciennes restent dans un espace réduit, et leur sort "
                              "sera décidé au cas par cas avant la fin du bail court.",
            "numbers": "Sur 5 ans, option 1: 5,25 M$ de bail plus 1,6 M$ de serveurs, 6,85 M$. Option 3: bail de "
                       "2 ans 2,3 M$, migration 2,2 M$, infonuagique environ 1,7 M$ à partir du mois 15, espace "
                       "réduit 0,45 M$ sur 3 ans: environ 6,65 M$. Ensuite, 600 000 $ par année au lieu de "
                       "1,05 M$.",
            "risks": "Dépassement des coûts infonuagiques: budget mensuel suivi par la directrice TI. Retard de "
                     "migration: le bail de 2 ans laisse 10 mois de marge.",
            "decision": "Mandater Sylvie Ross, directrice TI, pour négocier un bail de 2 ans d'ici le 28 février, "
                        "et présenter le plan de migration détaillé au conseil du 15 avril.",
        },
    },
    # ---------------- agenda ----------------
    {
        "id": "fr-hotels",
        "kind": "agenda",
        "module": "fr-work-discover",
        "title": "La découverte chez les hôtels",
        "situation": "Groupe Hôtelier du Fleuve, une entreprise fictive de 9 hôtels entre Québec et Rimouski, veut "
                     "savoir si l'IA peut améliorer la tarification des chambres. Le taux d'occupation moyen est de "
                     "64 % et les tarifs sont fixés chaque semaine par les directeurs d'hôtel dans un tableur. Le "
                     "revenu par chambre disponible varie de 30 % entre des hôtels comparables. Vous animez un "
                     "atelier de découverte d'une demi-journée au siège de Québec avec 10 personnes. Un collègue a "
                     "proposé un ordre du jour.",
        "ask": "Réécrivez l'ordre du jour pour que l'atelier se termine sur une décision.",
        "start": {
            "objective": "Explorer les opportunités de l'IA.",
            "outcomes": "Une meilleure compréhension commune.",
            "attendees": "Toutes les personnes intéressées.",
            "prework": "Aucun travail préparatoire demandé.",
            "blocks": "Présentation de notre firme, démo IA, brainstorming, pause, discussion, prochaines étapes.",
            "roles": "Notre équipe anime.",
            "followup": "On vous revient.",
        },
        "model": {
            "objective": "Décider si un essai de tarification assistée sur 2 hôtels vaut la peine, et avec quelle "
                         "mesure de succès.",
            "outcomes": "1. La façon actuelle de fixer les tarifs, décrite étape par étape. 2. Les 3 causes "
                        "principales de l'écart de 30 % entre hôtels comparables. 3. Une décision oui ou non sur un "
                        "essai, avec 2 hôtels choisis.",
            "attendees": "Vice-présidente revenus (décideuse), 3 directeurs d'hôtel dont celui qui a le meilleur "
                         "revenu par chambre, responsable des réservations en ligne, contrôleur financier, "
                         "responsable TI. Nous: animatrice et analyste.",
            "prework": "Chaque directeur envoie d'ici le 20 janvier ses tarifs et son occupation par semaine de "
                       "2025. Nous préparons une page qui compare les 9 hôtels.",
            "blocks": "9 h à 9 h 15: objectif et règles. 9 h 15 à 10 h: un directeur montre comment il fixe ses "
                      "tarifs, on note chaque étape. 10 h à 10 h 40: lecture de la comparaison des 9 hôtels, en "
                      "silence puis en équipes de deux. 10 h 40 à 10 h 55: pause. 10 h 55 à 11 h 40: causes de "
                      "l'écart, 1-2-4-Tous. 11 h 40 à 12 h 15: critères de succès d'un essai, vote. 12 h 15 à "
                      "12 h 30: décision de la vice-présidente, responsables et dates.",
            "roles": "Animatrice: Geneviève Caron. Analyste et preneur de notes au tableau: Hugo Lambert. "
                     "Décideuse: la vice-présidente revenus. Gardien du temps: le contrôleur financier.",
            "followup": "Compte rendu en 48 heures avec la décision, les 2 hôtels et la mesure de succès. Si oui, "
                        "plan d'essai de 8 semaines envoyé d'ici le 6 février.",
        },
    },
    {
        "id": "fr-municipalite",
        "kind": "agenda",
        "module": "fr-work-facilitate",
        "title": "Prioriser 23 projets TI",
        "situation": "La municipalité fictive de Val-des-Cèdres, 48 000 habitants en Outaouais, a 23 projets de TI "
                     "demandés par ses directions et un budget de 2,4 M$ pour les deux prochaines années, alors que "
                     "les demandes totalisent 6,1 M$. Le directeur des travaux publics, très influent, parle "
                     "toujours le premier. Vous animez un atelier de priorisation de trois heures avec 9 directeurs "
                     "et la directrice générale. Le premier jet d'ordre du jour vient de la direction des TI.",
        "ask": "Réécrivez l'ordre du jour pour obtenir une liste priorisée que tous les directeurs acceptent.",
        "start": {
            "objective": "Prioriser les projets.",
            "outcomes": "Une liste de projets.",
            "attendees": "Tous les directeurs concernés.",
            "prework": "Lire la liste des projets.",
            "blocks": "Tour de table de chaque directeur sur ses projets, discussion ouverte, vote à main levée.",
            "roles": "La direction des TI.",
            "followup": "Envoyer la liste.",
        },
        "model": {
            "objective": "Choisir les projets qui entrent dans 2,4 M$ sur deux ans, sur 23 demandes qui totalisent "
                         "6,1 M$, avec des critères acceptés avant la discussion.",
            "outcomes": "1. Quatre critères pondérés et acceptés. 2. Les 23 projets notés. 3. Une liste ordonnée "
                        "jusqu'à 2,4 M$, approuvée par la directrice générale. 4. Une réponse écrite pour chaque "
                        "projet refusé.",
            "attendees": "Directrice générale (tranche), 9 directeurs, directeur des TI (coûts et dépendances), "
                         "trésorière (budget). Animation externe pour la neutralité.",
            "prework": "Chaque direction remplit d'ici le 9 février une fiche d'une page par projet: problème, "
                       "coût, bénéfice chiffré, obligation légale ou non. Les TI ajoutent les dépendances.",
            "blocks": "13 h à 13 h 15: objectif, budget et règles. 13 h 15 à 13 h 45: critères et poids "
                      "(obligation légale, bénéfice aux citoyens, risque de ne rien faire, coût), vote par points. "
                      "13 h 45 à 14 h 30: notation silencieuse et individuelle des 23 projets. 14 h 30 à 14 h 45: "
                      "pause et compilation. 14 h 45 à 15 h 30: discussion des seuls projets à forts écarts de "
                      "note, 3 minutes chacun. 15 h 30 à 15 h 50: liste jusqu'à 2,4 M$. 15 h 50 à 16 h: décision de "
                      "la directrice générale.",
            "roles": "Animatrice externe: Julie Desrosiers. Directrice générale: tranche les égalités. Trésorière: "
                     "tient le cumul budgétaire à l'écran. Directeur des TI: répond sur les dépendances.",
            "followup": "Liste approuvée envoyée en 24 heures. Chaque direction dont un projet est refusé reçoit la "
                        "raison et la date de la prochaine révision, en septembre.",
        },
    },
]

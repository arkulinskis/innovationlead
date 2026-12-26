"""Exercices courts (classe française, Québec) : dix questions d'entrevue, le cimetière des pilotes et le labo de valeur.
Tout est fictif. Même forme que content_en_practice.py, avec d'autres clients, d'autres échecs et d'autres chiffres."""

INTERVIEWS = [
    {"id": "fr-discovery", "title": "Votre première heure chez un client", "who": "Gestionnaire qui recrute", "module": "fr-work-discover",
     "q": "Une coopérative vous dit : « On veut de l'IA pour le service aux membres. » Vous avez une heure avec eux jeudi. Racontez-moi cette heure.",
     "tests": "Cherchez-vous le problème avant de proposer une réponse?",
     "rubric": ["Se prépare : qui sera là, qu'est-ce qu'on sait déjà", "Demande un cas réel et récent", "Trouve un chiffre qui servira de mesure",
                "Demande qui décide et qui pourrait dire non", "Termine par une étape, un nom et une date"],
     "model": "Avant jeudi, je demande qui sera présent et dix demandes récentes de membres. J'ouvre en disant avec quoi je veux repartir : la cause, un chiffre et une prochaine étape. Ensuite, on prend une vraie "
              "demande de la semaine passée et on la suit du début à la fin avec la personne qui l'a traitée. Je demande ce que ça coûte, où ça paraît dans leurs chiffres et ce qui a déjà été essayé. Dans les quinze "
              "dernières minutes, je redis ce que j'ai entendu, je demande qui signe et qui pourrait s'opposer, et on s'entend sur un petit geste. Je ne montre aucun produit.",
     "trap": "Énumérer des outils ou une architecture. On vous parle d'une heure, pas d'une plateforme."},
    {"id": "fr-demo", "title": "« Montrez-moi donc le produit »", "who": "Directrice des ventes, dans le rôle du client", "module": "fr-role-lifecycle",
     "q": "Je suis la cliente. J'ai vingt minutes et pas envie de répondre à des questions. Montrez-moi le produit.",
     "tests": "Restez-vous utile sous pression, sans céder ni faire la leçon?",
     "rubric": ["Accepte la limite de temps", "Demande une seule chose qui rend la démo pertinente", "Montre quelque chose de court, lié à cette réponse",
                "Vérifie la réaction au lieu de continuer à parler", "Obtient une prochaine étape"],
     "model": "Avec plaisir. Pour que les vingt minutes parlent de vous : quelle tâche aimeriez-vous voir disparaître? Les factures de fournisseurs, parfait. Je vous montre seulement ça, six minutes. Voici une facture qui "
              "concorde, et en voici une qui ne concorde pas. Des comme ça, vous en voyez souvent? Une sur cinq : c'est donc cette partie-là qu'il faut tester. Je vous propose de prendre cinquante de vos factures la "
              "semaine prochaine et de compter les bonnes réponses. Qui pourrait me les donner?",
     "trap": "Refuser (« chez nous, on commence toujours par la découverte ») ou dérouler la démo complète."},
    {"id": "fr-technical", "title": "L'expliquer au VP Finances", "who": "Architecte de solutions du comité", "module": "fr-exec-translate",
     "q": "Expliquez la génération augmentée par la recherche à un VP Finances en moins d'une minute. Puis dites-moi quand vous ne l'utiliseriez pas.",
     "tests": "Pouvez-vous être simple et exact en même temps?",
     "rubric": ["Aucun jargon dans la première moitié", "Donne une image juste : on cherche d'abord, on répond ensuite", "Dit que l'outil peut encore se tromper",
                "Fait le lien avec un coût ou un risque qui compte pour cette personne", "Nomme un cas où plus simple fait mieux"],
     "model": "C'est un examen à livre ouvert. Avant de répondre, l'assistant cherche les bonnes pages dans vos propres documents et rédige à partir d'elles, en montrant la page. La réponse est donc plus facile à "
              "vérifier, et quand une règle change, on met à jour un document, pas un modèle. Il peut encore prendre la mauvaise page ou mal la lire : tout ce qui engage de l'argent passe par une personne. Je ne "
              "l'utiliserais pas pour un chiffre qui se trouve dans une base de données, un rapport le donne exactement, ni pour vingt questions qui ne changent jamais. Une bonne page de questions fréquentes coûte moins cher.",
     "trap": "Dire que ça élimine les erreurs. Ça en réduit une partie."},
    {"id": "fr-objection", "title": "« L'IA, on a déjà donné »", "who": "Directeur TI du client", "module": "fr-exec-politics",
     "q": "On a eu un robot conversationnel il y a deux ans. Il nous a fait honte et on l'a débranché. Pourquoi je recommencerais?",
     "tests": "Défendez-vous la technologie, ou devenez-vous curieux?",
     "rubric": ["Reconnaît l'échec sans argumenter", "Demande précisément ce qui s'est passé", "Ne blâme pas l'ancien fournisseur", "Dit ce qui serait différent, de façon vérifiable",
                "Propose un petit pas avec une règle d'arrêt"],
     "model": "Vous avez peut-être raison de ne pas recommencer. Il se trompait sur quoi, et qui l'a vu en premier? Il répondait avec de vieilles pages, et ce sont les clients qui l'ont vu. Alors je ne commencerais pas par "
              "les clients. Je commencerais avec dix de vos agents, sur un seul sujet dont les pages sont à jour, et on écrit aujourd'hui ce qui nous fait arrêter : plus de deux erreurs sur cinquante, par exemple. Si ça "
              "ne passe pas en quatre semaines, on arrête et vous aurez dépensé peu. Est-ce que la personne qui l'a débranché se joindrait à nous? C'est elle qui en sait le plus.",
     "trap": "« La technologie a beaucoup évolué depuis. » C'est vrai, et ça ne donne aucune raison de vous croire."},
    {"id": "fr-numbers", "title": "Un chiffre, tout de suite", "who": "Associée, services financiers", "module": "fr-value-money",
     "q": "Chez un client, 40 personnes recopient des données entre deux systèmes, une heure par jour chacune. Un projet de 200 000 $, est-ce que ça vaut la peine? Réfléchissez à voix haute.",
     "tests": "Savez-vous structurer une estimation, et en douter?",
     "rubric": ["Dit ses hypothèses à voix haute", "Arrive à peu près au bon calcul", "Retranche pour l'adoption et pour le temps qu'on ne récupère pas", "Donne un délai de récupération en mois",
                "Dit ce qu'il faut vérifier en premier"],
     "model": "Quarante personnes, une heure, environ 220 jours : 8 800 heures par année. À 45 $ l'heure avec les avantages sociaux, 396 000 $. Je ne promettrais pas ça. Peut-être que 80 % de la recopie disparaît "
              "vraiment, et que la moitié du temps libéré devient de l'argent visible. Il reste environ 158 000 $ par année, moins 20 000 $ de fonctionnement : 138 000 $. Les 200 000 $ reviennent en 17 mois à peu près. "
              "Correct, sans plus. Avant de dire oui, je mesurerais cette fameuse heure pendant une semaine, parce que tout repose dessus, et je demanderais à quoi servira le temps.",
     "trap": "Annoncer 396 000 $ d'économies."},
    {"id": "fr-nobid", "title": "Le mandat que vous refuseriez", "who": "Responsable de pratique", "module": "fr-deal-rfp",
     "q": "Votre directrice de comptes tient à répondre à un appel d'offres que vous croyez perdu d'avance. Que faites-vous?",
     "tests": "Savez-vous dire non avec des faits et rester en bons termes?",
     "rubric": ["S'appuie sur des critères, pas sur une impression", "Chiffre ce que coûte une réponse", "Écoute ce que la personne cherche vraiment", "Fait une recommandation claire",
                "Propose un autre chemin vers le client"],
     "model": "Je lui demande vingt minutes et on note ensemble : a-t-on parlé au client avant la publication, respecte-t-on chaque exigence obligatoire, qui est déjà en place, qui ferait le travail, reste-t-il une marge? "
              "Si on arrive à 5 % de chances et à 400 heures d'effort, je le dis : c'est dix semaines d'une personne pour un billet de loterie. Ensuite je demande ce qu'elle espérait. Souvent, c'est une première "
              "rencontre. On peut l'obtenir avec une lettre de refus polie et une demande de discussion sur l'après-contrat. Et si elle sait quelque chose que j'ignore, je change d'avis.",
     "trap": "« J'en parlerais à mon patron. » Réglez d'abord la chose avec la personne."},
    {"id": "fr-wrong", "title": "Vous avez trop promis", "who": "Directrice de la livraison", "module": "fr-work-handoff",
     "q": "Vous avez dit au client que l'intégration prendrait deux semaines. La livraison vous dit huit. Le client l'apprend demain. Que se passe-t-il aujourd'hui?",
     "tests": "L'honnêteté, la vitesse et la responsabilité.",
     "rubric": ["Prévient le client aujourd'hui, de vive voix", "Prend l'erreur sur soi sans nommer un collègue", "Apporte des options, avec leurs conséquences", "Vérifie d'abord les faits avec la livraison",
                "Dit ce qui changera la prochaine fois"],
     "model": "D'abord, trente minutes avec la livraison pour comprendre pourquoi c'est huit, et ce qui pourrait tenir en deux. Puis j'appelle le client aujourd'hui : j'ai dit deux semaines, je me suis trompé, c'est huit, et "
              "voici pourquoi. J'apporte deux options : un transfert manuel de fichiers en deux semaines pour que le pilote commence à temps, puis l'intégration complète, ou bien on déplace le début. Je recommande la "
              "première et je confirme par écrit. Ensuite, je change ma façon d'estimer : aucune date ne sort avant que la livraison ait vu l'interface.",
     "trap": "« Je demanderais à l'équipe d'aller plus vite. » C'est comme ça qu'on brise la promesse suivante."},
    {"id": "fr-sceptic", "title": "Les bras croisés", "who": "Animatrice d'ateliers du comité", "module": "fr-work-facilitate",
     "q": "En plein atelier, un employé d'expérience lance : « Dites-le donc, que c'est pour couper des postes. » Silence. Que répondez-vous?",
     "tests": "Savez-vous calmer la salle avec la vérité?",
     "rubric": ["N'écarte pas la question", "Dit ce qui est connu et ce qui ne l'est pas", "Ne promet pas ce qui ne dépend pas de soi", "Laisse le commanditaire répondre pour sa part", "Donne à la personne un vrai rôle"],
     "model": "Merci de le dire, vous n'êtes sûrement pas le seul à y penser. Ce que je sais : on est ici parce que des dossiers attendent onze jours, et personne ne m'a demandé de regarder les postes. Ce que je ne sais pas, "
              "c'est ce que l'entreprise décidera plus tard, alors je ne le promettrai pas à sa place. Sylvie, voulez-vous répondre pour votre part? Et vous, vous connaissez ces dossiers mieux que nous tous : "
              "choisiriez-vous le premier cas qu'on regarde, et nous diriez-vous quand on se trompe? J'inscris l'inquiétude au mur, on y revient avant de finir.",
     "trap": "« Mais non, l'IA vous libère pour des tâches à valeur ajoutée. » Tout le monde l'a déjà entendue."},
    {"id": "fr-pilot", "title": "Ce pilote va-t-il finir?", "who": "Responsable de l'innovation chez un client", "module": "fr-deal-poc",
     "q": "On a onze pilotes d'IA et rien en production. Vous en proposez un douzième. Convainquez-moi.",
     "tests": "Concevez-vous un pilote pour qu'il mène à une décision?",
     "rubric": ["Reconnaît que le nombre est un problème", "Fixe la note de passage avant de commencer", "Nomme qui décide, et quand", "Parle de ce qu'exige la production : données, sécurité, responsable, budget",
                "Est prêt à ne pas proposer de nouveau pilote"],
     "model": "Peut-être que je ne le ferai pas. Donnez-moi une heure avec les onze : lequel a un responsable aux opérations et un chiffre qui a bougé? S'il y en a un, finissons celui-là plutôt que de lancer le mien. Si on lance le "
              "mien, quatre choses sont écrites avant : la mesure et la note de passage, la personne qui décide, la date, et le budget de production si ça passe. La sécurité et les TI le voient à la première semaine, pas à la "
              "dixième. Si on rate la cible, on ferme avec une note d'une page, et il vous en reste dix.",
     "trap": "Expliquer que votre pilote est différent parce que la technologie est meilleure."},
    {"id": "fr-why", "title": "Pourquoi ce métier?", "who": "Associé, dernière ronde", "module": "fr-role-toolkit",
     "q": "Vous pourriez être ingénieur, ou vendeur. Pourquoi vouloir vous tenir entre les deux?",
     "tests": "Savez-vous de quoi le métier est vraiment fait?",
     "rubric": ["Décrit le métier concrètement", "Raconte une histoire vraie tirée de son travail", "Nomme honnêtement ce qu'il lui reste à apprendre", "Parle du client et de la livraison", "Pose une bonne question en retour"],
     "model": "Parce que mon moment préféré, c'est l'heure où une demande vague devient quelque chose qu'une équipe peut bâtir. L'an dernier, une collègue voulait un tableau de bord. Après trois questions, elle avait besoin "
              "d'une seule alerte, et on l'a faite en deux jours. Je veux faire ça avec des clients, et être encore là à la livraison pour voir si j'avais raison. Ce qui me manque, c'est le côté commercial : je n'ai jamais "
              "négocié de contrat. Comment est-ce qu'on l'apprend chez vous, et à quel moment est-ce que je serais dans la salle?",
     "trap": "« J'aime la technologie et j'aime le monde. » Les autres dans la salle d'attente aussi."},
]

GRAVES = [
    {"id": "fr-g01", "name": "Gertrude, la lectrice de bons de commande", "client": "un grossiste en plomberie fictif de Laval", "lived": "9 semaines", "module": "fr-deal-poc",
     "story": "Gertrude lisait 96 % des bons sans faute et la démo a été applaudie. Personne n'avait demandé ce qu'on faisait des 4 % restants. Pour les trouver, il fallait tout relire. Les commis sont revenus au clavier, et "
              "Gertrude s'est éteinte pendant une mise à jour.",
     "ask": ["Quelle précision atteint le modèle?", "Que fait la personne quand c'est faux, et comment le saura-t-elle?", "Peut-on avoir un modèle plus rapide?", "Lit-elle l'écriture cursive?"], "right": 1,
     "why": "Un résultat de 96 % n'est utile que si les 4 % se voient. Demandez un indice de confiance et concevez le chemin des exceptions avant de fêter la moyenne."},
    {"id": "fr-g02", "name": "Boussole, le planificateur de déneigement", "client": "un entrepreneur en déneigement fictif de Québec", "lived": "deux tempêtes", "module": "fr-work-discover",
     "story": "Boussole avait trouvé des trajets 12 % plus courts. À la deuxième tempête, les opérateurs l'ont fermée : elle les envoyait dans la côte avant l'épandage de sel. Tous le savaient. Aucun n'avait été invité aux réunions, "
              "qui se tenaient pendant qu'ils dormaient.",
     "ask": ["Comment les opérateurs choisissent-ils leur trajet, et pourquoi?", "Combien de kilomètres peut-on sauver?", "Quel fournisseur de cartes coûte le moins cher?", "Est-ce que ça fonctionne aussi l'été?"], "right": 0,
     "why": "Quand les gens ignorent un outil, ils ont souvent une raison. Une nuit dans la cabine l'aurait montrée."},
    {"id": "fr-g03", "name": "Sagesse, l'assistante RH", "client": "un manufacturier de meubles fictif de Victoriaville", "lived": "3 jours", "module": "fr-data-gov",
     "story": "Sagesse répondait aux questions sur les vacances à partir du disque partagé. Le troisième jour, un contremaître lui a demandé « du nouveau pour l'atelier 2 », et elle a résumé un projet de fermeture, avec les noms. Le dossier "
              "était ouvert à tous depuis 2019. Personne ne l'avait cherché avant elle.",
     "ask": ["Le ton des réponses plaît-il au personnel?", "Combien de documents peut-elle lire?", "Qui peut ouvrir ces fichiers aujourd'hui, et est-ce normal?", "Peut-elle rédiger des offres d'emploi?"], "right": 2,
     "why": "Un assistant rend visibles d'un coup tous les accès oubliés. On révise les droits avant de brancher les documents."},
    {"id": "fr-g04", "name": "Écho, le résumeur d'appels", "client": "un fournisseur Internet fictif de l'Outaouais", "lived": "7 mois", "module": "fr-value-realize",
     "story": "Écho faisait gagner deux minutes par appel. Au bout de sept mois, la VP Finances a demandé où était l'argent. Les appels étaient plus courts, la file aussi, et le nombre d'agents et les heures supplémentaires "
              "n'avaient pas bougé. Personne n'avait décidé quoi faire des deux minutes. La licence n'a pas été renouvelée.",
     "ask": ["Les résumés sont-ils bien écrits?", "Si ça marche, que ferons-nous du temps gagné, et qui le décide?", "Pourrait-on gagner trois minutes?", "Est-ce que ça comprend l'accent?"], "right": 1,
     "why": "Du temps gagné ne devient de l'argent que si quelqu'un change un plan : moins d'heures supplémentaires, plus d'appels pris, une embauche de moins. À décider avant le pilote."},
    {"id": "fr-g05", "name": "Faucon, le chasseur de fraude", "client": "un assureur en ligne fictif", "lived": "6 semaines", "module": "fr-ai-usecase",
     "story": "Faucon signalait 900 réclamations suspectes par semaine. L'équipe pouvait en vérifier 60. Les 840 autres attendaient, d'honnêtes clients se plaignaient, et la meilleure enquêteuse a remis sa démission. "
              "Le modèle a été déclaré un succès technique.",
     "ask": ["Combien d'alertes l'équipe peut-elle traiter par semaine?", "Quel algorithme utilise-t-on?", "Peut-il apprendre en temps réel?", "Combien y a-t-il de fraude dans l'industrie?"], "right": 0,
     "why": "Le bon nombre d'alertes est fixé par ceux qui doivent agir. Classez par valeur et envoyez-en 60, pas 900."},
    {"id": "fr-g06", "name": "Merlin, le prévisionniste", "client": "une chaîne de jardineries fictive", "lived": "un printemps", "module": "fr-data-ready",
     "story": "Merlin avait appris sur trois ans de ventes et annonçait un mois de mai tranquille. Dans ces trois années, il y en avait deux avec des magasins fermés et une avec un toit en réparation. Le 10 mai, les tablettes étaient vides.",
     "ask": ["La prévision peut-elle être quotidienne?", "Combien de produits sont couverts?", "Dans quel nuage est-ce hébergé?", "Qu'est-ce qui était anormal dans les années qui servent à apprendre?"], "right": 3,
     "why": "Les données disent ce qui est arrivé, pas pourquoi. Dix minutes avec quelqu'un qui était là valent mieux qu'une semaine de réglages."},
    {"id": "fr-g07", "name": "Rosalie, l'assistante du site", "client": "un détaillant de matelas fictif", "lived": "11 semaines", "module": "fr-ai-risk",
     "story": "Rosalie a offert la livraison gratuite « à vie » à un client de Gatineau. C'était une phrase gentille, et une promesse au nom de l'entreprise. Les avocats ont mis une semaine à régler le cas d'un seul matelas. Le conseil a "
              "mis cinq minutes à débrancher Rosalie.",
     "ask": ["Qu'est-ce qu'elle n'a jamais le droit de promettre, et qu'est-ce qui l'en empêche?", "Peut-on lui donner plus de personnalité?", "Combien de conversations peut-elle tenir?", "Devrait-elle avoir un visage?"], "right": 0,
     "why": "L'entreprise répond de ce que dit son assistant. Les prix, les remboursements et les promesses passent par un texte fixe ou une personne, et par un test qui essaie de briser la règle."},
    {"id": "fr-g08", "name": "Passerelle, l'intégration", "client": "un réseau de pharmacies fictif", "lived": "4 mois, à attendre", "module": "fr-deal-blueprint",
     "story": "Le pilote devait durer huit semaines. Les six premières ont servi à obtenir l'accès au logiciel de dossiers, dont le fournisseur répondait par courrier et facturait chaque question. Personne ne lui avait parlé avant "
              "de signer.",
     "ask": ["L'interface est-elle moderne?", "Peut-on travailler toujours avec des données fictives?", "Qui contrôle les systèmes dont on a besoin, et à quoi a-t-il dit oui?", "Pourrait-on le faire en six semaines?"], "right": 2,
     "why": "Un plan qui dépend d'un tiers a besoin de son oui, par écrit, avec une date. On le demande avant de fixer le prix."},
    {"id": "fr-g09", "name": "Complice, l'entraîneur des ventes", "client": "un revendeur de logiciels fictif de Brossard", "lived": "2 mois", "module": "fr-exec-politics",
     "story": "Complice donnait un conseil après chaque appel. Le premier matin, l'équipe a appris que les gestionnaires verraient aussi les notes. Les appels ont déménagé sur les cellulaires personnels. Le tableau de bord était "
              "très propre, et plutôt vide.",
     "ask": ["La note est-elle précise?", "À quoi est-ce que ça servira qu'on n'a pas encore dit aux gens?", "Peut-on ajouter un classement?", "Est-ce relié au CRM?"], "right": 1,
     "why": "La confiance se conçoit. Dites qui voit quoi, et tenez parole, avant le premier enregistrement."},
    {"id": "fr-g10", "name": "Atome, l'aide de laboratoire", "client": "un fabricant de peinture fictif", "lived": "jusqu'au départ de son commanditaire", "module": "fr-exec-steer",
     "story": "Atome fonctionnait. Deux chimistes s'en servaient tous les jours. Puis son commanditaire a accepté un poste à Toronto, le budget est passé en révision, et personne autour de la table n'a su dire ce qu'était Atome. "
              "On l'a coupé en moins d'une minute, très poliment.",
     "ask": ["Qui d'autre que le commanditaire se battrait pour le garder?", "Combien y a-t-il de chimistes dans l'industrie?", "Peut-on changer son nom?", "Que fera la prochaine version?"], "right": 0,
     "why": "Un seul commanditaire, c'est un point de rupture. À la quatrième semaine, une deuxième personne aux opérations doit pouvoir l'expliquer sans vous."},
    {"id": "fr-g11", "name": "Iris, la caméra de qualité", "client": "une cidrerie fictive de Rougemont", "lived": "un été", "module": "fr-ai-kinds",
     "story": "Tout l'hiver, Iris a repéré les bouteilles égratignées sans une erreur. En juin, le soleil est entré par la fenêtre de l'ouest à 16 h, et toutes les bouteilles étaient égratignées. En juillet, on a acheté un rideau. "
              "L'équipe était déjà revenue à l'inspection à l'œil.",
     "ask": ["Combien de mégapixels a la caméra?", "Peut-elle lire les étiquettes aussi?", "Le modèle nous appartient-il?", "Quand et où les conditions seront-elles différentes du test?"], "right": 3,
     "why": "Testez un cycle complet : chaque quart, chaque saison, la pire lumière. Un rideau coûte 40 $ quand on y pense en mars."},
    {"id": "fr-g12", "name": "Lutin, le trouveur de cadeaux", "client": "une chaîne de jouets fictive", "lived": "promis pour décembre, livré en janvier", "module": "fr-role-lifecycle",
     "story": "Le trouveur de cadeaux était charmant, testé et prêt le 9 janvier. Les systèmes du détaillant sont gelés du 1er novembre au 5 janvier, tous les ans. C'est écrit à la première page du calendrier des TI, que personne du "
              "projet n'avait demandé à voir.",
     "ask": ["Les enfants vont-ils l'aimer?", "Quelles dates ne bougent pas, et lesquelles sont fermées?", "Peut-il emballer les cadeaux?", "Doit-on le lancer dans toutes les succursales?"], "right": 1,
     "why": "Demandez les dates de gel à la première rencontre et planifiez à rebours."},
]

VALUE_CASES = [
    {"id": "fr-notes", "title": "Les soumissions chez Climatix", "client": "Climatix, un entrepreneur en ventilation fictif de Trois-Rivières", "module": "fr-value-case",
     "situation": "Les estimateurs visitent un chantier, puis montent la soumission le soir. Le président veut un assistant qui prépare la première version. Vous avez trois courriels, un appel et un chiffrier, et rien ne concorde. "
                  "Montez le dossier et défendez chaque chiffre.",
     "unit": "soumissions",
     "inputs": [
         {"key": "volume", "label": "Soumissions par année", "sources": [("Le président, au téléphone", "« On en sort une bonne dizaine par jour : 2 500. »", 2500), ("Le registre des soumissions", "1 860 soumissions envoyées dans les 12 derniers mois", 1860), ("Une représentante", "« Facilement 3 000. »", 3000)],
          "pick": 1860, "why": "Le registre compte ce qui est vraiment parti. Les autres comptent ce qu'ils ressentent.", "cfo": "Votre volume est plus bas que celui du président. Pourquoi je vous croirais, vous?"},
         {"key": "minutes", "label": "Minutes gagnées par soumission", "sources": [("Le fournisseur", "« Jusqu'à deux heures »", 120), ("Dix soumissions chronométrées par vous", "95 minutes aujourd'hui, 50 avec une version à corriger : 45 de moins", 45), ("L'estimateur en chef", "« Une bonne heure »", 60)],
          "pick": 45, "why": "Dix cas chronométrés battent un « jusqu'à » et une impression, et la correction est déjà comptée. L'échantillon est petit : dites-le.", "cfo": "Dix soumissions. Et si c'était plutôt 25 minutes?"},
         {"key": "rate", "label": "Coût d'une heure ($)", "sources": [("L'offre d'emploi", "42 $ l'heure", 42), ("La paie, avec les charges sociales", "56 $ l'heure", 56), ("La liste de prix", "135 $ l'heure facturés au client", 135)],
          "pick": 56, "why": "On prend ce que l'heure coûte à l'entreprise. Le prix facturé ne compte que si chaque heure libérée est vraiment vendue.", "cfo": "Pourquoi pas les 135 $ qu'on facture?"},
         {"key": "adoption", "label": "Soumissions qui passeront par l'outil (%)", "sources": [("Le fournisseur", "« Tout le monde embarque : 100 % »", 100), ("Le dernier logiciel déployé ici", "70 % d'utilisation après six mois", 70), ("Votre intuition", "« La plupart, disons 85 % »", 85)],
          "pick": 70, "why": "Ce qui prédit le mieux l'adoption dans cette entreprise, c'est la dernière adoption dans cette entreprise.", "cfo": "Qu'est-ce que vous ferez de mieux que la dernière fois?"},
         {"key": "cash", "label": "Temps libéré qui devient de l'argent (%)", "sources": [("Personne n'en parle", "Tout, par défaut", 100), ("La paie", "La moitié des soumissions se font en heures supplémentaires payées", 50), ("Le pessimiste des finances", "Rien : les gens rentrent souper plus tôt", 0)],
          "pick": 50, "why": "Les heures supplémentaires, c'est un poste qui baisse. Le reste est vrai pour les soirées des gens : racontez-le, mais ne l'additionnez pas.", "cfo": "Montrez-moi le poste qui baisse dans mon budget."},
         {"key": "oneoff", "label": "Coût unique ($)", "sources": [("La soumission du fournisseur", "16 000 $ d'installation", 16000), ("La soumission et votre propre liste", "16 000 $, plus les gabarits, la formation et deux semaines d'essais : 38 000 $", 38000)],
          "pick": 38000, "why": "Le fournisseur chiffre son travail. Les heures du client sont aussi un coût.", "cfo": "Est-ce qu'il manque autre chose?"},
         {"key": "run", "label": "Coût annuel de fonctionnement ($)", "sources": [("Le fournisseur", "7 200 $ de licences", 7200), ("Les licences et l'entretien", "7 200 $, plus la mise à jour des prix des matériaux : 12 000 $", 12000)],
          "pick": 12000, "why": "Les prix des matériaux changent. Quelqu'un les tiendra à jour, et ce quelqu'un coûte de l'argent.", "cfo": "Et la deuxième année, le prix fait quoi?"},
     ],
     "model": "Je présente environ 27 300 $ par année d'heures supplémentaires qu'on ne paie plus, moins 12 000 $ de fonctionnement : 15 300 $ nets. Les 38 000 $ reviennent en 30 mois environ. C'est long, et je le dis. Sur les "
              "économies seules, je ne recommande pas le projet tout de suite. La vraie question est ailleurs : répondre en deux jours plutôt qu'en huit ferait-il gagner des contrats? Ça se vérifie en un mois dans le "
              "registre, en comparant le taux de succès des soumissions rapides et des lentes. C'est ce que je propose de faire avant de signer."},
    {"id": "fr-emails", "title": "Les courriels du centre dentaire", "client": "Sourire Laurentides, un réseau fictif de cliniques dentaires", "module": "fr-value-money",
     "situation": "Le réseau répond à la main aux courriels des patients. Une gestionnaire a entendu dire que « l'IA règle 80 % des courriels ». Les chiffres viennent d'un rapport mensuel, d'un fournisseur et de gens fatigués. Montez le "
                  "dossier et défendez chaque chiffre.",
     "unit": "courriels",
     "inputs": [
         {"key": "volume", "label": "Courriels par année", "sources": [("Le rapport mensuel", "5 200 en janvier, fois 12 : 62 400", 62400), ("Les boîtes de réception, 12 derniers mois", "44 700. Janvier, c'est le mois des nouvelles assurances.", 44700), ("La superviseure", "« On dirait 80 000. »", 80000)],
          "pick": 44700, "why": "Un mois exceptionnel fois douze ne fait pas une année. Demandez toujours ce que le mois du rapport avait de particulier.", "cfo": "Pourquoi votre chiffre n'est-il pas celui de notre rapport?"},
         {"key": "minutes", "label": "Minutes gagnées par courriel", "sources": [("Le fournisseur", "« 8 minutes : tout le courriel »", 8), ("Essai sur 200 anciens courriels", "4 minutes en moyenne : un brouillon pour les simples, rien pour les autres", 4), ("La chef d'équipe", "« Peut-être 5 ou 6 »", 6)],
          "pick": 4, "why": "Deux cents vrais courriels, c'est un bon test, et il comprend ceux où l'outil n'aide pas.", "cfo": "Ces 200 courriels étaient-ils typiques?"},
         {"key": "rate", "label": "Coût d'une heure ($)", "sources": [("L'échelle salariale", "28 $ l'heure", 28), ("Les finances, avec les charges sociales", "37 $ l'heure", 37)],
          "pick": 37, "why": "Les avantages sociaux et les cotisations de l'employeur font partie de l'heure.", "cfo": "Est-ce que ça comprend des frais qu'on paierait de toute façon?"},
         {"key": "adoption", "label": "Courriels où le brouillon sert (%)", "sources": [("L'article", "« L'IA règle 80 % des courriels »", 80), ("Le même essai", "Les agentes ont gardé le brouillon 55 fois sur 100", 55), ("Déjà compris dans les 4 minutes", "La moyenne inclut les courriels sans brouillon utile : 100", 100)],
          "pick": 100, "why": "Attention : les 4 minutes sont une moyenne de tous les courriels, y compris ceux où le brouillon ne sert pas. Appliquer 55 % par-dessus retranche deux fois la même chose.",
          "cfo": "N'avez-vous pas retranché ça deux fois?"},
         {"key": "cash", "label": "Temps libéré qui devient de l'argent (%)", "sources": [("Par défaut", "Tout", 100), ("Le plan des RH", "Un poste vacant qu'on renonce à pourvoir : environ 60 % du temps", 60), ("La chef d'équipe", "Rien, on est déjà débordées", 0)],
          "pick": 60, "why": "Un poste vacant qu'on ne pourvoit pas est une vraie économie, et personne ne perd son emploi. Ça dépend d'une confirmation des RH.", "cfo": "Et si on décide finalement de pourvoir le poste?"},
         {"key": "oneoff", "label": "Coût unique ($)", "sources": [("Le fournisseur", "20 000 $", 20000), ("Avec l'intégration, l'EFVP et la formation", "52 000 $", 52000)],
          "pick": 52000, "why": "Des renseignements de santé : l'évaluation des facteurs relatifs à la vie privée est à faire, que le fournisseur en parle ou non.", "cfo": "L'évaluation de la vie privée est-elle là-dedans?"},
         {"key": "run", "label": "Coût annuel de fonctionnement ($)", "sources": [("Le fournisseur, prix de la première année", "9 000 $", 9000), ("Le prix courant dès la deuxième année, plus la surveillance", "24 000 $", 24000)],
          "pick": 24000, "why": "Prenez le prix que vous paierez pendant la plus grande partie du contrat, pas le rabais du début.", "cfo": "Combien ça coûte si le volume double?"},
     ],
     "model": "Pour 44 700 courriels à 4 minutes, on libère environ 2 980 heures, soit 110 000 $. Seuls 60 % se voient au budget, grâce au poste vacant : 66 000 $ par année. Moins 24 000 $ de fonctionnement, il reste environ "
              "42 000 $ pour 52 000 $ au départ : une récupération en 15 mois à peu près. Tout repose sur la décision des RH de ne pas pourvoir le poste; je la veux par écrit avant le comité directeur. Et je ne répéterai pas le "
              "80 % : dans notre essai, les agentes ont gardé le brouillon 55 fois sur 100."},
]

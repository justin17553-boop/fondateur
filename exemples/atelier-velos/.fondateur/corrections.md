# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, mineur, C6 : securite → developpeur
- Constat : purge seulement au démarrage, à une réservation ou par `purger` (serveur.py:308, stockage.py:81) ; serveur allumé sans demande, les données dépassent 30 jours et `lister` les affiche, contrairement à la page (index.html:105,146). Même constat que le juriste (J1).
- Preuve : seuls appels de purger : serveur.py:308, stockage.py:81, atelier.py:89
- Correction proposée : purger aussi avant lister et périodiquement dans le serveur ; test avec horloge avancée ; README et page disent la limite (application arrêtée)
- Essai 1 (developpeur, d41a4570f0d94f77) : purge au démarrage, à chaque changement de jour tant que le serveur tourne (service_actions), à chaque réservation reçue, avant lister et par purger ; page, README, produit.md et donnees-personnelles.md disent la limite « application arrêtée » ; tests à horloge avancée et lister
- Nouveau contrôle 1 (securite, d41a4570f0d94f77) : réussi. lecture sur d41a4570f0d94f77 : atelier.py:86-91 et 105-108, serveur.py:285-301 ; tests test_api.py:150-159, test_commandes.py:76-91 (non exécutés par ce contrôleur)

## D2, mineur, C1 : securite → developpeur
- Constat : atelier.py:50-55, tout OSError de creer_serveur est présenté comme un problème de port, y compris un dossier de base impossible à créer
- Preuve : lecture ; creer_serveur appelle preparer dans le même try
- Correction proposée : préparer la base hors du try du port ; test avec ATELIER_BASE sous un fichier ordinaire
- Essai 1 (developpeur, d41a4570f0d94f77) : la base est préparée hors du try du port (atelier.py) ; test avec ATELIER_BASE sous un fichier ordinaire, message « Base inutilisable » sans mention du port
- Nouveau contrôle 1 (securite, d41a4570f0d94f77) : réussi. lecture sur d41a4570f0d94f77 : atelier.py:86-91 et 105-108, serveur.py:285-301 ; tests test_api.py:150-159, test_commandes.py:76-91 (non exécutés par ce contrôleur)

## D3, mineur, C4 : gardien → developpeur
- Constat : serveur.py:157, une demande HTTP/0.9 (GET / sans version) reçoit 500 au lieu de 400
- Preuve : .fondateur/preuves/lot4-gardien-d1.txt, AttributeError sur headers.get_all
- Correction proposée : tolérer l'absence de get_all, répondre 400 ; test
- Essai 1 (developpeur, d41a4570f0d94f77) : HTTP/0.9 ou demande sans en-têtes refusée en 400 avec les en-têtes de sécurité (serveur.py, _traiter) ; test
- Nouveau contrôle 1 (gardien, d41a4570f0d94f77) : réussi. .fondateur/preuves/lot4-gardien-d3-rejeu.txt : GET / sans version (avec ou sans Host) répond 400 avec CSP, 0 « erreur interne » au journal ; Host admis 200, étranger, absent ou double 400 ; purge périodique, 65e connexion et Ctrl+C tiennent

## D4, grave, C8 : testeur → developpeur
- Constat : serveur.py:286-291, Ctrl+C pendant Thread.start() est remplacé par ValueError (sémaphore) et le serveur continue ; la suite de tests échoue parfois
- Preuve : .fondateur/preuves/lot4-testeur-arret.txt ; test_servir_demarre_purge_et_s_arrete échoue 1 fois sur 40
- Correction proposée : except Exception au lieu de except BaseException à serveur.py:289 (essayé sur copie, 0 blocage sur 300)
- Essai 1 (developpeur, d41a4570f0d94f77) : cause traitée, Ctrl+C ne lève plus d'exception (gestionnaire SIGINT qui lève un drapeau, serve_forever dans un fil, atelier.py) et process_request ne rend la place que sur Exception ; deux tests ; script du testeur 0 bloqué sur 100, suite complète 12 fois sur 12 en boucle (lot3-d4-arret.txt, lot3-d4-boucle.txt)
- Nouveau contrôle 1 (testeur, 2e73790f5964205e) : réussi. sur d41a4570f0d94f77, arret.py (SIGINT juste après une demande) 0 blocage sur 123 ; test_servir_demarre_purge_et_s_arrete 63 réussis sur 63 en boucle ; suite entière 59 réussis, 0 échoué, 0 ignoré

## D5, mineur, C2 : testeur → developpeur
- Constat : public/app.js:247-252, page restée ouverte après minuit, min et max de la date restent ceux de la veille
- Preuve : horloge pilotée 31/12 23h59 puis 01/01 00h05
- Correction proposée : rappeler preparerDates au retour sur la page (visibilitychange) et à la prise de focus du champ date
- Essai 1 (developpeur, d41a4570f0d94f77) : preparerDates rappelée au retour sur la page et au focus de la date, créneaux rechargés si le jour a changé ; joué avec horloge pilotée (lot3-defauts.txt)
- Nouveau contrôle 1 (testeur, 2e73790f5964205e) : réussi. Chrome, horloge pilotée : au focus de la date après le 31/12 min/max passent à 2027-01-01 / 2027-01-31 ; au retour sur la page (visibilitychange simulé) à 2027-01-03 / 2027-02-02, la date devenue passée est signalée ; parcours entier 0 échec

## D6, mineur : testeur → developpeur
- Constat : docs/produit.md:56-66, le 429 trop_de_demandes n'est pas au contrat
- Preuve : lecture du tableau et de regles.py:41, serveur.py:203
- Correction proposée : ajouter la ligne 429 (message, limite 60 par minute)
- Essai 1 (developpeur, d41a4570f0d94f77) : ligne 429 trop_de_demandes ajoutée au tableau de docs/produit.md (message, 60 par minute, --debit, Retry-After)
- Nouveau contrôle 1 (testeur, 2e73790f5964205e) : réussi. docs/produit.md:66 décrit le 429 trop_de_demandes ; message identique à regles.py, 60 par minute et Retry-After conformes au code ; test de la suite réussi

## D7, mineur, C7 : auditeur-telephone → developpeur
- Constat : A1 style.css:104, l'outline d'erreur des radios remplace celui du focus, le radio focalisé ne se distingue presque pas
- Preuve : lot4-radio-focus-1.png et lot4-clavier.txt
- Correction proposée : input[type="radio"][aria-invalid="true"]:focus-visible { outline: 3px solid var(--petrole); }
- Essai 1 (developpeur, d41a4570f0d94f77) : contour de focus pétrole 3px pour un radio en erreur et focalisé (style.css) ; mesuré au navigateur
- Nouveau contrôle 1 (auditeur-telephone, d41a4570f0d94f77) : réussi. émulé, 320 et 390 px : radio en erreur focalisé, contour 3px pétrole distinct des autres (lot4-rejeu.txt, lot4-rejeu-radio-focus-390.png)

## D8, mineur, C7 : auditeur-telephone → developpeur
- Constat : A2 texte seul à 200 %, défilement horizontal de 87 px à 320 et 21 px à 390 ; référence qui dépasse de la fiche ; lien d'évitement qui dépasse en haut
- Preuve : lot4-texte200-320.png, lot4-etats.txt
- Correction proposée : overflow-wrap sur h1 ; min-width 0 sur .vedette-grille ; .bouton max-width 100% ; .reference font-size min(2rem,9vw) ; .evitement masqué par translateY(-200%)
- Essai 1 (developpeur, d41a4570f0d94f77) : titre borné par la largeur et sécable, colonnes min-width 0, bouton max-width 100%, référence min(2rem, 9vw), lien d'évitement masqué par translation, prix à la ligne s'il ne tient pas ; 0 px de débordement à 320 et 390 avec la racine à 200 %
- Nouveau contrôle 1 (auditeur-telephone, d41a4570f0d94f77) : réussi. texte seul à 200 %, débordement 0 à 320 et 390 (formulaire et confirmation), référence 256/256 et 302/302, évitement masqué puis visible au focus (lot4-rejeu.txt, lot4-rejeu-texte200-*.png) ; réserve : le h1 n'atteint alors que 44,8 px à 320 et 54,6 px à 390 pour 36 px au départ ; contrôle web 0 défaut jusqu'au zoom 200 %

## D9, mineur, C4 : auditeur-telephone → developpeur
- Constat : A3 app.js:217, chargerCreneaux redessine les radios après signaler(), aria-invalid est perdu
- Preuve : lot4-etats.txt
- Correction proposée : rappeler signaler("heure", ...) après le rechargement
- Essai 1 (developpeur, d41a4570f0d94f77) : les créneaux redessinés reprennent aria-invalid si l'erreur est affichée ; vérifié au navigateur
- Nouveau contrôle 1 (auditeur-telephone, d41a4570f0d94f77) : réussi. envoi sans créneau, les 5 radios redessinés portent aria-invalid=true, retiré après le choix (lot4-rejeu.txt, lignes D9)

## D10, mineur, C4 : auditeur-telephone → developpeur
- Constat : A4 erreurs de champ et nombre de créneaux chargés non annoncés au lecteur d'écran quand le focus ne change pas
- Preuve : lot4-parcours.txt, lot4-etats.txt (déduit du DOM)
- Correction proposée : zone role=status toujours présente, visuellement masquée
- Essai 1 (developpeur, d41a4570f0d94f77) : zone role=status toujours présente et masquée visuellement : créneaux chargés, jour fermé ou complet, erreur de date, erreurs de champ quand le focus ne bouge pas ; contenu vérifié dans le DOM, pas avec un lecteur d'écran
- Nouveau contrôle 1 (auditeur-telephone, d41a4570f0d94f77) : réussi. contenu de role=status lu dans le DOM : créneaux chargés, Entrée depuis téléphone invalide (et répétée), date hors plage, dimanche, échec de chargement (lot4-rejeu.txt, lignes D10) ; non écouté avec un lecteur d'écran

## D11, mineur, C7 : auditeur-telephone → developpeur
- Constat : A5 sans JavaScript, l'alerte noscript colle à la légende 1
- Preuve : lot4-sans-js-390.png
- Correction proposée : noscript .alerte { margin-bottom: 24px; }
- Essai 1 (developpeur, d41a4570f0d94f77) : noscript .alerte margin-bottom 24px ; écart mesuré 24 px sans JavaScript
- Nouveau contrôle 1 (auditeur-telephone, d41a4570f0d94f77) : réussi. sans JavaScript, 24 px entre l'alerte et la légende 1 à 320 et 390 (lot4-rejeu.txt, lot4-rejeu-sans-js-320.png)

## D12, mineur, C6 : juriste → developpeur
- Constat : J2 le texte de la page dit « nom et téléphone » alors que prestation, date, heure et référence sont enregistrées avec ; (le reste de l'information légale dépend de l'exploitant, voir docs/donnees-personnelles.md)
- Preuve : index.html:105,146 et le schéma de stockage.py
- Correction proposée : compléter la phrase ; aligner la formulation de l'effacement sur ce que le code garantit après correction de la purge ; ne rien inventer
- Essai 1 (developpeur, d41a4570f0d94f77) : la page énumère tout ce qui est enregistré (dont référence et identifiant technique) et dit l'effacement tel que le code le garantit ; contact laissé « [à compléter] » ; produit.md et brief alignés
- Nouveau contrôle 1 (juriste, d41a4570f0d94f77) : réussi. lecture : index.html:107 et 148 conformes au schéma et à la purge de stockage.py, serveur.py, atelier.py

## D13, mineur, C1 : securite → developpeur
- Constat : atelier.py:73-77, si le fil serve_forever meurt sur une erreur, `servir` affiche « Arrêt. » et rend le code 0
- Preuve : lecture ; rien ne distingue l'arrêt demandé d'un fil mort après la boucle
- Correction proposée : si l'arrêt n'a pas été demandé, message d'échec et code 1 ; test avec serve_forever remplacé par une fonction qui lève
- Essai 1 (developpeur, 2e73790f5964205e) : servir rend 1 avec « Le serveur s'est arrêté sur une erreur. » si le fil meurt sans Ctrl+C ; au journal, le type d'erreur seul (atelier.py) ; test avec serve_forever qui lève ; 60 tests OK
- Nouveau contrôle 1 (securite, 2e73790f5964205e) : réussi. lecture sur 2e73790f5964205e : atelier.py:62,72-87,99 ; test_commandes.py:117-128 (non exécuté par ce contrôleur)

## D14, mineur, C11 : verificateur → developpeur
- Constat : après un retour arrière, date et prestation restent remplies mais les créneaux et la fiche ne sont pas rétablis (app.js:318-321)
- Preuve : .fondateur/preuves/lot6-retour.txt, lot6-retour-arriere.png
- Correction proposée : écouteur pageshow : chargerCreneaux() si la date est remplie, sinon majFiche()
- Essai 1 (developpeur, 0a6affbb015538a9) : créneaux et fiche rétablis sur pageshow (app.js) ; joué au navigateur, échec avant puis OK après (lot3-d14-d15.txt)
- Nouveau contrôle 1 (verificateur, 0a6affbb015538a9) : réussi. sur 0a6affbb015538a9, retour arrière joué deux fois : 5 créneaux et fiche rétablis, puis réservation aboutie ; .fondateur/preuves/lot6-rejeu/d14-d15.txt, d14-retour.png

## D15, mineur, C4 : verificateur → developpeur
- Constat : à 320 px, le numéro d'exemple du message d'erreur téléphone est coupé sur deux lignes
- Preuve : .fondateur/preuves/lot6-erreur-tel-320.png
- Correction proposée : espaces insécables entre les chiffres dans typographie (app.js:21)
- Essai 1 (developpeur, 0a6affbb015538a9) : espaces insécables entre les chiffres dans typographie (app.js) ; numéro d'exemple sur une ligne à 320 px, deux avant
- Nouveau contrôle 1 (verificateur, 0a6affbb015538a9) : réussi. sur 0a6affbb015538a9, numéro d'exemple sur 1 ligne à 320 et 390 px, texte 100 % et 200 %, débordement 0 ; .fondateur/preuves/lot6-rejeu/d14-d15.txt, d15-320-100.png

## D16, mineur, C14 : verificateur → developpeur
- Constat : .fondateur/01-brief.md:77 annonce encore l'ancienne phrase d'effacement, contrairement à la page (index.html:148)
- Preuve : comparaison des deux textes
- Correction proposée : recopier la phrase de la page dans le brief
- Essai 1 (developpeur, 0a6affbb015538a9) : la phrase de la page est recopiée mot pour mot dans .fondateur/01-brief.md
- Nouveau contrôle 1 (verificateur, 0a6affbb015538a9) : échec. sur 0a6affbb015538a9, .fondateur/01-brief.md:77 dit toujours « Nom et téléphone, effacés 30 jours après le rendez-vous. » ; seule la ligne 72 (texte du formulaire) a changé ; public/index.html:148 dit autre chose
- Essai 2 (PDG, 0a6affbb015538a9) : phrase de la page recopiée à la ligne 77 de 01-brief.md
- Nouveau contrôle 2 (verificateur, 0a6affbb015538a9) : réussi. sur 0a6affbb015538a9, .fondateur/01-brief.md:77 reprend la phrase « Vos données » de public/index.html:148

---
role: developpeur
execution: agent
entrees: .fondateur/00-cadrage.md, docs/produit.md, .fondateur/01-brief.md, .fondateur/lots/1-chef-produit.md, .fondateur/lots/2-designer.md, public/*.svg
statut: pret
candidat: 0a6affbb015538a9
---
## Périmètre
Application complète : API, stockage, page, commandes de l'atelier, tests, mode d'emploi. Hors lot : mentions de protection des données (lot 5), mise en ligne.

## Données
Fourni : contrat, brief, SVG. Essais avec des noms et numéros inventés, bases temporaires. Rien de téléchargé ni d'installé : Python 3.13.18 (bibliothèque standard) ; pour le contrôle seulement, Node, Playwright global et Google Chrome déjà présents (versions et licences non relevées, aucun n'est une dépendance de l'application).

## Résultats
Livrés : `atelier.py`, `serveur.py`, `stockage.py`, `regles.py`, `public/index.html`, `public/style.css`, `public/app.js`, `tests/`, `README.md`.
Lancer : `python3 atelier.py servir [--port N] [--debit N]`. Base : `ATELIER_BASE`, sinon `~/.rayon-tetu/reservations.sqlite3`. Tester : `python3 -m unittest`.
Protections : écoute fixée à 127.0.0.1 (pas d'option) ; liste blanche de 5 fichiers ; contrôle de `Host` ; CSP stricte et en-têtes ; corps 4 096 octets ; HTTP/0.9 refusé ; silence 10 s et connexion 20 s au plus ; 64 connexions ; requêtes paramétrées ; `textContent` ; journaux sans donnée venue du client ; `secure_delete`, base 0600.
Capacité et double envoi : `BEGIN IMMEDIATE`, plus `UNIQUE(date, heure, place)`, `CHECK(place 1..2)` et `UNIQUE(cle_envoi)` dans la table.

Écarts au contrat ou au brief :
- Ajout : HTTP 429 `trop_de_demandes` (« Trop de demandes. Patientez une minute, puis réessayez. »), 60 demandes de réservation par minute, réglable par `--debit`.
- `Host` étranger : 400 `requete_invalide`. `HEAD` accepté sur les routes en `GET`.
- Noms : les caractères invisibles de format (inversion du sens d'écriture, etc.) sont refusés comme les caractères de contrôle.
- La page affiche les messages de l'API avec l'apostrophe ’ ; l'API garde ceux du contrat.
- Texte sur les données complété et précisé (D1, D12) : `docs/produit.md` et le brief (qui renvoie au contrat) alignés ; `docs/donnees-personnelles.md` mis à jour sur la purge.
- Purge : aussi au changement de jour serveur en marche, et avant `lister`.
- Titre borné à 14 % de la largeur sur écran très étroit (35 px au lieu de 36 à 320 px).
- La fiche confirmée est un bloc distinct qui prend la place du formulaire.
- Pas de mode WAL (contrairement au module) : un effacement ne laisse ainsi rien dans un fichier annexe.

Limites : voir README. En plus : 64 connexions lentes d'un programme local bloquent les autres jusqu'à 20 s ; un changement de date pendant le chargement peut faire perdre l'heure déjà choisie.

## Preuves
- `python3 -m unittest` : « Ran 60 tests … OK » (`.fondateur/preuves/lot3-tests.txt`). `projet.py controle` : 3 sur 3, code 0.
- Rafale sur copies cassées hors projet (`lot3-rafale-code-casse.txt`, script `lot3-muter.py.txt`) : sans transaction ni contraintes, 201 pour toutes les demandes ; sans transaction avec contraintes, des 500. Code livré : cinq passages OK (`lot3-rafale-code-livre.txt`) avant les corrections ; rafale comprise ensuite dans chaque passage de la suite.
- `controle_web.mjs` : 0 défaut à 320, 390, 768, 1440 px et zoom 200 % (`lot3-controle-web/`).
- Parcours navigateur (`lot3-parcours.txt`, script `lot3-parcours.js.txt`) : 34 lignes OK, 0 échec : erreurs près des champs et focus, jour fermé, coupure réseau puis même clé, double clic = 1 envoi, confirmation, 409, 500 simulé, Réessayer, C10 à C13 et C15, aucune requête hors origine, aucune erreur de script ou de CSP en console.
- D4 : script du testeur 0 bloqué sur 100 (`lot3-d4-arret.txt`) ; suite complète 12 passages sur 12 (`lot3-d4-boucle.txt`), joués avant la dernière retouche de `style.css`, suite repassée une fois après.
- D5, D7 à D11 au navigateur : 19 lignes OK (`lot3-defauts.txt`, script `lot3-defauts.js.txt`).
- Base par défaut créée en 700/600 (HOME jetable) ; port occupé : message clair, code 1.

Non vérifié : autres navigateurs, vrai téléphone, lecteur d'écran, axe-core (absent) ; contrastes des états ouverts (erreurs, confirmation) non mesurés par script ; port 8000 par défaut non lancé ; parcours « sans JavaScript » non joué.

## Dépendances
Attend les contrôles `securite`, `testeur`, `auditeur-telephone` ; puis `juriste` (texte « [à compléter] » pour annuler ou supprimer).

## Corrections
D14 à D16 reçus et corrigés (créneaux et fiche après retour arrière, numéro d'exemple insécable, phrase du brief) : suite 60 sur 60, D14 et D15 au navigateur (`lot3-d14-d15.txt`, script `lot3-d14-d15.js.txt`), parcours 34 sur 34 ; `controle_web.mjs` non rejoué. D13 reçu et corrigé (échec de `servir` annoncé, code 1) ; la suite a été rejouée, pas le parcours navigateur ni la boucle D4 (seul `atelier.py` et son test ont changé). D1 à D12 reçus, corrigés et enregistrés (`relais.py reponse`) ; D4 était le seul grave. Détail dans `.fondateur/corrections.md`. En attente du nouveau contrôle par leurs auteurs.

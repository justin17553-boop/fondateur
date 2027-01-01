---
role: developpeur
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, deux règles ajoutées par le PDG en cours de lot (téléphone, FERMETURES), précision du brief sur site/
statut: pret
---

## Périmètre
Livré : `server/` (index, app, base, regles, reglages, validation, securite, statique, tests), `package.json`, `.gitignore`, `.env.example`. Aucune dépendance. `app/`, `site/`, `PLAN.md` non touchés.

Lancement (Node 22.13 ou plus) : `cp .env.example .env`, remplir `GESTION_MOT_DE_PASSE`, puis `npm start`. Tests : `npm test`.
Variables : `GESTION_MOT_DE_PASSE` (obligatoire, 12 caractères), `PORT` (8787 si vide, 0 = libre), `BASE` (`donnees/paniers.sqlite` si vide), `FERMETURES` (facultatif), `PROXY_DE_CONFIANCE` (`false` si vide ; `true` derrière un relais). Autres réglages : `server/reglages.js`. `LISEZMOI.md` complété pour `PROXY_DE_CONFIANCE`.

Règles ajoutées par le PDG (contrat inchangé) :
1. 5 paniers par téléphone et par vendredi, commandes confirmées cumulées : 422 `invalide`, `champ` = `petits` (ou `grands` si aucun petit), message « 5 paniers au plus par numéro de téléphone et par vendredi, commandes déjà passées comprises. ». `06…`, `+33 6…`, `+33 (0)6…`, `0033 6…`, espaces, points, tirets et barres donnent le même numéro. Vérifié dans la transaction et par un déclencheur SQLite.
2. `FERMETURES=AAAA-MM-JJ,…` : `/api/semaine` et la commande passent au vendredi ouvert suivant ; un formulaire resté sur un vendredi fermé reçoit 409 `semaine_changee`. Une valeur qui n'est pas un vendredi arrête le démarrage.

Ajout au contrat (PDG) et champ ajouté, pour le lot site :
- Chaque ligne de `GET /api/gestion/commandes` porte `id` (entier).
- `DELETE /api/gestion/commandes/:id` avec le jeton de gestion : 204 (aussi si déjà annulée), 404 `introuvable`, 401 sans session ; possible après la limite. Après le vendredi du retrait : coordonnées effacées, statut et totaux inchangés (`prenom` et `telephone` vides dans la liste ; `ma-commande` reste `confirmee`).
- La réponse de la liste porte `vendredis` : tableau trié de `AAAA-MM-JJ` réunissant tout vendredi avec des commandes confirmées (passés compris), le vendredi affiché par défaut, le suivant ouvert et celui visé par la commande. La navigation doit partir de ce tableau et non de « + 7 jours ».
- Sans paramètre : premier vendredi à partir d'aujourd'hui qui est ouvert ou qui a des commandes.

Pour les lots application et site :
- Pas de CORS : l'application web doit appeler la même origine (`EXPO_PUBLIC_API_URL` vide). Avec `expo start` sur un autre port, le navigateur refusera ; essayer l'export sous `/app/`.
- Export attendu dans `app/dist` avec base `/app`.
- La CSP bloque tout script en ligne et toute ressource distante dans `site/` ; dans `/app/`, les scripts en ligne de l'HTML exporté sont autorisés par leur empreinte, les styles en ligne partout.
- Après annulation ou 30 jours, `commande.prenom` vaut `""`.
- Codes d'erreur hors liste du contrat, même forme : 400 et 415 `illisible`, 413 `trop_gros`, 404 `introuvable` (adresse d'API inconnue), 405 `methode`, 500 `interne`. Un `vendredi` mal formé en gestion : 422 `invalide` sans `champ`.

## Données
Table `commandes` (SQLite, `strict`) : clé d'envoi, empreinte du jeton, vendredi, quantités, lieu, prénom, téléphone, total en euros entiers, statut, date de création. Table `secrets` : clé qui sert à recalculer le jeton client à partir de `cle` (même clé, même réponse ; jeton jamais en clair). Fichier en droits 600, `secure_delete`, journal WAL vidé après effacement. Effacement : à l'annulation ; 30 jours après le retrait, au démarrage, toutes les heures et à chaque lecture de la liste. Journal sur la sortie standard : date, méthode, route connue, statut, durée.
Schéma créé au démarrage (`user_version = 1`) ; pas de migration ni de retour, il n'existe aucune base antérieure.

## Résultats
- D11 : périmètre étendu à `site/gestion.js` (`gestion.html` inchangé) ; parcours joué dans Chromium à 320 px, réussi, sans défilement horizontal.
- `npm test` : 48 tests, 48 réussis, 0 échec, 0 `todo` (dont ceux du testeur dans `server/tests/parcours.test.js`).
- Démarrage réel : `PROXY_DE_CONFIANCE=oui` arrêté avec une phrase claire ; avec `true`, `/api/semaine` 200 et `DELETE` sans session 401.
- `tests/parcours-web.test.js` (navigateur, lot site) non rejoué.
- C3 : limite été et hiver, 19:59:59 et 20:00:00, annulation refusée `trop_tard`. Réussi.
- C4 : 20 demandes pour 5 places : 5 × 201, 15 × 409, 40 en base. Les deux rafales jouées cinq fois : réussies. Sur une copie sans transaction ni déclencheurs, avec 5 ms de pause : 6 acceptées au lieu de 5, et 10 paniers au lieu de 5 pour un même téléphone.
- Deux serveurs sur la même base, 10 places, 40 demandes : 10 × 201, 30 × 409, 0 restant.
- C5, C6 : liste refusée sans jeton de gestion ; prénom et téléphone absents des fichiers de la base après annulation ; effacement à J+30 et pas à J+29 ; journal sans donnée de client.
- C10 (serveur) : refus clair sans mot de passe ou avec une fermeture mal écrite. La copie neuve et `LISEZMOI.md` ne sont pas de ce lot et n'ont pas été joués.
- Vrai `site/` servi : les 12 chemins essayés répondent 200 avec le bon type. Non joués : pages dans un navigateur, liaison avec l'application (`app/dist` absent ; essayé avec un faux dossier).
- `projet.py controle` : `server` réussi. `types (app)` en échec et `tests (app)` vide : lot application en cours, non touché.

## Preuves
`.fondateur/preuves/developpeur/` : `rouge-regles.txt`, `vert-regles.txt`, `rouge-telephone-fermetures.txt`, `rouge-corrections.txt`, `rouge-d11.txt`, `d11-ecran.mjs.txt` et `.txt`, `d11-*-320.png`, `npm-test.txt`, `rouge-rafale-copie-naive.txt`, `rafale-x5.txt`, `rafale-2-serveurs.mjs.txt` et `.txt`, `site-reel.txt`.
Les tests des routes ont été écrits avec le code, sans passage au rouge préalable (seuls le calendrier, les deux règles ajoutées et la rafale en ont un).
Empreinte relevée à la fin du lot : `4e3f48deaed03636` (elle couvre aussi `app/` et `site/`, écrits en parallèle : à recalculer).

## Dépendances
aucune (rien de téléchargé ; `node:http`, `node:sqlite` de Node 22.24.0).

Limites :
- Débit : 30 envois de commande par adresse en 10 minutes ; 8 mots de passe faux en 15 minutes. En mémoire, remis à zéro au redémarrage, comme les sessions de gestion (8 h).
- Derrière un hébergeur ou un relais, mettre `PROXY_DE_CONFIANCE=true`, sinon tous les clients partagent la même limite. Le HTTPS est à fournir par l'hébergeur.
- Sans compte ni vérification du téléphone, quelqu'un peut réserver avec de faux numéros (ou celui d'un autre) ; la limite par numéro permet aussi de deviner qu'un numéro a déjà commandé.
- FERMETURES n'annule pas les commandes déjà prises pour un vendredi fermé après coup ; la gestion les montre toujours (la maraîchère peut les annuler une à une).
- La politique de confidentialité devrait dire que l'adresse IP sert en mémoire à limiter le débit.

## Corrections
D11 (serveur et gestion) : corrigé, réponse enregistrée, à rejouer.
D1 (partie serveur), D3, D4, D5 (partie serveur), D6 : corrigés, réponses enregistrées dans `.fondateur/corrections.md`, à rejouer par les contrôleurs. Rouge avant : `rouge-corrections.txt` (6 échecs). Attendus de `gestion.test.js` et `parcours.test.js` complétés avec `id` et `vendredis` (contrat modifié), aucun assoupli.

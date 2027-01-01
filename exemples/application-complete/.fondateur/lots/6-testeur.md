---
role: testeur
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, notes 3, 4, 5, code server/ app/ site/, modules/ecrire-des-tests-qui-tranchent.md, modules/demarrer-un-projet.md
statut: conforme
---

## Périmètre
Parcours complet, calendrier aux bords, fermetures, pannes, copie neuve. Ajoutés : `server/tests/parcours.test.js`, `tests/calendrier.test.js`, `tests/parcours-web.test.js`, `LISEZMOI.md`. Application non modifiée.
Non joué : Android, iPhone, autre moteur que Chromium, installation de Playwright par la commande du mode d'emploi (déjà présent sur la machine), Node 22.13 à 22.17.

## Données
Prénoms et numéros fictifs, bases temporaires effacées avec les dossiers d'essai. Serveurs d'essai arrêtés.

## Résultats
Copie sans node_modules, dist, .env ni base, cache npm vide ; commandes de LISEZMOI.md jouées :

| Suite | Réussis | Échoués | Ignorés | TODO (défauts ouverts, échouent) | Non lancés |
|---|---|---|---|---|---|
| `npm test` | 37 | 0 | 0 | 1 | 0 |
| `app` : `npm test` | 8 | 0 | 0 | 0 | 0 |
| `tests/calendrier.test.js` | 1 | 0 | 0 | 1 | 0 |
| `tests/parcours-web.test.js` | 3 | 0 | 0 | 2 | 0 |

`npm ci`, `build:web`, `typecheck` : réussis. `npm start` avec `.env` (port libre) : session de gestion 201, `/`, `/app/`, `/gestion` 200.
Les 4 TODO se rapportent à D1 (3) et D2 (1). D3 n'a pas de test.
Un échec en cours d'écriture venait de mon test (espace insécable), corrigé.
5 règles faussées sur une copie, 5 détectées (limite de commande, limite d'annulation, plafond de 40, annulées dans la liste, heure d'été) ; témoin sans rapport : vert.

Constats : D1 grave (serveur, site), D2 mineur (application), D3 mineur (serveur), enregistrés par `relais.py constat`.

## Preuves
Les fichiers de tests ci-dessus ; les commandes sont dans LISEZMOI.md. Empreinte finale : `9dfe9f852cdd1e32` (d'autres lots ont écrit dans `site/` pendant le passage : `assistance.html` à 04:09, avant la copie neuve).

## Dépendances
Aucune ajoutée au projet. `tests/parcours-web.test.js` utilise le Playwright global de la machine. `npm ci` de `app/` : 498 paquets du registre npm, 3 alertes modérées (déjà notées au lot 4).
Des processus `server/index.js` lancés depuis le dossier du projet tournaient pendant mon passage (8 vus) : pas à moi, non arrêtés.

## Corrections
Rejeu sur le code corrigé (copie neuve, empreinte au départ `9b7a23cf5f639207`) : D1, D2, D3 réussis, enregistrés par `relais.py rejeu`. Les résultats ci-dessus (premier passage) sont remplacés par ceux-ci.

| Suite | Réussis | Échoués | Ignorés | TODO | Non lancés |
|---|---|---|---|---|---|
| `npm test` | 48 | 0 | 0 | 0 | 0 |
| `app` : `npm test` | 8 | 0 | 0 | 0 | 0 |
| `tests/calendrier.test.js` | 3 | 0 | 0 | 0 | 0 |
| `tests/parcours-web.test.js` | 6 | 0 | 0 | 0 | 0 |

`npm ci`, `build:web`, `typecheck`, `npm start` avec `.env` (session 201, `/`, `/app/`, `/gestion` 200) : réussis. Tests adaptés (libellé « avec obligation de paiement », todo retirés) et ajout de l'annulation par la gestion (API et navigateur). D1, D2, D3 et l'annulation remis en défaut sur copie : les tests échouent. D4 à D11 : à rejouer par leurs auteurs. Dernier passage après le correctif D11, sur `b35deb72ade3c2a0` : mêmes résultats, `npm test` 48 sur 48.

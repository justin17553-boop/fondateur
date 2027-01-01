---
role: gardien
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/lots/3-developpeur.md, server/, site/, app/dist (copie), empreinte 1c109cab8ece546f
statut: conforme
---

## Périmètre
Protections du serveur, jouées par `npm start` sur une copie dans <dossier temporaire>, sur 127.0.0.1. Conforme aux critères C4, C5, C6 sur ce qui a été essayé ; deux réserves mineures (Corrections).
Non joué : application et gestion dans un navigateur, Android et iPhone, HTTPS, hébergeur ou relais réel, analyse des paquets de app/ (pas d'accord donné), lenteur volontaire des requêtes.

## Données
Prénoms et numéros inventés, mot de passe d'essai tiré au hasard, bases SQLite temporaires.

## Résultats
| Protection | Demande permise : résultat | Demande à refuser : résultat |
|---|---|---|
| Liste privée | mot de passe puis liste : 201, 200, témoin présent | sans jeton, jeton client, forgé, mot de passe en porteur : 401 |
| Jetons d'autrui | A lit sa commande : 200, rien de B | sans jeton, jeton altéré, jeton en adresse, jeton de gestion : 404 |
| Sessions | 7 h 59 : 200 | 8 h 01 : 401 ; après déconnexion : 401 |
| Autre site | envoi JSON de même origine : 201 | text/plain, formulaire : 415 ; préflight 405, aucun CORS |
| Champs et entrées | commande valide : 201 | total, statut, id imposés : ignorés ; valeurs fausses : 422 |
| Taille | commande ordinaire : 201 | 5 Ko, 2 Mo : 413 ; JSON cassé : 400 |
| Sortie de dossier | /, /gestion, /app/, style.css : 200 | 20 chemins (.., encodés, cachés, lien symbolique, serveur, base) : 404 |
| En-têtes | présents sur pages, API, 404 ; gestion en no-store | script en ligne et ressource distante exclus par la CSP (lue, non jouée en navigateur) |
| Débit des commandes | envois 25 à 28 sur 30 : acceptés | suivants : 429, retry-after 600, X-Forwarded-For varié sans effet |
| Débit du mot de passe | 8 essais faux : 401 | suivants : 429, y compris le bon mot de passe depuis la même adresse |
| 40 paniers | 20 simultanées sur 5 places : 5 x 201 | 15 x 409, 40 en base |
| 5 par téléphone | 20 simultanées, 5 écritures du numéro : 5 x 201 | 15 x 422 |
| Renvoi de la même clé | 1 x 201, 7 x 200, même jeton | aucune seconde ligne |
| Annulation et effacement | annulation : 200, répétable | prénom et numéro absents des fichiers ; à 20 h 00 : 409 ; J+29 gardé, J+30 effacé, au redémarrage aussi |
| Erreur interne | base verrouillée : 500, phrase générale | aucun détail dans la réponse |
| Journaux et fichiers | refus tracés ; base, wal, shm en 600 | aucun prénom, numéro, jeton ni mot de passe |
| Démarrage | mot de passe de 12 caractères ou plus | absent ou 11 caractères : refus de démarrer |

## Preuves
`.fondateur/preuves/gardien/resultats.txt`, `essais.mjs.txt`, `journaux-serveur.txt`.

## Dépendances
aucune

## Corrections
1. Mineur (grave si mise en ligne derrière un relais) : `proxyDeConfiance` figé à false dans server/reglages.js, limites alors communes à tous les clients.
2. Mineur : 8 numéros inventés suffisent à prendre les 40 paniers, et la gestion n'a aucune action pour annuler une fausse commande.

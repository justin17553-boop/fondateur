---
role: juriste
execution: agent
entrees: .fondateur/00-cadrage.md, docs/produit.md, README.md, public/index.html, public/app.js, atelier.py, serveur.py, stockage.py, regles.py, .fondateur/lots/3-developpeur.md
statut: pret
candidat: 4dd012554e3f992b
---
## Périmètre
Données personnelles de la réservation : carte des données, texte d'information proposé, manques avant mise en ligne. Hypothèse : France, clients particuliers. Mentions légales et CGV non rédigées (atelier fictif, aucune identité, pas de mise en ligne). Code et page non modifiés.

## Données
Code lu le 31/12/2026 (candidat indiqué par la mission, avant ajout du livrable, qui change l'empreinte). Sources : aucune page officielle ouverte, WebFetch refusé par le proxy (5 essais) ; extraits de recherche web seulement, requêtes sans donnée du projet.

## Résultats
Livré : `docs/donnees-personnelles.md`. Constats sur la page (à traiter par developpeur) :
- J1, mineur : la durée affichée n'est pas tenue sans redémarrage, nouvelle réservation ou `purger`.
- J2, mineur ici, bloquant avant mise en ligne : information incomplète (art. 13) et contact « [à compléter] ».

## Preuves
Lu dans le code : `stockage.py` (`reserver` appelle `purger` ; `lister` et `places_prises` non), `serveur.py` (`creer_serveur` purge au démarrage, aucune tâche planifiée ; journal sans IP ; IP en mémoire dans `Debit`), `public/index.html` lignes 105 et 146.
Non vérifié : aucun essai en marche (rôle sans commandes) ; toutes les sources officielles.

## Dépendances
Attend l'exploitant (identité, contact, hébergeur) et un professionnel (quatre questions du livrable). Le verificateur contrôle ce lot ; les sources restent à ouvrir.

## Corrections
aucune

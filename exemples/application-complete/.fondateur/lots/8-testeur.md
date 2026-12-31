---
role: testeur
execution: agent
entrees: activite.md, produit.md, docs/api.md, README.md, .fondateur/00-cadrage.md, .fondateur/lots/3, 5, 6
statut: conforme
---
## Périmètre
Parcours de bout en bout des lots 3, 5, 6 : commande et annulation dans /app/, liste de /gestion, limites de date et de stock, envois simultanés, commandes documentées depuis une copie propre. C1, C2, C3, C5, C10. C6 non contrôlé ici.

## Données
Fictives (Zoelie, Basile, numéros 06 00…), bases temporaires hors projet, ports libres, horloge choisie (serveur et navigateur, navigateur au fuseau de New York). Playwright et Chrome déjà installés sur la machine. npm ci de l'application depuis le registre, dans la copie.
D'autres rôles modifiaient le code pendant le contrôle (plafond de 12 paniers par adresse apparu en cours de route). Parcours navigateur joués sur la copie ee53dda237012658 ; dernier npm test sur le projet à fdb8c2484b8cb7ae.

## Résultats
- Ajouté : app/test/bout-en-bout.test.mjs (6 tests : logique de l'application contre le vrai serveur).
- Premier passage : 54 joués, 52 réussis, 2 échoués (D14, D15). Après correction (eb290553b862d58f) : 55 joués, 55 réussis, 0 échoué, 0 ignoré, 0 non lancé ; D14 et D15 recontrôlés réussis. D18 (mineur) corrigé, recontrôlé réussi sur 7752bd3c83b16323 (55/55, navigateur 45, 7, 9 et 24 réussis, 0 échec).
- Navigateur : parcours 45 réussis sur 45 ; plafond par adresse et saisie par la maraîchère connectée 9 sur 9 ; clé d'envoi 2 échecs (D14, D15).
- C2, C3, C5 : réussis sur les cas joués, hors D14 pour C3. C1 : réussi, D14, D15 et D18 recontrôlés.
- C10 : sur copie propre, npm run construire:web réussi, npm test 47/47 avant mes tests (44/44 sur la première copie) ; npm start (première copie) sert /, /app/, /gestion/, les pages légales et l'API. Après correction, npm test 55/55 sur copie propre et construction web réussie.

## Preuves
- .fondateur/preuves/lot8-parcours.txt (sorties navigateur), lot8-npm-test.txt ; scripts lot8-*.mjs.txt.
- Règles cassées sur une copie (référence 52 réussis, 2 échecs) : capacité 41, limite > au lieu de >=, annulation permise après la limite, liste sans session, annulation sans effacement : 5 sur 5 détectées. Ligne sans rapport changée : aucun échec de plus.
- Non détecté : retrait de VACUUM, de secure_delete, ou des deux. Sonde sur 5 dispositions de la base sans les deux : ni prénom ni numéro retrouvés dans le fichier. Le test R9 ne prouve donc pas l'utilité de ces deux garde-fous.
Non vérifié : Android et iOS (rien exécuté sur appareil ni simulateur) ; autres navigateurs ; https et relais réel ; lecteur d'écran ; changements d'heure dans le navigateur (couverts par les tests du serveur et de l'application) ; npm start depuis la seconde copie.

## Dépendances
Aucune. Preuves du rejeu : .fondateur/preuves/lot8-rejeu.txt.

## Corrections
D14 (grave) et D15 (mineur) : corrigés, rejoués, réussis. D18 (mineur) : corrigé, rejoué, réussi.

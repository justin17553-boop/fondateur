---
role: verificateur
execution: agent
entrees: .fondateur/02-realisation.md, .fondateur/01-brief.md, .fondateur/corrections.md, README.md, docs/produit.md, docs/donnees-personnelles.md, atelier.py, serveur.py, stockage.py, regles.py, public/index.html, public/app.js, public/style.css
candidat: 0a6affbb015538a9
statut: conforme
---
## Périmètre
Premier passage (2e73790f5964205e) : C1 à C15. Second passage (0a6affbb015538a9) : D14 à D16, parcours, suite de tests, controle_web. Seul public/app.js a changé côté code. Mise en ligne laissée de côté. Rien corrigé.
## Données
Fictives, bases temporaires, horloge de la machine (31/12/2026).
## Résultats

| Critère | Résultat | Preuve |
|---|---|---|
| C1 | réussi | `python3 atelier.py servir --port 0` rejoué. Premier passage : `python3 -S`, port 8000, bibliothèque standard seule |
| C2 | réussi | Parcours au clavier, RT-4X4UY4 retrouvée par `lister` (lot6-rejeu/) |
| C3 | non rejoué, réussi sur 2e73790f5964205e | 2×201 et 18×409 sur 3 créneaux ; même envoi 20 fois : 1 ligne (lot6-c3.txt). Rejoué : double Entrée = 1 POST, réponse perdue = même clé |
| C4 | non rejoué, réussi sur 2e73790f5964205e | Refus de l'API : lot6-api.txt. Partie page rejouée : 5 erreurs sous leur champ |
| C5 | non rejoué, réussi sur 2e73790f5964205e | lot6-api.txt ; journaux du second passage sans nom ni numéro |
| C6 | non rejoué, réussi sur 2e73790f5964205e | purger efface J-31 et J-400, garde J-30 ; supprimer fonctionne |
| C7 | réussi | controle_web : 0 défaut (axe-core absent) ; 0 px de débordement de 320 à 1440 ; clavier ; ratio de texte minimal 5,92, survols non mesurés |
| C8 | réussi | 60 tests, projet.py controle 3 sur 3 (lot6-rejeu/tests.txt) |
| C9 | réussi | Aucun style ou script en ligne, aucune requête hors origine |
| C10 | réussi | Roue entière au premier écran à 390 et 1440 |
| C11 | réussi | Fiche à droite à 1440, avant le bouton à 390 (lot6-rejeu/c11.txt) |
| C12 | réussi | Trop tard, Complet, 1 place, 2 places ; indisponibles disabled |
| C13 | réussi | Focus sur la confirmation, ni nom ni numéro visibles |
| C14 | réussi | Mentions « fictif », texte sur les données avant le bouton |
| C15 | réussi | 0 animation avec reduce |

Défauts : D14, D15 corrigés et recontrôlés. D16 (brief interne) en échec à l'essai 1, puis, après correction : « D16 : réussi, .fondateur/01-brief.md:77 reprend la phrase « Vos données » de la page ; rejeu enregistré par verificateur. Empreinte : 0a6affbb015538a9 ; le verdict reste conforme, sans défaut ouvert parmi D14 à D16. »

Verdict : conforme.
## Preuves
.fondateur/preuves/lot6-* et lot6-rejeu/. Non vérifié : vrai téléphone, Firefox, Safari, lecteur d'écran ; texte seul à 200 % sur toute la page ; durée réelle de conservation (simulée) ; purge au passage de minuit et page restée ouverte après minuit ; limite de 64 connexions et délais de coupure.
## Dépendances
Adresse, téléphone et contact d'annulation « [à compléter] » : à fournir par l'exploitant.
## Corrections
D14, D15, D16 recontrôlés, réussis.

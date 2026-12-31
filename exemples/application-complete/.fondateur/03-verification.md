---
role: verificateur
execution: agent
entrees: .fondateur/02-realisation.md, .fondateur/corrections.md, distribution/
statut: conforme
candidat: 38429566e5dde544
---
## Périmètre
C1 à C11. Android et iOS jamais lancés ; rien n'est publié.
## Critères
| Critère | Résultat | Preuve |
|---|---|---|
| C1 | réussi | commande, confirmation, annulation client et maraîchère (preuves/verif/rejeu.txt) ; choix du café non rejoué, réussi sur 804a6114c15df7bd |
| C2 | non rejoué, réussi sur 804a6114c15df7bd | 40 en base après 60 demandes simultanées ; server/ inchangé |
| C3 | non rejoué, réussi sur 804a6114c15df7bd | preuves/verif/api.txt |
| C4 | non rejoué, réussi sur 804a6114c15df7bd | preuves/verif/api.txt, parcours.txt |
| C5 | non rejoué, réussi sur 804a6114c15df7bd | preuves/verif/api.txt ; connexion seule rejouée |
| C6 | non rejoué, réussi sur 804a6114c15df7bd | preuves/verif/accueil/ |
| C7 | non rejoué, réussi sur 804a6114c15df7bd | gestion seule rejouée (320 et 390 px, texte 200 %, axe-core) |
| C8 | réussi | SHA-256, manifestes, signatures, alignement 16 Ko relus ; défaut mineur D24 |
| C9 | non rejoué, réussi sur 804a6114c15df7bd | pages inchangées ; a-valider.md relu |
| C10 | réussi | copie propre : construire:web, npm test 55/55, npm start |
| C11 | non rejoué, réussi sur 804a6114c15df7bd | preuves/verif/parcours.txt, complet.txt |
## Défauts
D20 à D23 rejoués et réussis. D24 (mineur) : google-play.md n'a pas suivi la réserve du juriste.
## Verdict
Conforme. Ne signifie ni publié ni prêt à soumettre.

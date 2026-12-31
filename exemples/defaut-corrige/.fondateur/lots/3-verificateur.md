---
role: verificateur
execution: agent
entrees: .fondateur/corrections.md, .fondateur/lots/1-comptable.md, .fondateur/lots/2-developpeur.md, ventes.csv, tableau.py, tableau.html
statut: conforme
---
## Périmètre
Second passage : C1 à C4 rejoués, D1 et D2 recontrôlés, retouches du développeur essayées sur copie. Aucune correction de ma part. Pièces sources non contrôlées, car absentes.
## Données
`ventes.csv` corrigé (6 pièces). Net HT recalculé sur ces seules données : 2 988,50 €. Les cas limites utilisent des données inventées, dans un dossier temporaire.
## Résultats
C1 à C4 réussis, D1 et D2 clos par `relais.py rejeu`. Empreinte 86963786224874d7.
## Preuves
.fondateur/preuves/rejeu.txt, recalcul.sh.txt, rejeu/, rejeu-nom-long/.
Non vérifié : exactitude et exhaustivité face aux pièces, règles axe, autres navigateurs.
## Dépendances
Une personne doit confirmer la facture FV-2026-203. Le PDG doit mettre à jour `.fondateur/02-realisation.md`, puis lancer `relais.py controle`.
## Corrections
D1 et D2 rejoués : réussis.

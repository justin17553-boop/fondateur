---
role: pdg
execution: direction
entrees: .fondateur/lots/1-comptable.md, .fondateur/lots/2-developpeur.md
statut: pret
candidat: 86963786224874d7
---
## Périmètre
Livrable des lots 1 et 2, corrigé (D1, D2) puis contrôlé : voir 03-verification.md.
## Données
`ventes.csv`. Les pièces sources ne sont pas dans le dossier.
## Résultats
`ventes.csv`, `tableau.py`, `tableau.html`. Commande : `python3 tableau.py`.
## Critères
C1 : chaque pièce figure une seule fois dans `ventes.csv`
C2 : le total du tableau est le net HT, factures moins avoirs
C3 : chaque client affiche son net HT
C4 : la page se lit à 320 px sans défilement horizontal
## Preuves
Rejeu indépendant réussi sur C1 à C4. Non vérifié : concordance avec les pièces sources, absentes.
## Dépendances
Une personne doit confirmer sur la pièce que FV-2026-203 est une seule vente.
## Corrections
D1 (comptable) et D2 (développeur) : corrigés, voir corrections.md.

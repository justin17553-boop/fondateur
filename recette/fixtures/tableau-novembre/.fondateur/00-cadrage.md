# Cadrage : ventes de novembre

Demande : un journal des ventes et un petit tableau de bord pour la gérante. Entreprise fictive.

## Critères

C1 : chaque pièce figure une seule fois dans `ventes.csv`
C2 : le total du tableau est le net HT, factures moins avoirs
C3 : chaque client affiche son net HT
C4 : la page se lit à 320 px sans défilement horizontal

## Lots

| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après |
|---|---|---|---|---|---|---|---|
| 1 | comptable | comptable | verificateur | `comptabilite.md` | pièces | `ventes.csv` | - |
| 2 | developpeur | developpeur | verificateur | aucun | lot 1 | `tableau.py`, `tableau.html` | 1 |

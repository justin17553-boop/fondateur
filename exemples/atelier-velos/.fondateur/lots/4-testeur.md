---
role: testeur
execution: agent
entrees: .fondateur/lots/3-developpeur.md
statut: non-conforme
---
## Périmètre
Contrat d'API, règles R1-R5 et R8, champs, changement d'année, parcours navigateur.
## Données
Inventées, bases temporaires.
## Résultats
Trois constats : Ctrl+C parfois ignoré (grave, C8), bornes de date après minuit, 429 absent du contrat.
## Preuves
53 tests réussis sur trois fuseaux (un test instable, 1/40) ; 5 altérations détectées ; 11 contrôles navigateur. .fondateur/preuves/lot4-testeur-*. Non vérifié : autres navigateurs, vrai téléphone.
## Dépendances
Attend la correction puis le rejeu.
## Corrections
Trois constats transmis au PDG.
Rejeu : D4, D5, D6 réussis, enregistrés au registre ; suite de 60 tests réussie sur 2e73790f5964205e. Le statut ci-dessus est celui du premier passage.

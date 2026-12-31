---
role: verificateur
execution: agent
entrees: notes.md, commandes.csv, offre.md, calculs.md, calculs.py, page.md, annonce.md, .fondateur/00-cadrage.md, .fondateur/02-realisation.md, .fondateur/lots/1 à 3
statut: conforme
---
## Périmètre
Contrôle final des cinq livrables (empreinte 512262c42cda3a5f), critères C1 à C5. Aucun livrable modifié, aucun message aux auteurs. Juridique et fiscal non vérifiés.
## Données
notes.md et commandes.csv (fournis). Recalcul indépendant de calculs.py. Aucune recherche web.
## Résultats
Second passage (b0ad1d9b9c4c00eb) : D1 à D7 rejoués réussis ; C1, C2, C3, C5 réussis, C4 échec (D8, mineur). Troisième passage (537fad3434bc7209) : D8 rejoué réussi, C4 réussi, statut conforme. Les lignes suivantes datent du premier passage.
C1 échec (mineur), C2 échec (mineur), C3, C4, C5 réussis. Défauts graves D1 (page et annonce vendent l'offre jugée perdante), D2 (bascule des clients de boutique non comptée). Mineurs D3 à D7. Détail dans la réponse au PDG.
## Preuves
`python3 -I .fondateur/preuves/4-recalcul.py.txt` : sortie 4-recalcul.log. `python3 -I calculs.py` : sortie 4-calculs-py.log. Chiffres concordants. Non vérifié : port payé aujourd'hui, commandes expédiées, demande réelle, TVA, W9001/W9002 essais.
## Dépendances
Utilisateur : port ou retrait aujourd'hui, commandes expédiées, choix de la formule. PDG : enregistrer les défauts et faire corriger.
## Corrections
D1 à D7 rejoués : réussis. D8 rejoué : réussi.

---
role: analyste
execution: agent
entrees: notes.md, commandes.csv, .fondateur/00-cadrage.md
statut: pret
---
## Périmètre
Rentabilité de l'offre de notes.md (C2, C3, C5). offre.md lu après coup (20 places). Hors périmètre : charges fixes, temps, première année mois par mois (données non fournies).
## Données
notes.md (fourni) ; commandes.csv, juin à novembre 2026 (fourni) : 211 lignes, 208 gardées (1 doublon W4158, 2 essais W9001/W9002). Estimé : envoi 6,70 quel que soit le nombre de sachets, traitement actuel du port (cas A payé / cas B offert), « régulier » = 3 mois sur 6.
## Résultats
calculs.md, calculs.py. Verdict : ne tient pas tel que décrit (marge 2,36 HT par colis ; cas A : 50 nouveaux nécessaires, 72 colis pour 60). Cas B seulement : tient si au moins 5 nouveaux, gain faible. Capacité en deux lectures (60 pour les abonnés, ou commandes actuelles comprises : 22 à 26 restants, maximum 59,04/mois). À 20 places : gain si au plus 6 réguliers (A) ou 16 (B) ; port payé positif dans les cas calculés. À demander aussi : les commandes actuelles sont-elles expédiées et comptées dans les 60 ? À demander à l'utilisateur : ce que paie aujourd'hui la livraison en ligne. Pistes pour offre.md : port payé (25,52 TTC) ou retrait en boutique.
## Preuves
`python3 -I calculs.py` exécuté, sorties reprises dans calculs.md ; assertions des seconds chemins passées (marge tout en TTC ; marges clients par totaux). sha256 inchangés : notes.md 0f51c296…, commandes.csv 6295d21e…
Non vérifié : W9001/W9002 sont bien des essais ; traitement du port ; taux de TVA (pris de notes.md) ; demande réelle pour un abonnement.
## Dépendances
Attend : réponses sur la livraison et la capacité. L'attendent : lot 3 (rédacteur), relecteur.
## Corrections
D2 (relecteur, grave) reçu et vérifié : « nouveau » défini (n'achetait nulle part), bascule boutique chiffrée (-9,17 / -2,58 / -2,47), verdict, sections 3, 5 et 6 corrigés, limites ajoutées (en ligne non réguliers, retrait = cas A, port d'un sachet). D7 reçu : origine F/C/E sous chaque tableau. calculs.py relancé (section 9).

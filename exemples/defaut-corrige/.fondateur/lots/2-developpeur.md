---
role: developpeur
execution: agent
entrees: ventes.csv (lot 1, doublon retiré), .fondateur/lots/1-comptable.md, .fondateur/corrections.md (D2)
statut: pret
---
## Périmètre
Page de lecture seule : `tableau.py` et `tableau.html`. Correction de D2, plus le singulier « 1 pièce » et le nom de client d'un seul long mot à 320 px. `ventes.csv` non modifié.
## Données
`ventes.csv`, lot 1 : montants HT en centimes, positifs, le sens donné par `type`. Les essais de cas limites utilisent des données inventées, dans un dossier temporaire.
## Résultats
`tableau.py` corrigé, `tableau.html` régénéré. Commande : `python3 tableau.py`.
Les avoirs sont retranchés ; un montant négatif s'affiche « -120,50 € » ; un type autre que `facture` ou `avoir` arrête le script avec le numéro de la pièce, sans toucher à la page existante.
Page actuelle : total 2 988,50 € ; Club Nautique 1 352,00 € ; Hôtel Bellevue 1 140,00 € ; Lycée Camus 399,00 € ; Mme Rosalie Quint 97,50 € ; 6 pièces.
Empreinte : 86963786224874d7. Aucun téléchargement.
## Preuves
`python3 tableau.py`, puis `sh .fondateur/preuves/recalcul.sh.txt` : net 2988.50, 6 pièces, mêmes montants par client que la page (la « somme brute 3229.50 » de ce script additionne l'avoir, ce n'est pas un total).
`sh .fondateur/preuves/essai-lot2.sh.txt` : solde client -121,00 + -0,50 + 0,00 donne total -121,00 € ; -50 centimes donne -0,50 € ; -123456705 donne -1 234 567,05 € ; « 1 pièce » ; type `remise` : code 1, page inchangée.
`controle_web.mjs tableau.html` (320, 390, 768, 1440 px, zoom 200 %) : 0 défaut, rapport dans `.fondateur/preuves/lot2-page/`.
Même contrôle à 320 px et zoom 200 % avec un nom de 62 lettres sans espace : 0 défaut, `.fondateur/preuves/lot2-nom-long/`. Les deux captures à 320 px ont été regardées.
`projet.py controle` : 2 contrôles réussis sur 2, avant et après.
Non vérifié : règles axe (paquet absent), navigateurs autres que celui du script, confrontation aux pièces sources (absentes).
## Dépendances
Nouveau contrôle par le vérificateur. `.fondateur/02-realisation.md` porte encore l'ancienne empreinte (à mettre à jour par son auteur).
La confirmation de la facture FV-2026-203 par une personne reste demandée (lot 1).
## Corrections
D2 reçu du vérificateur : constat confirmé, corrigé, réponse enregistrée. Nouveau contrôle à faire.

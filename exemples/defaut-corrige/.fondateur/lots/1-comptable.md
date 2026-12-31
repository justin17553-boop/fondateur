---
role: comptable
execution: agent
entrees: .fondateur/corrections.md (D1), ventes.csv ; pièces sources de novembre absentes du dossier
statut: pret
---
## Périmètre
Factures et avoirs de vente de novembre 2026. Correction de D1 dans `ventes.csv` seulement. `tableau.py` et `tableau.html` (lot 2, D2) n'ont pas été touchés.
## Données
Montants HT en centimes, toujours positifs. La colonne `type` dit `facture` ou `avoir` : un avoir se retranche.
Origine : `ventes.csv` fourni. Aucune pièce source n'est dans le dossier.
## Résultats
`ventes.csv` : six lignes, six numéros distincts (cinq factures, un avoir). Net HT : 2 988,50 € (298850 centimes).
Par client : Club Nautique 1 352,00 € ; Hôtel Bellevue 1 140,00 € ; Lycée Camus 399,00 € ; Mme Rosalie Quint 97,50 €.
Ligne retirée, ancienne ligne 6 du fichier (la ligne 4 est conservée) :
`FV-2026-203;2026-11-12;Lycée Camus;facture;39900`
Le retrait repose sur le fichier, pas sur la pièce : deux lignes identiques à l'octet près (numéro, date, client, type, montant), et un net sans doublon égal aux 2 988,50 € déjà annoncés dans cette note avant correction (somme faite à la main par le même rôle, donc pas une source indépendante).
## Preuves
`sh .fondateur/preuves/recalcul.sh.txt` avant : "doublon FV-2026-203 2", "net dedoublonne 2988.50 (6 pieces); somme brute 3628.50".
Après : aucune ligne "doublon", "net dedoublonne 2988.50 (6 pieces); somme brute 3229.50" (la somme brute additionne l'avoir au lieu de le retrancher, ce n'est pas un total).
Comptage : 6 lignes, 6 numéros distincts.
Empreinte sha256 de `ventes.csv` : avant 236726cc...d4ca, après 61435c92...bca9.
Non vérifié : la confrontation à la facture FV-2026-203 et aux autres pièces (absentes), l'existence d'une pièce manquante dans le fichier, la TVA et le rapprochement bancaire (hors de ce lot, aucune donnée).
## Dépendances
À confirmer par une personne : la facture FV-2026-203 émise n'existe bien qu'en un exemplaire de 399,00 € HT. S'il y a eu deux ventes, il faut retrouver le numéro de la seconde et l'ajouter.
Le lot 2 attend ce fichier : `tableau.html` doit être régénéré par le développeur (D2).
## Corrections
D1 reçu du vérificateur : constat confirmé, doublon retiré, réponse enregistrée. Nouveau contrôle à faire.

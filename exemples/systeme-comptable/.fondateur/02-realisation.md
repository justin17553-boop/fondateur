---
role: pdg
execution: direction
entrees: .fondateur/lots/1-comptable.md, .fondateur/lots/2-developpeur.md, .fondateur/lots/2-casseur.md
statut: pret
candidat: c2cb3699691b48f3
---
## Périmètre
Comptes de novembre 2026 en brouillon, commande mensuelle, tableau de bord, export. Aucune déclaration ni paiement.
## Données
Fournies : pièces, relevé, A-LIRE.md. Dates de TVA : extraits de recherche du lot 1, pages non ouvertes.
## Résultats
comptabilite/ (ouvrir tableau-de-bord.html, a-valider.md, MODE-EMPLOI.md), outils/. Commande : python3 outils/compta_atelier.py --mois 2026-11
## Critères
C1 : chacun des 16 fichiers de pièces a une ligne dans pieces.csv ; les originaux ont la même empreinte à la fin qu'au début.
C2 : le journal est équilibré, chaque écriture cite sa pièce ou le relevé, aucune facture n'y est comptée deux fois.
C3 : les 16 lignes du relevé (dont les deux soldes) sont traitées : 14 mouvements au rapprochement, solde initial + mouvements = 3 180,53 au centime.
C4 : chaque anomalie des pièces et de la banque est listée dans a-valider.md avec pièce, montant et geste à faire.
C5 : le tableau de bord est calculé depuis les fichiers, ses totaux se retrouvent dans le journal, il s'ouvre hors ligne et ne défile pas horizontalement à 360 px.
C6 : un export au format FEC (18 colonnes) est produit à partir d'un journal équilibré, sans date de validation.
C7 : une seule commande reconstruit tout ; la relancer ne change rien ; une entrée illisible ou inattendue est signalée et jamais ignorée en silence.
C8 : rien n'est présenté comme définitif, certifié ou déclaré.
## Preuves
31 tests et compta.py controle (0 défaut) ; défauts rejoués, voir 03-verification.md. Non vérifié : tableur, autres navigateurs que Chromium, Windows, Mac.
## Dépendances
Utilisateur : espèces, déclaration de novembre, comptes d’octobre.
## Corrections
D1 à D17, voir corrections.md

---
role: comptable
execution: agent
entrees: A-LIRE.md, pieces/ (16 fichiers), releve-novembre.csv, .fondateur/00-cadrage.md
statut: pret
---

## Périmètre
Novembre 2026. Livré dans `comptabilite/` : empreintes.txt (pièces, relevé, A-LIRE), pieces.csv, journal.csv, rapprochement.csv, comptes.csv, export-comptable.txt, a-valider.md. Non fait ici : commande unique (C6) et tableau de bord (C4). Les CSV ont été produits par un script temporaire non conservé : la commande est à construire.

## Données
CSV UTF-8, séparateur `;`, virgule décimale, deux décimales, dates AAAA-MM-JJ. Calcul en centimes entiers. Relevé : cp1252, `;`, CRLF, dates JJ/MM/AAAA, milliers avec espace, colonnes Date;Libellé;Débit;Crédit;Solde, lignes SOLDE INITIAL et SOLDE FINAL hors mouvements ; vérifier le solde courant ligne à ligne.

Colonnes :
- pieces.csv `piece;fichier;date;tiers;sens;ht;tva;ttc;statut;remarque` (sens vente|achat ; statut retenue|doublon|hors période|à vérifier ; `fichier` = chemin relatif)
- journal.csv `date;journal;ecriture;piece;compte;libelle;debit;credit`
- rapprochement.csv `date;libelle;montant;piece;statut;remarque` (montant négatif = sortie ; plusieurs pièces `A + B` ; piece vide si sans pièce ; statut rapproché|sans pièce|à vérifier)
- comptes.csv `compte;libelle`

Lecture : ventes = `FACTURE|AVOIR <n>`, `Date : 3 novembre 2026` (mois en lettres), `Client :`, `Total HT / TVA 20 % / Total TTC`. Achats = tiers en 1re ligne, `Facture n°`, `Émise le JJ/MM/AAAA`, `Montant HT / TVA 20 % / Net à payer`.

Signe des avoirs : la pièce `AV-*` imprime des montants positifs ; dans pieces.csv ht, tva, ttc sont négatifs. Au journal, sens inversé (706 et 44571 au débit, 411 au crédit), montants positifs.

Classement :
- Piece : ttc = HT + TVA, jamais le « Net à payer » (écart : remarque et anomalie). TVA écrite gardée si écart de 1 centime avec 20 %.
- Doublon : même tiers et même numéro. Hors période : date hors du mois (pas d'écriture AC ; reste à payer).
- Ventes : 411 / 706 / 44571. Achats : compte par fournisseur / 44566 / 401. Cyclopièces 607, Gommerie du Port 607, Voltéa 6061, SCI des Forges 6132, OutilPro 6063, Papeterie Centrale 6064.
- TVA : 44571 ou 44566 si la pièce est réglée dans le mois, sinon 4458. Le mois du règlement, OD : ventes 4458 vers 44571, achats 4458 vers 44566, écritures séparées citant les factures.
- Banque : FRAIS DE TENUE DE COMPTE : 627 ; ASSURANCES MUTIO : 616 ; REMISE ESPECES : 471 ; tous `sans pièce`, piece `RELEVE-AAAA-MM` au journal. Libellé inconnu : 471. Règlement : 512 contre 411 (entrée) ou 401 (sortie).
- Correspondance banque/pièce : numéro dans le libellé (`FV-2026-112`, `F7719`, `88410`, `2207`, `111 MOINS AVOIR 009` = FV-2026-111 + AV-2026-009) ; sinon tiers et montant exact (SCI DES FORGES, VOLTEA, PAPETERIE).
- Journaux AN, VE, AC, BQ (puis OD), numéros qui se suivent ; ventes et achats triés par date, banque dans l'ordre du relevé.
- AN : 512 / 471 pour 4 120,55, **une seule fois**, au premier mois tenu. En décembre, pas de nouvel AN.

Cas F7719 : rapprochement `à vérifier` (payé 308,80, pièce 298,80) ; écriture BQ de 308,80 au 401. La facture est **payée** : à payer = 0, trop-payé 10,00. `compta.py controle` affiche « F7719 : aucun règlement trouvé », car il ignore les lignes `à vérifier` : le tableau de bord ne doit pas la compter en « à payer ».

Relevé du jugement, que le programme ne peut pas déduire : compte de chaque fournisseur (un nouveau fournisseur : `à vérifier`, pas de compte deviné) ; les ventes toutes en service (706, TVA à l'encaissement) ; 6063 plutôt qu'immobilisation ; 616/627 pour des lignes sans pièce ; lecture de « 111 MOINS AVOIR 009 » ; 88197 à payer ; quel des deux fichiers 2207 garder (celui sans note) ; la note dans le scan ; les mentions manquantes des factures. Les phrases de `remarque` et de a-valider.md sont rédigées à la main.

## Résultats (totaux attendus)
- pieces.csv : 16 lignes = 14 retenues, 1 doublon, 1 hors période
- Ventes nettes : HT 1 406,03 ; TVA 281,21 ; TTC 1 687,24
- Achats retenus : HT 1 471,56 ; TVA 294,30 ; TTC 1 765,86
- Charges sans pièce : 76,20 ; résultat (classes 7 - 6) : -141,73
- TVA : 44571 142,01 ; 44566 294,30 ; 4458 139,20 (ventes) ; crédit 152,29
- Banque : 4 120,55 - 940,02 = 3 180,53 ; 14 mouvements : 10 rapprochés, 1 à vérifier, 3 sans pièce
- À encaisser : 835,20 (FV-113 547,20 ; FV-117 288,00 ; 0 à 30 jours au 30/11)
- À payer : 171,60 (88197, 34 jours au 30/11) ; trop-payé OutilPro 10,00
- Journal : 29 écritures, 72 lignes, débit = crédit = 10 368,95
- Soldes : 401 D 10,00 ; 411 D 835,20 ; 471 C 4 180,55 ; 512 D 3 180,53
- Points à régler : a-valider.md, 14 lignes

## Preuves
- `compta.py controle comptabilite --periode 2026-11 --soldes 4120,55 3180,53 --pieces pieces` : 0 défaut, 9 à revoir (3 sans pièce, OutilPro banque et « sans règlement », 113, 117, 88197, compte 471)
- `compta.py export comptabilite` : 72 lignes, 18 colonnes
- `sha256sum --quiet -c comptabilite/empreintes.txt` : rien à signaler

## Dépendances
Lot 2 (developpeur). Relevé de décembre, bilan d'ouverture, justificatifs manquants. Pages officielles non rouvertes (proxy : connexion refusée).

## Corrections
aucune

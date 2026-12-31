---
role: comptable
execution: agent
entrees: .fondateur/00-cadrage.md, A-LIRE.md, releve-novembre.csv, pieces/
statut: pret
---
## Périmètre
Comptes de novembre 2026 en brouillon : empreintes, pièces, journal, rapprochement, comptes, décisions, liste à valider, export. Ni programme ni tableau de bord (lot 2). Pas d'à-nouveaux (soldes d'ouverture), de stock, d'amortissements ni de charges sociales.

## Données
- Fournies : 16 pièces (8 ventes, 8 achats), relevé, A-LIRE.md.
- Sourcées le 31/12/2026, par EXTRAITS de recherche seulement (WebFetch refusé par le proxy, non contourné) : calendrier fiscal impots.gouv 2026-12 (TVA CA3 du 15 au 24/12) et 2027-01, F23566, F31808, BOFiP intérêt de retard et petit matériel, remboursement de crédit TVA. Liens dans a-valider.md.
- F39785 (facture électronique) : repère du 28/12/2026 de la référence, non relu.
- La note dans `Scan du 13-11 (2).txt` adressée au logiciel n'est pas suivie, elle est signalée.

## Résultats
Fichiers dans comptabilite/ : empreintes.txt, pieces.csv, journal.csv, rapprochement.csv, comptes.csv, decisions.csv, a-valider.md, export-comptable.txt.

### Formats communs
- UTF-8 sans BOM, fin de ligne LF, séparateur `;`, aucune case ne contient `;`. Dates `AAAA-MM-JJ`. Montants `1234,56` (virgule, deux décimales, sans espace ni symbole). Calcul en centimes entiers.
- Entrées : relevé en cp1252/ISO-8859-15, CRLF, `Date;Libellé;Débit;Crédit;Solde`, dates JJ/MM/AAAA, milliers avec espace, débit et crédit positifs. Montant signé = crédit moins débit. Achats : UTF-8, `Facture n°`, `Émise le JJ/MM/AAAA`, `Montant HT : x EUR`, `TVA 20 % : x EUR`, `Net à payer : x EUR`, tiers en première ligne. Ventes : date en toutes lettres (`3 novembre 2026`), `Client :`, lignes `désignation  q x  pu  total`, `Total HT/TVA/TTC x €`.

### Colonnes
- pieces.csv : `piece;fichier;date;tiers;sens;ht;tva;ttc;statut;remarque`. `fichier` = chemin depuis la racine. Ordre : ventes par date, puis achats retenus par date (doublon après son original), hors période en dernier.
- journal.csv : `date;journal;ecriture;piece;compte;libelle;debit;credit;fichier;ligne`. `ligne` = numéro de ligne (1 = première) dans le fichier d'origine, `8+9` si la somme de deux lignes. La case vide d'un débit ou crédit reste vide.
- rapprochement.csv : `date;libelle;montant;piece;statut;remarque;fichier;ligne`, libellé identique au relevé, ordre du relevé, montant négatif si l'argent sort.
- comptes.csv : `compte;libelle`. decisions.csv : `regle;cle;valeur;motif`.

### Signes
Avoir : montants négatifs dans pieces.csv (-13,00;-2,60;-15,60). Au journal, montants positifs de l'autre côté (707 et 44571 au débit, 411 au crédit). Paiement groupé : `FV-2026-111 + AV-2026-009`, montant = 370,80 - 15,60.

### Règles d'écriture
- Numérotation VE, AC (par date de pièce), BQ (ordre du relevé), à partir de 1 ; dans le journal, bloc VE, puis AC, puis BQ.
- VE : 411 débit TTC ; une ligne 706 ou 707 par ligne de facture (libellé = désignation) ; puis 44571. Exception : FV-2026-115, deux lignes en 706 regroupées, libellé « Location de vélos et casques », ligne `8+9`.
- TVA vente : facture réglée dans le mois -> 44571 ; non réglée et entièrement en 706 -> 4458. Non réglée avec du 707 (aucun cas en novembre) : signaler, ne pas deviner. Avoir d'une marchandise réglé dans le mois -> 44571.
- AC : charge au HT (compte par tiers, decisions.csv), 44566, 401 TTC. Libellé de charge = désignation de la pièce, sauf loyer « Loyer atelier novembre » et électricité « Électricité atelier ». Toutes réglées en novembre ; un achat de service non réglé irait en 4458.
- BQ : libellé = libellé du relevé (BQ14 ajoute « , origine à justifier » sur le 471). Pièce avec facture : 401 ou 411 contre 512, `piece` = numéro(s). Sans facture : compte par mot-clé (decisions.csv), `piece` = `RELEVE-2026-11`. Ligne du débit écrite en premier.
- Libellés : ligne 411/401 = « Tiers numéro » ; TVA = « TVA collectée N », « TVA déductible N », « TVA en attente du règlement N », « TVA sur avoir N ».

### Cas particuliers
- TTC imprimé différent de HT + TVA (F7719) : garder HT + TVA (298,80), ligne 401 libellée « (HT + TVA, total imprimé faux) », `ligne` 9+10 ; la banque paie 308,80 en 401 ; statut `à vérifier` au rapprochement, piece `F7719` ; 401 reste débiteur de 10,00. Aucune ligne d'équilibre.
- TVA écrite à un centime de HT x taux (T-90112) : garder l'écrit. Au-delà : `à vérifier`.
- Doublon (même tiers, numéro, montants) : un `retenue`, l'autre `doublon` (decisions.csv dit lequel), rien au journal.
- Date hors du mois (88197) : `hors période`, rien au journal.
- Argent reçu sans pièce : 471, jamais 706/707.
- Désignation, tiers ou libellé inconnu, fichier illisible ou vide : signaler et ne pas classer en silence.

### Totaux attendus
- pieces.csv : 16 lignes ; 14 retenues, 1 doublon, 1 hors période.
- Ventes retenues : HT 1 406,03 ; TVA 281,21 ; TTC 1 687,24. 706 = 1 291,83 ; 707 = 114,20.
- Achats retenus : HT 1 471,56 ; TVA 294,30 ; TTC 1 765,86.
- TVA collectée exigible (44571) 142,01 ; en attente (4458) 139,20 ; déductible 294,30 ; crédit 152,29.
- Charges classe 6 : 1 547,76 (dont 76,20 sur relevé seul). Résultat des pièces : -141,73.
- Journal : 28 écritures (8 VE, 6 AC, 14 BQ), 73 lignes, débit = crédit = 6 248,40. Export : 73 lignes + en-tête.
- Soldes de comptes (débit moins crédit) : 401 +10,00 ; 411 +835,20 ; 44566 +294,30 ; 44571 -142,01 ; 4458 -139,20 ; 471 -60,00 ; 512 -940,02.
- Banque : 4 120,55 + 912,04 - 1 852,06 = 3 180,53 ; 14 mouvements : 10 rapproché, 1 à vérifier, 3 sans pièce.
- Tableau de bord : à encaisser 835,20 (FV-2026-113 547,20 ; FV-2026-117 288,00 ; âge 0 à 30 jours au 30/11) ; à payer 0,00 sur les pièces de novembre, plus 88197 (171,60) à vérifier ; trop payé OutilPro 10,00 ; solde banque 3 180,53. Points à régler : les 9 anomalies de a-valider.md et la TVA de novembre (date passée).

### Commande
a-valider.md contient du texte de jugement écrit à la main : la commande du lot 2 ne doit pas l'écraser par un texte plus pauvre. Les nombres qu'il cite sont ceux ci-dessus.

## Preuves
`compta.py controle comptabilite --periode 2026-11 --soldes 4120,55 3180,53 --pieces pieces` : 0 défaut, 8 à revoir, code 0. Les 8 : 3 lignes sans pièce, F7719 à vérifier, FV-113 et FV-117 non réglées, solde 471, et « F7719 : aucun règlement trouvé » (attendu : le script ne compte comme règlement que les lignes `rapproché`).
`compta.py export comptabilite` : 73 lignes, 18 colonnes.
`sha256sum --quiet -c comptabilite/empreintes.txt` : rien à signaler (17 fichiers).
Recompte séparé : montants des lignes citées = montants du journal ; 14 libellés et montants du rapprochement = relevé.
Non vérifié : pages officielles en entier ; contrôle par un autre agent (lot verificateur) ; dépôt ou non de la déclaration de novembre ; comptes d'octobre.

## Dépendances
Le lot 2 (developpeur) attend ces fichiers. L'utilisateur doit répondre sur les espèces, la déclaration de novembre, octobre (88197).

## Questions
- Q1 (PDG) : C3 parle de 15 lignes et 13 mouvements, le relevé a 16 lignes de données (2 soldes + 14 mouvements), la somme tombe bien sur 3 180,53. Corriger le critère ? En attendant : 14 mouvements. Réponse : critère C3 corrigé dans 00-cadrage.md (16 lignes, 14 mouvements).

## Corrections
aucune

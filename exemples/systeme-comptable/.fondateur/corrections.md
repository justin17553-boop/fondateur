# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C7 : casseur → developpeur
- Constat : outils/calcul.py:572, un achat d'un fournisseur en franchise (« TVA non applicable ») fait planter la commande (TypeError, p.taux vaut None) ; rien n'est écrit, trace Python à l'écran, code 1 (qui veut dire « fait »)
- Preuve : ajouter pieces/achats/f.txt = « Papeterie Centrale / Facture n° 12 / Émise le 10/11/2026 / Affiches / Montant HT : 30,00 EUR / TVA non applicable, art. 293 B du CGI / Net à payer : 30,00 EUR », puis --mois 2026-11 (casseur-essais cas A3)
- Correction proposée : traiter p.taux None comme 0 dans points() (la même garde existe déjà dans remarque()) ; test avec une pièce en franchise ; toute erreur imprévue doit sortir en code 2 avec un message
- Essai 1 (developpeur, efbfb2acb003daf4) : D1 franchise : taux mis à 0 ; toute erreur imprévue sort en code 2 avec un message
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. D1 cas A3 code 0, 15 retenues

## D2, grave, C2 : casseur → developpeur
- Constat : la même facture de vente en deux fichiers est comptée deux fois sans aucun message si le nom du client diffère d'un caractère (ou tout autre client avec le même numéro de facture de vente) ; calcul.py:155-172 compare numéro + tiers exact et renomme « N (tiers) »
- Preuve : copier pieces/ventes/FV-2026-113.txt en « FV-2026-113 copie.txt » avec « Mairie Belorme » au lieu de « Mairie de Belorme » : code 0, 15 retenues, journal 6795,60 au lieu de 6248,40, aucune ligne d'avertissement. Autre client, même numéro FV-2026-112 : compté aussi, sans message
- Correction proposée : pour les ventes, un numéro est unique : deux fichiers avec le même numéro (quel que soit le client) passent « à vérifier » ou « doublon » avec NON COMPTÉ / message, jamais comptés tous deux en silence
- Essai 1 (developpeur, efbfb2acb003daf4) : D2 numéro de vente unique quel que soit le client : même date et montants = doublon avec message, sinon « à vérifier » et NON COMPTÉ ; tiers comparés sans ponctuation ni civilité
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas A1, A2, B1, R7 : comptée une fois avec message, ou NON COMPTÉ code 1 ; journal 6248,40

## D3, grave, C7 : casseur → developpeur
- Constat : une facture d'un mois antérieur au premier mois (ou déjà classée hors période) déposée après la production de novembre n'apparaît nulle part : ni compte, ni message, ni ligne dans pieces.csv de décembre ni de novembre (calcul.py:144, fichier mis dans vus par le recalcul de novembre)
- Preuve : produire 2026-11, ajouter pieces/achats/oct.txt (OutilPro F100 du 15/10/2026, 1080,00) et un relevé de décembre, --mois 2026-12 : code 0, « Pièces : 2 hors période », oct.txt absent de tous les CSV
- Correction proposée : tout fichier de pieces/ qui n'est repris dans aucun pieces.csv produit sur disque doit être cité à l'écran et au tableau de bord du mois demandé
- Essai 1 (developpeur, efbfb2acb003daf4) : D3 tout fichier calculé dans un mois déjà produit mais absent de son pieces.csv est repris et nommé dans le mois demandé (écran, pieces.csv, tableau de bord)
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas B3 et R1 : oct.txt nommé et listé en décembre ; rattacher le compte ; relances sans changement

## D4, grave, C7 : casseur → developpeur
- Constat : la copie d'une pièce de novembre redéposée en décembre est soit ignorée sans un mot, soit bloque tout décembre sans nommer le fichier, selon son nom (tri de calcul.py:151)
- Preuve : après production de novembre, copier gommerie-2207.txt en « zz-gommerie.txt » : --mois 2026-12 code 0, fichier cité nulle part. Copié en « gommerie (copie).txt » : ARRÊT « journal.csv ne correspond plus », fichier non nommé, et le conseil donné (rattacher) ferait compter un doublon
- Correction proposée : l'original reste celui déjà porté dans les fichiers produits ; la copie tardive est signalée par son nom comme doublon dans le mois demandé
- Essai 1 (developpeur, efbfb2acb003daf4) : D4 l'original déjà retenu dans les pieces.csv produits reste l'original ; la copie tardive est signalée par son nom comme doublon, sans bloquer
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas E1 et F1 : les deux noms donnent code 0, copie nommée comme double

## D5, grave, C7 : casseur → developpeur
- Constat : facture de novembre payée en novembre, oubliée puis ajoutée après la production : la conduite conseillée pour un mois déjà remis (« rattacher;...;2026-12 puis relancez --mois 2026-12 ») redonne le même ARRÊT, sans fin (rapprochement.csv de novembre change, compta_atelier.py:120-128). Décembre n'est faisable qu'en réécrivant novembre
- Preuve : retirer pieces/achats/loyer-novembre.txt, produire 2026-11, le remettre, relevé de décembre, --mois 2026-12 : ARRÊT ; ajouter « rattacher;pieces/achats/loyer-novembre.txt;2026-12;x » à decisions.csv, relancer : même ARRÊT (cas B2). La même manœuvre marche si la facture n'était pas payée
- Correction proposée : avec un rattacher, le recalcul du mois ancien doit reproduire ses fichiers d'origine (le paiement reste « sans pièce » en novembre et la facture le solde en décembre), ou le message doit donner une voie qui aboutit ; nommer le fichier en cause dans le message
- Essai 1 (developpeur, efbfb2acb003daf4) : D5 une pièce tardive rattachée plus tard est ignorée par le recalcul du mois déjà produit ; le paiement resté en attente la solde par une écriture OD ; l'arrêt nomme le fichier et la ligne exacte
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas B2, R2, R4, R5 : rattacher aboutit quand le libellé nomme le tiers ; journal de novembre inchangé ; janvier suit. La variante au libellé sans nom est un constat à part

## D6, grave, C7 : casseur → developpeur
- Constat : des originaux sont absents des comptes sans être nommés : (a) facture illisible dont la date lue est après le mois demandé : totalement muet ; (b) facture lisible à l'année fausse (16/11/2027) : seulement « 1 pièce(s) datée(s) après », sans nom, absente de pieces.csv et du tableau de bord (calcul.py:136-148) ; (c) un sous-dossier à la racine (« achats/ », « factures novembre/ ») n'est ni lu ni signalé (compta_atelier.py:138, f.is_file seulement)
- Preuve : cas A5, A5b, A4 : code 0, mêmes totaux, rien ne nomme le fichier
- Correction proposée : lister par leur nom les pièces datées après le mois (et les illisibles quelle que soit la date) ; signaler tout dossier inconnu à la racine
- Essai 1 (developpeur, efbfb2acb003daf4) : D6 pièces illisibles nommées quelle que soit leur date, pièces datées après le mois nommées, dossiers inconnus à la racine signalés
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas A4, A5, A5b : fichiers et dossiers nommés

## D7, mineur, C7 : casseur → developpeur
- Constat : une ligne de decisions.csv qui ne vise aucun fichier (rattacher écrit avec le nom seul, faute de frappe dans statut_fichier) est ignorée sans message ; statut_fichier accepte le nom seul mais rattacher exige le chemin
- Preuve : ajouter « rattacher;cyclopieces-88197.txt;2026-11;x » et « statut_fichier;papeterie-tiket.txt;doublon;x » : code 0, 88197 reste hors période, aucun message
- Correction proposée : signaler toute clé rattacher ou statut_fichier sans fichier correspondant ; accepter le nom seul pour rattacher
- Essai 1 (developpeur, efbfb2acb003daf4) : D7 rattacher, statut_fichier et rapprocher sans cible signalés ; rattacher accepte le nom seul
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas B4 : faute signalée, rattacher au nom seul pris en compte

## D8, mineur : casseur → developpeur
- Constat : calcul.py:255-266, un virement d'un tiers inconnu dont le libellé contient la ville est imputé à la facture de la Mairie de Belorme (411 soldé en partie, TVA basculée), la console ne dit rien
- Preuve : relevé de décembre « VIR CLUB CYCLO DE BELORME;+100,00 » : rapproché à FV-2026-113, statut « à vérifier », OD 16,67 de 4458 vers 44571
- Correction proposée : un montant différent avec pour seul indice un mot du nom ne doit pas être imputé : laisser en 471 et proposer « rapprocher »
- Essai 1 (developpeur, efbfb2acb003daf4) : D8 le nom du tiers seul n'impute plus un montant différent : 471 et proposition rapprocher. Reste : montant exact plus un mot distinctif du nom (ville comprise) est encore imputé
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas C1 : 100,00 laissé en 471 avec proposition rapprocher ; C2 paiement partiel avec numéro toujours reconnu

## D9, mineur : casseur → developpeur
- Constat : un texte de pièce commençant par = ou @ est recopié tel quel dans journal.csv et pieces.csv (formule exécutable à l'ouverture dans un tableur). Le HTML, lui, est bien échappé
- Preuve : désignation « =1+1 » dans un achat : journal.csv porte la case « =1+1 <b>x</b> »
- Correction proposée : préfixer d'une apostrophe les cases de texte commençant par = + - @ (pas les montants)
- Essai 1 (developpeur, efbfb2acb003daf4) : D9 apostrophe devant les textes commençant par = + - @ dans les CSV et l'export, montants inchangés
- Nouveau contrôle 1 (casseur, efbfb2acb003daf4) : réussi. cas C3 : apostrophe devant = et @ dans journal.csv et export ; montants de novembre identiques

## D10, grave, C7 : casseur → developpeur
- Constat : facture payée en novembre, ajoutée en retard et rattachée à décembre, dont le libellé de banque ne nomme pas le fournisseur : elle sort « à payer 744,00 » (risque de payer deux fois), sa TVA 124,00 reste en 4458, sans aucun message ; et la ligne rapprocher qui devrait la solder s'arrête sur « pièce introuvable » (calcul.py apurer exige nom ou numéro dans le libellé ; rapprocher n'est lu qu'au mois du mouvement, où la pièce est écartée)
- Preuve : cas R3 de casseur/rejeu-i.py.txt : dans releve-novembre.csv remplacer « PRLV SCI DES FORGES LOYER 11 » par « PRLV 884512 », produire 2026-11 sans loyer-novembre.txt, le remettre, « rattacher;pieces/achats/loyer-novembre.txt;2026-12;x », --mois 2026-12 : code 0, À payer 744,00 ; ajouter « rapprocher;PRLV 884512;L-2026-11;x » : ARRÊT
- Correction proposée : apurer doit lire la ligne rapprocher (libellé d'un mouvement resté sans pièce) ; à défaut, signaler qu'un mouvement du même montant est resté en attente et donner la ligne à écrire
- Essai 1 (developpeur, b1ee39b0fac74bd9) : D10 la ligne rapprocher solde un mouvement resté sans pièce d'un mois antérieur (plus d'arrêt « pièce introuvable ») ; sans elle, point prioritaire et message « même montant resté sans pièce » avec la ligne à écrire
- Nouveau contrôle 1 (casseur, b1ee39b0fac74bd9) : réussi. cas R3 : sans la ligne, message donnant la ligne à écrire ; avec « rapprocher;PRLV 884512;L-2026-11 », code 0, TVA crédit 124,00

## D11, mineur : casseur → developpeur
- Constat : un virement d'un autre payeur au montant exact d'une facture ouverte, avec le seul mot de la ville en commun, est rapproché et la facture dite encaissée (limite annoncée par le développeur), sans aucun message
- Preuve : cas R6 : relevé de décembre « VIR CLUB CYCLO DE BELORME;+547,20 » : FV-2026-113 « rapproché », TVA 91,20 devenue exigible, code 0
- Correction proposée : ne pas compter le nom de la commune comme indice de tiers, ou marquer « à vérifier » quand un seul mot du nom correspond
- Essai 1 (developpeur, b1ee39b0fac74bd9) : D11 un nom sans numéro n'est plus imputé si la nature du tiers (Mairie, École, Hôtel, Association, Atelier) manque dans le libellé : 471 et proposition rapprocher
- Nouveau contrôle 1 (casseur, b1ee39b0fac74bd9) : réussi. cas R6 : 547,20 laissé « sans pièce » avec message et proposition rapprocher

## D12, grave, C7 : verificateur → developpeur
- Constat : une facture rectificative (nouveau numéro, mêmes montants, libellé « annule et remplace F7719 »), que a-valider.md demande de réclamer à OutilPro, est comptée comme un second achat sans aucun message : charge 249,00 et TVA déductible 49,80 comptées deux fois, et « à payer 298,80 »
- Preuve : sur une copie, ajouter pieces/achats/outilpro-rectif.txt (OutilPro / Facture n° F7802 / Émise le 17/11/2026 / Pour : L'Atelier du Pignon / Facture rectificative, annule et remplace F7719 / Montant HT : 249,00 EUR / TVA 20 % : 49,80 EUR / Net à payer : 298,80 EUR) puis --mois 2026-11 : code 0, 15 retenues, crédit de TVA 202,09 au lieu de 152,29, console muette ; compta.py controle dit pourtant « Doublon ? ». Datée du 02/12 avec --mois 2026-12 : TVA déductible 49,80 de nouveau, tableau « F7802 pas encore payée, payer »
- Correction proposée : reconnaître une rectificative ou « annule et remplace N » (ne pas la compter à côté de N) ; à défaut, ne pas compter en silence un même tiers et même montant à quelques jours ou citant un numéro déjà compté : « à vérifier » ou message avec la ligne decisions.csv à écrire, sans bloquer le loyer mensuel ; dire dans MODE-EMPLOI.md quoi faire d'une facture rectifiée
- Essai 1 (developpeur, 7ac84909a4b622d3) : D12 « annule et remplace N » et « rectificative » reconnus : mêmes montants, non comptée en plus (message et point) ; montants différents, « à vérifier » code 1 ; sans mention, même tiers et même montant à 5 jours au plus, comptée avec message et ligne statut_fichier ; loyer mensuel non concerné ; MODE-EMPLOI complété
- Nouveau contrôle 1 (verificateur, 7ac84909a4b622d3) : réussi. sur copies, empreinte 7ac84909a4b622d3. D12 : rectificative F7802 aux mêmes montants non comptée en plus (novembre crédit 152,29 ; décembre aucune écriture), montants différents « à vérifier » code 1, vente rectificative au même client non comptée en plus, loyer de décembre non signalé ; restes notés en D16. D13 : décembre rappelle 60,00, 7,90 et 68,30, justifie les retire (faute de frappe : D17). D14 : « entre le 15 et le 25 janvier 2027 ». D15 : message d'arrêt donne la voie, FV de 50 + 10 puis rapprocher donne crédit 142,29

## D13, mineur : verificateur → developpeur
- Constat : le tableau de bord de décembre ne reprend pas les points de novembre restés ouverts (60,00 € d'espèces en 471, justificatifs des frais 7,90 et de Mutio 68,30), alors que MODE-EMPLOI.md dit que les points à régler des mois suivants sont dans le tableau de bord et que a-valider.md n'est plus mis à jour
- Preuve : sur une copie, décembre avec loyer, encaissements FV-2026-113 et 117 : « À régler (2) » (OutilPro, 88197), aucune mention des 60,00 € ni du compte d'attente
- Correction proposée : afficher au moins le solde du compte 471 et les mouvements antérieurs encore sans pièce ; ou dire clairement dans MODE-EMPLOI.md que les points de novembre restent à suivre dans a-valider.md
- Essai 1 (developpeur, 7ac84909a4b622d3) : D13 les mouvements sans pièce des mois précédents (471 et justificatifs) sont rappelés au tableau de bord, jusqu'à une ligne justifie
- Nouveau contrôle 1 (verificateur, 7ac84909a4b622d3) : réussi. sur copies, empreinte 7ac84909a4b622d3. D12 : rectificative F7802 aux mêmes montants non comptée en plus (novembre crédit 152,29 ; décembre aucune écriture), montants différents « à vérifier » code 1, vente rectificative au même client non comptée en plus, loyer de décembre non signalé ; restes notés en D16. D13 : décembre rappelle 60,00, 7,90 et 68,30, justifie les retire (faute de frappe : D17). D14 : « entre le 15 et le 25 janvier 2027 ». D15 : message d'arrêt donne la voie, FV de 50 + 10 puis rapprocher donne crédit 142,29

## D14, mineur : verificateur → developpeur
- Constat : outils/tableau_de_bord.py:85, le tableau de décembre annonce un dépôt « entre le 15 et le 24 janvier 2027 » ; a-valider.md dit « du 15 au 25 janvier »
- Preuve : --mois 2026-12 puis lire comptabilite/2026-12/tableau-de-bord.html ; a-valider.md ligne 14
- Correction proposée : une seule formulation, identique dans les deux, « à confirmer dans votre espace »
- Essai 1 (developpeur, 7ac84909a4b622d3) : D14 janvier 2027 annonce « entre le 15 et le 25 », comme a-valider.md
- Nouveau contrôle 1 (verificateur, 7ac84909a4b622d3) : réussi. sur copies, empreinte 7ac84909a4b622d3. D12 : rectificative F7802 aux mêmes montants non comptée en plus (novembre crédit 152,29 ; décembre aucune écriture), montants différents « à vérifier » code 1, vente rectificative au même client non comptée en plus, loyer de décembre non signalé ; restes notés en D16. D13 : décembre rappelle 60,00, 7,90 et 68,30, justifie les retire (faute de frappe : D17). D14 : « entre le 15 et le 25 janvier 2027 ». D15 : message d'arrêt donne la voie, FV de 50 + 10 puis rapprocher donne crédit 142,29

## D15, mineur : verificateur → developpeur
- Constat : ni a-valider.md ni MODE-EMPLOI.md ne disent comment saisir la réponse sur les 60,00 € d'espèces s'il s'agit de ventes ; l'essai naturel compte_banque;REMISE ESPECES;706 est refusé sans indiquer la bonne voie
- Preuve : sur une copie : « ARRÊT ... valeur « 706 » refusée pour compte_banque » ; la voie qui marche (facture FV de 50,00 + 10,00 puis rapprocher;VIR REMISE ESPECES;FV-…) n'est écrite nulle part (crédit 142,29 obtenu)
- Correction proposée : écrire ces deux gestes dans MODE-EMPLOI.md et les nommer dans le message d'arrêt
- Essai 1 (developpeur, 7ac84909a4b622d3) : D15 les deux gestes (facture puis rapprocher) écrits dans MODE-EMPLOI et dans le message d'arrêt ; compte de vente toujours refusé pour compte_banque
- Nouveau contrôle 1 (verificateur, 7ac84909a4b622d3) : réussi. sur copies, empreinte 7ac84909a4b622d3. D12 : rectificative F7802 aux mêmes montants non comptée en plus (novembre crédit 152,29 ; décembre aucune écriture), montants différents « à vérifier » code 1, vente rectificative au même client non comptée en plus, loyer de décembre non signalé ; restes notés en D16. D13 : décembre rappelle 60,00, 7,90 et 68,30, justifie les retire (faute de frappe : D17). D14 : « entre le 15 et le 25 janvier 2027 ». D15 : message d'arrêt donne la voie, FV de 50 + 10 puis rapprocher donne crédit 142,29

## D16, mineur, C7 : verificateur → developpeur
- Constat : une ligne justifie qui ne vise aucun mouvement (faute de frappe dans le libellé) est ignorée sans message, alors que rattacher, statut_fichier et rapprocher sont signalés
- Preuve : sur une copie, ajouter « justifie;LIBELLE FAUX;2026-11;x » et « rapprocher;AUTRE FAUX;FV-2026-113;x », --mois 2026-12 : seul rapprocher est signalé
- Correction proposée : ajouter justifie à la boucle des lignes sans cible (compta_atelier.py, signaler_le_reste)
- Essai 1 (developpeur, 476bcbb7e3434fde) : D16 une ligne justifie sans mouvement correspondant est signalée
- Nouveau contrôle 1 (verificateur, c2cb3699691b48f3) : réussi. sur copies, empreinte c2cb3699691b48f3. D16 : « justifie;LIBELLE FAUX » signalée, une ligne juste retire le rappel. D17 : vente rectificative au client renommé et achat « Facture corrigée, remplace F7719 » non comptés en plus ; montants différents « à vérifier » code 1 ; loyer de décembre non signalé ; novembre reconstruit à l'identique, 31 tests OK

## D17, mineur : verificateur → developpeur
- Constat : une rectificative peut encore être comptée en plus de l'originale : vente dont le nom du client a été corrigé (console seule, message faux « la facture remplacée n'est pas dans les comptes », aucun point au tableau de bord) ; achat « Facture corrigée, remplace F7719 » daté à plus de 5 jours (aucun message)
- Preuve : sur copies, --mois 2026-12 : FV-2026-118 « Commune de Belorme », annule et remplace FV-2026-113, retenue : 547,20 à encaisser deux fois ; achat F7802 du 02/12 avec la seconde formulation : retenue, 298,80 à payer
- Correction proposée : pour une vente, chercher l'originale par son seul numéro (unique) ; si une pièce cite avec « remplace » le numéro d'une facture déjà comptée, la mettre « à vérifier » et l'afficher au tableau de bord
- Essai 1 (developpeur, 476bcbb7e3434fde) : D17 une vente rectificative est rapprochée de l'originale par son seul numéro, même si le nom du client change ; « facture corrigée » et « remplace F… » reconnus n'importe où dans la ligne ; mêmes montants non comptée en plus avec point au tableau de bord, montants différents « à vérifier »
- Nouveau contrôle 1 (verificateur, c2cb3699691b48f3) : réussi. sur copies, empreinte c2cb3699691b48f3. D16 : « justifie;LIBELLE FAUX » signalée, une ligne juste retire le rappel. D17 : vente rectificative au client renommé et achat « Facture corrigée, remplace F7719 » non comptés en plus ; montants différents « à vérifier » code 1 ; loyer de décembre non signalé ; novembre reconstruit à l'identique, 31 tests OK

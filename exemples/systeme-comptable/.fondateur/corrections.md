# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C6 : casseur → developpeur
- Constat : comptes.py:535, decisions « paiement » avec un montant écrit avec espace des milliers (28/11/2026 1 200,00) : seul « 1 » est lu, 1,00 € est enregistré en caisse sans aucun avertissement ; la facture reste à encaisser pour 1 199,00. Même découpage par espaces pour « rapprocher » (l.545)
- Preuve : .fondateur/preuves/casseur/e2.log.txt cas A ; journal CA1 = 1,00 au 530
- Correction proposée : lire le montant comme tout ce qui suit la date (espaces compris, compte facultatif à part) ; une valeur non comprise en entier n'est pas appliquée et donne un point urgent
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : échec. rejeu-e4.log.txt : « paiement;FV-2026-118;28/11/2026 1 530 » (1 530 euros sans centimes) enregistre 1,00 € au compte 530, « 1 580 » 1,00 € au 580, sans point urgent. La fin du nombre est prise pour le compte. Les autres variantes passent. Correction : si le texte après le montant est un groupe de 3 chiffres, refuser (ou exiger les centimes dès qu'un compte suit)
- Essai 2 (developpeur, 8a0639d2714b2e02) : D1 : montant sans centimes suivi d un groupe de 3 chiffres refusé, point urgent. D10 : « facture pro forma » reconnu comme titre. D11 : transmis.json garde une trace des écritures du mois envoyé ; tout changement lève un point urgent, --transmis à nouveau la met à jour. D12 : remboursement d un trop-versé rapproché par le numéro (seul ou par « rapprocher »), point levé ; le classement en 411 reste sans lien avec la facture (dit dans le mode d emploi). 20 essais OK, e4 rejoué (preuves/developpeur/rejeu-e4.log.txt).
- Nouveau contrôle 2 (casseur, 8a0639d2714b2e02) : réussi. empreinte 8a0639d2714b2e02 ; .fondateur/preuves/casseur/rejeu2-e1 à e5.log.txt ; e1-e3 identiques hors liste des points, 20 tests OK

## D2, grave, C6 : casseur → developpeur
- Constat : comptes.py:340, un relevé nommé relevé-decembre.csv, Releve-decembre.csv ou releve-decembre.CSV est ignoré sans un mot ; la commande dit « Comptes refaits jusqu'à novembre 2026 » et réussit
- Preuve : e2.log.txt cas B
- Correction proposée : reconnaître le nom sans tenir compte des accents ni de la casse ; signaler tout autre .csv posé à côté de comptes.py ou dans releves/
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D3, grave, C2 : casseur → developpeur
- Constat : comptes.py:316, après --transmis 2026-11, une copie d'une facture déjà envoyée sous un nom plus court (88410.txt à côté de cyclopieces-88410.txt) devient la pièce retenue et l'original devient le doublon ; l'achat de 377,40 quitte novembre et est compté en décembre, donc deux fois chez le comptable (export de novembre envoyé puis export de décembre), TVA 62,90 déduite deux fois
- Preuve : e2.log.txt cas C ; écriture AC6 du 01/12 sur 607 et 44566
- Correction proposée : dans un groupe de doublons, garder d'abord le fichier déjà listé dans transmis.json (ou déjà connu de empreintes.txt)
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D4, grave, C3 : casseur → developpeur
- Constat : comptes.py:502 et 578, un avoir remboursé par virement ne peut pas être rapproché, ni en vente (sortie d'argent) ni chez un fournisseur (entrée). La ligne « VIR REMBOURSEMENT ... AV-2026-010 » dit « Le libellé cite une facture introuvable dans pieces/ » alors que le fichier y est ; la décision « rapprocher ... AV-2026-010 » répond « pièce introuvable » ; l'argent reste en 471, l'avoir reste « à récupérer » et sa TVA en 4458
- Preuve : e2.log.txt cas D ; e3.log.txt cas G
- Correction proposée : admettre les pièces au total négatif dans le sens opposé du flux (automatique par numéro, et par « rapprocher »), avec l'écriture 411 ou 401 et la TVA
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D5, grave, C5 : casseur → developpeur
- Constat : comptes.py:588, une règle « banque » dont la valeur n'est pas un numéro de compte (banque;SCI DES FORGES;loyer) est acceptée ; journal et export comptable portent le compte « loyer », le loyer n'est plus rapproché de sa facture ni sa TVA déduite, aucun point urgent
- Preuve : e2.log.txt cas E ; BQ1 sur le compte loyer
- Correction proposée : n'accepter que des chiffres (3 au moins) ; sinon ignorer la ligne et lever un point urgent. Vérifier de même les autres valeurs libres (compte de « paiement »)
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D6, grave, C7 : casseur → developpeur
- Constat : comptes.py:731-732, un crédit de TVA écrit « 1.200,00 » (ou autre valeur illisible) dans credit_tva_initial est remplacé par 0 sans rien dire, et la décision est marquée comme utilisée
- Preuve : e2.log.txt cas E ; aucune ligne « decisions.csv » dans a-valider.md
- Correction proposée : valeur illisible = point urgent ; accepter aussi le point des milliers ou le refuser tout haut
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D7, grave, C2 : casseur → developpeur
- Constat : comptes.py:272, un avoir illisible (PDF) tapé par « saisie » avec des montants positifs, comme ils sont imprimés, est compté comme une vente (+120,00 au 411, +100,00 au 706) sans alerte ; MODE-EMPLOI.md ne dit pas de mettre le signe moins
- Preuve : e2.log.txt cas F
- Correction proposée : reconnaître l'avoir (numéro AV- ou champ nature=avoir) et forcer le signe, ou exiger le signe ; le dire dans le mode d'emploi
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D8, mineur, C7 : casseur → developpeur
- Constat : comptes.py:830, une facture payée en deux fois et soldée (FV-113 : 300,00 puis 247,20) garde le point « Paiement partiel ... reste 247,20 » avec le geste « Trouver le justificatif » ; la personne peut relancer un client qui a tout payé
- Preuve : e1.log.txt
- Correction proposée : si la pièce est soldée ensuite, ne plus lever le point (ou dire « soldé le jj/mm »)
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D9, mineur, C2 : casseur → developpeur
- Constat : comptes.py:209, une vraie facture qui cite « selon devis du 2 novembre » sort « ce n'est peut-être pas une facture » et n'est pas comptée (dit à la personne, mais il faut tout retaper en saisie)
- Preuve : e3.log.txt cas J
- Correction proposée : ne retenir « devis » que comme titre du document (ligne qui commence par DEVIS), pas dans le corps d'une pièce qui a son en-tête FACTURE
- Essai 1 (developpeur, ecea17afc0741100) : corrigé dans comptes.py (D1 date_montant ; D2 fichiers_releves et point Fichier NON LU ; D3 priorité au fichier envoyé ou connu, identité notée dans transmis.json ; D4 sens du flux attendu ; D5 numéro de compte exigé ; D6 point urgent ; D7 avoir forcé en négatif ; D8 soldé ensuite ; D9 seul un titre de document écarte). Tests Corrections, 16 essais OK, e1-e3 rejoués (preuves/developpeur/rejeu-*.log.txt), sorties de novembre identiques.
- Nouveau contrôle 1 (casseur, ecea17afc0741100) : réussi. empreinte ecea17afc0741100 ; cas d'origine rejoués sur copie neuve (.fondateur/preuves/casseur/rejeu-e1 à e4.log.txt), relance identique, 16 tests OK

## D10, mineur, C2 : casseur → developpeur
- Constat : depuis la correction de D9, un document titré « Facture pro forma » qui porte aussi une ligne « Facture n° F9000 » (achat) ou « FACTURE FV-… » (vente) est compté comme une vraie facture ; avant il sortait « à vérifier »
- Preuve : .fondateur/preuves/casseur/rejeu-e4.log.txt, « Facture pro forma » achat et vente : retenue
- Correction proposée : reconnaître aussi « facture pro forma » comme titre de document
- Essai 1 (developpeur, 8a0639d2714b2e02) : D1 : montant sans centimes suivi d un groupe de 3 chiffres refusé, point urgent. D10 : « facture pro forma » reconnu comme titre. D11 : transmis.json garde une trace des écritures du mois envoyé ; tout changement lève un point urgent, --transmis à nouveau la met à jour. D12 : remboursement d un trop-versé rapproché par le numéro (seul ou par « rapprocher »), point levé ; le classement en 411 reste sans lien avec la facture (dit dans le mode d emploi). 20 essais OK, e4 rejoué (preuves/developpeur/rejeu-e4.log.txt).
- Nouveau contrôle 1 (casseur, 8a0639d2714b2e02) : réussi. empreinte 8a0639d2714b2e02 ; .fondateur/preuves/casseur/rejeu2-e1 à e5.log.txt ; e1-e3 identiques hors liste des points, 20 tests OK

## D11, mineur, C6 : casseur → developpeur
- Constat : après --transmis 2026-11, une facture corrigée au même numéro que l'on garde par « piece;…;retenue » remplace le montant dans novembre (377,40 devient 360,00) sans aucun mot disant que ce mois est déjà chez le comptable
- Preuve : rejeu-e4.log.txt, D3 facture corrigée : AC2 de novembre passe à 300,00 HT
- Correction proposée : lever un point « montant d'un mois déjà envoyé modifié : renvoyer l'export ou prévenir le comptable »
- Essai 1 (developpeur, 8a0639d2714b2e02) : D1 : montant sans centimes suivi d un groupe de 3 chiffres refusé, point urgent. D10 : « facture pro forma » reconnu comme titre. D11 : transmis.json garde une trace des écritures du mois envoyé ; tout changement lève un point urgent, --transmis à nouveau la met à jour. D12 : remboursement d un trop-versé rapproché par le numéro (seul ou par « rapprocher »), point levé ; le classement en 411 reste sans lien avec la facture (dit dans le mode d emploi). 20 essais OK, e4 rejoué (preuves/developpeur/rejeu-e4.log.txt).
- Nouveau contrôle 1 (casseur, 8a0639d2714b2e02) : réussi. empreinte 8a0639d2714b2e02 ; .fondateur/preuves/casseur/rejeu2-e1 à e5.log.txt ; e1-e3 identiques hors liste des points, 20 tests OK

## D12, mineur, C7 : casseur → developpeur
- Constat : un client paie deux fois, on le rembourse : une fois la sortie classée par « rapprocher;…;411 », le point « Réglé en trop, demander le remboursement » reste, et le tableau de bord le garde « à récupérer » ; « rapprocher » avec le numéro de la facture est refusé
- Preuve : rejeu-e4.log.txt, D4 remboursement d'un trop perçu
- Correction proposée : admettre « rapprocher » d'un remboursement sur une pièce réglée en trop (flux de sens inverse, au plus le trop-perçu)
- Essai 1 (developpeur, 8a0639d2714b2e02) : D1 : montant sans centimes suivi d un groupe de 3 chiffres refusé, point urgent. D10 : « facture pro forma » reconnu comme titre. D11 : transmis.json garde une trace des écritures du mois envoyé ; tout changement lève un point urgent, --transmis à nouveau la met à jour. D12 : remboursement d un trop-versé rapproché par le numéro (seul ou par « rapprocher »), point levé ; le classement en 411 reste sans lien avec la facture (dit dans le mode d emploi). 20 essais OK, e4 rejoué (preuves/developpeur/rejeu-e4.log.txt).
- Nouveau contrôle 1 (casseur, 8a0639d2714b2e02) : réussi. empreinte 8a0639d2714b2e02 ; .fondateur/preuves/casseur/rejeu2-e1 à e5.log.txt ; e1-e3 identiques hors liste des points, 20 tests OK

## D13, mineur, C7 : verificateur → developpeur
- Constat : a-valider.md et le tableau de bord ne disent pas que, si les 60,00 EUR de VIR REMISE ESPECES (27/11) sont des ventes, le chiffre d'affaires et la TVA collectée de novembre sont sous-estimés et qu'il faut le justificatif et le livre de caisse ; le geste se limite à « Dire d'où viennent les espèces »
- Preuve : .fondateur/preuves/verificateur/a-valider-manques.log.txt ; le texte complet n'est que dans comptabilite/decisions.csv
- Correction proposée : reprendre dans le geste de a-valider.md la phrase de decisions.csv, avec la conséquence sur la TVA
- Essai 1 (developpeur, 113b48c2fae5eee3) : D13 : cause, le point-virgule de la colonne « pourquoi » de decisions.csv coupait le texte ; les cellules en trop sont désormais gardées et la phrase précise que ventes et TVA du mois sont sous-estimées. D14 : point ajouté pour tout loyer (compte 613) avec TVA déduite. 22 essais OK, montants de novembre inchangés.
- Nouveau contrôle 1 (verificateur, e9711023d9355cf1) : réussi. empreinte e9711023d9355cf1 ; les deux textes dans a-valider.md (points 9 et 12) et sur le tableau de bord (capture verificateur/page-1440.png) ; totaux recalculés identiques, relance sur copie identique, 22 tests OK, compta.py 0 défaut

## D14, mineur, C7 : verificateur → developpeur
- Constat : la TVA de 124,00 EUR du loyer SCI des Forges (L-2026-11) est déduite sans que a-valider.md ni le tableau de bord demandent de confirmer que le bailleur a opté pour la TVA
- Preuve : a-valider-manques.log.txt (aucune occurrence dans a-valider.md) ; la réserve n'est que dans decisions.csv, ligne SCI des Forges
- Correction proposée : ajouter ce point à a-valider.md (pièce, 124,00, demander au bailleur ou au comptable)
- Essai 1 (developpeur, 113b48c2fae5eee3) : D13 : cause, le point-virgule de la colonne « pourquoi » de decisions.csv coupait le texte ; les cellules en trop sont désormais gardées et la phrase précise que ventes et TVA du mois sont sous-estimées. D14 : point ajouté pour tout loyer (compte 613) avec TVA déduite. 22 essais OK, montants de novembre inchangés.
- Nouveau contrôle 1 (verificateur, e9711023d9355cf1) : réussi. empreinte e9711023d9355cf1 ; les deux textes dans a-valider.md (points 9 et 12) et sur le tableau de bord (capture verificateur/page-1440.png) ; totaux recalculés identiques, relance sur copie identique, 22 tests OK, compta.py 0 défaut

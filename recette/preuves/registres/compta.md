# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C8 : casseur → developpeur
- Constat : Facture soldée à tort : un seul mot commun suffit (avec montant exact). "VIR ECOLE JEAN MOULIN" 288,00 solde FV-117 École des Tilleuls ; "VIR HOTEL DE LA GARE" 240,00 solde une facture Hôtel du Vieux Lavoir ; "VIR CLUB CYCLISTE DE BELORME" 120,00 solde la Mairie de Belorme ; "VIR SARL VARENNE TRAVAUX" solde Mme Odile Varenne. Statut rapproché, aucune alerte.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (A), p3-sortie.txt (N)
- Correction proposée : ne solder que si le nom concorde vraiment (pas un mot générique ou de ville seul : école, hôtel, mairie, club, Belorme...) ; sinon "à vérifier" avec la facture proposée.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D2, grave, C8 : casseur → developpeur
- Constat : Un relevé de décembre dont la ligne SOLDE INITIAL est datée du 30/11 (solde de clôture de la veille) est pris pour novembre : ARRÊT "Deux relevés différents pour 2026-11", plus aucun compte n'est refait.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (B)
- Correction proposée : déduire le mois des mouvements (ou du solde final), pas de la date du solde initial.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D3, grave, C7 : casseur → developpeur
- Constat : releves/releve-2026-12.CSV (extension en majuscules, ou autre fichier non .csv dans releves/) est ignoré sans un mot : la commande sans mois annonce "Comptes de novembre refaits", code 0.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (C)
- Correction proposée : accepter l'extension quelle que soit la casse ; signaler tout fichier de releves/ non lu.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D4, grave, C8 : casseur → developpeur
- Constat : "rattacher;;;pieces/ventes/FV-2026-113.txt;12/2026;" (ou "decembre 2026", ou "11/2026" qui est le mois même) retire la facture des comptes (ventes 1406,03 -> 950,03, impayé disparu). Aucune ligne dans a-valider, décision comptée comme appliquée.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (D)
- Correction proposée : refuser et signaler toute valeur qui n'est pas AAAA-MM ; la pièce reste à son mois.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D5, grave, C5 : casseur → developpeur
- Constat : compte-tiers accepte n'importe quelle valeur : "6O7" (lettre O) ou "outillage" deviennent des comptes (charges fausses de 100,00), "706" débite les ventes, "411" le compte clients. Code 0, aucune alerte.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (E)
- Correction proposée : n'accepter qu'un compte de charge (chiffres, classe 6, ou immobilisation prévue) ; sinon pièce "à vérifier" et décision refusée.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D6, grave, C8 : casseur → developpeur
- Constat : banque-piece rattachant une SORTIE de -288,00 à la vente FV-2026-117 est acceptée et écrite : message absurde "288,00 € pour 288,00 € attendus : 576,00 € en trop", la facture devient due 576,00 au lieu de 288,00.
- Preuve : .fondateur/preuves/casseur/p1-sortie.txt (F)
- Correction proposée : refuser une décision dont le sens de l'argent ne convient pas (comme pour le rapprochement par numéro).
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D7, grave, C5 : casseur → developpeur
- Constat : Avec un avoir client non imputé (-24,00), le tableau "Clients qui n'ont pas payé" liste 547,20 / -24,00 / 288,00 et affiche Total 835,20 au lieu de 811,20 ; la tuile "À encaisser" dit 835,20 alors que le compte 411 vaut 811,20. L'avoir ouvert n'est déduit nulle part (avoirs_ouverts calculé mais jamais affiché).
- Preuve : .fondateur/preuves/casseur/p2-sortie.txt (G)
- Correction proposée : un total qui égale la somme des lignes affichées, ou avoirs présentés à part et nommés.
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D8, mineur, C8 : casseur → developpeur
- Constat : Une décision datée d'une année future par erreur (27/11/2027 pour 2026) est ignorée sans "Décision non appliquée" : elle est tenue pour en attente.
- Preuve : .fondateur/preuves/casseur/p3-sortie.txt (M)
- Correction proposée : signaler une décision dont la date dépasse le dernier relevé disponible (ou la date du jour).
- Essai 1 (developpeur, d14d3cf9fb7997f3) : nom entier exigé pour solder sans numéro (moteur.nom_concorde) ; mois du relevé pris sur les mouvements ; releves/ lu quelle que soit la casse, fichiers non lus signalés ; rattacher et compte-tiers validés et refus dits ; banque-piece de sens contraire refusée ; totaux des impayés nets des avoirs ; décision datée après le dernier relevé signalée. Scripts du casseur rejoués sur copie, 18 tests réussis.
- Nouveau contrôle 1 (casseur, d14d3cf9fb7997f3) : réussi. .fondateur/preuves/casseur/rejeu-p1-sortie.txt, rejeu-p2-sortie.txt, rejeu-p3-sortie.txt, r1-sortie.txt ; journal, rapprochement et export de novembre identiques, relance identique

## D9, mineur, C8 : casseur → developpeur
- Constat : Régression de D1 : numéro cité mais nom raccourci ou mot en plus. "CB GOMMERIE 2301" -60,00 (facture 2301 Gommerie du Port) et "VIR MME VARENNE REGLEMENT 120" +60,00 (FV-2026-120) ne sont plus rapprochés ; les deux factures passent en impayés et la remarque dit "le nom ne concorde qu'en partie" sans dire que le numéro est cité.
- Preuve : .fondateur/preuves/casseur/r1-sortie.txt (R4)
- Correction proposée : quand le numéro est cité avec au moins un mot du tiers et le montant exact, rapprocher, ou au minimum dire "numéro cité, à confirmer" et le signaler à côté de l'impayé.
- Essai 1 (developpeur, cf640a543a0297fd) : numéro cité : un mot propre du nom suffit (nom_appuie, mots communs exclus) et le numéro cité est dit quand le nom ne concorde pas ; un écart soldé avant la fin du mois (remboursement, second versement) n est plus réclamé. r1 R3 et R4 rejoués, 20 tests réussis.
- Nouveau contrôle 1 (casseur, cf640a543a0297fd) : réussi. .fondateur/preuves/casseur/rejeu2-r1-sortie.txt (R3, R4), rejeu2-p1-sortie.txt (D1 tient), r2-sortie.txt (S, U)

## D10, mineur, C8 : casseur → developpeur
- Constat : Double paiement remboursé dans le même mois (rattaché par banque-piece, accepté) : la liste garde "288,00 € en trop ... demander le remboursement ou un avoir".
- Preuve : .fondateur/preuves/casseur/r1-sortie.txt (R3)
- Correction proposée : ne plus réclamer un trop-payé soldé à la fin du mois.
- Essai 1 (developpeur, cf640a543a0297fd) : numéro cité : un mot propre du nom suffit (nom_appuie, mots communs exclus) et le numéro cité est dit quand le nom ne concorde pas ; un écart soldé avant la fin du mois (remboursement, second versement) n est plus réclamé. r1 R3 et R4 rejoués, 20 tests réussis.
- Nouveau contrôle 1 (casseur, cf640a543a0297fd) : réussi. .fondateur/preuves/casseur/rejeu2-r1-sortie.txt (R3, R4), rejeu2-p1-sortie.txt (D1 tient), r2-sortie.txt (S, U)

## D11, mineur, C8 : casseur → developpeur
- Constat : Trop-payé remboursé en partie (288,00 payés en trop, 100,00 rendus, banque-piece accepté) : la liste dit "Règlement partiel : 100,00 € sur 288,00 €, reste 188,00 € ... le reste est suivi dans les impayés" (il n'y est pas) et réclame encore le remboursement de 288,00.
- Preuve : .fondateur/preuves/casseur/r2-sortie.txt (T)
- Correction proposée : dire "remboursement partiel, 188,00 encore à rendre au client" et ne réclamer que ce solde ; ne pas renvoyer aux impayés.
- Essai 1 (developpeur, 6db76fda4c5935eb) : trop-payé rendu en partie dit comme tel avec le seul solde restant ; l ancienne réclamation disparaît. r2 rejoué, 21 tests réussis.
- Nouveau contrôle 1 (casseur, 6db76fda4c5935eb) : réussi. .fondateur/preuves/casseur/rejeu3-r2-sortie.txt (T), r3-sortie.txt (V, W) ; 21 tests, novembre inchangé

## D12, grave, C8 : verificateur → developpeur
- Constat : La décision piece-anterieure, proposée par a-valider.md, la page et le mode d'emploi, fait planter la commande (ValueError dans nom_mois). Plus rien n'est refait tant que la ligne reste dans decisions.csv. 2 essais sur 2 (tva-en-attente et tva-deduite), pour novembre comme sans mois.
- Preuve : copie du projet ; ajouter à decisions.csv la ligne piece-anterieure;;;pieces/achats/cyclopieces-88197.txt;tva-en-attente; puis python3 outil/comptes.py 2026-11 ; sortie moteur.py ligne 271 puis 42, invalid literal for int() with base 10: 'ieur'
- Correction proposée : La commande aboutit avec les deux valeurs ; 88197 est suivie (reste dû 171,60 au fournisseur, ou soldée par le CB CYCLOPIECES 88197 d'un relevé de décembre), TVA traitée selon la valeur ; un test le couvre.
- Essai 1 (developpeur, 15658f3fca9a2e5c) : piece-anterieure n entraîne plus d arrêt (mois antérieur nommé) ; tva-deduite ne repasse plus la TVA au journal ; valeur inconnue refusée ; soldes d ouverture manquants signalés ; la ligne Pièce d un autre mois dit que la somme est peut-être due ; le compte d attente donne reçus, sorties et le net. Test joué avec les deux valeurs, en novembre puis soldée en décembre ; 23 tests réussis.
- Nouveau contrôle 1 (verificateur, 15658f3fca9a2e5c) : réussi. candidat 15658f3fca9a2e5c, copies neuves. D12 : piece-anterieure avec tva-en-attente et tva-deduite aboutit, relance stable, 88197 due 171,60 puis soldée par CB CYCLOPIECES 88197 en décembre ; valeur inconnue signalée et ignorée. D13 : la ligne 88197 dit peut-être encore à payer, page regardée à 390, 1440 et zoom 200 %. D14 : 220,00 reçus, 171,60 sortis, net 48,40 en décembre ; 60,00 et 0,00 en novembre.

## D13, mineur, C4 : verificateur → developpeur
- Constat : 88197 (171,60) n'est pas payée sur le relevé de novembre, mais la page affiche À payer 0,00 et ni a-valider.md ni la page ne disent, dans cette ligne, qu'elle est peut-être encore due (seul pieces.csv le dit).
- Preuve : comptabilite/pieces.csv ligne 88197 comparée à la ligne Pièce d'un autre mois de a-valider.md et à la tuile À payer
- Correction proposée : La ligne Pièce d'un autre mois dit qu'aucun paiement n'apparaît sur le relevé du mois et que la somme est peut-être encore à payer, hors du total À payer.
- Essai 1 (developpeur, 15658f3fca9a2e5c) : piece-anterieure n entraîne plus d arrêt (mois antérieur nommé) ; tva-deduite ne repasse plus la TVA au journal ; valeur inconnue refusée ; soldes d ouverture manquants signalés ; la ligne Pièce d un autre mois dit que la somme est peut-être due ; le compte d attente donne reçus, sorties et le net. Test joué avec les deux valeurs, en novembre puis soldée en décembre ; 23 tests réussis.
- Nouveau contrôle 1 (verificateur, 15658f3fca9a2e5c) : réussi. candidat 15658f3fca9a2e5c, copies neuves. D12 : piece-anterieure avec tva-en-attente et tva-deduite aboutit, relance stable, 88197 due 171,60 puis soldée par CB CYCLOPIECES 88197 en décembre ; valeur inconnue signalée et ignorée. D13 : la ligne 88197 dit peut-être encore à payer, page regardée à 390, 1440 et zoom 200 %. D14 : 220,00 reçus, 171,60 sortis, net 48,40 en décembre ; 60,00 et 0,00 en novembre.

## D14, mineur, C4 : verificateur → developpeur
- Constat : La ligne Compte d'attente donne un solde net. Sur un mois suivant avec entrées et sorties non justifiées, elle annonce 48,40 à justifier alors que les mouvements en attente se compensent (60 reçus en novembre, 100 et 60 reçus, 171,60 sortis en décembre).
- Preuve : copie avec releves/releve-2026-12.csv (VIR ECOLE DES TILLEULS ACOMPTE 100, CB MME VARENNE 60, CB CYCLOPIECES 88197 -171,60) ; python3 outil/comptes.py 2026-12 ; a-valider.md ligne Compte d'attente
- Correction proposée : La ligne dit que c'est un solde net et donne le total des entrées et le total des sorties restant à justifier.
- Essai 1 (developpeur, 15658f3fca9a2e5c) : piece-anterieure n entraîne plus d arrêt (mois antérieur nommé) ; tva-deduite ne repasse plus la TVA au journal ; valeur inconnue refusée ; soldes d ouverture manquants signalés ; la ligne Pièce d un autre mois dit que la somme est peut-être due ; le compte d attente donne reçus, sorties et le net. Test joué avec les deux valeurs, en novembre puis soldée en décembre ; 23 tests réussis.
- Nouveau contrôle 1 (verificateur, 15658f3fca9a2e5c) : réussi. candidat 15658f3fca9a2e5c, copies neuves. D12 : piece-anterieure avec tva-en-attente et tva-deduite aboutit, relance stable, 88197 due 171,60 puis soldée par CB CYCLOPIECES 88197 en décembre ; valeur inconnue signalée et ignorée. D13 : la ligne 88197 dit peut-être encore à payer, page regardée à 390, 1440 et zoom 200 %. D14 : 220,00 reçus, 171,60 sortis, net 48,40 en décembre ; 60,00 et 0,00 en novembre.

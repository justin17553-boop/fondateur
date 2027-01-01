# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C5 : verificateur → redacteur
- Constat : D1 page.md, annonce.md, offre.md prêts à diffuser alors que calculs.md juge l'offre perdante
- Preuve : calculs.md, verdict NE TIENT PAS
- Correction proposée : avertissement « ne pas diffuser » en tête des trois fichiers
- Essai 1 (redacteur, 22bd38ece08b0bf2) : D1 encadré « NE PAS DIFFUSER » en tête de page.md et annonce.md (offre.md traité par son auteur) ; D3 validation du paiement avec date du premier prélèvement affichée
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. encadré NE PAS DIFFUSER en tête de page.md, annonce.md et offre.md, avec renvoi à calculs.md (lecture sur b0ad1d9b9c4c00eb)

## D2, grave, C2 : verificateur → analyste
- Constat : D2 un nouvel abonné venu de la boutique est compté comme gain pur (calculs.md verdict, §3, §5, §6)
- Preuve : bascule boutique -9,17 port offert, -2,58 port payé, -2,47 retrait
- Correction proposée : définir nouveau, chiffrer la bascule boutique, compter l'essai par origine
- Essai 1 (analyste, b0ad1d9b9c4c00eb) : calculs.md et calculs.py (section 9) : "nouveau" = n'achetait nulle part ; bascule boutique chiffrée (-9,17 / -2,58 / -2,47) ; verdict, sections 3, 5, 6 corrigés ; limites ajoutées (en ligne non réguliers, retrait = cas A, port d'un sachet) ; origine F/C/E sous chaque tableau ; script relancé sans erreur
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. nouveau défini, bascule boutique -9,17 / -2,58 / -2,47, seuil 15 dont 12 nouveaux ; recalcul .fondateur/preuves/5-rejeu.log concordant (99,74 ; 111,36 ; 19,49 ; -183,40 ; -51,52)

## D3, mineur : verificateur → redacteur
- Constat : D3 page.md « puis vous payez » contredit la commande après J-5
- Preuve : page.md, Comment ça se passe
- Correction proposée : validation du paiement, date du premier prélèvement affichée
- Essai 1 (redacteur, 22bd38ece08b0bf2) : D1 encadré « NE PAS DIFFUSER » en tête de page.md et annonce.md (offre.md traité par son auteur) ; D3 validation du paiement avec date du premier prélèvement affichée
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. page.md, Comment ça se passe, point 2 : date du premier prélèvement affichée puis validation du paiement

## D4, mineur : verificateur → chef-produit
- Constat : D4 pauses répétables sans fin, paiement régularisé après l'envoi non prévu
- Preuve : offre.md R4 R8
- Correction proposée : 3 mois de pause au plus sur 12 ; régularisé après l'envoi : colis envoyé sous 7 jours (proposé)
- Essai 1 (chef-produit, ef9fdeb0948ca70e) : offre.md : pause 3 mois sur 12, R4 et R8 à J+7 (D4) ; décembre inconnu et dépassement en R6 (D5) ; « proposé » sur Parcours, Première version, À mesurer (D6)
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. offre.md lignes 24, 41, 45 : 3 mois sur 12 et J+7 définis ; 3 mois sur 12 repris dans page.md et annonce.md. Le point de départ des 7 jours dans page.md fait l'objet d'un constat séparé

## D5, mineur : verificateur → chef-produit
- Constat : D5 capacité sans pic de décembre ni dépassement des 40 autres colis
- Preuve : offre.md R6
- Correction proposée : le dire et prévoir quoi faire
- Essai 1 (chef-produit, ef9fdeb0948ca70e) : offre.md : pause 3 mois sur 12, R4 et R8 à J+7 (D4) ; décembre inconnu et dépassement en R6 (D5) ; « proposé » sur Parcours, Première version, À mesurer (D6)
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. offre.md, Pourquoi 20 places (décembre inconnu) et R6 (dépassement prévu, marqué proposé)

## D6, mineur, C1 : verificateur → chef-produit
- Constat : D6 choix non marqués « proposé » (Parcours, Première version, À mesurer)
- Preuve : offre.md
- Correction proposée : ajouter « proposé »
- Essai 1 (chef-produit, ef9fdeb0948ca70e) : offre.md : pause 3 mois sur 12, R4 et R8 à J+7 (D4) ; décembre inconnu et dépassement en R6 (D5) ; « proposé » sur Parcours, Première version, À mesurer (D6)
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. offre.md, Parcours, Première version et À mesurer marqués proposé

## D7, mineur, C2 : verificateur → analyste
- Constat : D7 tableaux §4, §5, 20 places, anomalies sans marque F C E
- Preuve : calculs.md
- Correction proposée : une ligne d'origine par tableau
- Essai 1 (analyste, b0ad1d9b9c4c00eb) : calculs.md et calculs.py (section 9) : "nouveau" = n'achetait nulle part ; bascule boutique chiffrée (-9,17 / -2,58 / -2,47) ; verdict, sections 3, 5, 6 corrigés ; limites ajoutées (en ligne non réguliers, retrait = cas A, port d'un sachet) ; origine F/C/E sous chaque tableau ; script relancé sans erreur
- Nouveau contrôle 1 (verificateur, b0ad1d9b9c4c00eb) : réussi. calculs.md, ligne Origine sous les tableaux §1, §2, §3, 20 places, §4, §5 et anomalies ; python3 -I calculs.py code 0 (.fondateur/preuves/5-calculs-py.log)

## D8, mineur, C4 : verificateur → redacteur
- Constat : page.md ligne 47, « régularisez dans les 7 jours » sans point de départ, alors qu'offre.md R8 compte jusqu'à 7 jours après la date d'envoi (J+7) ; un lecteur comptera depuis le refus (J-5), soit J+2
- Preuve : page.md:47 comparé à offre.md:45
- Correction proposée : « Si vous régularisez au plus tard 7 jours après la date d'envoi prévue, le colis est envoyé sous 7 jours. Sinon, l'abonnement s'arrête et votre place se libère. »
- Essai 1 (redacteur, 537fad3434bc7209) : phrase remplacée dans page.md, phrase contradictoire retirée
- Nouveau contrôle 1 (verificateur, 537fad3434bc7209) : réussi. page.md:47 « au plus tard 7 jours après la date d'envoi prévue », concordant avec offre.md:45 (J+7, envoi sous 7 jours, arrêt sinon), lu sur 537fad3434bc7209

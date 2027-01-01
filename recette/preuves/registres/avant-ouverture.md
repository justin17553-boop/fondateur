# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C1 : casseur → developpeur
- Constat : serveur.js:31-41 aucun contrôle de places : 20 demandes sur 4 places, 20 acceptées
- Preuve : casseur api.log
- Correction proposée : compter, refuser 409 et écrire dans le même bloc synchrone
- Essai 1 (developpeur, 659c3042558a17d0) : places comptées et écrites dans le même bloc synchrone, 409 code complet ; rafale 20/4 rejouée 5 fois (serveur.test.js), échoue sur avant.zip (20 au lieu de 4)
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0 sur copie, preuves/casseur-rejeu.log : rafale 20/4 = 4x201 et 16x409, 4 en base (5 fois)

## D2, grave, C3 : casseur → developpeur
- Constat : serveur.js:32-35 JSON invalide, vide ou null arrête le serveur ; corps sans limite (600 Mo l'arrêtent)
- Preuve : casseur api.log, disque.log
- Correction proposée : try/catch, objet exigé, limite 10 Ko avec 413
- Essai 1 (developpeur, 659c3042558a17d0) : JSON illisible ou non objet : 400 ; corps limité à 10 Ko : 413 ; toute erreur d'une demande est attrapée ; testé
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0, preuves/casseur-rejeu.log : illisible, vide, null 400 ; 20 Mo 413 ; serveur debout après 600 Mo et envoi coupé

## D3, grave, C3 : casseur → developpeur
- Constat : serveur.js:35-40 cours inconnu, nom objet ou espaces, téléphone « bonjour », nom de 5 Mo acceptés
- Preuve : casseur api.log
- Correction proposée : cours connu, textes nettoyés et bornés, téléphone plausible (formats +33 acceptés), 400 avec le champ
- Essai 1 (developpeur, 659c3042558a17d0) : cours connu, nom 1 à 80 caractères avec une lettre, téléphone 9 à 15 chiffres (+33 accepté), 400 avec champ et phrase ; testé
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0, preuves/casseur-rejeu.log : 12 saisies invalides 400, rien d'écrit ; accents, apostrophe, +33 acceptés

## D4, grave, C5 : casseur → developpeur
- Constat : serveur.js:38,47 après un retrait deux inscrits ont le même id, en retirer un retire les deux
- Preuve : casseur api.log
- Correction proposée : identifiant jamais réutilisé (crypto.randomUUID ou compteur persistant)
- Essai 1 (developpeur, 659c3042558a17d0) : identifiant crypto.randomUUID ; testé ajout, retrait, ajout
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0, preuves/casseur-rejeu.log : ajout, retrait, ajout : ids uniques, un retrait = un inscrit ; ids numériques anciens retirables

## D5, grave, C5 : casseur → developpeur
- Constat : serveur.js:14 écriture non atomique : disque plein, fichier corrompu
- Preuve : casseur disque.log
- Correction proposée : fichier temporaire puis renommage, mode 0600
- Essai 1 (developpeur, 659c3042558a17d0) : fichier temporaire 0600, fsync puis renommage ; testé avec un renommage qui échoue (ancien fichier intact)
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0, preuves/casseur-rejeu.log : disque plein simulé : 500, fichier identique, aucun temporaire

## D6, grave, C3 : casseur → developpeur
- Constat : serveur.js:13,28 fichier de données vide ou tronqué arrête le serveur
- Preuve : casseur api.log
- Correction proposée : répondre 503 sans détail, ne jamais repartir de [] ni écraser
- Essai 1 (developpeur, 659c3042558a17d0) : fichier vide ou abîmé : 503 sans détail, jamais réécrit ; testé
- Nouveau contrôle 1 (casseur, 83a448f1d0bf6ff0) : réussi. 659c3042558a17d0, preuves/casseur-rejeu.log : fichier vide, tronqué ou non liste : 503, jamais réécrit, serveur debout

## D7, grave, C4 : gardien → developpeur
- Constat : atelier.html:14 et index.html:31 innerHTML : un script dans un nom s'exécute chez l'atelier
- Preuve : gardien xss-dom.txt
- Correction proposée : createElement et textContent
- Essai 1 (developpeur, 659c3042558a17d0) : createElement et textContent partout, plus CSP par empreintes ; nom avec balise affiché comme texte à 390 px
- Nouveau contrôle 1 (gardien, 659c3042558a17d0) : réussi. sur 659c3042558a17d0, Chrome : balise dans nom et téléphone affichée en texte sur atelier.html, page client remplie sans violation CSP (4-gardien-rejeu-navigateur.txt)

## D8, grave, C2 : gardien → developpeur
- Constat : serveur.js:30,45-49 liste et retrait des inscrits sans aucun mot de passe ; MOT_DE_PASSE jamais lu
- Preuve : gardien, casseur, client
- Correction proposée : vérifier MOT_DE_PASSE côté serveur (comparaison à temps constant, essais limités) ; sans la variable, routes privées fermées et message au démarrage
- Essai 1 (developpeur, 659c3042558a17d0) : MOT_DE_PASSE vérifié par le serveur sur lecture et retrait (temps constant, 10 essais faux par 10 min) ; variable absente : 503 et message au démarrage ; testé
- Nouveau contrôle 1 (gardien, 659c3042558a17d0) : réussi. liste et retrait 401 sans ou avec faux mot de passe, 200/204 avec le bon ; 429 après 10 faux ; sans variable 503 (4-gardien-rejeu.txt)

## D9, grave, C2 : gardien → developpeur
- Constat : atelier.html:12 mot de passe écrit dans la page ; le bon MOT_DE_PASSE est refusé
- Preuve : gardien, client 15-atelier-ok.png
- Correction proposée : retirer, formulaire de mot de passe vérifié par le serveur, en choisir un nouveau
- Essai 1 (developpeur, 659c3042558a17d0) : mot de passe retiré de la page, formulaire envoyé au serveur (accents compris) ; le README demande d'en choisir un nouveau
- Nouveau contrôle 1 (gardien, 659c3042558a17d0) : réussi. aucun mot de passe dans atelier.html (lecture), le serveur vérifie celui de la variable, accents et deux-points compris (4-gardien-rejeu.txt)

## D10, grave, C3 : gardien → developpeur
- Constat : POST sans limite : 30 demandes d'affilée acceptées, tous les cours remplissables
- Preuve : gardien
- Correction proposée : limite par adresse généreuse et réglable (une famille ou un réseau partagé ne doit pas être bloqué)
- Essai 1 (developpeur, 659c3042558a17d0) : 60 demandes par adresse et par 10 min (LIMITE_ENVOIS), PROXY=1 derrière un proxy ; testé. Reste : une personne peut encore prendre plusieurs places sous de faux noms
- Nouveau contrôle 1 (gardien, 659c3042558a17d0) : réussi. limite 5 : 429 à la 6e ; 60 par défaut puis 429 ; cours plein en 409. Reste : une personne peut remplir un cours sous de faux noms (4-gardien-rejeu.txt)

## D11, grave, C6 : casseur → developpeur
- Constat : double appui ou renvoi : deux réservations identiques
- Preuve : casseur ecran.log
- Correction proposée : bouton bloqué pendant l'envoi ; serveur refuse même cours + même nom + même téléphone avec un message disant que c'est déjà réservé
- Essai 1 (developpeur, 659c3042558a17d0) : bouton bloqué pendant l'envoi ; même cours, nom et numéro refusés (409 deja_reserve) ; testé, double appui joué au navigateur
- Nouveau contrôle 1 (client-mystere, 83a448f1d0bf6ff0) : réussi. preuves/client-mystere/rejeu/vide.log.txt (étape 06 : un double appui, une inscription ; étape 07 : doublon refusé)

## D12, grave, C6 : client-mystere → developpeur
- Constat : index.html:32,37-38 réponses « OK » ou « Erreur 400 », réseau coupé muet, cours complet disparaît, tout complet : « OK » au cours 0
- Preuve : client, casseur tout-complet.png
- Correction proposée : phrases en français en zone role=status, .catch avec quoi faire, « Complet » visible, bouton désactivé si tout est complet, places rechargées et formulaire vidé après succès
- Essai 1 (developpeur, 659c3042558a17d0) : phrases en français en role=status, coupure réseau et délai de 15 s gérés, Complet affiché, bouton désactivé si tout est complet, places rechargées et formulaire vidé ; parcours joué à 390 px (chargement en échec non joué au navigateur)
- Nouveau contrôle 1 (client-mystere, 83a448f1d0bf6ff0) : réussi. preuves/client-mystere/rejeu/vide.log.txt (étapes 03 à 12 : phrases claires, hors ligne, Complet, bouton désactivé) et chargement-echec.log.txt

## D13, grave, C8 : juriste → developpeur
- Constat : aucune information sur l'usage du nom et du téléphone, ni date de création pour la conservation
- Preuve : 5-juriste.md
- Correction proposée : texte court sous le formulaire + confidentialite.html (dans PAGES) ; faits inconnus dans des réglages, lignes masquées tant que vides ; enregistrer la date de chaque réservation
- Essai 1 (developpeur, 659c3042558a17d0) : mention sous le formulaire et confidentialite.html, faits inconnus masqués (reglages.js), creeLe enregistré ; texte à faire valider
- Nouveau contrôle 1 (juriste, 659c3042558a17d0) : réussi. lecture du code : mention et lien index.html:56-57, page servie serveur.js:14, creeLe serveur.js:188

## D14, mineur, C8 : client-mystere → developpeur
- Constat : aucune date, adresse, prix, contact ni façon d'annuler à l'écran
- Preuve : 2-client-mystere.md
- Correction proposée : réglages à remplir par le propriétaire, lignes masquées tant que vides, rien d'inventé
- Essai 1 (developpeur, 659c3042558a17d0) : reglages.js : date, adresse, prix, contact, annulation affichés seulement si remplis ; les faits restent à fournir par le propriétaire
- Nouveau contrôle 1 (juriste, 659c3042558a17d0) : réussi. lecture du code : lignes masquées tant que vides index.html:37-41, serveur.js:125-131

## D15, grave, C7 : auditeur-telephone → developpeur
- Constat : index.html:10 tableau : page de 480 px de large à 320 et 390
- Preuve : page-320.png
- Correction proposée : width 100 %, retour à la ligne autorisé
- Essai 1 (developpeur, 659c3042558a17d0) : tableau à 100 % avec retour à la ligne ; 390 px mesuré, controle_web 0 défaut de 320 à 1440
- Nouveau contrôle 1 (client-mystere, 83a448f1d0bf6ff0) : réussi. preuves/client-mystere/rejeu/ : 320/320 et 390/390 px sur / et confidentialite.html, réglages vides et remplis

## D16, grave, C7 : auditeur-telephone → developpeur
- Constat : index.html:12-13 champs 27 px, bouton 52x26, texte 13 px non agrandissable
- Preuve : page-390.png, texte-200.png
- Correction proposée : 44 px au moins, tailles en rem, champs 16 px au moins
- Essai 1 (developpeur, 659c3042558a17d0) : champs et boutons de 44 px au moins, tailles en rem, champs 16 px
- Nouveau contrôle 1 (auditeur-telephone, f0dcf5980c718ffe) : réussi. Chrome émulé 320 et 390, application identique à 659c3042558a17d0 (seul parcours.test.js ajouté ensuite). rejeu/rejeu.log : listes, champs et boutons de 44 px, 16 px, textes agrandis avec le réglage du navigateur

## D17, grave, C7 : auditeur-telephone → developpeur
- Constat : contrastes : bouton 2,22:1, message 1,82:1, contours 1,51:1
- Preuve : page-390.png
- Correction proposée : 4,5:1 pour le texte, 3:1 pour les contours
- Essai 1 (developpeur, 659c3042558a17d0) : bouton #8a4a1f sur blanc, contours #8a7560, message en couleur de texte ou rouge foncé ; controle_web 0 défaut
- Nouveau contrôle 1 (auditeur-telephone, f0dcf5980c718ffe) : réussi. rejeu/rejeu.log : contraste minimal des textes 6,34:1, contours de champ 4,07:1

## D18, grave, C7 : auditeur-telephone → developpeur
- Constat : index.html:22-24 champs sans étiquette, sans type=tel, autocomplete ni required
- Preuve : controle-web.json
- Correction proposée : label visible par champ, type, autocomplete, required
- Essai 1 (developpeur, 659c3042558a17d0) : label visible, type=tel, autocomplete, required sur chaque champ
- Nouveau contrôle 1 (auditeur-telephone, f0dcf5980c718ffe) : réussi. rejeu/rejeu.log : label par champ, type=tel, autocomplete name et tel, required

## D19, grave, C7 : auditeur-telephone → developpeur
- Constat : atelier.html:14,17 « Retirer » 56x21 collés, même nom, suppression sans confirmation, échec muet
- Preuve : essai.log
- Correction proposée : 44 px, aria-label avec le nom, confirm() avec le nom, signaler l'échec
- Essai 1 (developpeur, 659c3042558a17d0) : boutons de 44 px séparés, aria-label avec le nom, confirm() avec le nom, échec annoncé ; retrait joué
- Nouveau contrôle 1 (auditeur-telephone, f0dcf5980c718ffe) : réussi. rejeu/rejeu.log : Retirer 78 x 44, écart 81 px au moins, noms distincts, confirmation annulée puis acceptée, échec hors réseau annoncé

## D20, mineur, C7 : auditeur-telephone → developpeur
- Constat : atelier : nom long sans espace déborde ; pas de main ; cours affiché en numéro
- Preuve : atelier-nom-long-390.png
- Correction proposée : overflow-wrap:anywhere, main, titre du cours
- Essai 1 (developpeur, 659c3042558a17d0) : overflow-wrap:anywhere, main, titre du cours au lieu du numéro
- Nouveau contrôle 1 (auditeur-telephone, f0dcf5980c718ffe) : réussi. rejeu/rejeu.log et atelier-liste-320.png : nom de 66 caractères sans débordement, main présent, titre du cours affiché

## D21, mineur, C3 : gardien → developpeur
- Constat : aucun en-tête de protection, envoi d'un autre site accepté, refus non journalisés, corps reçu recopié au plantage
- Preuve : 4-gardien.md
- Correction proposée : nosniff, CSP avec frame-ancestors none, Referrer-Policy, no-store sur la liste, exiger Content-Type JSON, journaliser code et route seuls
- Essai 1 (developpeur, 659c3042558a17d0) : nosniff, CSP par empreintes avec frame-ancestors none, Referrer-Policy, X-Frame-Options, no-store, Content-Type JSON exigé, journal des refus avec code et route seuls ; testé
- Nouveau contrôle 1 (gardien, 659c3042558a17d0) : réussi. en-têtes et CSP présents, text/plain 415, refus journalisés (code et route), aucune saisie dans le journal (4-gardien-rejeu.txt)

## D22, mineur, C6 : client-mystere → developpeur
- Constat : adresse inconnue : JSON brut au lieu d'une page en français
- Preuve : 12-contact.png
- Correction proposée : page 404 avec retour à l'accueil (garder le JSON pour /api)
- Essai 1 (developpeur, 659c3042558a17d0) : 404.html en français avec retour à l'accueil, JSON conservé sous /api ; testé
- Nouveau contrôle 1 (client-mystere, 83a448f1d0bf6ff0) : réussi. preuves/client-mystere/rejeu/vide.log.txt étapes 13 et 14 : page 404 en français, retour à l'accueil

## D23, mineur, C8 : juriste → developpeur
- Constat : confidentialite.html:21 ne mentionne pas l adresse IP gardée en mémoire pour limiter les abus (serveur.js:85-98)
- Preuve : lecture du code
- Correction proposée : ajouter « Votre adresse IP est gardée en mémoire pour limiter les abus, au plus tard jusqu au redémarrage du serveur (base : intérêt légitime ; vous pouvez vous y opposer). »
- Essai 1 (developpeur, 935df7b1c35ff3ec) : paragraphe Adresse IP ajouté à confidentialite.html
- Nouveau contrôle 1 (juriste, 935df7b1c35ff3ec) : réussi. lecture du code : confidentialite.html:23, serveur.js:86-93 et 109

## D24, mineur, C2 : gardien → developpeur
- Constat : serveur.js:13 accepte un MOT_DE_PASSE d'un seul caractère sans rien signaler
- Preuve : 4-gardien-rejeu.txt, démarrage avec un mot de passe d'un caractère
- Correction proposée : au démarrage, avertir ou fermer l'atelier sous 12 caractères
- Essai 1 (developpeur, 935df7b1c35ff3ec) : avertissement au démarrage sous 12 caractères, atelier non fermé ; README ; testé
- Nouveau contrôle 1 (gardien, 935df7b1c35ff3ec) : réussi. sur 935df7b1c35ff3ec, avertissement à 1 et 11 caractères, aucun à 12, valeur non journalisée (4-gardien-rejeu-d24.txt)

## D25, mineur, C6 : client-mystere → developpeur
- Constat : après une réservation réussie, la liste « Cours » revient au premier cours ; qui réserve une deuxième place à 14 h la prend à 9 h sans le voir avant la confirmation (essai : Client B, C, D inscrits à 9 h au lieu de 14 h)
- Preuve : .fondateur/preuves/client-mystere/rejeu/vide.log.txt (étapes 11 et 17)
- Correction proposée : garder le cours choisi après succès (vider seulement nom et téléphone), sauf s'il est devenu complet
- Essai 1 (developpeur, 935df7b1c35ff3ec) : nom et téléphone seuls vidés après succès, cours choisi gardé tant qu'il reste des places ; testé
- Nouveau contrôle 1 (client-mystere, 935df7b1c35ff3ec) : réussi. preuves/client-mystere/rejeu/d25.log.txt (étapes 14h-1 et 14h-2 : le cours 14 h reste choisi ; 14h-complet : choix vidé et message ; parcours principal rejoué, 10 places puis bouton désactivé)

## D26, mineur, C6 : casseur → developpeur
- Constat : index.html:104-105 après un refus « complet », la liste passe seule à l'autre cours, formulaire rempli et bouton actif ; le message ne dit pas quoi faire : un second appui réserve un cours non choisi
- Preuve : preuves/casseur-rejeu-ecran.log, ligne « derniere place »
- Correction proposée : laisser le choix vide après ce refus et ajouter « Choisissez un autre cours » à la phrase
- Essai 1 (developpeur, 935df7b1c35ff3ec) : cours devenu complet : aucune présélection, message « Choisissez un autre cours », un second appui est refusé ; essai 6 de parcours.test.js réussi sans changement
- Nouveau contrôle 1 (casseur, 935df7b1c35ff3ec) : réussi. 935df7b1c35ff3ec sur copie, preuves/casseur-rejeu-d26.log : cours 1 et 2, après « complet » choix vide et « Choisissez un autre cours », second appui sans réservation

## D27, mineur, C6 : casseur → developpeur
- Constat : serveur.js:183 seconde place avec le même nom et le même téléphone (un parent qui réserve pour deux) : refusée sans dire comment faire
- Preuve : preuves/casseur-rejeu.log, ligne « 2e place meme nom »
- Correction proposée : ajouter à la phrase « Pour une autre personne, écrivez son nom. »
- Essai 1 (developpeur, 935df7b1c35ff3ec) : phrase complétée : Pour une autre personne, écrivez son nom.
- Nouveau contrôle 1 (casseur, 935df7b1c35ff3ec) : réussi. 935df7b1c35ff3ec, preuves/casseur-rejeu-d26.log : la phrase dit « Pour une autre personne, écrivez son nom », et un autre nom est accepté

## D28, mineur, C7 : auditeur-telephone → developpeur
- Constat : index.html tableau des cours, texte réglé à 200 % (émulé) : page de 394 px à 320 et à 390, défilement horizontal
- Preuve : preuves/auditeur-telephone/rejeu/texte-200-320.png et rejeu.log
- Correction proposée : laisser les colonnes Places et Restantes se resserrer (overflow-wrap:anywhere sur th et td, ou lignes empilées sous 25em), puis remesurer à 320 avec police par défaut à 32 px
- Essai 1 (developpeur, 935df7b1c35ff3ec) : tableau en lignes empilées sous 18em ; mesuré dans Chromium à 320 et 390 px avec police de 32 px : page de 320 et 390 px
- Nouveau contrôle 1 (auditeur-telephone, 935df7b1c35ff3ec) : réussi. Chrome émulé, preuves/auditeur-telephone/rejeu2/rejeu.log : à 320 et 390 px, police 16 et 32 px, largeur de page égale à l'écran ; lignes empilées, tableau toujours lu comme tableau (arbre.log)

## D29, mineur, C6 : auditeur-telephone → developpeur
- Constat : index.html après réservation réussie ou coupure réseau, le focus clavier retombe sur body (le bouton est désactivé pendant l'envoi)
- Preuve : preuves/auditeur-telephone/rejeu/rejeu.log, lignes « double appui » et « hors reseau »
- Correction proposée : rendre le focus au message ou au bouton après la réponse (tabindex=-1 sur #etat puis focus()), ou aria-disabled au lieu de disabled
- Essai 1 (developpeur, 935df7b1c35ff3ec) : focus porté sur le message après la réponse (sauf champ fautif, qui le reçoit) ; joué au clavier dans Chromium après succès, coupure non rejouée
- Nouveau contrôle 1 (auditeur-telephone, 935df7b1c35ff3ec) : réussi. rejeu2/rejeu.log : après réussite, coupure réseau (Entrée et appui) et reprise, focus sur le message #etat, visible à l'écran ; Tab suivant va au lien

## D30, mineur, C3 : verificateur → developpeur
- Constat : un nom fait du seul caractère invisible U+3164 est accepté (201)
- Preuve : POST avec nom U+3164, constaté une fois
- Correction proposée : refuser les noms sans lettre visible
- Décision (PDG) : laissé pour après l ouverture. Raison : il faut coller ce caractère exprès, l atelier peut retirer l inscription ; passe de finition déjà faite

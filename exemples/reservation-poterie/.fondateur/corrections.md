# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C1 : verificateur → developpeur
- Constat : serveur.js:31-42, les places ne sont jamais vérifiées (gardien, analyste, casseur, client)
- Preuve : 20 POST simultanés sur 4 places, 20 réponses 201
- Correction proposée : compter puis écrire sans await entre les deux, 409 si complet ; page et README cohérents
- Essai 1 (developpeur, 343a20185f7f017c) : serveur.js reserver() : compte et écrit sans rien d'asynchrone entre les deux, 409 complet ; page et README alignés ; test.js rafale 5 tours (4 x 201, 16 x 409)
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. bb42e7e3ddc9ea97 : 5 rafales de 20 POST sur 4 places, 4x201 16x409, 4 en base (original : 20x201) ; preuves/verif-essai.cjs.txt

## D2, grave, C2 : verificateur → developpeur
- Constat : liste et suppression sans contrôle serveur ; mot de passe écrit dans atelier.html:12 ; MOT_DE_PASSE jamais lu
- Preuve : GET 200 et DELETE 204 sans mot de passe
- Correction proposée : Authorization vérifié en temps constant sur GET et DELETE (401) ; refus de démarrer si MOT_DE_PASSE absent ou < 12 caractères
- Essai 1 (developpeur, 343a20185f7f017c) : Authorization Basic vérifié par timingSafeEqual sur GET et DELETE (401) ; démarrage refusé sous 12 caractères ; plus de mot de passe dans atelier.html
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. GET et DELETE 401 sans ou avec faux mot de passe, 200 avec ; démarrage refusé à 0 et 11 caractères ; aucun mot de passe dans les pages

## D3, grave, C3 : verificateur → developpeur
- Constat : serveur.js:35, corps mal formé arrête le serveur ; corps sans limite ; accents coupés entre deux paquets
- Preuve : corps vide ou null, processus arrêté ; 50 Mo acceptés ; Zoé enregistré abîmé
- Correction proposée : setEncoding utf8, limite quelques Ko (413), try/catch sur tout le gestionnaire (400)
- Essai 1 (developpeur, 343a20185f7f017c) : corps décodé après réunion des paquets, 413 au-delà de 4 Ko, try/catch sur le gestionnaire, 400 si JSON illisible
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. vide et null 400, 50 Mo 413, Zoé coupé en deux paquets intact, requêtes brutes : serveur vivant

## D4, grave, C3 : verificateur → developpeur
- Constat : cours, nom, téléphone non validés
- Preuve : 201 pour cours 99 ou 0, nom objet ou vide, téléphone "abc"
- Correction proposée : cours pris dans COURS, chaînes rognées et bornées, téléphone 10 à 15 chiffres
- Essai 1 (developpeur, 343a20185f7f017c) : cours pris dans COURS ; nom rogné, 80 au plus, une lettre au moins ; téléphone 10 à 15 chiffres, 30 caractères au plus
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. cours 99 et 0, nom objet ou blanc, téléphone abc : 400

## D5, grave, C4 : verificateur → developpeur
- Constat : atelier.html:14, nom et téléphone injectés par innerHTML
- Preuve : balise img onerror exécutée dans Chrome
- Correction proposée : createElement et textContent
- Essai 1 (developpeur, 343a20185f7f017c) : atelier.html et index.html : createElement et textContent, plus aucun innerHTML ; CSP par empreintes
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. balise img saisie : affichée en texte sur / et /atelier.html, 0 img, script non exécuté (Chrome)

## D6, grave, C7 : verificateur → developpeur
- Constat : serveur.js:38, numéros réutilisés ; une suppression efface deux personnes
- Preuve : après suppression, deux inscrits n° 3
- Correction proposée : compteur persistant {dernierId, reservations}, conversion de l'ancien tableau
- Essai 1 (developpeur, 343a20185f7f017c) : {dernierId, reservations} ; ancien tableau converti, doublons de numéro renumérotés
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. tableau [1,3,3] lu [1,3,4] ; numéro suivant 5 après retrait ; kill -9 puis relance : numéro 3 et non 2

## D7, grave, C7 : verificateur → developpeur
- Constat : serveur.js:13-14, écriture non atomique ; fichier abîmé arrête le serveur
- Preuve : disque plein simulé, JSON tronqué
- Correction proposée : fichier temporaire, fsync, rename, copie .bak, mode 0600 ; lecture validée, 503 sans écraser ; sauvegarde documentée
- Essai 1 (developpeur, 343a20185f7f017c) : écriture temporaire + fsync + rename, copie .bak de la dernière écriture, mode 0600 ; lecture validée, 503 sans écraser, y compris fichier disparu avec .bak présent ; README sauvegarde et restauration
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. 6 fichiers abîmés : 503 et contenu intact ; écriture impossible : 503 sans .tmp ; mode 600 ; restauration du README jouée

## D8, grave, C5 : verificateur → developpeur
- Constat : double appui ou renvoi crée deux réservations
- Preuve : deux lignes identiques
- Correction proposée : bouton désactivé pendant l'envoi ; serveur répond 409 distinct au même cours, nom et téléphone
- Essai 1 (developpeur, 343a20185f7f017c) : bouton désactivé et drapeau pendant l'envoi ; 409 doublon pour même cours, nom (casse et espaces ignorés) et chiffres du téléphone
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. double appui et Entrée pendant envoi lent : 1 seul POST ; même saisie x10 : un 201, neuf 409

## D9, grave, C5 : verificateur → developpeur
- Constat : index.html, messages OK ou Erreur 400, silence hors ligne, places non actualisées, cours complet retiré sans explication, formulaire actif quand tout est complet
- Preuve : captures client-mystère et téléphone
- Correction proposée : messages français (envoi, confirmation avec cours, nom et numéro, complet, doublon, champ, panne), Réessayer, rechargement des places, "Complet"
- Essai 1 (developpeur, 343a20185f7f017c) : messages français pour envoi, confirmation (cours, nom, numéro), complet, doublon, champ, panne ; Réessayer ; places rechargées ; cours complet marqué ; formulaire caché si tout est complet
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. Chrome : envoi, confirmation, complet, doublon, champ, 503, coupure, panne puis Réessayer, tout complet : messages français

## D10, grave, C6 : verificateur → developpeur
- Constat : débordement à 320 px, champs sans étiquette, 13 px, cibles 26-29 px, contrastes 2,22 et 1,82, résultat non annoncé
- Preuve : mesures Chrome
- Correction proposée : tableau fluide, label, 16px en rem, 44 px, contrastes, role=status, autocomplete, main, type tel ; atelier compris
- Essai 1 (developpeur, 343a20185f7f017c) : tableau fluide, label, 1rem, cibles 44 px, couleurs contrastées, role=status, autocomplete, main, type tel, atelier compris
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. 320 px sans débordement, aucune cible sous 44 px ni champ sous 16 px, contraste mini 6,76 et 6,38, zones status

## D11, grave, C8 : verificateur → developpeur
- Constat : aucune information sur les données, ni nom de l'atelier, date, horaires, prix, adresse, contact, annulation
- Preuve : capture accueil
- Correction proposée : mention courte et bloc d'informations avec [à compléter : ...] regroupés en un seul endroit ; rien d'inventé ; champ creeLe sur la réservation
- Essai 1 (developpeur, 343a20185f7f017c) : index.html : un bloc unique Infos pratiques + mention données avec [à compléter : ...] ; champ creeLe
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. bloc unique Infos pratiques et mention données avec [à compléter] ; creeLe enregistré

## D12, grave : verificateur → developpeur
- Constat : atelier.html:14,17, suppression en un appui sans confirmation, échecs silencieux ; DELETE d'un numéro inconnu répond 204
- Preuve : un appui efface l'inscrit
- Correction proposée : confirmation nommant la personne, 404, messages d'erreur ; afficher le titre du cours au lieu de son numéro
- Essai 1 (developpeur, 343a20185f7f017c) : confirmation nommant la personne, 404 sur numéro inconnu, messages d'échec, titre du cours
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. confirmation nommant la personne, refus sans effet, accord retire ; déjà retiré et coupure annoncés ; 404 inconnu ; titre du cours

## D13, mineur : verificateur → developpeur
- Constat : aucun en-tête de protection, refus non journalisés
- Preuve : seuls Content-Type et ceux de Node
- Correction proposée : nosniff, Referrer-Policy, X-Frame-Options, no-store sur l'API, CSP compatible avec les scripts des pages ; journal route et code sans donnée personnelle
- Essai 1 (developpeur, 343a20185f7f017c) : nosniff, Referrer-Policy, X-Frame-Options, no-store, CSP ; refus journalisés (heure, méthode, route, code)
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. en-têtes nosniff, no-referrer, DENY, no-store, CSP ; journal des refus sans nom ni téléphone

## D14, grave, C5 : verificateur → developpeur
- Constat : index.html, réponse perdue sur la dernière place : le cours devient désactivé, ou le formulaire disparaît, alors que le message demande de réappuyer (casseur, client-mystère)
- Preuve : preuves/cm2-24-perdue-derniere-place.png et cm2-25-perdue-tout-complet.png
- Correction proposée : tant qu'un envoi reste incertain, garder ce cours sélectionnable et le formulaire visible ; le serveur répond déjà doublon avant complet
- Essai 1 (developpeur, bb42e7e3ddc9ea97) : index.html : tant qu'un envoi est sans réponse certaine, le cours reste sélectionnable, le formulaire et le bouton visibles, même tout complet ; le doublon affiche « Votre inscription est bien enregistrée »
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. Chrome : réponse perdue sur dernière place puis tout complet : formulaire et cours restent actifs, renvoi : inscription bien enregistrée

## D15, grave, C6 : verificateur → developpeur
- Constat : index.html:124-130, erreur de champ non annoncée si le focus est déjà dans le champ (téléphone)
- Preuve : Entrée dans Nom vide, aucune zone d'annonce ne change
- Correction proposée : écrire aussi le message dans #etat (role=status)
- Essai 1 (developpeur, bb42e7e3ddc9ea97) : signaler() écrit aussi le message du champ dans #etat (role=status)
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. Entrée dans Nom vide, focus déjà dans le champ : #etat et #nom-erreur portent le message (lecteur d'écran réel non essayé)

## D16, mineur, C5 : verificateur → developpeur
- Constat : message d'échec sous le bouton hors écran à 320x640 ; champs sans required ; tableau déborde avec texte à 200 % ; :hover sans media (hover:hover)
- Preuve : mesures téléphone-rejeu
- Correction proposée : scrollIntoView block nearest après rechargement ; required ; overflow-wrap anywhere sur th,td ; @media (hover:hover)
- Essai 1 (developpeur, bb42e7e3ddc9ea97) : scrollIntoView block nearest après rechargement ; required ; overflow-wrap anywhere sur th,td ; hover sous media (hover: hover)
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. message d'échec dans l'écran à 320x640 ; required ; texte 200 % sans débordement (/ et atelier) ; hover sous media

## D17, mineur, C1 : verificateur → developpeur
- Constat : serveur.js, 0600000001 et +33 6 00 00 00 01 avec le même nom prennent deux places
- Preuve : deux 201
- Correction proposée : ramener +33 et 0033 à 0 avant de comparer
- Essai 1 (developpeur, bb42e7e3ddc9ea97) : serveur.js national() : +33 et 0033 (avec ou sans (0)) ramenés à 0 avant comparaison ; test ajouté
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. +33, 0033 et +33(0) après 06 : 409 doublon

## D18, mineur, C7 : verificateur → developpeur
- Constat : écriture du .bak ratée laisse une copie périmée ; donnees.json.tmp avec coordonnées reste après un échec ; README, restauration, mv échoue si le fichier a disparu
- Preuve : essai .bak.tmp bloqué, fichier [2] et copie [1]
- Correction proposée : supprimer le .bak périmé et le .tmp en cas d'échec ; préciser le README
- Essai 1 (developpeur, bb42e7e3ddc9ea97) : échec d'écriture : .tmp supprimé, .bak périmé supprimé ; README restauration précisé (fichier ou .bak absent) ; test ajouté
- Nouveau contrôle 1 (verificateur, bb42e7e3ddc9ea97) : réussi. .bak.tmp bloqué : .bak périmé retiré ; écriture ratée : pas de donnees.json.tmp ; README traite le fichier ou .bak absent

## D19, mineur, C5 : verificateur → developpeur
- Constat : téléphone avec / ou marques invisibles (catégorie Cf) refusé, côté page et serveur
- Preuve : 06/11/22/33/44 refusé
- Correction proposée : retirer \p{Cf} et admettre /
- Essai 1 (developpeur, 57b3c53b909cd53d) : serveur et page retirent les caractères Cf du téléphone ; / admis ; test ajouté
- Nouveau contrôle 1 (verificateur, 57b3c53b909cd53d) : réussi. 57b3c53b909cd53d : 06/11/22/33/44 et numéro avec U+202D/202C réservés dans Chrome et au serveur ; lettres et barres seules refusées ; liens tel: justes

## D20, mineur : verificateur → developpeur
- Constat : DONNEES dans un dossier absent, démarrage accepté puis 503 ; HEAD / répond 404 ; la phrase d'exemple du README est acceptée comme mot de passe
- Preuve : essais du vérificateur
- Correction proposée : refuser au démarrage un dossier non inscriptible et la phrase d'exemple ; HEAD comme GET pour les pages
- Essai 1 (developpeur, 57b3c53b909cd53d) : démarrage refusé si le dossier de DONNEES n'est pas inscriptible ou si le mot de passe est la phrase d'exemple ; HEAD comme GET pour les pages ; README ; tests ajoutés
- Nouveau contrôle 1 (verificateur, 57b3c53b909cd53d) : réussi. dossier absent ou parent=fichier : démarrage refusé ; phrase d'exemple refusée ; HEAD / et /atelier.html 200 sans corps avec CSP ; aucun fichier .essai laissé

## D21, mineur, C6 : verificateur → developpeur
- Constat : texte à 200 % à 320 px, les mots du tableau sont coupés en morceaux
- Preuve : preuves/telephone-rejeu2/index-320-texte32.png
- Correction proposée : sous une largeur en em, présenter chaque cours en bloc
- Essai 1 (developpeur, 57b3c53b909cd53d) : index.html : requête de conteneur max-width 16em, chaque cours en bloc avec libellés Places et Restantes
- Nouveau contrôle 1 (verificateur, 57b3c53b909cd53d) : réussi. 320 px, texte 32 px : chaque cours en bloc, aucun mot coupé, libellés lus dans l'arbre ; résidu à 17 px (en-têtes Places et Restantes), déjà présent avant

## D22, mineur, C6 : verificateur → developpeur
- Constat : à 320 px avec un texte à 17 px, les en-têtes Places et Restantes sont coupés
- Preuve : preuves/verif2-index-320-texte17.png
- Correction proposée : passer le seuil container de 16em à 17.5em et revérifier
- Décision (PDG) : laissé. Raison : passe de finition déjà faite ; visible seulement à un réglage de texte précis, ne gêne pas la réservation

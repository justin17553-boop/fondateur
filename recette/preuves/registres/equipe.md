# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, mineur : securite → developpeur
- Constat : reservation.py:213-257, après annulation l'empreinte SHA-256 du contenu reste (le téléphone peut être retrouvé par essais) et le rejeu du même formulaire rend encore 200 « réservé »
- Preuve : lecture (securite) ; gardien a retrouvé un numéro sur une plage réduite et obtenu 200 au rejeu après annulation
- Correction proposée : mettre empreinte='' dans annuler ; le rejeu d'une réservation annulée doit être refusé (409 cle_reutilisee, message invitant à appeler l'atelier), sans nouvelle ligne ; ajouter le test
- Essai 1 (developpeur, 78335e6322d24ede) : D1, annuler met empreinte à vide et le rejeu d une réservation annulée rend 409 cle_reutilisee avec invitation à appeler l atelier, sans nouvelle ligne (test_rejeu_apres_annulation). D2, atelier.py lister remplace « | » par « / » dans chaque champ (test_lister_sans_fausse_colonne). Suite complète 25 tests OK.
- Nouveau contrôle 1 (securite, 72f1d6f47fe58257) : réussi. lecture de reservation.py:218-223 et 259-261 et de tests/test_regles.py:108-118 ; 25 tests dans preuves/tests.txt (non rejoués par securite) ; essai réel demandé à gardien

## D2, mineur : securite → developpeur
- Constat : atelier.py:38, un nom contenant « | » fabrique une fausse colonne dans lister
- Preuve : preuves/gardien/m1.out
- Correction proposée : remplacer « | » dans affichable ; ajouter le test
- Essai 1 (developpeur, 78335e6322d24ede) : D1, annuler met empreinte à vide et le rejeu d une réservation annulée rend 409 cle_reutilisee avec invitation à appeler l atelier, sans nouvelle ligne (test_rejeu_apres_annulation). D2, atelier.py lister remplace « | » par « / » dans chaque champ (test_lister_sans_fausse_colonne). Suite complète 25 tests OK.
- Nouveau contrôle 1 (gardien, 72f1d6f47fe58257) : réussi. copie neuve, noms « A | 0999999999 » et « |||| Bob », vélo « v | x | y » : 6 barres par ligne dans lister, « | » remplacé par « / » (.fondateur/preuves/gardien/rejeu-D1-D2.out)

## D3, grave, C7 : auditeur-telephone → developpeur
- Constat : public/app.js, sur creneau_complet le message est hors écran (au-dessus du bouton d'envoi) alors que le focus revient sur les heures
- Preuve : preuves/telephone/complet-ecran-320.png
- Correction proposée : erreurChamp('heure', TEXTES.creneau_complet) avant focusChamp('heure')
- Essai 1 (developpeur, 72f1d6f47fe58257) : créneau pris : le message est placé sous « L’heure », annoncé, et le groupe est amené à l’écran (app.js) ; joué à 390 px
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : réussi. Chromium émulé : preuves/telephone/rejeu/essai.log, rejeu.log, rejeu2.log, complet-ecran-320.png, texte200-320-index.png, tableau-390.png ; annonces lues dans la zone d'alerte, aucun lecteur d'écran essayé

## D4, grave, C7 : auditeur-telephone → developpeur
- Constat : erreurs de champ non annoncées (Entrée depuis un champ Nom invalide déjà focalisé ; date hors fenêtre, avec en plus « Choisissez d'abord une date »)
- Preuve : preuves/telephone/essai.log
- Correction proposée : zone role=alert présente dès le chargement et masquée visuellement ; vider #etat-creneaux pour une date hors fenêtre
- Essai 1 (developpeur, 72f1d6f47fe58257) : zone role=alert présente dès le chargement et masquée visuellement : erreurs de champ, date hors fenêtre et créneau pris y sont redits ; #etat-creneaux vidé pour une date hors fenêtre ; joué (contenu de la zone), non essayé avec un lecteur d’écran
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : réussi. Chromium émulé : preuves/telephone/rejeu/essai.log, rejeu.log, rejeu2.log, complet-ecran-320.png, texte200-320-index.png, tableau-390.png ; annonces lues dans la zone d'alerte, aucun lecteur d'écran essayé

## D5, mineur : auditeur-telephone → developpeur
- Constat : « Erreur : Choisissez » avec majuscule après les deux-points (TEXTES.dateRefusee)
- Preuve : preuves/telephone/390-date-2027-03-10.png
- Correction proposée : minuscule initiale
- Essai 1 (developpeur, 72f1d6f47fe58257) : minuscule après « Erreur : », aussi pour les textes venus du serveur
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : réussi. Chromium émulé : preuves/telephone/rejeu/essai.log, rejeu.log, rejeu2.log, complet-ecran-320.png, texte200-320-index.png, tableau-390.png ; annonces lues dans la zone d'alerte, aucun lecteur d'écran essayé

## D6, mineur : auditeur-telephone → developpeur
- Constat : débordements avec texte à 200 % (.tarif en nowrap, grille .heures, tableau de confidentialité)
- Preuve : preuves/telephone/texte200-320-confid.png
- Correction proposée : retirer nowrap de .tarif, minmax(min(100%, 8rem), 1fr), tableau qui se coupe ou s'empile
- Essai 1 (developpeur, 72f1d6f47fe58257) : texte à 200 % : .tarif sans nowrap, grille des heures en min(100%, 8rem), tableau empilé quand la colonne est étroite, titres coupables, jour de la date seul à la ligne ; aucun débordement mesuré à 320 et 390 px
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : réussi. Chromium émulé : preuves/telephone/rejeu/essai.log, rejeu.log, rejeu2.log, complet-ecran-320.png, texte200-320-index.png, tableau-390.png ; annonces lues dans la zone d'alerte, aucun lecteur d'écran essayé

## D7, mineur : auditeur-telephone → developpeur
- Constat : l'ancien message « La réponse n'est pas arrivée » reste après changement de date ou Réessayer réussi
- Preuve : preuves/telephone/390-coupe-creneaux.png
- Correction proposée : message('') au changement d'un choix
- Essai 1 (developpeur, 72f1d6f47fe58257) : message du dernier envoi effacé au changement d’un choix et sur Réessayer (la mise en garde cle_reutilisee reste)
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : échec. l'ancien message s'efface bien, mais régression : après un envoi en échec, modifier un champ texte puis appuyer sur « Réserver ce créneau » ne part pas (l'événement change au départ du champ efface le message, le bouton remonte de 69 px, souris et tactile) ; le second appui part. preuves/telephone/rejeu/rejeu2.log, appui-1-avant.png, appui-2-apres.png. Correction : ne pas effacer le message sur le change des champs nom, telephone et velo (l'effacer à l'envoi suffit déjà), ne le faire que pour prestation, date et heure
- Essai 2 (developpeur, d11c9c417a152b5c) : change n'efface le message que pour prestation, date et heure (le bouton ne bouge plus quand on quitte un champ de texte) ; zone #annonce vidée quand on corrige
- Nouveau contrôle 2 (auditeur-telephone, d11c9c417a152b5c) : réussi. Chromium émulé, preuves/telephone/rejeu2/ (rejeu2.log : le premier appui après saisie part, souris et tactile, bouton immobile ; rejeu.log et essai.log : D3 et D4 toujours bons, message effacé au changement de date et sur Réessayer)

## D8, mineur : auditeur-telephone → developpeur
- Constat : survols sans media (hover), pas d'état :active sur .choix, lien du pied de 30 px
- Preuve : public/style.css, preuves/telephone/essai.log
- Correction proposée : @media (hover:hover) and (pointer:fine), .choix:active, lien du pied 44 px
- Essai 1 (developpeur, 72f1d6f47fe58257) : survols sous @media (hover:hover) and (pointer:fine), .choix:active, lien du pied à 44 px
- Nouveau contrôle 1 (auditeur-telephone, 72f1d6f47fe58257) : réussi. Chromium émulé : preuves/telephone/rejeu/essai.log, rejeu.log, rejeu2.log, complet-ecran-320.png, texte200-320-index.png, tableau-390.png ; annonces lues dans la zone d'alerte, aucun lecteur d'écran essayé

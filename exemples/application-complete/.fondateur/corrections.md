# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C5 : testeur → developpeur serveur
- Constat : avec FERMETURES, des commandes prises restent invisibles dans la gestion (server/regles.js vendrediEnCours ignore les fermetures ; site/gestion.js n'offre que « Ce vendredi » et le même + 7 jours). Touche aussi le lot site.
- Preuve : tests/parcours-web.test.js tests 4 et 5 (todo) : commande du 22/01 prise, liste vide sur les deux boutons ; server/tests/parcours.test.js, dernier test : sans paramètre, rend 2027-01-08 fermé au lieu de 2027-01-22
- Correction proposée : semaine en cours et « suivant » de la gestion sautent les vendredis fermés et atteignent le vendredi ouvert à la commande, sans masquer un vendredi fermé qui a déjà des commandes
- Essai 1 (developpeur, 3487a95f8309672c) : partie serveur. Sans paramètre, la gestion saute les vendredis fermés sans commande et garde ceux qui en ont ; nouveau champ « vendredis » (tous les vendredis avec commandes, le courant, le suivant ouvert, celui de la commande). La navigation de site/gestion.js reste au lot site. Tests server/tests/corrections.test.js et dernier test de parcours.test.js (todo retiré).
- Nouveau contrôle 1 (testeur, 60e10794107b16aa) : réussi. copie neuve, tests/parcours-web.test.js 4 et 5 (commande du 22/01 visible dans la gestion) et dernier test fermetures de server/tests/parcours.test.js ; défaut remis sur copie : ce dernier échoue

## D2, mineur, C2 : testeur → developpeur application
- Constat : l'application refuse « 0033 6 12 34 56 78 » et « 06/12/34/56/78 », acceptés par le serveur (app/src/regles.ts validerSaisie)
- Preuve : node --test tests/calendrier.test.js, test 2 (todo) : erreur « numéro de téléphone valide » là où aucune n'est attendue
- Correction proposée : appliquer la même normalisation que server/validation.js normaliserTelephone
- Essai 1 (developpeur, 52ac8bfdfd61a687) : app/src/regles.ts normaliserTelephone, identique au serveur ; npm test (0033, /, +33 (0)) et le test todo de tests/calendrier.test.js passe (todo à retirer par le testeur).
- Nouveau contrôle 1 (testeur, 60e10794107b16aa) : réussi. copie neuve, tests/calendrier.test.js test 2 sans todo (00 33, /, +33 (0)) ; défaut remis sur copie : échec

## D3, mineur, C6 : testeur → developpeur serveur
- Constat : un numéro français incomplet « +33 6 12 34 56 » est accepté (server/validation.js), la maraîchère ne pourra pas rappeler
- Preuve : lireCommande rend +336123456 sans refus
- Correction proposée : pour +33, exiger exactement 9 chiffres après l'indicatif
- Essai 1 (developpeur, 3487a95f8309672c) : server/validation.js refuse tout numéro resté en +33 après normalisation (il faut exactement 9 chiffres). Test D3 de server/tests/corrections.test.js, rouge avant, vert après.
- Nouveau contrôle 1 (testeur, 60e10794107b16aa) : réussi. copie neuve, tests/calendrier.test.js test 3 et server/tests/corrections.test.js D3 ; défaut remis sur copie : échec

## D4, grave : securite → developpeur
- Constat : serveur, server/reglages.js:16, proxyDeConfiance figé : derrière un relais, limites de débit partagées par tous
- Preuve : lecture (securite) et essai 429 avec bon mot de passe après 8 faux (gardien)
- Correction proposée : variable d'environnement PROXY_DE_CONFIANCE (false par défaut), dans .env.example, testée dans les deux cas
- Essai 1 (developpeur, 3487a95f8309672c) : variable PROXY_DE_CONFIANCE (false par défaut, valeur inconnue = arrêt au démarrage), dans .env.example et LISEZMOI.md ; reglages.js ne la fige plus. Testée dans les deux cas (tests D4).
- Nouveau contrôle 1 (securite, 60e10794107b16aa) : réussi. relecture fichier:ligne (D4 securite.js:64-69, D5 app.js:188-195 et gestion.js:176-196, D6 securite.js:44-58), tests corrections.test.js

## D5, mineur : securite → developpeur
- Constat : serveur et gestion, la maraîchère ne peut ni annuler une commande ni effacer des coordonnées ; de faux numéros peuvent prendre les 40 paniers
- Preuve : 7 commandes à numéros différents, 35 places prises (gardien) ; routes lues
- Correction proposée : id dans la liste de gestion, DELETE /api/gestion/commandes/:id sous session, bouton avec confirmation
- Essai 1 (developpeur, 3487a95f8309672c) : partie serveur. « id » sur chaque ligne de la liste ; DELETE /api/gestion/commandes/:id sous session, 204 répétable, 404, 401, possible après la limite ; coordonnées effacées, place libérée. Le bouton reste au lot site. Test D5.
- Nouveau contrôle 1 (securite, 60e10794107b16aa) : réussi. relecture fichier:ligne (D4 securite.js:64-69, D5 app.js:188-195 et gestion.js:176-196, D6 securite.js:44-58), tests corrections.test.js

## D6, mineur : securite → developpeur
- Constat : serveur, server/securite.js limiteur, adresses IP expirées gardées en mémoire jusqu'au redémarrage
- Preuve : lecture (juriste E3)
- Correction proposée : purge des entrées expirées
- Essai 1 (developpeur, 3487a95f8309672c) : limiteur purgé chaque minute (server/securite.js purger, appelé par server/app.js) ; une simple lecture ne retient plus d'adresse. Test D6 sur le limiteur.
- Nouveau contrôle 1 (securite, 60e10794107b16aa) : réussi. relecture fichier:ligne (D4 securite.js:64-69, D5 app.js:188-195 et gestion.js:176-196, D6 securite.js:44-58), tests corrections.test.js

## D7, grave, C7 : securite → developpeur
- Constat : application, Commander.tsx, message d'échec d'envoi caché sous la barre d'action ou hors écran à 320 et 390 px
- Preuve : .fondateur/preuves/telephone/app-coupure-320.png, app-429-320.png
- Correction proposée : message visible (dans la barre ou défilement) avec focus
- Essai 1 (developpeur, 52ac8bfdfd61a687) : Messages d'envoi (coupure, 429, date changée, reste insuffisant, autre) placés contre le bouton, avec focus et défilement ; parcours : visibles et non recouverts à 320 et 390 px (coupure) et 320 px (reste 2). 429 et date changée : même emplacement, visibilité non mesurée à part.
- Nouveau contrôle 1 (auditeur-telephone, 0cfbba9e74fdca09) : réussi. preuves/telephone/rejeu-{coupure,429,autre,changee}-{320,390}.png et rejeu-reste2-320.png : message visible et focalisé (aussi à 320 px texte 200 %) ; app réexportée index-2fec0867, émulé Chromium ; script-rejeu1.txt, script-rejeu2.txt

## D8, mineur : securite → developpeur
- Constat : application, erreurs quantité et lieu non annoncées ; focus perdu après annulation, trop tard, complet ; bandeau de date affiché sur complet ; symboles des cartes de lieu lus en natif ; deux arrêts de tabulation sur le lieu et second h1 dans le dialogue
- Preuve : .fondateur/preuves/telephone/ (script-app1 à 3, app-complet-320.png)
- Correction proposée : role alert et aria-describedby, annonces natives, focus sur le nouvel état, bandeau masqué, accessibilityLabel, tabIndex unique, aria-level 2
- Essai 1 (developpeur, 52ac8bfdfd61a687) : Erreurs quantité et lieu en role=alert et aria-describedby (annonce native ajoutée) ; focus sur annulée, trop tard, complet ; pas de bandeau de date sur complet ; symboles masqués au lecteur ; un arrêt de tabulation sur le lieu ; titre du dialogue en h2. Web rejoué (focus complet et annulée, attributs) ; focus trop tard et natif non mesurés.
- Nouveau contrôle 1 (auditeur-telephone, 0cfbba9e74fdca09) : réussi. preuves/telephone/script-rejeu2.txt : erreurs en role=alert reliées, focus sur annulée, trop tard et complet, pas de bandeau sur complet, un seul arrêt sur le lieu, titre du dialogue h2 ; natif lu dans le code seulement, non essayé sur appareil

## D9, mineur : securite → developpeur
- Constat : application, Commander.tsx, « Seulement pour vous prévenir » est faux ; bouton sans mention de l'obligation de paiement ; pas de lien Mentions légales
- Preuve : lecture (juriste E1, E2, E6)
- Correction proposée : « Pour vous prévenir en cas d'imprévu et limiter à 5 paniers par numéro. » ; « Commander avec obligation de paiement » ; lien dans ui.tsx
- Essai 1 (developpeur, 52ac8bfdfd61a687) : Aide « … limiter à 5 paniers par numéro », boutons d'envoi « … avec obligation de paiement » (Commander, Réessayer, Confirmer), lien Mentions légales au pied.
- Nouveau contrôle 1 (juriste, bcb3e21d1035fa79) : réussi. relecture du code, E1, E2, E6 conformes

## D10, mineur : securite → developpeur
- Constat : site, /gestion à 320 px et texte à 200 % déborde de 10 px et coupe « janvier »
- Preuve : .fondateur/preuves/telephone/gestion-200-320.png
- Correction proposée : colonnes minmax(0,1fr), numéro autorisé à passer à la ligne, titre plus petit
- Essai 1 (developpeur, 865ffb6ad7d28313) : site/style.css : colonnes minmax(0,1fr), titres de la gestion bornés par la largeur, numéro autorisé à passer à la ligne (site/gestion.js). Essai à 320 px, texte 100 % et 200 % : aucun débordement, « janvier » entier (preuves/developpeur-site/corrections.txt, d10-gestion-320-200.png).
- Nouveau contrôle 1 (auditeur-telephone, 0cfbba9e74fdca09) : réussi. preuves/telephone/rejeu-gestion-200-320.png : largeur 320 sur 320, « janvier » entier ; script-rejeu3.txt

## D11, mineur : juriste → developpeur
- Constat : gestion, « Annuler » sur un retrait passé met la vente en « annulée », la sort des totaux, et la confirmation ne le dit pas
- Preuve : server/app.js annulerEnGestion et 205-210, site/gestion.js:192-193 (lecture juriste et securite)
- Correction proposée : après le retrait, effacer prénom et téléphone sans changer le statut ; bouton et confirmation disent « Effacer les coordonnées »
- Essai 1 (developpeur, 0cfbba9e74fdca09) : après le vendredi du retrait (heure de Paris), DELETE /api/gestion/commandes/:id efface prénom et téléphone sans changer statut ni totaux ; la gestion dit « Effacer les coordonnées » (bouton et confirmation). Test D11 (server/tests/corrections.test.js) et preuves/developpeur/d11-ecran.mjs.txt à 320 px, rouges avant, verts après.
- Nouveau contrôle 1 (securite, 60e10794107b16aa) : réussi. relecture server/app.js:188-194 et site/gestion.js:189-201 ; npm test 48/48 selon le développeur

## D12, mineur, demande : verificateur → PDG
- Constat : PLAN.md, remis à la personne, ne correspond plus au livrable : « le plan est écrit », étapes « À faire », « Fermer un vendredi » et « Annuler toi-même » rangés en « Plus tard » alors que FERMETURES et l annulation en gestion existent ; il annonce « 5 paniers au plus par commande » alors que la règle appliquée est 5 par téléphone et par vendredi, commandes cumulées
- Preuve : PLAN.md sections « Où on en est », « Décidé », « Plus tard », « Les étapes » ; POST /api/commandes : deuxième commande de 3 paniers du même numéro refusée 422 (preuves/verificateur/cas.log)
- Correction proposée : mettre PLAN.md à jour et annoncer à la personne la limite par téléphone
- Essai 1 (PDG, eab5e8d457eacc6b) : PLAN.md mis à jour (état, règle des 5 paniers par téléphone et vendredi, étapes, ajouts faits)
- Nouveau contrôle 1 (verificateur, a5e3a0f4c7120b3f) : réussi. D12 : PLAN.md relu (état, étapes, ajouts faits, limite de 5 par téléphone et par vendredi, conforme au comportement de preuves/verificateur/cas.log). D13 : preuves/verificateur/rejeu-d13.log et rejeu-d13-complet.png, site à 320, 390, 1440 px, 40 restants, 1 restant, complet ; API muette : section absente

## D13, mineur, C16 : verificateur → developpeur
- Constat : site, section « Cette semaine » quand la semaine est complète : « Complet pour ce vendredi » est suivi de « Commande jusqu au mercredi 6 janvier à 20 h », qui laisse croire qu on peut encore commander
- Preuve : .fondateur/preuves/verificateur/site-complet-390.png ; site/accueil.js, fonction charger
- Correction proposée : quand restants vaut 0, remplacer la phrase de limite (par exemple par la date d ouverture de la semaine suivante, comme dans l application)
- Essai 1 (developpeur, a5e3a0f4c7120b3f) : site/accueil.js : à 0 place, la phrase de limite devient « Les commandes pour le vendredi suivant ouvrent le mercredi {date} à 20 h. » Vérifié à 390 px, complet et non complet (preuves/developpeur-site/d13.txt, d13-complet-390.png).
- Nouveau contrôle 1 (verificateur, a5e3a0f4c7120b3f) : réussi. D12 : PLAN.md relu (état, étapes, ajouts faits, limite de 5 par téléphone et par vendredi, conforme au comportement de preuves/verificateur/cas.log). D13 : preuves/verificateur/rejeu-d13.log et rejeu-d13-complet.png, site à 320, 390, 1440 px, 40 restants, 1 restant, complet ; API muette : section absente

## D14, mineur, demande : verificateur → deployeur
- Constat : depuis la correction de D13, distribution/constructions/paniers-web.tar.gz contient l ancien site/accueil.js, et distribution/etat.md dit encore « archive identique aux sources » avec un SHA-256 des sources périmé
- Preuve : archive décompressée : seul site/accueil.js diffère ; sources app server site recalculées e07484a6d57e2ae125c85cf78a3ba2be4d9fa432f21a360809954d8503c80ddf, etat.md annonce a043fdce088624e58470171499e71866644bbfe9a350d4bb1ce8d56d7ac0802a
- Correction proposée : refaire l archive web (hebergement.md), puis reporter dans etat.md ses octets, son SHA-256 et celui des sources
- Essai 1 (deployeur, 585bb6c50addd9f8) : paniers-web.tar.gz refait (208 845 octets), identique aux sources une fois décompressé et essayé ; etat.md mis à jour (SHA-256 archive abf205ae…, sources e07484a6…). Pas de gradle, app/ inchangé.
- Nouveau contrôle 1 (verificateur, 585bb6c50addd9f8) : réussi. paniers-web.tar.gz : 208 845 octets et SHA-256 abf205ae comme dans etat.md ; 28 fichiers identiques aux sources, aucun manquant, ni .env ni tests ni base ; archive décompressée et lancée : pages 200, .env et server/app.js 404, commande 201 ; SHA-256 des sources recalculé e07484a6, comme dans etat.md

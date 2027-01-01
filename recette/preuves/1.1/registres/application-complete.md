# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave : securite → developpeur
- Constat : server/api.mjs, une seule adresse peut prendre les 40 paniers d'une semaine (10 envois de 4, numéros inventés)
- Preuve : aucune limite de paniers acceptés par adresse, seulement 20 tentatives par heure
- Correction proposée : plafond en mémoire de paniers acceptés par adresse sur 24 h, réglable
- Essai 1 (developpeur, 65c9871dc5e30890) : D1 plafond LIMITE_PANIERS_PAR_ADRESSE (12, sur 24 h, refus 429 TROP_DE_PANIERS, rien enregistré), sauf session de gestion valide (cookie désormais Path=/api) ; test ajouté dans server/test/web.test.mjs
- Nouveau contrôle 1 (securite, 65f0690189565ab8) : échec. fenêtre de 24 h : une adresse pouvait encore prendre les 40 paniers d'un vendredi (12+12+12+4 à 24 h d'écart)
- Essai 2 (developpeur, 65f0690189565ab8) : essai 2, plafond compté par adresse ET vendredi, gardé 8 jours, Retry-After jusqu'au mercredi 20 h ; test à +25 h (429) et vendredi suivant (201)
- Nouveau contrôle 2 (securite, ee53dda237012658) : réussi. lecture de server/api.mjs:36 et :83-90, securite.mjs:19-24 et du test web.test.mjs:119-152 (lu, non exécuté par securite)

## D2, mineur : securite → developpeur
- Constat : server/api.mjs, un envoi illisible sur POST /api/commandes est compté sans vérification, la liste d'une adresse grandit sans borne
- Preuve : noter() appelé sans verifier() dans le catch
- Correction proposée : appeler tentatives.verifier avant noter
- Essai 1 (developpeur, 65c9871dc5e30890) : D2 tentatives.verifier avant noter pour les envois illisibles ; test ajouté (400 trois fois puis 429)
- Nouveau contrôle 1 (securite, 65f0690189565ab8) : réussi. lecture de server/api.mjs:69-73, verifier précède noter ; le test de web.test.mjs couvre le cas (lu, non exécuté par securite)

## D3, mineur : securite → juriste
- Constat : du mercredi 20 h au samedi 0 h, les commandes du vendredi suivant ne sont que comptées, la maraîchère ne peut pas les annuler ; textes/confidentialite.md:58 ne dit pas ce délai
- Preuve : listeDeGestion ne rend que le vendredi courant (voulu par produit.md, parcours maraîchère, point 5)
- Correction proposée : préciser le délai dans le texte de confidentialité, code inchangé
- Essai 1 (juriste, 978c83c3262b5bdd) : textes/confidentialite.md et site/confidentialite.html, site/aide.html et les conditions disent le délai (annulation par la maraîchère à partir du samedi 0 h pour le vendredi suivant). Code inchangé.
- Nouveau contrôle 1 (securite, 978c83c3262b5bdd) : réussi. délai décrit dans textes/confidentialite.md:49 et 81, site/confidentialite.html:54 et 75, site/aide.html:32 (lecture)

## D4, mineur, C1 : securite → developpeur
- Constat : app/src/logique/parcours.mjs, messageRefus ne connaît pas TROP_DE_PANIERS et affiche un message générique sans inviter à appeler
- Preuve : lecture du switch ; aucune occurrence de TROP_DE_PANIERS dans app/src
- Correction proposée : texte dédié invitant à appeler la maraîchère, sans durée ; test ; reconstruire app/dist
- Essai 1 (developpeur, ee53dda237012658) : cas TROP_DE_PANIERS ajouté à messageRefus (rien enregistré, appeler la maraîchère, numéro à compléter, aucune durée) ; test ajouté ; app/dist reconstruit ; message vu dans Chrome (.fondateur/preuves/app-plafond.txt)
- Nouveau contrôle 1 (securite, ee53dda237012658) : réussi. app/src/logique/parcours.mjs:15-16 ; le même cas est présent dans app/dist (index-431850cea55d0dce51275add327c6d5b.js). Tests et essai Chrome lus dans ta réponse et dans .fondateur/preuves/app-plafond.txt, non exécutés par moi.

## D5, mineur : gardien → developpeur
- Constat : server/api.mjs, aucun refus ne laisse de trace dans le journal (mot de passe faux, blocage 429 de la gestion, plafonds) : une suite d'essais sur la gestion passe inaperçue
- Preuve : .fondateur/preuves/gardien/essai-serveur.txt : après 5 mots de passe faux, un 6e et un envoi bloqué, la sortie du serveur ne contient que les lignes de démarrage
- Correction proposée : écrire une ligne par refus de connexion de gestion et par blocage 429 (heure, code, statut), sans mot de passe, ni corps, ni prénom, ni téléphone, ni adresse IP ; au plus une ligne par blocage pour ne pas remplir le journal
- Essai 1 (developpeur, 0fd5605c5007db6d) : une ligne sur la sortie d'erreur par mot de passe faux et une par blocage 429 (heure, statut, code, gestion ou commande), sans adresse ni saisie (server/securite.mjs journaliser et compteur, server/api.mjs) ; test ajouté dans server/test/gestion.test.mjs ; README.md, section Journal
- Nouveau contrôle 1 (gardien, fdb8c2484b8cb7ae) : réussi. .fondateur/preuves/gardien/essai-d5.txt (5 faux puis blocage : 5 lignes 401 et 1 ligne 429, ni adresse ni saisie ; 1 ligne par blocage pour paniers et tentatives ; rien sur les accès permis) ; essai-serveur.txt (121 ok) et essai-navigateur.txt (21 ok) sans échec

## D6, mineur, C4 : gardien → juriste
- Constat : textes/a-valider.md:15 annonce l'adresse IP gardée 1 h en mémoire pour 20 tentatives par heure ; depuis la correction de D1, le serveur garde aussi adresse + vendredi des paniers acceptés pendant 8 jours
- Preuve : server/api.mjs:36 et :83-90 (compteur paniers, clé adresse et vendredi) ; textes/confidentialite.md:26 ne parle que des envois de commande et ne donne pas de durée
- Correction proposée : ajouter à a-valider.md le plafond de paniers (adresse IP, 8 jours au plus, en mémoire) et dire dans la politique de confidentialité la durée de ce compte
- Essai 1 (juriste, 978c83c3262b5bdd) : textes/a-valider.md §1 détaille les trois comptes par adresse IP (1 h, 8 jours au plus, 15 min). La politique donne ces durées dans « Votre adresse réseau » et annonce le plafond de 12 paniers, repris dans les conditions.
- Nouveau contrôle 1 (gardien, 978c83c3262b5bdd) : réussi. textes/a-valider.md:17-19 et textes/confidentialite.md:30-32 donnent 1 h, 8 jours au plus et 15 min, comme server/api.mjs:34-36 ; .fondateur/preuves/gardien/essai-d6.txt : page servie /confidentialite identique à la section source, chaque compte tenu avant le terme et oublié après ; absence d'adresse au journal vue dans essai-d5.txt

## D7, mineur : auditeur-telephone → developpeur
- Constat : Android et iOS, lecteur d'écran : erreurs et refus non annoncés. app/src/ui/composants.js (Erreur) n'a ni accessibilityLiveRegion ni announceForAccessibility ; les role="alert" et role="status" de ecrans/Commander.js (refus serveur, sans réponse, date dépassée, « Il reste n paniers ») et MaCommande.js (échec d'annulation) n'annoncent rien en natif ; montrer() appelle .focus() sur un bouton ou une carte, ce qui ne déplace pas le lecteur d'écran
- Preuve : lecture du code, non essayé sur appareil. react-native 0.88.2 : ReactAccessibilityDelegate.kt:678 (ALERT ne pose qu'une roleDescription), RCTViewManager.m:31 (alert = aucun trait iOS)
- Correction proposée : en natif, AccessibilityInfo.announceForAccessibility(texte) à l'apparition de chaque message (un petit composant commun), après montrer() pour la première erreur de saisie
- Essai 1 (developpeur, c8c181d1656cf08a) : D7 : annoncer() et <Message> (ui/composants.js) appellent announceForAccessibilityWithOptions (file d'attente) en natif pour les refus, l'échec de chargement, la date dépassée, la quantité bloquée, l'échec d'annulation, la confirmation et le bandeau hors réseau ; la première erreur de saisie est annoncée après le focus. D8 : fenêtre dans un ScrollView avec marges de sécurité et supportedOrientations portrait et paysage ; minHeight au lieu de height pour le champ et les ronds. D9 : marges gauche et droite sur l'en-tête et la barre. D10 : le bouton de l'encadré reçoit le focus s'il était perdu. app/dist reconstruit ; D8 (320x200) et D10 rejoués dans Chrome ; D7, D9 et la part native de D8 non essayés sur appareil (export Android réussi avant D14-D15)
- Contrôle bloqué (auditeur-telephone, 978c83c3262b5bdd) : ni appareil ni émulateur Android/iOS. Relu seulement : D7, annoncer() et <Message> branchés sur erreurs, refus, date, échec d'annulation (announceForAccessibilityWithOptions présent dans react-native 0.88.2) ; D9, marges.left et right posées sur l'en-tête et la barre. Lecture conforme, comportement non essayé
- Décision (PDG) : correction gardée, à essayer sur de vrais appareils avant toute soumission aux magasins. Raison : défauts mineurs propres à Android et iOS, code relu par l'auditeur, aucun appareil disponible ici

## D8, mineur : auditeur-telephone → developpeur
- Constat : Android et iOS, grands textes ou paysage : la fenêtre d'annulation (app/src/ecrans/MaCommande.js, Modal) ne défile pas, ses boutons peuvent sortir de l'écran ; le champ (Commander.js, saisie height 52) et les ronds − + (48 × 48 fixes) risquent de rogner leur texte aux plus grandes tailles
- Preuve : lecture du code, non essayé sur appareil (sur le web à 320x256, les deux boutons restent visibles, preuves/audit-tel/app-fenetre-320x256.png)
- Correction proposée : envelopper la fenêtre dans un ScrollView (contentContainerStyle flexGrow 1, centré) avec les marges de sécurité ; minHeight au lieu de height pour le champ et les ronds
- Essai 1 (developpeur, c8c181d1656cf08a) : D7 : annoncer() et <Message> (ui/composants.js) appellent announceForAccessibilityWithOptions (file d'attente) en natif pour les refus, l'échec de chargement, la date dépassée, la quantité bloquée, l'échec d'annulation, la confirmation et le bandeau hors réseau ; la première erreur de saisie est annoncée après le focus. D8 : fenêtre dans un ScrollView avec marges de sécurité et supportedOrientations portrait et paysage ; minHeight au lieu de height pour le champ et les ronds. D9 : marges gauche et droite sur l'en-tête et la barre. D10 : le bouton de l'encadré reçoit le focus s'il était perdu. app/dist reconstruit ; D8 (320x200) et D10 rejoués dans Chrome ; D7, D9 et la part native de D8 non essayés sur appareil (export Android réussi avant D14-D15)
- Contrôle bloqué (auditeur-telephone, 978c83c3262b5bdd) : partie web rejouée (fenêtre à 320x256, 320x200, 568x320 : titre et boutons atteignables, focus, Échap ; champ 52 et ronds 48 inchangés ; rejeu-app.txt). Grands textes et paysage sur Android/iOS non essayés, faute d'appareil
- Décision (PDG) : correction gardée, à essayer sur de vrais appareils avant toute soumission aux magasins. Raison : défauts mineurs propres à Android et iOS, code relu par l'auditeur, aucun appareil disponible ici

## D9, mineur : auditeur-telephone → developpeur
- Constat : Android et iOS en paysage (orientation libre) : l'en-tête (app/App.js, s.entete) et la barre du bas (app/src/ui/Barre.js) ignorent les marges de sécurité gauche et droite, l'encoche peut couvrir le signe ou un onglet
- Preuve : lecture du code : seuls marges.top et marges.bottom sont appliquées ; non essayé sur appareil
- Correction proposée : ajouter paddingLeft marges.left et paddingRight marges.right à l'en-tête et à la barre
- Essai 1 (developpeur, c8c181d1656cf08a) : D7 : annoncer() et <Message> (ui/composants.js) appellent announceForAccessibilityWithOptions (file d'attente) en natif pour les refus, l'échec de chargement, la date dépassée, la quantité bloquée, l'échec d'annulation, la confirmation et le bandeau hors réseau ; la première erreur de saisie est annoncée après le focus. D8 : fenêtre dans un ScrollView avec marges de sécurité et supportedOrientations portrait et paysage ; minHeight au lieu de height pour le champ et les ronds. D9 : marges gauche et droite sur l'en-tête et la barre. D10 : le bouton de l'encadré reçoit le focus s'il était perdu. app/dist reconstruit ; D8 (320x200) et D10 rejoués dans Chrome ; D7, D9 et la part native de D8 non essayés sur appareil (export Android réussi avant D14-D15)
- Contrôle bloqué (auditeur-telephone, 978c83c3262b5bdd) : ni appareil ni émulateur Android/iOS. Relu seulement : D7, annoncer() et <Message> branchés sur erreurs, refus, date, échec d'annulation (announceForAccessibilityWithOptions présent dans react-native 0.88.2) ; D9, marges.left et right posées sur l'en-tête et la barre. Lecture conforme, comportement non essayé
- Décision (PDG) : correction gardée, à essayer sur de vrais appareils avant toute soumission aux magasins. Raison : défauts mineurs propres à Android et iOS, code relu par l'auditeur, aucun appareil disponible ici

## D10, mineur : auditeur-telephone → developpeur
- Constat : /app/ : quand la limite est passée, le bouton « Commander… » est remplacé par l'encadré et le focus retombe sur <body> ; au clavier ou au lecteur d'écran on perd sa place
- Preuve : preuves/audit-tel/parcours-clavier-etats.txt, ligne « date: alertes » (activeElement = BODY), horloge d'essai 2027-01-06T19:59:15
- Correction proposée : app/src/ecrans/Commander.js, à l'apparition de l'encadré, donner le focus à son bouton (web : ref.focus()) ou à l'encadré (tabIndex -1)
- Essai 1 (developpeur, c8c181d1656cf08a) : D7 : annoncer() et <Message> (ui/composants.js) appellent announceForAccessibilityWithOptions (file d'attente) en natif pour les refus, l'échec de chargement, la date dépassée, la quantité bloquée, l'échec d'annulation, la confirmation et le bandeau hors réseau ; la première erreur de saisie est annoncée après le focus. D8 : fenêtre dans un ScrollView avec marges de sécurité et supportedOrientations portrait et paysage ; minHeight au lieu de height pour le champ et les ronds. D9 : marges gauche et droite sur l'en-tête et la barre. D10 : le bouton de l'encadré reçoit le focus s'il était perdu. app/dist reconstruit ; D8 (320x200) et D10 rejoués dans Chrome ; D7, D9 et la part native de D8 non essayés sur appareil (export Android réussi avant D14-D15)
- Nouveau contrôle 1 (auditeur-telephone, 978c83c3262b5bdd) : réussi. preuves/audit-tel/rejeu-app.txt et r-d10-clavier.png : horloge 2027-01-06T19:59:15, Entrée après 20 h, focus sur « Commander pour le 15… », Entrée mène à la confirmation. npm non rejoué par l'auditeur

## D11, mineur : auditeur-telephone → developpeur
- Constat : site, texte agrandi à 200 % à 320 et 390 px : défilement horizontal sur les pages légales (confidentialite.html 459 px de large, titre « confidentialité » coupé ; aide.html 367 px et conditions.html 360 px à 320 ; mentions.html 387 px à 320)
- Preuve : preuves/audit-tel/parcours-gestion-site.txt (lignes texte200, scrollWidth) et s-conf-320-texte200.png ; racine passée à 200 %. À 100 %, aucun débordement
- Correction proposée : site/style.css : .page { overflow-wrap: break-word } et hyphens: auto sur .page h1 (ou borne basse du h1 en vw), puis rejouer les quatre pages
- Essai 1 (developpeur, 0f04b02225098a81) : D11 .page { overflow-wrap: break-word } et césures douces dans le h1 de confidentialite.html (site/style.css). D12 aria-describedby="perdue" sur #mot-de-passe à la perte de session (gestion/gestion.js). D13 nom accessible des boutons avec numéro, quantités et lieu ; ligne #fenetre-laquelle dans la fenêtre, vidée à la fermeture (gestion/gestion.js, index.html, gestion.css). Rejeu développeur : .fondateur/preuves/lot6-corrections.txt (13 ok) et lot6-parcours.txt (37 ok)
- Nouveau contrôle 1 (auditeur-telephone, 59310def6a094c24) : réussi. preuves/audit-tel/rejeu-lot6.txt et rejeu-controle-web.txt. D11 : 4 pages légales à 320 et 390 px, racine 200 %, scrollWidth égal à la largeur. D12 : champ décrit par « Reconnectez-vous… », remplacé par l'erreur, absent après déconnexion volontaire. D13 : noms et fenêtre distinguent trois « Ana », ligne vidée à la fermeture, boutons visibles à 320x256, axe 0. Émulé, sans lecteur d'écran

## D12, mineur : auditeur-telephone → developpeur
- Constat : /gestion, session perdue : « Reconnectez-vous pour voir la liste. » (#perdue) n'est pas annoncé ; le focus part sur le champ mot de passe, qui n'y est pas relié
- Preuve : gestion/index.html (p#perdue sans role ni lien) et gestion/gestion.js montrerConnexion() (lecture du code ; affichage et focus joués, parcours-gestion-site.txt « session perdue »)
- Correction proposée : aria-describedby="perdue" sur #mot-de-passe quand la session est perdue (à concilier avec signaler(), qui retire l'attribut)
- Essai 1 (developpeur, 0f04b02225098a81) : D11 .page { overflow-wrap: break-word } et césures douces dans le h1 de confidentialite.html (site/style.css). D12 aria-describedby="perdue" sur #mot-de-passe à la perte de session (gestion/gestion.js). D13 nom accessible des boutons avec numéro, quantités et lieu ; ligne #fenetre-laquelle dans la fenêtre, vidée à la fermeture (gestion/gestion.js, index.html, gestion.css). Rejeu développeur : .fondateur/preuves/lot6-corrections.txt (13 ok) et lot6-parcours.txt (37 ok)
- Nouveau contrôle 1 (auditeur-telephone, 59310def6a094c24) : réussi. preuves/audit-tel/rejeu-lot6.txt et rejeu-controle-web.txt. D11 : 4 pages légales à 320 et 390 px, racine 200 %, scrollWidth égal à la largeur. D12 : champ décrit par « Reconnectez-vous… », remplacé par l'erreur, absent après déconnexion volontaire. D13 : noms et fenêtre distinguent trois « Ana », ligne vidée à la fermeture, boutons visibles à 320x256, axe 0. Émulé, sans lecteur d'écran

## D13, mineur : auditeur-telephone → developpeur
- Constat : /gestion, deux clients au même prénom : deux boutons nommés « Annuler cette commande de Ana » et la fenêtre « Annuler la commande de Ana ? » ne dit pas laquelle part
- Preuve : preuves/audit-tel/parcours-gestion-site.txt, arbre d'accessibilité à 390 px (deux « Ana »)
- Correction proposée : gestion/gestion.js : ajouter le numéro (ou le lieu) au texte de la fenêtre et au nom accessible du bouton, en gardant le texte visible au début
- Essai 1 (developpeur, 0f04b02225098a81) : D11 .page { overflow-wrap: break-word } et césures douces dans le h1 de confidentialite.html (site/style.css). D12 aria-describedby="perdue" sur #mot-de-passe à la perte de session (gestion/gestion.js). D13 nom accessible des boutons avec numéro, quantités et lieu ; ligne #fenetre-laquelle dans la fenêtre, vidée à la fermeture (gestion/gestion.js, index.html, gestion.css). Rejeu développeur : .fondateur/preuves/lot6-corrections.txt (13 ok) et lot6-parcours.txt (37 ok)
- Nouveau contrôle 1 (auditeur-telephone, 59310def6a094c24) : réussi. preuves/audit-tel/rejeu-lot6.txt et rejeu-controle-web.txt. D11 : 4 pages légales à 320 et 390 px, racine 200 %, scrollWidth égal à la largeur. D12 : champ décrit par « Reconnectez-vous… », remplacé par l'erreur, absent après déconnexion volontaire. D13 : noms et fenêtre distinguent trois « Ana », ligne vidée à la fermeture, boutons visibles à 320x256, axe 0. Émulé, sans lecteur d'écran

## D14, grave, C1, C3 : testeur → developpeur
- Constat : app/src/logique/parcours.mjs:commander, après une réponse perdue non réessayée, une nouvelle commande faite la semaine suivante affiche « C'est noté » pour l'ancien vendredi déjà passé ; la nouvelle commande n'est pas enregistrée
- Preuve : mardi 5 janvier 10 h, 1 grand, réponse coupée ; lundi 11 janvier, le formulaire dit « Retrait vendredi 15 janvier », 2 petits, Commander : écran « 1 grand panier, vendredi 8 janvier », base = 1 ligne du 8, rien pour le 15. Test rouge : app/test/bout-en-bout.test.mjs (« une semaine après une réponse perdue »)
- Correction proposée : quand la commande rendue par le 201 ne correspond pas à ce qui vient d'être saisi (vendredi, quantités, lieu), ne pas afficher « C'est noté » : dire qu'un envoi précédent avait été enregistré, garder la saisie, et laisser le clic suivant créer la nouvelle commande avec la clé renouvelée
- Essai 1 (developpeur, c8c181d1656cf08a) : D14 : après un 201, si la commande rendue diffère de la saisie (vendredi, quantités, lieu), issue « ancienne » : pas de « C'est noté », message qui nomme la commande retrouvée (gardée dans « Ma commande ») et dit que la saisie n'est pas commandée ; saisie conservée, clé renouvelée, le clic suivant la commande. Le nouvel essai à saisie identique rend toujours la commande existante. D15 : magasin.envoi() relit la clé dans le coffre à chaque appel, la mémoire ne sert que si l'appareil ne garde rien. npm test 55/55 (les deux tests rouges passent), app/dist reconstruit, cas rejoués dans Chrome (.fondateur/preuves/app-rejeu-d7-d15.txt)
- Nouveau contrôle 1 (testeur, 978c83c3262b5bdd) : réussi. copie propre eb290553b862d58f, Chrome : D14 (ancienne commande nommée, pas de « C'est noté », second geste enregistre le 15) et D15 (deux onglets, deux commandes) réussis ; npm test 55/55 ; parcours 45/45. .fondateur/preuves/lot8-rejeu.txt

## D15, mineur, C1 : testeur → developpeur
- Constat : app/src/logique/magasin.mjs:envoi, la clé d'envoi est gardée en mémoire (cleEnMemoire) ; avec deux onglets ouverts, la commande passée dans le second n'est pas enregistrée et il affiche « C'est noté » avec la commande du premier
- Preuve : ouvrir /app/ dans deux onglets ; onglet 1 : 1 grand à la ferme ; onglet 2 : 2 petits au café, autre prénom : écran « 1 grand panier, à la ferme », base = 1 ligne. Test rouge : app/test/bout-en-bout.test.mjs (« deux onglets »)
- Correction proposée : dans envoi(), relire la clé dans le coffre à chaque appel et ne garder la copie en mémoire que si le coffre ne répond pas
- Essai 1 (developpeur, c8c181d1656cf08a) : D14 : après un 201, si la commande rendue diffère de la saisie (vendredi, quantités, lieu), issue « ancienne » : pas de « C'est noté », message qui nomme la commande retrouvée (gardée dans « Ma commande ») et dit que la saisie n'est pas commandée ; saisie conservée, clé renouvelée, le clic suivant la commande. Le nouvel essai à saisie identique rend toujours la commande existante. D15 : magasin.envoi() relit la clé dans le coffre à chaque appel, la mémoire ne sert que si l'appareil ne garde rien. npm test 55/55 (les deux tests rouges passent), app/dist reconstruit, cas rejoués dans Chrome (.fondateur/preuves/app-rejeu-d7-d15.txt)
- Nouveau contrôle 1 (testeur, 978c83c3262b5bdd) : réussi. copie propre eb290553b862d58f, Chrome : D14 (ancienne commande nommée, pas de « C'est noté », second geste enregistre le 15) et D15 (deux onglets, deux commandes) réussis ; npm test 55/55 ; parcours 45/45. .fondateur/preuves/lot8-rejeu.txt

## D16, mineur : auditeur-telephone → developpeur
- Constat : accueil du site, texte à 200 % à 320 px : défilement horizontal (344 px), le h1 « … vendredi. » dépasse. Présent dès le premier passage, hors du périmètre de D11
- Preuve : preuves/audit-tel/rejeu-accueil-200.txt et r-index-320-200.png
- Correction proposée : site/style.css : h1 de l'accueil avec overflow-wrap: break-word, ou taille en min(clamp(…), 18vw) ; rejouer à 320 et 390 px
- Essai 1 (developpeur, 422759987c408132) : D16 overflow-wrap: break-word sur .vedette-texte (site/style.css) et césure douce dans « vendredi » du h1 (site/index.html). Rejeu développeur : .fondateur/preuves/lot6-d16.txt (5 ok)
- Nouveau contrôle 1 (auditeur-telephone, 61b2af832796258a) : réussi. preuves/audit-tel/rejeu-d16.txt et r-d16-320-200.png : accueil à 320, 390, 768, 1440 px, racine 100 et 200 %, scrollWidth égal à la largeur ; h1 lu en entier ; controle_web 0 défaut. Émulé

## D17, mineur, C9 : securite → juriste
- Constat : la politique ne décrit pas tout ce que fait le code (données conservées sans durée, usages de l'adresse IP, contenu gardé sur l'appareil, trousseau iOS)
- Preuve : server/base.mjs:22-37, server/api.mjs:36 et 98-105, app/src/logique/magasin.mjs, app/src/plateforme/coffre.js:14-26
- Correction proposée : compléter textes/ et site/*.html, avec une durée pour les données conservées
- Essai 1 (juriste, 978c83c3262b5bdd) : politique, aide et carte des données décrivent les données conservées, les usages de l'adresse IP, le journal des refus, le contenu de l'appareil, le trousseau iOS, le cookie de gestion. Durée annoncée : aujourd'hui sans limite.
- Nouveau contrôle 1 (securite, 978c83c3262b5bdd) : réussi. les quatre écarts sont couverts, textes/confidentialite.md:17, 26-36, 44, 59-61, 67 et site/aide.html:36, 43 (lecture)

## D18, mineur, C1 : testeur → developpeur
- Constat : app/src/ecrans/Commander.js, semaine complète : le message « Un envoi précédent avait bien été enregistré » (issue ancienne) n'est jamais affiché, car il est dans le bloc masqué quand ferme = complet et pas d'envoi en attente
- Preuve : 39 paniers pris ; 1 grand, ferme, réponse coupée (prend la dernière place) ; changer le lieu pour le café et renvoyer : écran « Complet pour vendredi 8 janvier » seul ; la commande est pourtant dans « Ma commande ». Script .fondateur/preuves/lot8-rejeu.mjs.txt
- Correction proposée : afficher ce message hors du bloc « ferme » (ou garder le formulaire ouvert pour l'issue ancienne)
- Essai 1 (developpeur, 7752bd3c83b16323) : le message du refus est affiché aussi quand la semaine est complète (Commander.js) ; la phrase « touchez de nouveau le bouton » est à part et n'est pas affichée en semaine complète ; app/dist reconstruit ; cas rejoué dans Chrome (.fondateur/preuves/app-rejeu-d18.txt)
- Nouveau contrôle 1 (testeur, 7752bd3c83b16323) : réussi. copie propre 7752bd3c83b16323, Chrome : message visible en semaine complète, sans invitation à toucher un bouton ; D14, D15 et parcours toujours réussis (45, 7, 9, 24 sur autant) ; npm test 55/55. .fondateur/preuves/lot8-rejeu.txt

## D19, mineur, C8 : deployeur → developpeur
- Constat : app/app.config.js, l'APK construit demande USE_BIOMETRIC et USE_FINGERPRINT, inutilisées
- Preuve : aapt2 dump badging sur l'APK release de 7752bd3c83b16323 ; ajoutées par androidx.biometric 1.1.0 (expo-secure-store) ; aucun requireAuthentication dans app/src
- Correction proposée : les ajouter à AUTORISATIONS_BLOQUEES, npm test, reconstruire l'APK et l'AAB
- Essai 1 (developpeur, 08e0bb019e279789) : USE_BIOMETRIC et USE_FINGERPRINT ajoutées à AUTORISATIONS_BLOQUEES ; coffre.js n'emploie pas requireAuthentication, seul cas où le module s'en sert ; npm test 55/55 ; introspect : les deux marquées « remove ». APK non reconstruit ni essayé par moi
- Nouveau contrôle 1 (deployeur, aebb52657ffecb55) : réussi. APK et AAB reconstruits (empreinte 08e0bb019e279789) ; aapt2 dump badging et bundletool dump manifest ne listent plus USE_BIOMETRIC ni USE_FINGERPRINT. Démarrage de l application non essayé (ni émulateur ni appareil).

## D20, mineur, C1 : verificateur → developpeur
- Constat : app/src/ecrans/MaCommande.js:19, la carte d'une commande annulée (par le client ou par la maraîchère) affiche toujours « … € à payer sur place », au-dessus de « Commande annulée »
- Preuve : .fondateur/preuves/verif/annulee-390.png : « 14 € à payer sur place » puis « Commande annulée. Les paniers sont remis à disposition. »
- Correction proposée : n'afficher la ligne du montant que si la commande est active (ou « rien à payer »), puis reconstruire app/dist, APK et AAB
- Essai 1 (developpeur, b7b3cbc81040aee8) : MaCommande.js n'affiche le montant que si la commande est active ; npm test réussi, app/dist reconstruit, annulation par le client rejouée dans Chrome (.fondateur/preuves/app-rejeu-d20.txt) ; même branche pour une annulation par la maraîchère, non rejouée. APK et AAB non reconstruits (lot 7)
- Nouveau contrôle 1 (verificateur, 38429566e5dde544) : réussi. .fondateur/preuves/verif/rejeu.txt et r-annulee-*.png : montant présent si active, absent après annulation par le client (et après rechargement) et par la maraîchère ; app/dist identique à un export neuf ; code de l'APK et de l'AAB identique à un export Android neuf (hermesc, hors infos de débogage)

## D21, mineur : verificateur → developpeur
- Constat : /gestion, écran de connexion à 320 px avec texte à 200 % : défilement horizontal (395 px), « commandes » du h1 dépasse
- Preuve : .fondateur/preuves/verif/gestion200.txt et gestion-200-connexion.png ; la liste connectée reste à 320 px
- Correction proposée : gestion/gestion.css, h1 { overflow-wrap: break-word } (ou borne basse de la taille en vw), puis rejouer à 320 px
- Essai 1 (developpeur, 17452f793ed803c6) : D21 overflow-wrap: break-word sur le h1 de la gestion (gestion/gestion.css) et césure douce dans « commandes » (gestion/index.html). Rejeu développeur : .fondateur/preuves/lot6-d21.txt (6 ok à 320 et 390 px, texte à 200 %)
- Nouveau contrôle 1 (verificateur, 38429566e5dde544) : réussi. .fondateur/preuves/verif/rejeu.txt et r-gestion-*-200.png : connexion et liste à 320 et 390 px, texte à 100 et 200 %, scrollWidth égal à la largeur ; titre lu « Gestion des commandes » ; axe sans violation

## D22, mineur, C8 : verificateur → deployeur
- Constat : distribution/etat.md « Sources » annonce ab77053012736e68 ; la commande documentée donne aujourd'hui a51a2925e711f029 car .gitignore a été modifié après le calcul
- Preuve : copie sans distribution/ ni node_modules : a51a2925e711f029 ; la même sans les lignes « fichiers de magasin » de .gitignore : ab77053012736e68
- Correction proposée : recalculer après toutes les retouches et reporter la valeur dans etat.md
- Essai 1 (deployeur, 38429566e5dde544) : empreinte des sources recalculée après toutes les retouches (f114274f28bcd3cd) et reportée dans distribution/etat.md ; APK et AAB reconstruits (D20), SHA-256 et tailles mis à jour, manifestes relus ; aucun code modifié
- Nouveau contrôle 1 (verificateur, 38429566e5dde544) : réussi. commande documentée sur une copie neuve : f114274f28bcd3cd, comme distribution/etat.md ; SHA-256 de l'APK et de l'AAB identiques à etat.md

## D23, mineur, C9 : verificateur → juriste
- Constat : textes/a-valider.md §2 et §4 ne disent rien de firebase-messaging, firebase-installations, datatransport ni installreferrer signalés par lots/7-deployeur.md ; la personne qui valide ce document ne voit pas la question (seul google-play.md la porte)
- Preuve : grep -rniE "firebase|installreferrer|datatransport" textes site : aucune ligne ; composants présents dans le manifeste de l'APK (aapt2 dump xmltree)
- Correction proposée : ajouter au §2 (non vérifié) et au §4 ces bibliothèques, l'absence de configuration Firebase et l'observation réseau à faire avant de répondre « Non » aux identifiants
- Essai 1 (juriste, b7b3cbc81040aee8) : textes/a-valider.md §2 et §4 mentionnent firebase-messaging, firebase-installations, datatransport et installreferrer ; réponses aux magasins en attente d'un relevé réseau sur appareil.
- Nouveau contrôle 1 (verificateur, 38429566e5dde544) : réussi. textes/a-valider.md §2 (ligne 35 et relevé à faire) et §4 (identifiants, activité et diagnostics en attente)

## D24, mineur, C8 : verificateur → deployeur
- Constat : distribution/google-play.md, « Déclarations proposées », n'a pas suivi textes/a-valider.md §4 révisé : « Partage : Non » sans réserve, pas de ligne « Activité, diagnostics : en attente »
- Preuve : a-valider.md §4 : partage « Non, sous réserve du relevé réseau », activité et diagnostics « En attente » ; google-play.md : partage « Non », aucune ligne activité ou diagnostics
- Correction proposée : reporter la réserve et la ligne « En attente » dans google-play.md (document seul, rien à reconstruire)
- Décision (PDG) : laissé, à reporter avant de remplir la déclaration Google Play. Raison : document interne au dossier de magasin, invisible à l'usage ; la réponse reste de toute façon à confirmer par un relevé réseau sur téléphone

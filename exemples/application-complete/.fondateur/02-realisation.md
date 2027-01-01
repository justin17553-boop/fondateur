---
role: pdg
execution: direction
entrees: .fondateur/00-cadrage.md, .fondateur/01-brief.md, .fondateur/lots/
statut: pret
candidat: 585bb6c50addd9f8
---
## Périmètre
Serveur, site, gestion, application (web, Android, iPhone), dossier des magasins. Rien de publié.
## Données
Faits d'activite.md (activité fictive) ; clients fictifs dans les essais.
## Résultats
server/, site/, app/, distribution/, LISEZMOI.md, PLAN.md. Lancer : GESTION_MOT_DE_PASSE=… npm start, puis /, /app/, /gestion.
## Preuves
npm test serveur 48/48, application 8/8, tests/ 9/9 (rapportés par testeur et deployeur). D1 à D14 recontrôlés.
Non vérifié : appareil Android, iPhone, HTTPS, relais réel.
## Dépendances
Nom légal, adresses, hébergeur, domaine, comptes, clé : la personne.
## Corrections
D1 à D14, voir .fondateur/corrections.md.
## Critères
C1 : le site s'ouvre sans compte, présente l'activité avec les faits de `activite.md` (prix, lieux, horaires, limite) et mène à l'application.
C2 : dans l'application web, on commande un panier de bout en bout, on revoit sa commande après rechargement et on l'annule avant la limite.
C3 : avant le mercredi 20 h (Europe/Paris) la commande vise le vendredi de la semaine, ensuite le suivant ; après la limite, l'annulation est refusée avec une phrase claire.
C4 : 20 demandes simultanées quand il reste 5 paniers : 5 paniers acceptés, jamais plus de 40 par vendredi en base.
C5 : la liste de la semaine est lisible sur téléphone avec le mot de passe, et refusée sans lui ; aucune autre route ne rend le prénom ou le téléphone d'autrui.
C6 : seuls le prénom et le téléphone sont demandés ; effacement à l'annulation et 30 jours après le retrait.
C7 : aucun défilement horizontal à 320 px, site, application web et gestion ; parcours faisable au clavier, contrastes 4,5:1.
C8 : un APK et un AAB se construisent ; le projet iOS se génère et le paquet JavaScript iOS s'exporte sans erreur ; chaque canal a sa ligne honnête dans `distribution/etat.md`.
C9 : `distribution/` contient fiches Google Play et App Store dans les limites de caractères, captures tirées de l'application réelle, déclarations préparées, et la liste des gestes que seule la personne peut faire ; politique de confidentialité ouvrable depuis l'application.
C10 : `LISEZMOI.md` permet de lancer le tout depuis une copie neuve.
C11 : les dix couleurs du §3 sont des variables uniques (site et application) ; toute paire texte/fond mesure au moins 4,5:1, tout contour utile 3:1.
C12 : aucune police, image ou script chargé depuis un autre domaine.
C13 : le logo, le visuel et l'icône de `site/assets/` sont ceux affichés ; l'icône de l'application n'est pas l'icône Expo par défaut.
C14 : à 390 × 844, l'accueil montre le titre, le bouton « Commander un panier » et le début du visuel sans défiler.
C15 : le casier montre autant de cases prises que `capacite − restants`, la phrase donne le même nombre ; il est absent si l'API ne répond pas.
C16 : chaque état des tableaux du §6 s'affiche avec son texte et son action.
C17 : serveur coupé pendant l'envoi : la saisie reste, et « Réessayer » ne crée qu'une commande.
C18 : l'annulation demande confirmation ; après la limite, le bouton est remplacé par la phrase.
C19 : la gestion groupe par lieu, affiche les totaux, appelle au toucher du numéro, et ne garde rien à l'écran après déconnexion ou 401.
C20 : à 320 px et texte à 200 %, la barre d'action ne cache ni champ ni bouton ; cibles d'au moins 44 px.
C21 : aucun badge ni lien de magasin tant que l'application n'y est pas publiée.
C22 : tous les `[à compléter : …]` restent visibles comme tels ; aucun fait absent de `activite.md` ou du cadrage.

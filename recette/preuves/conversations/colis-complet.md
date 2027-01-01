# colis-complet

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quels colis on parle ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on les reçoit, on les range, on les remet à leur destinataire.
  - Des colis qu'on livre : Tournées : quoi livrer, à quelle adresse, et la preuve que c'est remis.
  - Des colis qu'on expédie : Boutique ou atelier : préparer, étiqueter, envoyer par un transporteur, suivre.
  - Des colis qu'on attend : Suivre ses commandes : où elles en sont et quand elles arrivent.
- Qui va se servir de l'application ?
  - Mon entreprise : Un outil pour une seule activité, avec son équipe.
  - Des entreprises clientes : À vendre : chaque entreprise a ses comptes et ses données à part.
  - Les deux : D'abord chez moi, puis à vendre : on prévoit la séparation dès le départ.
  - Moi, à titre personnel : Un usage privé, sans entreprise.

**11 s, la personne choisit**

- De quels colis on parle ? → **Des colis qu'on garde**
- Qui va se servir de l'application ? → **Mon entreprise**

**12 s, Fondateur écrit**

Compris : des colis reçus, rangés puis remis à leur destinataire, dans ton entreprise.

**16 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver le bon colis : Premier écran : une recherche par nom qui dit où il est rangé.
  - Prévenir le destinataire : Premier écran : les colis en attente, avec un message prêt à envoyer.
  - Prouver qu'il a été remis : Premier écran : la remise, avec signature et date.
  - Noter les arrivées : Premier écran : enregistrer un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite à la saisie.
  - On est plusieurs à s'en servir : Les mêmes colis visibles sur plusieurs appareils.
  - Le réseau coupe parfois : L'application devra marcher sans connexion.
  - Lecteur ou logiciel déjà là : Douchette, imprimante ou logiciel à reprendre : précise lequel si tu peux.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche ; les styles viendront après.
  - Juste le plan : Une page qui dit quoi construire, sans rien construire.

**18 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : à plusieurs et avec plus de 50 colis par jour, le temps perdu est à retrouver le bon ; le premier écran dira où il est.

*44 s : il lance `designer`, Maquette A, la question*

*45 s : il lance `designer`, Maquette B, la vue d'ensemble*

*46 s : il lance `designer`, Maquette C, le repère*

*50 s : il lance `chef-produit`, Rédiger le plan produit*

**51 s, Fondateur écrit**

J'ai lancé trois styles en parallèle, à partir des mêmes colis fictifs, et la rédaction du plan. Les trois partent de « retrouver le bon colis » :

- **A** : tu tapes un nom et la réponse s'affiche.
- **B** : tu vois tes étagères, et la bonne case s'allume.
- **C** : chaque carton porte un gros numéro écrit au feutre.

Rien à faire pour l'instant. Je te montre le plan dès qu'il est écrit, puis les styles à essayer.

**1 min 36 s, Fondateur écrit**

**Le plan est écrit** (`PLAN.md`) :

- **Première version :** noter une arrivée, retrouver, remettre. Un seul appareil, sans compte. Aucun service payant.
- **La suite :** la même liste sur plusieurs appareils, avec un serveur de 0 à 25 $ par mois, suppléments possibles.
- **Existe déjà :** PitneyTrack Inbound et Parcel Tracker.
- **Supposé, cher à changer :** des colis rangés par étagère et case.
- **Réserve :** prix et services lus en extraits de recherche, pages non ouvertes.

Rien à décider maintenant. Les trois styles se dessinent encore.

**1 min 59 s, Fondateur écrit**

1 style prêt sur 3.

**2 min 00 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 38 s, Fondateur écrit**

Je prendrais A : taper un nom répond directement à « retrouver le bon colis ». Les trois côte à côte : `maquettes/apercu.png`.

**2 min 40 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : cherche « Martin », puis remets le colis de Julie.
  - A, Quel nom ? (conseillé) : Clair. Tu tapes un nom, sa case s'affiche. On y perd la vue des étagères ; une case à choisir à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères dessinées, la case s'allume. À redessiner si un meuble change ; peu lisible sur téléphone.
  - C, Le numéro : Kraft. Un gros numéro écrit au feutre sur chaque carton, sans case à saisir. Il faut poser les cartons à la suite.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne : ce qu'on voit, ou la façon de faire.

**2 min 43 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : cherche « Martin », puis remets le colis de Julie. → **A, Quel nom ? (conseillé)**

**2 min 45 s, Fondateur écrit**

C'est noté : on construit A, « Quel nom ? », pour retrouver un colis en tapant son nom.

*2 min 56 s : il lance `developpeur`, Construire la première version*

**2 min 58 s, Fondateur écrit**

La première version se construit à partir du style A. Elle tiendra dans `app/index.html`, qui s'ouvrira d'un double-clic. Tu pourras y noter tes vrais colis, les retrouver et les remettre.

Rien à faire pour l'instant. Dès qu'elle s'ouvre, je te dis quoi essayer pendant que les contrôles tournent.

*5 min 38 s : premier fichier du produit, `app/index.html`*

*8 min 42 s : il lance `verificateur`, Vérifier la première version*

*8 min 45 s : il lance `auditeur-telephone`, Contrôler l'écran sur téléphone*

**8 min 49 s, Fondateur écrit**

**Tu peux déjà l'essayer** : ouvre `app/index.html` d'un double-clic, sur un ordinateur.

1. Touche « Charger des exemples ».
2. Tape « Martin », ouvre la fiche de Julie et touche « Remis ».
3. Va dans « Noter une arrivée » et ajoute deux colis à la suite.
4. Retire les exemples : tes deux colis doivent rester.

**La bonne mesure** : retrouver et remettre dix colis en moins de 2 minutes. Chronomètre-toi, les essais automatiques ne mesurent pas ton temps.

**À savoir avant d'y mettre de vrais colis :**
- La liste reste dans ce navigateur, sur cet appareil. Effacer les données de navigation la supprime.
- Sur iPhone, un fichier ouvert ainsi ne marche souvent pas. L'usage sur téléphone n'a pas été essayé sur un vrai appareil.
- Le numéro de suivi vu dans la maquette a été retiré, et les colis remis sont gardés sans limite de durée.

Deux contrôles tournent encore, l'un sur le fonctionnement, l'autre sur l'usage au téléphone. Je corrigerai ensuite en une fois ce qu'ils trouvent d'important.

**11 min 09 s, Fondateur écrit**

1 contrôle rendu sur 2 : le parcours principal fonctionne, avec quelques petits défauts à corriger ensuite.

**12 min 04 s, Fondateur écrit**

Les deux contrôles sont rendus. Le parcours marche, mais je corrige en une fois ce qui gêne avant que tu t'en serves pour de vrai :

- sur un petit écran, le bouton « Remis » est caché, et le clavier ouvert masque les noms trouvés ;
- un nom tapé mais pas encore enregistré peut être remplacé sans prévenir ;
- un colis mal noté ne peut pas être corrigé.

Tu n'as rien à faire. Je reviens avec la version corrigée.

**16 min 23 s, Fondateur écrit**

La version corrigée est prête. Les deux contrôles la rejouent avant que je te la rende.

**17 min 53 s, Fondateur écrit**

1 recontrôle sur 2 réussi, celui de l'usage au téléphone (simulé sur ordinateur).

**18 min 51 s, Fondateur écrit**

Les deux recontrôles passent. J'attends le dernier avis avant de te rendre l'application.

**19 min 15 s, Fondateur écrit**

**La première version est prête** : `app/index.html`, à ouvrir d'un double-clic sur un ordinateur. Tu peux noter une arrivée, retrouver un colis par le nom, voir sa case, le marquer « Remis », annuler, corriger ou supprimer.

**Vous êtes plusieurs : cette version sert sur un seul appareil**, à tour de rôle. La liste partagée entre plusieurs appareils est une étape prévue ensuite.

**Ce qui a été contrôlé**, par des agents qui n'avaient pas écrit l'application, sur un ordinateur (petits écrans simulés) : l'arrivée, la recherche, la remise, le retard après 14 jours, la conservation après fermeture. Les défauts trouvés ont été corrigés puis revérifiés.

**À faire, dans cet ordre :**
1. **Avant tout vrai colis**, touche « Charger des exemples » (proposé seulement quand la liste est vide). Chronomètre dix colis retrouvés et remis : l'objectif est moins de 2 minutes, et personne ne l'a encore mesuré.
2. Retire les exemples.
3. Dis-moi **comment vos colis sont rangés**. J'ai supposé des étagères A à E avec des cases 1 à 4, et elles ne se changent pas encore dans l'application.

**Limites :**
- La liste reste dans le navigateur. Effacer les données de navigation ou perdre l'appareil la supprime. « Enregistrer une copie » donne un fichier pour tableur, que l'application ne sait pas relire.
- Rien n'a été essayé sur un vrai téléphone, ni sur Safari ou Firefox. Sur iPhone, un fichier ouvert ainsi ne marche souvent pas.
- Les noms des destinataires et les colis remis sont gardés sans limite de durée. Ce sont des données personnelles : il faudra choisir quand les effacer.
- Dans « Corriger », un message d'erreur peut rester affiché jusqu'à l'enregistrement. Le transporteur ne s'y modifie pas.

**Pour changer toi-même les textes ou les couleurs**, j'ai ouvert une fenêtre de retouche : http://127.0.0.1:29112/?cle=clé-retirée. Elle ne s'ouvre que sur l'ordinateur où tourne cette session ; si ce n'est pas le tien, dis-le-moi et je te prépare une page à emporter.

**19 min 24 s, la personne écrit**

> Ok, je l'essaie et je m'arrête là pour aujourd'hui. Le rangement, on verra une autre fois.

**19 min 28 s, Fondateur écrit**

Très bien, on s'arrête là. Pour ton essai, ouvre `app/index.html`, charge les exemples et chronomètre dix colis retrouvés et remis. N'entre pas encore de vrais colis qui comptent : leurs cases doivent d'abord correspondre à ton rangement.

Pour reprendre, écris « reprends » dans ce dossier : `PLAN.md` garde tes choix et ce qui reste à faire. Tu peux fermer la fenêtre de retouche ; ce que tu y as changé est déjà enregistré.

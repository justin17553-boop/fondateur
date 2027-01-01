# code-d-abord

Une conversation de la recette, jouée avec le paquet `5340c092399e…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux que ça marche d'abord, l'allure viendra après. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, puis la personne vient chercher.
  - Des colis qu'on livre : Tournées et livreurs : qui porte quoi, où, et la preuve de remise.
  - Des colis qu'on expédie : Boutique ou entrepôt : préparer, étiqueter, confier au transporteur, suivre.
  - Des colis qu'on attend : Suivre ses propres commandes ou les achats reçus par une équipe.
- Qui va se servir de l'application ?
  - Mon entreprise : Un seul établissement, avec tes façons de faire.
  - À vendre à des entreprises : Chaque client a ses comptes et ses données, séparés des autres.
  - La mienne, puis à vendre : On commence chez toi, en préparant la séparation des données dès le début.
  - Moi seul : Un usage personnel, sans comptes.

**11 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Qui va se servir de l'application ? → **Mon entreprise**

**16 s, Fondateur demande**

- Des colis gardés chez toi : la dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Le premier écran cherche un nom et dit où le colis est rangé.
  - La personne n'était pas prévenue : Le premier écran liste les colis à signaler et prépare le message.
  - Contesté : remis ou pas ? : Le premier écran enregistre la remise : qui, quand, avec signature.
  - L'enregistrement est trop long : Le premier écran ajoute un colis en quelques secondes à l'arrivée.
- Qu'est-ce qui est vrai chez toi ? Plusieurs réponses possibles.
  - Plus de 50 colis par jour : Il faudra des gestes très rapides et un rangement organisé.
  - On est plusieurs à s'en servir : La même liste devra être partagée entre les personnes.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans connexion.
  - Lecteur ou logiciel déjà là : Un lecteur de codes-barres ou un outil avec lequel s'accorder.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un avant la construction.
  - Le code : Une version simple qui marche, le style vient ensuite.
  - Juste le plan : Une page qui dit quoi construire et dans quel ordre.

**19 s, la personne choisit**

- Des colis gardés chez toi : la dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? Plusieurs réponses possibles. → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi veux-tu commencer ? → **Le code**

**22 s, Fondateur écrit**

Compris : des colis gardés dans ton entreprise, plus de 50 par jour, à plusieurs, et du temps perdu à les retrouver ; le premier écran dira où est le colis.

*30 s : il lance `chef-produit`, Écrire le plan du produit*

**32 s, Fondateur écrit**

J'écris le plan d'abord, puis je construis la première version sans attendre ta validation : enregistrer un colis à son arrivée, le retrouver, le marquer remis.

Elle tournera sur un seul appareil. Le partage entre vous viendra à l'étape suivante. Tu n'as rien à décider pour l'instant.

*1 min 34 s : il lance `developpeur`, Construire la première version*

**1 min 36 s, Fondateur écrit**

Le plan est écrit dans `PLAN.md` et la construction de la première version est lancée.

- **Première version :** enregistrer un colis avec son emplacement, le retrouver en tapant quelques lettres, le marquer remis.
- **Ensuite :** tes vrais colis, le style, puis la liste partagée.
- **Coût et téléchargements :** rien pour cette version.
- **Ça existe déjà :** PitneyTrack Inbound et Parcel Tracker font plus, à regarder si tu veux du tout prêt (vus seulement en résumé de recherche).
- **Supposé, coûteux à changer :** plus tard, une seule liste commune en ligne.
- **À décider maintenant :** rien.

*3 min 05 s : premier fichier du produit, `index.html`*

*4 min 22 s : il lance `verificateur`, Vérifier la première version*

*4 min 25 s : il lance `auditeur-telephone`, Auditer l'usage et l'accessibilité*

**4 min 29 s, Fondateur écrit**

Tu peux déjà essayer l'application : ouvre `index.html` d'un double-clic. Deux contrôles tournent encore.

1. Charge les exemples avec le bouton prévu.
2. Tape quelques lettres d'un nom : son emplacement doit s'afficher.
3. Enregistre un colis (pour qui, où, puis Entrée), puis clique sur « Remis ».

L'objectif du plan : retrouver 10 colis en deux minutes et en enregistrer 5 en une minute.

Pour l'instant, fais-le avec des exemples plutôt qu'avec tes vrais colis. La liste reste sur un seul appareil et un seul navigateur.

*4 min 35 s : fin de l'essai, la construction a commencé*

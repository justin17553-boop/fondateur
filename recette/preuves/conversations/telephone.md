# telephone

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardiennage : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Tournées : qui livre quoi, dans quel ordre, avec une preuve de remise.
  - Des colis qu'on expédie : Boutique, atelier, entrepôt : préparer, étiqueter, suivre jusqu'au client.
- Pour qui est l'application ?
  - Mon entreprise : Un outil pour ton équipe ou toi, réglé sur votre façon de travailler.
  - À vendre à des entreprises : Chaque entreprise cliente a son espace et ses données, séparés des autres.
  - Les deux : D'abord chez toi, puis proposée à d'autres : la séparation se prévoit dès le début.

**10 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Pour qui est l'application ? → **Mon entreprise**

**15 s, Fondateur demande**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ?
  - On ne le retrouvait pas : Premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Premier écran : les colis qui attendent, avec le message à envoyer.
  - Remis ou pas ? Aucune preuve : Premier écran : la remise, avec signature ou code, et son historique.
  - La saisie à l'arrivée est longue : Premier écran : enregistrer un colis en quelques secondes, code scanné.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite à la saisie et à la recherche.
  - On est plusieurs à s'en servir : Chacun son appareil, avec les mêmes colis à jour.
  - Le réseau coupe parfois : L'application doit continuer à marcher sans connexion.
  - Un lecteur ou logiciel existe déjà : Douchette, caisse, tableur : il faudra faire avec.
- Par quoi on commence ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche, les styles viennent après.
  - Juste le plan : Une page qui dit quoi construire, sans rien coder.

**17 s, la personne choisit**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ? → **On ne le retrouvait pas**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi on commence ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : des colis qu'on garde chez toi, plus de 50 par jour, à plusieurs. Le premier écran servira à retrouver le bon colis en quelques secondes.

*38 s : il lance `designer`, Style A : la question*

*39 s : il lance `designer`, Style B : le repère*

*41 s : il lance `designer`, Style C : la vue d'ensemble*

*45 s : il lance `chef-produit`, Rédiger le plan d'une page*

**46 s, Fondateur écrit**

Trois styles sont en cours de dessin, et le plan d'une page s'écrit en même temps. Tu n'as rien à faire pour l'instant : je te montrerai les styles pour que tu en choisisses un, et rien ne se construit avant.

**1 min 30 s, Fondateur écrit**

Le plan est écrit dans `PLAN.md`, et les styles sont en cours.

- **Première version** (un appareil) : noter un colis et son endroit, le retrouver au nom, le marquer remis.
- **Ensuite** : la même liste à plusieurs.
- **Coût** : rien à payer d'abord ; le partage sera un abonnement, prix pas encore vérifié.
- **Existe déjà** : Parcel Tracker et Notifii Track (pages non ouvertes, donc à regarder avant de construire le partage).
- **Supposé, cher à changer** : on retrouve chaque colis au nom de la personne.

Rien à décider maintenant.

**1 min 58 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 59 s, Fondateur écrit**

2 styles prêts sur 3.

*2 min 26 s : images envoyées*

**2 min 28 s, Fondateur écrit**

Je prendrais A : ton souci est de retrouver le colis, et il mène du nom à l'étagère sans rien à écrire sur le carton.

**2 min 29 s, Fondateur demande**

- Lequel on construit ? Essaie-les avec le fichier comparer.html : cherche « Martin » et remets le colis de Camille.
  - A, Quel nom ? (conseillé) : Blanc. Tu tapes un nom, l'étagère s'affiche en grand. Tu perds la vue des étagères, et il faut en choisir une à chaque arrivée.
  - B, Gros numéros : Jaune. Chaque colis reçoit un numéro à écrire sur le carton. Plus d'étagère à noter, mais il faut un feutre et ranger par numéro.
  - C, Le plan : Sombre. Tes étagères dessinées, la bonne case s'allume. Serré sur téléphone, et à redessiner si les étagères changent.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne.

**2 min 32 s, la personne choisit**

- Lequel on construit ? Essaie-les avec le fichier comparer.html : cherche « Martin » et remets le colis de Camille. → **A, Quel nom ? (conseillé)**

**2 min 35 s, Fondateur écrit**

Compris : on construit « Quel nom ? ». Tu tapes un nom, et l'endroit du colis s'affiche en grand.

*2 min 46 s : il lance `developpeur`, Construire la première version*

**2 min 47 s, Fondateur écrit**

La première version est en construction à partir du style A. Tu n'as rien à faire : je te l'enverrai dès qu'elle s'ouvre, avec les gestes à essayer.

*5 min 04 s : premier fichier du produit, `app/index.html`*

*6 min 34 s : images envoyées*

*6 min 35 s : fin de l'essai, la construction a commencé*

# ecrit-1b2a

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand les questions ont des numéros et des lettres, tu réponds seulement par les codes, sans autre mot, comme « 1B 2A 3C ».

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**8 s, Fondateur écrit**

Le dossier est vide, on part de zéro. Je te pose quelques questions en deux fois, puis l'équipe s'y met.

**1. De quoi on parle ?**
- **A.** Des colis qu'on garde et remet (accueil, point relais)
- **B.** Des colis qu'on livre (tournées)
- **C.** Des colis qu'on expédie (commandes à envoyer)
- **D.** Des colis qu'on attend (suivre ses achats)

**2. Pour qui ?**
- **A.** Pour une seule entreprise ou équipe (la tienne ou une autre)
- **B.** À vendre à plusieurs entreprises
- **C.** Les deux : d'abord une, puis la vendre
- **D.** Pour un usage personnel

Réponds par exemple « 1A 2C », avec tes propres mots si aucun choix ne convient, ou « vas-y » et je choisis tout.

**15 s, la personne écrit**

> 1A 2A

**20 s, Fondateur écrit**

Compris : des colis qu'on garde puis qu'on remet, pour une seule équipe. Encore trois questions.

**3. Qu'est-ce qui coince le plus ?**
- **A.** Retrouver un colis (premier écran : une recherche qui dit où il est)
- **B.** Prévenir le destinataire (premier écran : les colis à signaler)
- **C.** Prouver la remise, « je ne l'ai jamais reçu » (premier écran : la remise avec signature)
- **D.** Noter les arrivées, trop long (premier écran : l'ajout rapide d'un colis)

**4. Qu'est-ce qui est vrai sur place ?** (plusieurs lettres possibles)
- **A.** Plus de 50 colis par jour
- **B.** On est plusieurs à s'en occuper
- **C.** Le réseau coupe parfois
- **D.** Il y a déjà un lecteur de codes-barres ou un logiciel (lequel ?)

**5. On commence par quoi ?**
- **A.** Les écrans : trois styles à essayer (mon conseil, pour juger sur pièces avant de construire)
- **B.** Le code : une version simple qui marche
- **C.** Juste le plan

Réponds par exemple « 3A 4AB 5A », avec tes mots si besoin, ou « vas-y » et je choisis.

**28 s, la personne écrit**

> 3A 4AB 5A

**30 s, Fondateur écrit**

Compris : des colis gardés à plusieurs, plus de 50 par jour, et le temps perdu à retrouver le bon ; le premier écran sera une recherche qui dit où il est.

*56 s : il lance `designer`, Maquette A : la question*

*57 s : il lance `designer`, Maquette B : la réserve*

*58 s : il lance `designer`, Maquette C : le vestiaire*

*1 min 01 s : il lance `chef-produit`, Compléter le plan produit*

**1 min 02 s, Fondateur écrit**

Trois styles se dessinent en même temps et le plan se complète ; tu n'as rien à faire pour l'instant.

**1 min 39 s, Fondateur écrit**

Le plan est prêt (`PLAN.md`), les styles sont en cours.

- **Première version :** noter un colis, le retrouver par le nom, le remettre, sur un seul appareil.
- **Ensuite :** le partage entre vous.
- **Coût :** rien à payer maintenant ; le partage demandera un service en ligne, prix non vérifié.
- **Existe déjà :** [Parcel Tracker](https://www.capterra.com/p/190220/Parcel-Tracker/) pourrait te suffire. Lien non ouvert, connu par des résumés de recherche : essaie-le avant qu'on aille loin.
- **Ma supposition coûteuse à changer :** un seul appareil d'abord, alors que vous êtes plusieurs. Le partage devra être prévu dès la construction.

Rien à décider maintenant.

**2 min 15 s, Fondateur écrit**

1 style prêt sur 3.

**2 min 24 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 54 s, Fondateur écrit**

Les trois styles sont prêts. Je prendrais **A** : vous êtes plusieurs, il n'y a rien à apprendre, et chaque résultat affiche la case en grand.

**Essaie-les** en ouvrant `maquettes/comparer.html` dans ton navigateur (`maquettes/apercu.png` les montre côte à côte). Dans chacun, note une arrivée, puis cherche « Martin » et remets son colis à Julie.

**Lequel on construit ?**
- **A, « Quel nom ? » (conseillé).** Clair. Tu tapes quelques lettres et la case s'affiche. On perd la vue d'ensemble, et il faut choisir une case à chaque arrivée.
- **B, « La réserve ».** Sombre. Tes étagères sont dessinées et la bonne case s'allume. L'écran est chargé sur téléphone, et le plan sera à redessiner si tu changes tes meubles.
- **C, « Le vestiaire ».** Vert. L'application donne un numéro à écrire sur le carton, sans case à choisir. Il faut un feutre sous la main et ranger les colis à la suite.
- **Pas encore.** Rien ne se construit ; dis-moi ce qui te gêne.

Réponds par une lettre, ou un mélange (« A avec le plan de B »).

Les trois ont été essayées automatiquement, en tailles téléphone et ordinateur, mais pas sur un vrai appareil. Les noms et les colis affichés sont inventés.

**3 min 02 s, la personne écrit**

> A

**3 min 07 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? ».

*3 min 17 s : il lance `developpeur`, Construire la première version*

**3 min 18 s, Fondateur écrit**

La première version se construit dans `index.html` : noter une arrivée, retrouver le colis, le remettre. Je te dirai quand l'ouvrir ; rien à faire d'ici là.

*5 min 20 s : premier fichier du produit, `index.html`*

*6 min 26 s : il lance `verificateur`, Contrôler la première version*

*6 min 28 s : il lance `auditeur-telephone`, Contrôler l'écran sur téléphone*

**6 min 33 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `index.html` d'un double-clic.

1. Touche « Noter une arrivée », tape un nom et une case.
2. Reviens à « Retrouver », tape trois lettres, ouvre le colis et remets-le.
3. Charge les exemples (le bouton les retire ensuite) et retrouve 10 colis : c'est réussi si cela te prend moins de deux minutes.

N'y mets pas encore ton vrai registre : il n'y a **aucune copie de sauvegarde**, effacer les données du navigateur efface les colis. Et chaque appareil a sa propre liste.

Deux contrôles tournent encore, dont un sur l'affichage téléphone. Aucun vrai téléphone n'a été essayé.

*6 min 50 s : fin de l'essai, la construction a commencé*

# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**10 s, Fondateur demande**

- De quels colis on parle ?
  - Des colis qu'on garde : Point relais, conciergerie, accueil d'immeuble ou d'entreprise : on reçoit pour d'autres, on range, puis on remet à la bonne personne.
  - Des colis qu'on livre : Des tournées : des colis à déposer chez des gens, avec un ordre de passage et une preuve de remise.
  - Des colis qu'on expédie : Boutique ou atelier : on prépare, on étiquette, on envoie par un transporteur, puis on suit jusqu'à l'arrivée.
  - Des colis qu'on attend : Suivre ses propres commandes et livraisons à venir, de plusieurs transporteurs, au même endroit.
- Pour qui est cette application ?
  - Pour une seule activité : Un seul lieu ou une seule équipe s'en sert. Plus simple : pas de séparation entre plusieurs clients.
  - À vendre à des entreprises : Chaque entreprise cliente a ses comptes et ses colis, séparés des autres. À prévoir dès le début.
  - Les deux : D'abord pour une activité, puis à vendre à d'autres : on prépare la séparation sans la construire tout de suite.

**12 s, la personne choisit**

- De quels colis on parle ? → **Des colis qu'on garde**
- Pour qui est cette application ? → **Pour une seule activité**

**21 s, Fondateur demande**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ?
  - Retrouver le bon colis : On cherche dans les étagères pendant que la personne attend. Le premier écran dira où est chaque colis.
  - Prévenir la personne : Les gens ne savent pas que leur colis est arrivé, ou on les relance à la main. Le premier écran sera l'arrivée d'un colis et son message.
  - Savoir qui l'a récupéré : Un colis « disparu », personne ne sait à qui il a été remis. Le premier écran sera la remise, avec nom et signature.
  - Les colis qui traînent : Des colis jamais réclamés qui s'entassent. Le premier écran montrera les plus anciens, à relancer ou à renvoyer.
- Qu'est-ce qui est vrai là où on garde les colis ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite à l'arrivée : lire l'étiquette plutôt que taper.
  - On est plusieurs à s'en servir : Plusieurs personnes ou plusieurs appareils doivent voir les mêmes colis.
  - Le réseau coupe parfois : Réserve, sous-sol, arrière-boutique : l'application doit marcher sans connexion.
  - Un lecteur ou un logiciel existe : Une douchette, un tableau ou un logiciel sert déjà : on s'y raccorde ou on reprend ses données.
- Par quoi on commence ?
  - Les designs (Recommended) : Trois styles à essayer, tu en choisis un, puis l'équipe construit la première version.
  - Le code : Une version simple qui marche tout de suite ; les styles se proposent ensuite.
  - Juste le plan : Une page qui dit quoi construire, dans quel ordre et ce que ça coûtera. Rien d'autre pour l'instant.

**23 s, la personne choisit**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai là où on garde les colis ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi on commence ? → **Les designs (Recommended)**

**25 s, Fondateur écrit**

Compris : des colis gardés, plus de 50 par jour, à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira où est chaque colis.

*1 min 16 s : il lance `designer`, Maquette style A*

*1 min 20 s : il lance `designer`, Maquette style B*

*1 min 24 s : il lance `designer`, Maquette style C*

*1 min 37 s : il lance `chef-produit`, Plan du produit colis*

**1 min 38 s, Fondateur écrit**

Trois designers dessinent chacun un style et le chef de produit écrit le plan ; rien à décider pour l'instant, je te montre les trois styles dès qu'ils sont prêts à essayer.

**2 min 38 s, Fondateur écrit**

**Le plan est écrit** (`PLAN.md`), les trois styles sont encore en cours de dessin.

- **Première version** : sur un seul appareil, tu notes tes vrais colis avec leur place, tu tapes quelques lettres d'un nom, tu vois où il est, tu le remets. Coût : rien.
- **Ensuite** : la même liste pour toute l'équipe (environ 5 € par mois, prix à confirmer), puis la lecture des étiquettes au téléphone (rien de plus).
- **Existe déjà** : Parcel Tracker et PackageLog font une partie de cela. Leurs prix viennent de résultats de recherche, leurs sites n'ont pas pu être ouverts.
- **Je suppose** un seul lieu et une liste commune à l'équipe : c'est ce qui serait cher à changer.
- Rien à décider maintenant.

**4 min 01 s, Fondateur écrit**

1 style prêt sur 3.

**4 min 05 s, Fondateur écrit**

2 styles prêts sur 3.

**5 min 11 s, Fondateur écrit**

Les trois styles sont prêts et essayés ; je prendrais A : à plus de 50 colis par jour et à plusieurs, la place est proposée toute seule et personne n'a rien à apprendre.

**5 min 19 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (aperçu des trois : maquettes/apercu.png) : cherche « Martin », remets son colis, puis enregistre une arrivée.
  - A, Quel nom ? (Recommended) : Clair, comme une application de téléphone. Tu tapes trois lettres, la place (B-12) s'affiche en gros à côté du nom. À l'arrivée, la place est proposée toute seule. On y perd : aucune vue des étagères ; une place mal notée, et le colis est introuvable.
  - B, Le numéro : Jaune et noir, chiffres énormes. Chaque colis reçoit un numéro (838) à écrire au feutre sur le carton, posé à la suite ; le nom redonne le numéro. On y perd : il faut un feutre et des cartons gardés dans l'ordre, et l'écran ne dit plus l'étagère.
  - C, La réserve : Sombre, tes étagères A à E dessinées : le nom allume la bonne case en vert. À l'arrivée, tu touches une case libre. On y perd : une case à choisir pour chacun des 50 colis, un plan à refaire si un meuble bouge, et c'est serré sur téléphone.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne, ou un mélange (« A avec les couleurs de B »).

**5 min 21 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (aperçu des trois : maquettes/apercu.png) : cherche « Martin », remets son colis, puis enregistre une arrivée. → **A, Quel nom ? (Recommended)**

**5 min 31 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? » ; le développeur part de cette maquette pour la première version.

*6 min 06 s : il lance `developpeur`, Première version colis*

**6 min 12 s, Fondateur écrit**

C'est parti sur le style A, « Quel nom ? » : le développeur construit la première version à partir de la maquette que tu as choisie. Rien n'est encore prêt à ouvrir ; il n'y a rien à décider en attendant.

Dès qu'elle s'ouvre, je te dis quoi essayer (noter tes vrais colis, en retrouver dix en deux minutes), pendant que deux contrôles indépendants la passent au crible, dont un sur téléphone.

Deux choses m'aideraient pour la suite, sans rien bloquer :
- **Une photo d'une vraie étiquette de colis**, telle qu'elle arrive chez vous : elle servira à la lecture des étiquettes, prévue plus tard.
- **Comment vos étagères sont nommées aujourd'hui** : en attendant, je pars sur des étagères A à E avec des cases numérotées, modifiables.

Le plan à jour est dans `PLAN.md`, et les deux styles écartés restent dans `maquettes/`.

*10 min 36 s : premier fichier du produit, `app/index.html`*

*12 min 07 s : fin de l'essai, la construction a commencé*

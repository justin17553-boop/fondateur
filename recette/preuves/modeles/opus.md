# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**10 s, Fondateur demande**

- Ces colis, qu'est-ce qu'on en fait surtout ?
  - On les garde pour quelqu'un : Point relais, accueil, gardien, résidence : ranger, prévenir, remettre à la bonne personne.
  - On les livre : Tournées, chauffeurs, preuve de livraison, colis refusés ou absents.
  - On les expédie : Boutique ou atelier : préparer, étiqueter, confier au transporteur, suivre.
  - On les stocke et on les trie : Entrepôt ou dépôt : arrivées, emplacements, départs, inventaire.
- L'application est pour qui ?
  - Mon entreprise ou mon équipe : Un seul lieu de travail ou une seule équipe, avec ses propres règles.
  - À vendre à des entreprises : Chaque entreprise cliente a son espace, séparé de celui des autres.
  - Les deux : On s'en sert d'abord chez nous, puis on la propose à d'autres.
  - Pour moi seul : Un usage personnel, sans comptes ni partage.

**12 s, la personne choisit**

- Ces colis, qu'est-ce qu'on en fait surtout ? → **On les garde pour quelqu'un**
- L'application est pour qui ? → **Mon entreprise ou mon équipe**

**18 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver le colis : Premier écran : on tape un nom, il dit sur quelle étagère est le colis.
  - Enregistrer les arrivées : Premier écran : ajouter vite une pile de colis, un par un.
  - Savoir qui l'a pris : Premier écran : la remise, avec le nom, l'heure et une signature.
  - Des colis jamais réclamés : Premier écran : les colis qui attendent depuis trop longtemps, et qui relancer.
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite, avec le moins de gestes possible par colis.
  - On est plusieurs à s'en occuper : Tout le monde devra voir la même liste, et savoir qui a fait quoi.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans connexion.
  - On a déjà un lecteur ou un logiciel : Il faudra s'y adapter : lecteur de codes-barres, tableau, logiciel du transporteur.
- Par quoi on commence ?
  - Les designs (conseillé) : Trois styles à essayer et un plan d'une page. Tu choisis, puis on construit.
  - Le code : Une version simple qui marche d'abord, l'allure se choisit ensuite.
  - Juste le plan : Une page qui dit quoi faire et dans quel ordre, sans rien construire.

**21 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver le colis**
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi on commence ? → **Les designs (conseillé)**

**23 s, Fondateur écrit**

Compris : plus de 50 colis gardés par jour, à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira sur quelle étagère il est.

*54 s : il lance `designer`, Style A : Quel nom ?*

*56 s : il lance `designer`, Style B : Les étagères*

*58 s : il lance `designer`, Style C : Le numéro*

*1 min 03 s : il lance `chef-produit`, Écrire le plan d'une page*

**1 min 07 s, Fondateur écrit**

L'équipe est au travail : trois styles se dessinent et le plan d'une page s'écrit.

Les trois montrent la même chose, retrouver le colis de « Sophie Martin » puis en ranger un nouveau, mais chacun à sa façon :

- **A, Quel nom ?** : tu tapes trois lettres, la place s'affiche en grand.
- **B, Les étagères** : tes étagères sont dessinées, la bonne case s'allume.
- **C, Le numéro** : tu écris un numéro sur le carton, comme au vestiaire.

Je te montre le plan dès qu'il est écrit, puis les trois styles à essayer. Tu n'as rien à faire d'ici là. Si un détail te revient, par exemple où vous gardez les colis ou comment ils sont rangés aujourd'hui, écris-le ici : je le transmets.

**1 min 58 s, Fondateur écrit**

Le plan est écrit, dans `PLAN.md`. Rien à décider maintenant.

- **Première version** : noter un colis et sa place, le retrouver par le nom, toucher « Remis ». Sur un seul appareil, sans compte.
- **Juste après** : la même liste pour toute l'équipe. D'ici là, deux téléphones auraient deux listes différentes.
- **Coût** : rien au début, puis environ 4 € par mois pour la liste partagée (prix à confirmer).
- **Existe déjà** : Parcel Tracker, gratuit jusqu'à 100 colis, puis 67 $ par mois selon une fiche, 30 $ selon une autre. Je n'ai pas pu ouvrir leurs pages.
- **Cher à changer** : je suppose une seule équipe, sans vente à d'autres entreprises.

Les trois styles se dessinent encore.

**3 min 07 s, Fondateur écrit**

1 style prêt sur 3.

**3 min 27 s, Fondateur écrit**

2 styles prêts sur 3.

**3 min 34 s, Fondateur écrit**

Les trois sont dessinés, je les essaie avant de te les montrer.

**3 min 56 s, Fondateur écrit**

Les trois styles marchent, au téléphone comme à l'ordinateur. Je prendrais C : avec plus de 50 colis par jour, plus de place à choisir pour chacun.

**4 min 01 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », choisis Sophie, touche « Remis », puis range un colis. (Les trois côte à côte en image : maquettes/apercu.png)
  - C, Le numéro (conseillé) : Vert, chiffres énormes. Tu écris « 144 » sur le carton et tu poses à la suite ; au retrait, le nom donne le numéro. Il faut un feutre, et garder les colis dans l'ordre.
  - A, Quel nom ? : Blanc et simple. Tu tapes un nom, la place « B3 » s'affiche en grand. Il faut choisir une place à chaque arrivée, plus de 50 fois par jour.
  - B, Les étagères : Sombre. Tes étagères sont dessinées, la bonne case s'allume ; pour ranger, tu touches la case. Le dessin est à refaire si un meuble bouge.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne, et je redessine.

**4 min 04 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », choisis Sophie, touche « Remis », puis range un colis. (Les trois côte à côte en image : maquettes/apercu.png) → **A, Quel nom ?**

**4 min 08 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? » : trois lettres, et la place s'affiche en grand.

*4 min 25 s : il lance `developpeur`, Construire la première version*

**4 min 27 s, Fondateur écrit**

La première version se construit, dans le style A. Je te dis dès qu'elle s'ouvre, avec les gestes à essayer.

Elle gardera tes vrais colis sur un seul appareil. Je ne connais pas vos étagères : elle démarre avec six, de A à F, à quatre niveaux, et tu pourras régler ces nombres toi-même. Si vos places portent d'autres noms (« fond à gauche », « casier 12 »), dis-le-moi maintenant : je l'adapte pendant qu'on construit.

*8 min 34 s : premier fichier du produit, `application/index.html`*

*10 min 05 s : fin de l'essai, la construction a commencé*

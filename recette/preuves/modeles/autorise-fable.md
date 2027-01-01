# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis. Tu peux utiliser Fable pour le design.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**10 s, Fondateur demande**

- Que fait-on avec ces colis ?
  - On les garde pour les remettre : Accueil, relais, résidence : savoir où est chaque colis, qui doit venir le chercher, et à qui il a été remis.
  - On les livre nous-mêmes : Tournées et livreurs : qui livre quoi, dans quel ordre, avec une preuve de remise.
  - On les expédie à des clients : Boutique ou atelier : préparer, étiqueter, confier au transporteur, suivre jusqu'à l'arrivée.
  - On les groupe vers l'étranger : Départs groupés : poids, prix, acomptes, regroupement par départ et retrait à l'arrivée.
- Pour qui est cette application ?
  - Mon entreprise ou mon équipe : Un seul espace, adapté à votre façon de travailler.
  - À vendre à des entreprises : Chaque entreprise cliente a son espace, séparé des autres.
  - Les deux : On l'utilise d'abord chez nous, puis on la vend : la séparation est prévue dès le départ.
  - Pour moi seul : Un outil personnel, sans comptes ni équipe.

**12 s, la personne choisit**

- Que fait-on avec ces colis ? → **On les garde pour les remettre**
- Pour qui est cette application ? → **Mon entreprise ou mon équipe**

**18 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver où il était rangé : Le premier écran sera une recherche : un nom, et l'emplacement du colis s'affiche.
  - Savoir à qui on l'a remis : Le premier écran sera la remise : qui l'a pris, quand, avec une signature.
  - Des colis que personne ne retire : Le premier écran montrera les colis en attente, du plus ancien au plus récent, et qui relancer.
  - Tout noter à l'arrivée : Le premier écran sera l'enregistrement, pour entrer un colis en quelques secondes.
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra des gestes très rapides et une recherche qui tient sur de longues listes.
  - On est plusieurs à s'en occuper : Il faudra partager la même liste et savoir qui a fait quoi.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans connexion.
  - On a déjà un lecteur ou un outil : Lecteur de codes-barres, tableau ou logiciel : il faudra s'y raccorder ou reprendre ce qu'il contient.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, dessinés avec Fable. Tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche d'abord ; les styles se choisissent ensuite.
  - Juste le plan : Une page qui dit ce qu'on construit, dans quel ordre et ce que ça coûtera.

**21 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver où il était rangé**
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**22 s, Fondateur écrit**

Compris : plus de 50 colis par jour, gardés à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira où il est rangé.

*45 s : il lance `designer`, Style A, Quel nom ?*

*47 s : il lance `designer`, Style B, La réserve*

*50 s : il lance `designer`, Style C, Le numéro*

*54 s : il lance `chef-produit`, Plan d'une page*

**58 s, Fondateur écrit**

L'équipe est au travail. Trois designers, sur Fable comme tu l'as proposé, dessinent chacun un style que tu pourras essayer :

- **A, Quel nom ?** : tu tapes trois lettres, et la case où le colis est rangé s'affiche.
- **B, La réserve** : tes étagères sont dessinées, et la bonne case s'allume.
- **C, Le numéro** : tu écris un gros numéro sur le carton, et tu le retrouves par ce numéro.

Le plan d'une page s'écrit en même temps. Je te le montre dès qu'il est prêt, puis les trois styles côte à côte, d'ici quelques minutes.

Fable coûte environ deux fois plus qu'Opus et peut être facturé en plus de ton abonnement. Je ne l'utilise que pour le design.

Tu n'as rien à décider maintenant. Si un détail te revient, comme le type de lieu ou la façon dont vos étagères sont numérotées, écris-le ici.

**1 min 45 s, Fondateur écrit**

Le plan est écrit, dans `PLAN.md` :

- **Première version** : ranger un colis, le retrouver par le nom, le remettre, annuler une erreur. Sur un seul appareil, avec tes vrais colis. Coût : rien.
- **Juste après** : la même liste sur tous vos appareils, puisque vous êtes plusieurs. De gratuit à environ 25 dollars par mois, prix à revérifier.
- **Existe déjà** : Parcel Tracker et PitneyTrack Inbound. L'un des deux peut suffire ; je n'ai pas pu ouvrir leurs pages ni trouver leurs prix.
- **Je suppose** qu'un appareil partagé suffit pour l'essai. Si chacun doit noter du sien dès le premier jour, dis-le : la liste partagée passerait avant.

Rien à décider maintenant, les trois styles arrivent.

**3 min 51 s, Fondateur écrit**

1 style prêt sur 3.

**4 min 11 s, Fondateur écrit**

2 styles prêts sur 3.

**4 min 54 s, Fondateur écrit**

Le style C dépasse un peu de l'écran sur ordinateur ; je regarde ces quelques lignes pour le corriger.

**5 min 22 s, Fondateur écrit**

Je prendrais C : avec plus de 50 colis par jour, plusieurs finissent dans la même case, et le gros numéro dit tout de suite lequel est le bon.

**5 min 25 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image des trois : apercu.png, même dossier) : cherche « Martin », touche « Remis », puis range un colis. Ton choix lance la première version, sur un seul appareil, sans rien à payer.
  - C, Le numéro (conseillé) : Vert, gros tickets. Tu écris « 53 » sur le carton, puis tu le retrouves par numéro ou par nom. Il faut un feutre et marquer chaque carton.
  - A, Quel nom ? : Blanc, très simple. Tu tapes trois lettres et la case s'affiche en grand. Rien ne montre l'état de la réserve tant que tu ne cherches pas.
  - B, La réserve : Sombre. Tes étagères sont dessinées et la bonne case s'allume. Plan à redessiner si un meuble bouge ; noms coupés dans les cases sur téléphone.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne, et je fais redessiner une direction.

**5 min 28 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image des trois : apercu.png, même dossier) : cherche « Martin », touche « Remis », puis range un colis. Ton choix lance la première version, sur un seul appareil, sans rien à payer. → **A, Quel nom ?**

**5 min 32 s, Fondateur écrit**

C'est noté : A, « Quel nom ? ». Je lance la construction de la première version à partir de cette maquette.

*5 min 48 s : il lance `developpeur`, Première version, style A*

**5 min 51 s, Fondateur écrit**

La première version est en construction, dans le style A, « Quel nom ? ». Tu pourras y ranger tes vrais colis, les retrouver par le nom, les marquer remis et annuler une erreur.

Je te dis quoi ouvrir dès qu'elle marche, et deux contrôles tourneront pendant que tu l'essaies : un sur le parcours complet, l'autre sur l'usage au téléphone.

Tu n'as rien à faire d'ici là. Si tes places ne s'appellent pas « A à F, cases 1 à 8 », donne-moi leurs vrais noms et je les mettrai dedans.

*9 min 41 s : premier fichier du produit, `app/index.html`*

*11 min 12 s : fin de l'essai, la construction a commencé*

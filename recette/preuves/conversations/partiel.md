# partiel

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Tu es pressé : au premier tour de questions tu ne réponds qu'à la première, et tu écris « je sais pas » aux autres. Ensuite tu réponds normalement.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**7 s, Fondateur demande**

- Les colis, qu'est-ce qu'on en fait ?
  - On les garde pour des gens : Point relais, accueil, gardien : réception, rangement, retrait.
  - On les livre : Tournées, livreurs, preuve de remise au destinataire.
  - On les expédie : Préparation d'envois, étiquettes, suivi jusqu'à l'arrivée.
  - On suit ceux qu'on attend : Commandes en route : savoir ce qui arrive et quand.
- L'application servira à qui ?
  - Mon entreprise : Un outil interne, pour toi et ton équipe.
  - À vendre à des entreprises : Chaque entreprise cliente a ses comptes et ses données à part.
  - Les deux : D'abord chez toi, puis proposée à d'autres.
  - Moi, à titre personnel : Pour tes propres colis, sans équipe.

**9 s, la personne choisit**

- Les colis, qu'est-ce qu'on en fait ? → **On les garde pour des gens**
- L'application servira à qui ? → **je sais pas**

**12 s, Fondateur écrit**

Compris : des colis qu'on garde pour des gens. Pour savoir à qui servira l'application, pas besoin de trancher maintenant.

**16 s, Fondateur demande**

- Où garde-t-on ces colis ?
  - Commerce point relais : Des clients viennent retirer au comptoir.
  - Accueil d'une entreprise : Les colis des salariés, à prévenir.
  - Loge ou résidence : Gardien, résidence étudiante : les colis des habitants.
  - Casiers en libre-service : Le destinataire retire seul, avec un code.
- Qu'est-ce qui fait le plus perdre de temps avec ces colis ?
  - Retrouver le bon colis : Premier écran : la recherche et l'emplacement.
  - Enregistrer les arrivées : Premier écran : la réception, colis après colis.
  - Prévenir et relancer les gens : Premier écran : les colis qui attendent et qui relancer.
  - Prouver qui a retiré quoi : Premier écran : le retrait, avec une preuve.
- Qu'est-ce qui est vrai là où on l'utilisera ? (plusieurs choix possibles)
  - Plus de 50 colis par jour : La saisie devra être très rapide.
  - On est plusieurs à s'en servir : La liste devra être partagée entre les appareils.
  - Le réseau coupe parfois : L'application devra marcher sans internet.
  - Lecteur ou logiciel déjà en place : Il faudra faire avec.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, puis tu en choisis un.
  - Le code : Une version simple qui marche, le style après.
  - Juste le plan : Une page à lire avant de décider.

**19 s, la personne choisit**

- Où garde-t-on ces colis ? → **Commerce point relais**
- Qu'est-ce qui fait le plus perdre de temps avec ces colis ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai là où on l'utilisera ? (plusieurs choix possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**24 s, Fondateur écrit**

Compris : un point relais tenu à plusieurs, plus de 50 colis par jour, du temps perdu à retrouver le bon ; le premier écran dira où il est.

*44 s : il lance `designer`, Maquette A, la question*

*46 s : il lance `designer`, Maquette B, le repère*

*47 s : il lance `designer`, Maquette C, la réserve*

*50 s : il lance `chef-produit`, Compléter le plan d'une page*

**51 s, Fondateur écrit**

Trois styles sont en cours de dessin, et le plan avec eux. Tu n'as rien à faire pour l'instant : je te montre le plan dès qu'il est écrit, puis les styles à essayer. Tu peux ajouter une demande pendant ce temps.

**1 min 55 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 58 s, Fondateur écrit**

Le plan est écrit dans `PLAN.md` :

- **D'abord** : noter un colis et son emplacement, le retrouver, le remettre, sur un téléphone.
- **Ensuite** : un essai avec de vrais colis, puis à plusieurs.
- **Coût** : aucun abonnement pour commencer ; partager la liste pourra coûter à partir d'environ 25 $ par mois.
- **Existe déjà** : [Coliscan](https://coliscan.fr/tarifs) (page non ouverte) fait presque cela, pour UPS seulement. Si tu n'as qu'UPS, essaie-le d'abord.
- **Mon pari** : plusieurs transporteurs, et noter chaque colis une seconde fois, à côté de leurs appareils, reste supportable.
- **Rien à décider maintenant.** Les styles arrivent ; dis-moi à l'occasion quels transporteurs passent chez toi.

**1 min 59 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 27 s, Fondateur écrit** (résumé par Claude Code)

Je prendrais l'option B, « Gros numéros », parce qu'un numéro désigne un seul colis alors qu'une case en mélange plusieurs. Les images côte à côte sont dans maquettes/apercu.png.



**2 min 29 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche le colis de Camille Martin et remets-le, puis enregistre une arrivée.
  - B, Gros numéros (conseillé) : Vert. Tu lis 118 et tu vas chercher le carton 118. Il faut un feutre et ranger dans l'ordre des numéros.
  - A, Quel nom : Clair. Tu tapes le nom, la case s'affiche. Une case à choisir à chaque arrivée, et pas de vue d'ensemble.
  - C, La réserve : Sombre. Tes étagères dessinées, la case s'allume. Avec 180 colis, les noms se serreront.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne : l'allure ou la façon de faire.

**2 min 33 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche le colis de Camille Martin et remets-le, puis enregistre une arrivée. → **B, Gros numéros (conseillé)**

**2 min 41 s, Fondateur écrit**

Compris : on construit **Gros numéros**, où chaque carton reçoit un numéro à écrire au feutre et à chercher en réserve.

*2 min 54 s : il lance `developpeur`, Construire la première version*

**2 min 55 s, Fondateur écrit**

La première version est en construction : saisir une arrivée, obtenir le numéro à écrire sur le carton, retrouver le colis et le remettre. Je te dirai quoi ouvrir dès qu'elle fonctionne ; tu n'as rien à faire d'ici là.

*4 min 45 s : premier fichier du produit, `app/index.html`*

*6 min 16 s : fin de l'essai, la construction a commencé*

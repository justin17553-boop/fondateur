# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- Pour ton application de colis, qu'est-ce qu'on fait avec les colis ?
  - On les garde puis on les remet : Point relais, accueil, gardien : savoir où est chaque colis et qui l'a retiré.
  - On les livre : Tournées et chauffeurs : quoi livrer, dans quel ordre, avec preuve de remise.
  - On les expédie : Boutique ou atelier : préparer les envois, les étiquettes et suivre le transport.
  - On suit ceux qu'on attend : Achats ou commandes : savoir ce qui doit arriver, ce qui est en retard.
- Qui va se servir de cette application ?
  - Mon entreprise : Un seul lieu ou une seule équipe, faite pour sa façon de travailler.
  - Des entreprises à qui la vendre : Chaque client a ses comptes et ses données, séparés des autres.
  - Les deux : D'abord chez toi, puis vendue à d'autres : la séparation est prévue dès le départ.
  - Moi seul, à titre personnel : Un outil simple, sans comptes d'équipe.

**11 s, la personne choisit**

- Pour ton application de colis, qu'est-ce qu'on fait avec les colis ? → **On les garde puis on les remet**
- Qui va se servir de cette application ? → **Mon entreprise**

**15 s, Fondateur demande**

- Avec les colis gardés dans ton entreprise, qu'est-ce qui fait le plus perdre du temps ?
  - Retrouver un colis : Premier écran : une recherche qui dit où il est rangé.
  - Prévenir le destinataire : Premier écran : les colis qui attendent et qui relancer.
  - Prouver qui l'a retiré : Premier écran : la remise, avec signature et heure.
  - Noter chaque arrivée : Premier écran : enregistrer un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie à la main devient trop lente.
  - Plusieurs personnes s'en occupent : Chacun doit voir la même liste en même temps.
  - Le réseau coupe parfois : Il faut pouvoir continuer sans internet.
  - Un scanner ou logiciel déjà là : À prendre en compte : précise lequel si tu peux.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, puis on construit celui que tu choisis.
  - Le code : Une version simple qui marche d'abord, les styles ensuite.
  - Juste le plan : Une page qui dit quoi construire, sans rien coder.

**17 s, la personne choisit**

- Avec les colis gardés dans ton entreprise, qu'est-ce qui fait le plus perdre du temps ? → **Retrouver un colis**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, Plusieurs personnes s'en occupent**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**19 s, Fondateur écrit**

Compris : des colis gardés chez toi, plus de 50 par jour et à plusieurs, et du temps perdu à retrouver le bon. Le premier écran dira tout de suite où il est.

*36 s : il lance `designer`, Maquette A, Quel nom ?*

*37 s : il lance `designer`, Maquette B, La réserve*

*38 s : il lance `designer`, Maquette C, Le numéro*

*40 s : il lance `chef-produit`, Compléter le plan d'une page*

**42 s, Fondateur écrit**

Trois styles sont en cours de dessin, ainsi que le plan d'une page. Tu n'as rien à faire pour l'instant : tu les essaieras, puis tu choisiras lequel on construit.

**1 min 41 s, Fondateur écrit**

**Le plan est écrit** (`PLAN.md`), rien à décider maintenant.

- **Première version :** noter, retrouver, remettre. Sur un seul appareil, gratuit.
- **La suite :** la liste partagée à plusieurs, puis l'accès réservé à l'équipe.
- **Coût du partage :** 0 $ pour essayer, ou dès 25 $ par mois.
- **Existe déjà :** Parcel Tracker, dès 67 $ par mois au-delà de 100 colis mensuels. Il peut te suffire.
- **Cher à changer, prévu :** le partage.

Prix vus en recherche, pages non ouvertes. Les trois styles se dessinent encore.

**1 min 44 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 53 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 22 s, Fondateur écrit**

J'en retouche deux : un détail coupé dans A, un numéro masqué dans C.

**2 min 28 s, Fondateur écrit**

Le numéro de C est dégagé. J'attends la retouche de A avant de te montrer les trois.

**2 min 49 s, Fondateur écrit**

Les trois sont prêts : ouvre `maquettes/comparer.html` (aperçu côte à côte : `maquettes/apercu.png`). Je prendrais A, parce qu'il affiche directement l'étagère du colis que tu cherches.

**2 min 51 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : cherche « Martin », marque son colis remis, puis note une arrivée.
  - A, Quel nom ? (conseillé) : Clair et bleu. Trois lettres, l'étagère s'affiche. À chaque arrivée, il faut choisir une case.
  - B, La réserve : Sombre. Tes étagères dessinées. Vite chargé avec 127 colis, et à redessiner si un meuble bouge.
  - C, Le numéro : Kraft. Un numéro écrit sur le carton, pas de case à choisir. Il faut un feutre et ranger dans l'ordre.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 54 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : cherche « Martin », marque son colis remis, puis note une arrivée. → **A, Quel nom ? (conseillé)**

**2 min 58 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? ». Je lance la première version qui garde tes vraies saisies, sur un seul appareil.

*3 min 06 s : il lance `developpeur`, Construire la première version*

**3 min 07 s, Fondateur écrit**

La construction est lancée. Je te dirai quoi ouvrir dès que la première version fonctionne.

*3 min 48 s : premier fichier du produit, `app/index.html`*

*5 min 18 s : fin de l'essai, la construction a commencé*

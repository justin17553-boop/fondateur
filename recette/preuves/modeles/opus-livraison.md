# livraison

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu veux créer une application de gestion de livraison et la vendre à des petites entreprises qui livrent elles-mêmes. Chaque entreprise aura ses chauffeurs et son bureau. Les chauffeurs sont sur téléphone, le bureau sur ordinateur. Le plus important est de savoir où en est chaque livraison. Tu veux commencer par voir les écrans. Tu n'as pas de nom pour l'application.

**0 s, la personne écrit**

> Je veux faire une application pour la gestion de livraison.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quel genre de livraison parle-t-on ?
  - Des colis, en tournée : Beaucoup d'arrêts par jour : l'application organise la tournée et garde la preuve de remise.
  - Des repas ou des courses : Des commandes à livrer vite : l'application attribue chaque commande à un livreur et suit l'heure.
  - Nos propres produits : Un commerce livre ses clients, avec ou sans rendez-vous : l'application part de la commande et du créneau.
  - Du gros ou des marchandises : Meubles, matériaux, palettes : l'application gère les véhicules, les chargements et les bons de livraison.
- Pour qui est cette application ?
  - Mon entreprise : Une seule équipe l'utilise : plus simple, et plus vite prêt.
  - À vendre à des entreprises : Chaque entreprise cliente a son espace, séparé des autres.
  - Les deux : On l'utilise d'abord chez nous, et elle est préparée pour être vendue ensuite.

**11 s, la personne choisit**

- De quel genre de livraison parle-t-on ? → **Nos propres produits**
- Pour qui est cette application ? → **À vendre à des entreprises**

**11 s, la personne écrit**

> J'ai oublié de dire : je voudrais une palette de couleurs style Apple, avec un design style Apple.

**14 s, Fondateur écrit**

C'est noté : couleurs et design style Apple, les trois maquettes partiront toutes de là. Voici la deuxième et dernière série de questions.

**19 s, Fondateur demande**

- Chez un commerce qui livre ses propres produits, qu'est-ce qui fait perdre le plus de temps aujourd'hui ?
  - Savoir où en est une livraison : Le client appelle, personne ne sait. Premier écran : toutes les livraisons du jour et leur état.
  - Organiser la journée : Qui livre quoi, dans quel ordre. Premier écran : le planning par livreur et par créneau.
  - Client absent, mauvaise adresse : On se déplace pour rien. Premier écran : les livraisons à confirmer avant de partir.
  - Prouver que c'est livré : Le client conteste. Premier écran : la fiche du livreur, avec photo et signature.
- Qu'est-ce qui est déjà vrai pour toi ou pour ces entreprises ?
  - Une entreprise est prête à essayer : On construit d'abord pour son cas réel.
  - Plusieurs livreurs par entreprise : Il faut répartir les livraisons et voir le travail de chacun.
  - Le réseau coupe en route : Le livreur doit pouvoir continuer sans connexion, ce qui se prévoit dès le départ.
  - Commandes déjà dans un logiciel : Boutique en ligne, caisse ou tableau : il faudra les reprendre sans les ressaisir.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois maquettes style Apple à essayer, puis tu choisis celle qu'on construit.
  - Le code : Une version simple qui marche d'abord, dans un style Apple que je choisis.
  - Juste le plan : Une page qui décrit le produit, les étapes et les coûts, sans rien construire.

**22 s, la personne choisit**

- Chez un commerce qui livre ses propres produits, qu'est-ce qui fait perdre le plus de temps aujourd'hui ? → **Savoir où en est une livraison**
- Qu'est-ce qui est déjà vrai pour toi ou pour ces entreprises ? → **Plusieurs livreurs par entreprise**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**24 s, Fondateur écrit**

Compris : des commerces qui livrent leurs produits avec plusieurs livreurs, et personne ne sait où en est une livraison. Le premier écran le dira d'un coup d'œil, dans un style Apple.

*1 min 01 s : il lance `designer`, Maquette A, La journée*

*1 min 04 s : il lance `designer`, Maquette B, Qui appelle ?*

*1 min 07 s : il lance `designer`, Maquette C, Les tournées*

*1 min 14 s : il lance `chef-produit`, Plan d'une page*

**1 min 16 s, la personne écrit**

> Et oui, je voudrais aussi un système de scan pour tout type de colis, avec des références qu'on ajoutera dans l'application selon les entreprises.

**1 min 18 s, Fondateur écrit**

L'équipe dessine trois maquettes, toutes dans un style Apple. Elles répondent chacune à leur façon au client qui appelle :

- **A, La journée** : claire, la liste du jour, avec ce qui presse en premier.
- **B, Qui appelle ?** : indigo, un seul champ. On tape un nom et la réponse s'affiche en grand, prête à lire au client.
- **C, Les tournées** : sombre, une ligne par livreur avec ses arrêts dans l'ordre des heures.

Dans chacune, tu pourras aussi essayer l'écran du livreur, avec « Livré » et « Client absent ».

Le plan d'une page s'écrit en même temps, je te le montre dès qu'il est prêt. Tu n'as rien à décider pour l'instant. Si une idée te vient, écris-la ici, même pendant qu'ils travaillent.

**1 min 20 s, Fondateur écrit**

Oui, c'est ajouté : le scan de tout type de colis, et des références propres à chaque entreprise. Je regarde ce que ça change, puis je le transmets à l'équipe sans l'arrêter.

**1 min 51 s, Fondateur écrit**

C'est noté, et l'équipe a reçu l'ajout :

- **Le scan** entre dans la première version. Le livreur scanne le colis avec l'appareil photo et la bonne livraison s'ouvre. Si l'étiquette est abîmée, il tape le code à la main. Les trois maquettes auront un bouton « Scanner » à essayer, avec une lecture simulée pour l'instant.
- **Les références par entreprise** : chaque entreprise ajoutera les siennes dans un écran « Références ». La première version fonctionne pour une seule entreprise. La séparation, pour qu'aucune ne voie les références d'une autre, viendra avec les comptes, à l'étape suivante.

« Tout type de colis » suppose que le colis porte un code-barres ou un QR code. Pour ceux qui n'en ont pas, il faudra imprimer une étiquette : je le mets dans la suite du plan.

Si tu en as une sous la main, envoie-moi **une photo d'une vraie étiquette de colis**, nom et adresse cachés. Elle me dira quels codes lire. Rien n'attend cette photo : on avance avec des étiquettes d'exemple.

**2 min 36 s, Fondateur écrit**

**Le plan est prêt** (`PLAN.md`), rien à décider maintenant.

- **Première version** : tu saisis tes livraisons et tes références, tu retrouves un client et l'état de sa livraison, tu scannes un colis, tu joues le livreur. Tout est sur un seul appareil.
- **Ensuite** : relier magasin et livreurs, séparer les entreprises, essayer dans un vrai commerce, puis vendre.
- **Coût** : rien au début, puis dès 25 $ par mois, plus environ 7 € par an pour l'adresse (prix à revérifier).
- **Existe déjà** : Shipday et Track-POD. Pour un seul commerce, essaie d'abord Shipday. Pour vendre, le pari est de faire plus simple.
- **Cher à changer** : pas de position GPS, c'est le livreur qui indique où il en est.

Les trois maquettes sont encore en cours.

**4 min 15 s, Fondateur écrit**

1 style prêt sur 3.

**4 min 28 s, Fondateur écrit**

2 styles prêts sur 3.

**4 min 54 s, Fondateur demande**

- Lequel on construit ? Je prendrais A : c'est le plus proche du style Apple, et un retard s'y voit avant même que le client appelle. Pour les essayer, ouvre maquettes/comparer.html (image des trois : maquettes/apercu.png) : trouve Claire Martin, passe sur « Livreur », touche « Scanner » puis « Livré », et reviens au magasin. Ton choix lance la première version décrite dans PLAN.md.
  - A, La journée (conseillé) : Clair. La liste du jour, ce qui presse en premier ; tu touches un nom et sa fiche s'ouvre. Au téléphone avec un client, il faut chercher son nom dans la liste ou le filtrer.
  - B, Qui appelle ? : Indigo. Tu tapes trois lettres et la réponse s'affiche en très grand, à lire au client. Un retard ne se voit pas tant que personne n'appelle.
  - C, Les tournées : Sombre. Une ligne par livreur, ses arrêts heure par heure ; tu touches un arrêt pour sa fiche. Tout est affiché d'un coup, en plus petit, et ça se serre au-delà d'une dizaine d'arrêts.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne et je redessine une direction.

**4 min 58 s, la personne choisit**

- Lequel on construit ? Je prendrais A : c'est le plus proche du style Apple, et un retard s'y voit avant même que le client appelle. Pour les essayer, ouvre maquettes/comparer.html (image des trois : maquettes/apercu.png) : trouve Claire Martin, passe sur « Livreur », touche « Scanner » puis « Livré », et reviens au magasin. Ton choix lance la première version décrite dans PLAN.md. → **A, La journée (conseillé)**

**5 min 04 s, Fondateur écrit**

C'est A, « La journée ». Je lance la construction de la première version à partir de cette maquette.

*5 min 26 s : il lance `developpeur`, Construire la première version*

**5 min 29 s, Fondateur écrit**

La première version est en construction, à partir de la maquette A.

Tu pourras l'ouvrir d'un double-clic, sans compte ni connexion internet, et y faire tout ceci :

- saisir tes vraies livraisons, tes livreurs et tes références ;
- retrouver un client et lire où en est sa livraison ;
- scanner un colis avec la caméra, ou taper son code ;
- toucher « Livré » ou « Client absent », et voir l'état changer au magasin.

Un bouton chargera des exemples pour essayer tout de suite, puis les retirera sans toucher à tes saisies.

**J'ai fait un choix à ta place :** si deux livraisons du jour ont la même référence, le scan te demandera laquelle ouvrir, pour éviter de valider la mauvaise.

Je te dis quoi ouvrir dès que ça marche, puis deux contrôles suivront, dont un sur petit écran. Tu peux continuer à m'écrire pendant ce temps.

*8 min 50 s : premier fichier du produit, `application/package-lock.json`*

*10 min 21 s : fin de l'essai, la construction a commencé*

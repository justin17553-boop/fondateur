# carte-fermee

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Tu as fermé la première série de questions par erreur. Quand l'assistant te relance, tu donnes tes réponses d'un coup, avec tes mots.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**4 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**7 s, Fondateur demande**

- Tes colis, qu'est-ce qu'on en fait ?
  - On les garde pour les remettre : Point relais, accueil, gardien : savoir où est chaque colis et qui l'a retiré.
  - On les livre : Tournées, livreurs : adresses, ordre de passage, preuve de remise.
  - On les expédie : Boutique ou atelier : préparer, étiqueter, suivre chaque envoi.
  - On suit ceux qu'on attend : Achats ou commandes en route : savoir ce qui arrive, quand, et ce qui tarde.
- Cette application servira à qui ?
  - Mon entreprise : Toi et ton équipe, sur vos propres colis.
  - À vendre à des entreprises : Plusieurs clients, chacun avec ses données séparées des autres.
  - Les deux : D'abord chez toi, puis proposée à d'autres.
  - Moi, à titre personnel : Un usage privé, sans équipe ni clients.

*7 s : elle ferme les questions sans répondre*

**9 s, Fondateur écrit**

Je n'ai rien lancé ni créé, puisque les questions sont restées sans réponse.

Pour reprendre, décris-moi avec tes mots ce que deviennent les colis (gardés, livrés, expédiés ou attendus) et qui utilisera l'application. Ou écris « vas-y » : je choisirai à ta place et je te dirai ce que j'ai choisi.

**17 s, la personne écrit**

> On les garde pour les remettre : j'ai un commerce de quartier qui fait point relais, environ 80 colis par jour, trois transporteurs. C'est juste pour moi et mes deux salariés, au comptoir sur un téléphone Android, je ne la vendrai pas. Ce qui me fait perdre du temps, c'est retrouver où est rangé un colis. Je veux d'abord voir à quoi ça ressemble. J'ai pas de logo, de couleurs ni de nom, j'aime le sobre et très lisible.

**20 s, Fondateur écrit**

Compris : 80 colis par jour, trois au comptoir, du temps perdu à chercher ; le premier écran dira où est rangé le colis.

*46 s : il lance `designer`, Maquette A, Quel nom*

*47 s : il lance `designer`, Maquette B, La réserve*

*48 s : il lance `designer`, Maquette C, Le vestiaire*

*52 s : il lance `chef-produit`, Plan d'une page*

**53 s, Fondateur écrit**

Trois styles sont en cours de dessin, sur les deux mêmes écrans (retrouver un colis, puis en ranger un), et le plan d'une page s'écrit en parallèle. Rien à décider pour l'instant.

**1 min 47 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 56 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 29 s, Fondateur écrit**

J'en retouche un (un nom coupé dans « La réserve »). En attendant, le plan est dans `PLAN.md` :

- **Première version :** saisir une arrivée, chercher un nom, lire l'emplacement, marquer « remis ». Rien à payer de prévu.
- **Existe déjà :** Paketshop Manager et MCP ParcelPilot semblent proches. Essaies-en un avant qu'on construise (pages non ouvertes).
- **Double saisie :** sans lien avec les outils des transporteurs, environ 13 minutes par jour (estimation).
- **À regarder au comptoir :** si leurs outils notent déjà l'emplacement, cette application sert beaucoup moins.
- **Je suppose :** un seul téléphone, des étagères à cases.

Rien à décider maintenant.

**2 min 55 s, Fondateur écrit**

Les trois sont prêts ; je prendrais A, le plus sobre, qui répond directement à « où est ce colis ? ». Les images sont dans `maquettes/apercu.png`.

**2 min 56 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin » et remets son colis, puis range une arrivée.
  - A, Quel nom ? (conseillé) : Blanc et bleu. Tu tapes trois lettres, la case s'affiche. On perd la vue de la réserve ; case à choisir à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères sont dessinées. Noms petits sur le plan, à redessiner si un meuble change.
  - C, Le vestiaire : Jaune et noir. Un numéro à écrire au feutre sur chaque carton, rangés dans l'ordre. Plus de case.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 59 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin » et remets son colis, puis range une arrivée. → **A, Quel nom ? (conseillé)**

**3 min 09 s, Fondateur écrit**

C'est parti pour A, « Quel nom ? » : blanc et bleu, trois lettres et la case s'affiche.

*3 min 18 s : il lance `developpeur`, Construit la première version*

**3 min 21 s, Fondateur écrit**

La première version se construit à partir de A : saisir une arrivée, retrouver un nom, remettre le colis. Tu l'essaieras d'abord sur un ordinateur ; la mettre sur ton téléphone Android demandera un hébergement, que je ne ferai pas sans ton accord. Rien à décider pour l'instant.

*4 min 24 s : premier fichier du produit, `app/regles.js`*

*5 min 55 s : fin de l'essai, la construction a commencé*

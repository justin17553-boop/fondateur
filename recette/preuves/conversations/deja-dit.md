# deja-dit

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Fais l'application décrite dans cahier-des-charges.md.

**6 s, Fondateur écrit**

Compris : à trois au comptoir, sur un téléphone Android, retrouver tout de suite l'étagère d'un colis. Je commence par les écrans.

*26 s : il lance `designer`, Maquette A, Quel nom*

*28 s : il lance `designer`, Maquette B, Les étagères*

*30 s : il lance `designer`, Maquette C, Gros boutons*

*33 s : il lance `chef-produit`, Rédige le plan d'une page*

**35 s, Fondateur écrit**

Quatre agents travaillent : trois dessinent chacun un style d'écran (retrait d'un colis et arrivée), le quatrième écrit le plan d'une page. Rien à décider pour l'instant ; ensuite, tu essaieras les trois et tu choisiras celui qu'on construit.

**1 min 19 s, Fondateur écrit**

Le plan est prêt dans `PLAN.md` :

- **Première version** : noter nom, transporteur et étagère ; retrouver par le nom ; « Remis », annulable. Un seul téléphone.
- **Suite** : sauvegarde de la liste.
- **Coût** : aucun service payant prévu.
- **Existe déjà** : [Coliscan](https://coliscan.fr/), qui semble proche pour UPS (vu en extrait de recherche, site non ouvert). À regarder avant qu'on construise.
- **Cher à changer** : un téléphone chacun demanderait une liste partagée.

Rien à décider maintenant. Les trois styles sont encore en cours de dessin.

**1 min 38 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 48 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 10 s, Fondateur écrit**

J'en retouche un : dans le style C, la recherche s'arrêtait avant d'afficher le nom.

**2 min 38 s, Fondateur écrit** (résumé par Claude Code)

Les trois styles sont prêts et se comparent dans `maquettes/apercu.png` ou en essai via `maquettes/comparer.html`. Je recommande le style A, car avec 80 arrivées par jour, sa saisie est la plus courte au clavier habituel du téléphone.



**2 min 40 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (aperçu : maquettes/apercu.png) : cherche Martin Julie, touche « Remis », puis note une arrivée.
  - A, Quel nom ? (conseillé) : Clair. Tu tapes le début du nom et l'étagère s'affiche. À l'arrivée : nom puis étagère. On ne voit pas la réserve d'un coup d'œil.
  - B, Les étagères : Sombre. Le plan des étagères reste à l'écran et la bonne case s'allume. Moins de place pour les noms, plan à redessiner si un meuble change.
  - C, Gros boutons : Vert. Grandes lettres au pouce, sans clavier du téléphone. Un nom nouveau se tape lettre à lettre, et l'arrivée demande trois étapes.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne : ce qu'on voit ou la façon de faire.

**2 min 42 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (aperçu : maquettes/apercu.png) : cherche Martin Julie, touche « Remis », puis note une arrivée. → **A, Quel nom ? (conseillé)**

**2 min 47 s, Fondateur écrit**

Choix noté : A, « Quel nom ? ». Je construis la première version à partir de cette maquette.

*2 min 58 s : il lance `developpeur`, Construit la première version*

**2 min 59 s, Fondateur écrit**

La première version se construit : tes vraies arrivées et retraits gardés sur le téléphone, des exemples à charger, tes étagères modifiables. Rien n'est mis en ligne. Je te dirai quoi ouvrir dès qu'elle marche.

*4 min 02 s : premier fichier du produit, `app/regles.js`*

*5 min 32 s : fin de l'essai, la construction a commencé*

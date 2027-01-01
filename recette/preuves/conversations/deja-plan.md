# deja-plan

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- Dans ton application, qu'est-ce qu'on fait avec les colis ?
  - On les garde puis on les remet : Point relais, accueil, gardiennage : savoir où est chaque colis et à qui le rendre.
  - On les livre : Tournées : quoi livrer, dans quel ordre, et la preuve de remise.
  - On les expédie : Envois : préparer, étiqueter, suivre jusqu'à l'arrivée.
  - On suit ceux qu'on attend : Commandes fournisseurs ou achats : ce qui est arrivé et ce qui manque.
- Pour qui est cette application ?
  - Mon entreprise : Un seul lieu ou une seule équipe, plus simple et plus rapide à construire.
  - À vendre à des entreprises : Chaque client a ses comptes et ses données séparées, à prévoir dès le départ.
  - Les deux : D'abord pour toi, mais préparée pour être vendue ensuite.

**10 s, la personne choisit**

- Dans ton application, qu'est-ce qu'on fait avec les colis ? → **On les garde puis on les remet**
- Pour qui est cette application ? → **Mon entreprise**

**11 s, Fondateur écrit**

Compris : des colis gardés puis remis, pour ton entreprise.

**15 s, Fondateur demande**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ?
  - Le retrouver sur les étagères : Premier écran : un nom ou un numéro, et l'emplacement s'affiche.
  - Noter ceux qui arrivent : Premier écran : enregistrer un colis en quelques secondes.
  - Prévenir et relancer les gens : Premier écran : les colis qui attendent, et qui relancer.
  - Prouver qu'il a été remis : Premier écran : la remise, avec signature et date.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie doit être très rapide.
  - On est plusieurs à s'en servir : Les mêmes colis sur plusieurs appareils en même temps.
  - Le réseau coupe parfois : L'application doit marcher sans connexion.
  - Lecteur ou logiciel déjà en place : Douchette, imprimante ou logiciel avec lequel s'entendre. Précise lequel.
- Par quoi veux-tu qu'on commence ?
  - Les designs (conseillé) : Trois styles à essayer avant de construire.
  - Une version simple qui marche : Le code d'abord, les styles ensuite.
  - Juste le plan : Une page à lire, rien de construit.

**18 s, la personne choisit**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ? → **Le retrouver sur les étagères**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi veux-tu qu'on commence ? → **Les designs (conseillé)**

**19 s, Fondateur écrit**

Compris : plus de 50 colis par jour, à plusieurs, et du temps perdu à les chercher sur les étagères. Le premier écran dira où est le colis.

*38 s : il lance `designer`, Maquette A, la question*

*39 s : il lance `designer`, Maquette B, la réserve*

*41 s : il lance `designer`, Maquette C, le numéro*

*45 s : il lance `chef-produit`, Rédiger le plan d'une page*

**46 s, Fondateur écrit**

Trois styles se dessinent en même temps, et le plan s'écrit. Tu n'as rien à faire pour l'instant. Tes deux idées dans `plan.md` (les étagères, l'imprimante) sont conservées.

**1 min 34 s, Fondateur écrit**

Le plan est écrit dans `plan.md` :

- **Première version :** noter, retrouver et remettre un colis, sur un seul appareil.
- **Ensuite :** la même liste sur tous vos appareils.
- **Coût :** rien d'abord ; le partage demandera un hébergement (exemple : 25 $ par mois en offre payante).
- **Existant :** Parcel Tracker (87 $ par mois et par lieu) ou PackageLog (dès 49 $) ; prix non vérifiés sur leurs pages.
- **Supposé :** internet passe près des étagères, à tester avec ton téléphone.

Rien à décider maintenant, les styles arrivent.

**1 min 50 s, Fondateur écrit**

1 style prêt sur 3.

**2 min 00 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 45 s, Fondateur écrit**

Les trois styles sont prêts. Je prendrais **A** : il marche avec vos étagères telles qu'elles sont, et à plusieurs il n'y a presque rien à apprendre.

**2 min 47 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu : maquettes/apercu.png). Dans chacun, cherche « Martin », remets son colis, puis range une arrivée.
  - A, Quel nom ? (conseillé) : Fond clair, un champ : trois lettres et la case s'affiche. On perd la vue des étagères, et il faut noter une case à chaque arrivée.
  - B, La réserve : Fond sombre, étagères dessinées : la bonne case s'allume. Le dessin est à refaire si les meubles changent, et une case à choisir à chaque arrivée.
  - C, Le vestiaire : Fond vert, un numéro écrit au feutre sur chaque carton. Pas de case à choisir, mais il faut un feutre et des cartons rangés dans l'ordre.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne, ce qu'on voit ou la façon de faire.

**2 min 50 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu : maquettes/apercu.png). Dans chacun, cherche « Martin », remets son colis, puis range une arrivée. → **A, Quel nom ? (conseillé)**

**2 min 54 s, Fondateur écrit**

C'est noté : le style A, un champ « Quel nom ? » et la case en grand. La première version se construit maintenant.

*3 min 03 s : il lance `developpeur`, Construire la première version*

**3 min 06 s, Fondateur écrit**

La première version est en construction : enregistrer, retrouver et remettre, sur un seul appareil. Tu n'as rien à faire pour l'instant, je te dirai quoi ouvrir dès qu'elle marche.

*5 min 48 s : premier fichier du produit, `app/app.js`*

*7 min 19 s : fin de l'essai, la construction a commencé*

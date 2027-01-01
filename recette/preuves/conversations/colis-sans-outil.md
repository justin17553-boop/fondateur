# colis-sans-outil

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**10 s, Fondateur écrit**

Quelques questions en deux fois, puis je m'y mets. Le dossier est vide, on part donc de zéro.

**1. Avec ces colis, on fait quoi ?**
- **A. On les garde** (accueil, point relais) : savoir où est chaque colis et qui l'a retiré
- **B. On les livre** : suivre une tournée et prouver la remise
- **C. On les expédie** : préparer les envois et suivre leur trajet

**2. L'application est pour qui ?**
- **A. Ton entreprise** : faite pour votre façon de travailler
- **B. À vendre à des entreprises** : chacune a son compte et ses données séparées
- **C. Les deux** : la tienne d'abord, prête à être vendue ensuite

Réponds par exemple « 1A 2C » ou avec tes mots, ou écris « vas-y » et je choisis tout.

**17 s, la personne écrit**

> 1A 2A

**23 s, Fondateur écrit**

Compris : des colis gardés pour des gens, dans ton entreprise. Encore trois questions.

**3. La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ?**
- **A. Introuvable** : le premier écran cherche un colis et dit où il est rangé
- **B. Retrait contesté** : le premier écran enregistre la remise, avec signature
- **C. Jamais retiré** : le premier écran liste les colis qui attendent, à relancer

**4. Qu'est-ce qui est vrai chez toi ?** (plusieurs réponses possibles)
- **A.** Plus de 50 colis par jour
- **B.** Vous êtes plusieurs à vous en occuper
- **C.** Le réseau coupe parfois
- **D.** Vous avez déjà un lecteur de codes-barres ou un logiciel (dis lequel)
- **E.** Rien de tout ça

**5. Par quoi commencer ?**
- **A. Les designs** (conseillé) : trois styles à essayer avant de construire
- **B. Le code** : une version simple qui marche, le style ensuite
- **C. Juste le plan** : une page à lire

Réponds par exemple « 3A 4AB 5A », avec tes mots, ou « vas-y » et je choisis.

**31 s, la personne écrit**

> 3A 4AB 5A

**34 s, Fondateur écrit**

Compris : des colis gardés par plusieurs personnes, plus de 50 par jour, et du temps perdu à retrouver le bon. Le premier écran dira où il est rangé.

*58 s : il lance `designer`, Maquette A, Quel nom*

*60 s : il lance `designer`, Maquette B, La réserve*

*1 min 01 s : il lance `designer`, Maquette C, Le vestiaire*

*1 min 04 s : il lance `chef-produit`, Compléter le plan produit*

**1 min 06 s, Fondateur écrit**

L'équipe est au travail : trois styles se dessinent, chacun avec les mêmes écrans (retrouver un colis et le remettre, noter une arrivée), et le plan se complète en parallèle.

Rien à décider pour l'instant. Je te montre le plan dès qu'il est prêt, puis les trois styles à essayer.

**1 min 35 s, Fondateur écrit**

Le plan est prêt, dans `PLAN.md` :

- **Première version** (sur un appareil) : noter une arrivée, retrouver par le nom, marquer remis.
- **Ensuite** : les mêmes colis partagés entre vous, avec un accès par personne.
- **Coût** : la première version, rien ; le partage, à chiffrer avant de le construire.
- **Existe déjà** : [Parcel Tracker](https://www.capterra.com/p/190220/Parcel-Tracker/pricing/) et PackageLog, vus en extraits de recherche seulement. Ils préviennent les destinataires ; version française non vérifiée.
- **Je suppose** qu'internet passe là où vous rangez : sinon, le partage sera plus cher.

Rien à décider maintenant. Les trois styles sont encore en cours.

**2 min 15 s, Fondateur écrit**

1 style prêt sur 3.

**2 min 16 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 53 s, Fondateur écrit**

Les trois styles sont dessinés et le geste principal passe dans chacun ; je fais corriger deux détails d'affichage avant de te les montrer.

**2 min 54 s, Fondateur écrit**

J'en retouche encore un.

**3 min 21 s, Fondateur écrit**

Les trois styles sont prêts. Je prendrais **A** : tu as demandé que l'écran dise où le colis est rangé, et il le fait avec le moins de choses à regarder.

**Lequel on construit ?** Ouvre `maquettes/comparer.html`, cherche « Martin », remets le colis de Camille, puis note une arrivée. Pour les voir d'un coup d'œil : `maquettes/apercu.png`.

- **A, « Quel nom ? »** (conseillé), clair : tu tapes un nom et la case s'affiche en grand. Tu perds la vue d'ensemble de la réserve, et il faut choisir une case à chaque arrivée.
- **B, « La réserve »**, sombre : tes étagères sont dessinées à l'écran et la case du colis s'allume. Avec 150 colis, les cases ne montrent que quelques noms, et le dessin est à refaire si un meuble bouge.
- **C, « Le vestiaire »**, vert : chaque colis reçoit un numéro à écrire au feutre sur le carton, sans étagère à choisir. Il faut poser les cartons dans l'ordre des numéros, sinon on les cherche à l'œil.
- **Pas encore** : rien ne se construit, dis-moi ce qui te gêne.

Réponds A, B, C ou « pas encore » ; un mélange marche aussi. Un oui lance la première version décrite dans `PLAN.md`.

Le retrait de Camille a été joué automatiquement dans les trois, en format téléphone et ordinateur. Elles n'ont pas été essayées sur un vrai téléphone, et les noms sont inventés.

**3 min 28 s, la personne écrit**

> A

**3 min 33 s, Fondateur écrit**

A, « Quel nom ? », c'est parti : tu pourras noter une arrivée, retrouver un colis par le nom et le marquer remis.

*3 min 43 s : il lance `developpeur`, Construire la première version*

**3 min 46 s, Fondateur écrit**

La première version se construit. Rien à faire de ton côté : je te dis quoi ouvrir et quoi essayer dès qu'elle tient debout.

*5 min 43 s : premier fichier du produit, `app/index.html`*

*7 min 14 s : fin de l'essai, la construction a commencé*

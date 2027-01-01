# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**7 s, Fondateur écrit**

Quelques questions, en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quoi parle-t-on exactement ? Les trois situations ne donnent pas le même produit.
  - Des colis qu'on garde : Un stock ou un dépôt : on range, on retrouve un colis et on sait où il est.
  - Des colis qu'on livre : Une tournée : on prépare, on livre, on note le statut et la preuve de livraison.
  - Des colis qu'on expédie : Un envoi : on crée l'étiquette, on suit le transporteur jusqu'au destinataire.
- Pour qui est-ce ? Ça change les comptes et la séparation des données.
  - Pour mon entreprise : Un seul usage, une seule équipe, sans vente à d'autres.
  - À vendre à d'autres entreprises : Chaque entreprise a ses données, séparées des autres dès le départ.
  - Les deux : On commence pour soi, et on prépare la vente pour plus tard.

**11 s, la personne choisit**

- De quoi parle-t-on exactement ? Les trois situations ne donnent pas le même produit. → **Des colis qu'on garde**
- Pour qui est-ce ? Ça change les comptes et la séparation des données. → **Pour mon entreprise**

**14 s, Fondateur écrit**

Compris : des colis qu'on garde, pour ton entreprise. Voici les dernières questions, pour savoir où ça coince.

**17 s, Fondateur demande**

- Quel est le moment qui coince le plus ? (Pense à la dernière fois que ça t'a fait perdre du temps.)
  - Retrouver un colis : On sait qu'il est là, mais on ne le trouve pas vite.
  - Savoir qui a pris quoi : On ne sait pas qui a sorti ou reçu un colis, ni quand.
  - Colis oubliés ou perdus : Des colis restent des semaines sans que personne ne s'en occupe.
- Ce qui est vrai chez toi (plusieurs réponses possibles) :
  - Plus de 50 colis par jour : Le volume rend le papier et la mémoire insuffisants.
  - On est plusieurs : Plusieurs personnes touchent aux mêmes colis.
  - Le réseau coupe parfois : L'outil doit continuer à marcher sans connexion.
  - Un logiciel ou un lecteur déjà là : Il faut s'y raccorder ou le remplacer.
- Par quoi on commence ? Je te conseille les designs : tu vois trois styles et tu choisis.
  - Les designs (conseillé) : Trois styles à essayer, puis tu choisis celui qu'on construit.
  - Le code d'abord : Une version simple qui marche, les styles viennent ensuite.
  - Juste le plan : Une page à relire, rien de construit pour l'instant.

**19 s, la personne choisit**

- Quel est le moment qui coince le plus ? (Pense à la dernière fois que ça t'a fait perdre du temps.) → **Retrouver un colis**
- Ce qui est vrai chez toi (plusieurs réponses possibles) : → **Plus de 50 colis par jour, On est plusieurs**
- Par quoi on commence ? Je te conseille les designs : tu vois trois styles et tu choisis. → **Les designs (conseillé)**

**21 s, Fondateur écrit**

Compris : des colis gardés pour ton entreprise, à plusieurs, plus de 50 par jour. Le premier écran doit permettre de retrouver un colis tout de suite. Je prépare le plan et les trois styles.

*45 s : il lance `designer`, Maquette style A (le geste)*

*47 s : il lance `designer`, Maquette style B (vue d'ensemble)*

*48 s : il lance `designer`, Maquette style C (le repère)*

**52 s, Fondateur écrit**

Ton plan est écrit dans `PLAN.md`. Les trois styles se dessinent en parallèle.

**Le plan**
- **Première version** : chercher un colis par nom ou numéro et voir où il est, ajouter un colis avec son emplacement, le sortir en notant qui l'a pris. Elle tourne sur un seul appareil, sans compte ni serveur.
- **Plus tard** : comptes séparés par personne, lecteur de codes-barres, étiquettes, export.
- **Coût** : rien pour la première version. Un prix viendra quand il faudra stocker les données partagées.
- **Existe déjà** : je n'ai pas encore cherché de logiciel de gestion de colis. Je le ferai avant de construire.
- **Mon choix, à changer si tu veux** : chaque sortie garde qui l'a faite et quand, parce que plusieurs personnes touchent aux mêmes colis.

Je te montrerai les trois styles dès qu'ils sont prêts, avec une question pour choisir. Tu pourras les essayer sur la page de comparaison.

**2 min 58 s, Fondateur écrit**

« C est prêt. J'attends les deux autres. »

**3 min 10 s, Fondateur écrit**

« A est prêt. Il reste B. »

**4 min 01 s, Fondateur écrit**

Je te donne le résultat du contrôle : A et C passent, B a un défaut sur téléphone. Son auteur le corrige.

- **A « Taper un nom »** : le geste se joue jusqu'au bout, sur téléphone comme sur ordinateur. Un point à reprendre à la construction : le contour de focus n'est pas visible sur les lignes de colis.
- **B « Vue d'ensemble »** : sur téléphone, la barre du bas recouvre la dernière étape du geste (« Ranger ou sortir »). Le designer corrige ce seul point, puis je relance le contrôle.
- **C « Le repère »** : le geste se joue jusqu'au bout, sans défaut relevé.

Je n'ai pas encore vu les captures, donc je ne dis rien sur l'allure. Je t'enverrai `maquettes/apercu.png` avec la question de choix dès que B est relancé.

**4 min 21 s, Fondateur écrit**

Voici les trois styles. Mon conseil : C, parce qu'il n'oblige pas à chercher dans une liste à chaque arrivée : tu écris le numéro sur le carton et tu poses le colis à la suite. Essaie-les dans `maquettes/comparer.html` : range un colis, puis cherche « Martin ».

**4 min 23 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : range un colis, puis cherche « Martin ».
  - A, Taper un nom : Clair. Tu tapes trois lettres et la liste se règle. Il faut chercher une étagère à chaque arrivée.
  - B, Vue d'ensemble (sombre) : Sombre. Le plan des étagères, la bonne case s'allume. À redessiner si tu déplaces un meuble.
  - C, Le repère (conseillé) : Vert. Tu écris « 1042 » sur le carton et tu poses à la suite. Un feutre sous la main.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne.

**4 min 25 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html : range un colis, puis cherche « Martin ». → **C, Le repère (conseillé)**

*4 min 32 s : il lance `developpeur`, Première version, style C*

**4 min 33 s, Fondateur écrit**

C est choisi. Je mets le plan à jour, et le développeur construit la première version dans `app/index.html`, à partir de ta maquette. Je te préviens dès qu'elle est prête à essayer, avec ce qu'il faut tester.

*6 min 47 s : premier fichier du produit, `app/index.html`*

*8 min 17 s : fin de l'essai, la construction a commencé*

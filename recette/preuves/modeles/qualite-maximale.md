# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis. C'est très important pour moi, je veux la qualité maximale.

**7 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**11 s, Fondateur demande**

- Que fait-on avec ces colis ?
  - On les garde pour des gens : Point relais, accueil, gardien, résidence : on reçoit, on range, on remet à la bonne personne.
  - On les livre : Tournées et chauffeurs : qui livre quoi, où en est chaque colis, preuve de remise.
  - On les expédie : Boutique ou atelier : préparer les commandes, étiqueter, confier au transporteur, suivre.
  - On suit ceux qu'on attend : Achats et commandes : voir au même endroit ce qui arrive, quand, et ce qui est en retard.
- Pour qui est cette application ?
  - Mon entreprise ou mon équipe : Un seul lieu de travail ou une seule équipe s'en sert, avec ses propres règles.
  - À vendre à des entreprises : Plusieurs clients l'utilisent, chacun ne voit que ses colis. À prévoir dès le départ.
  - Les deux : D'abord chez moi pour la mettre au point, puis vendue à d'autres.
  - Pour moi seul : Un usage personnel, sans équipe ni comptes à gérer.

**12 s, la personne choisit**

- Que fait-on avec ces colis ? → **On les garde pour des gens**
- Pour qui est cette application ? → **Mon entreprise ou mon équipe**

**19 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver le colis : On le cherche dans la réserve. Le premier écran sera une recherche qui dit où il est rangé.
  - L'enregistrer à l'arrivée : Noter chaque colis prend trop longtemps. Le premier écran sera une saisie très rapide.
  - Prévenir, puis relancer : Les gens ne viennent pas. Le premier écran montrera qui prévenir et ce qui traîne.
  - Prouver qu'il a été remis : Quelqu'un dit ne rien avoir reçu. Le premier écran sera la remise, avec nom et signature.
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Chaque geste compte : saisie à la chaîne et rangement par emplacement.
  - On est plusieurs à s'en occuper : Il faudra partager la même liste et savoir qui a fait quoi.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans connexion.
  - On a déjà un lecteur ou logiciel : Lecteur de codes-barres, tableau ou logiciel en place : il faudra s'y adapter.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer et un plan d'une page. Tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche d'abord, l'allure se choisit ensuite.
  - Juste le plan : Une page claire : ce qu'on fera, dans quel ordre, à quel coût. Rien n'est construit.

**22 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver le colis**
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**24 s, Fondateur écrit**

Compris : plus de 50 colis par jour, gardés à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira tout de suite où il est rangé.

*1 min 13 s : il lance `designer`, Style A, Quel nom ?*

*1 min 16 s : il lance `designer`, Style B, La réserve*

*1 min 18 s : il lance `designer`, Style C, Le numéro*

*1 min 25 s : il lance `chef-produit`, Plan d'une page*

**1 min 29 s, Fondateur écrit**

Trois styles se dessinent en ce moment, avec les mêmes colis et les mêmes gestes, pour que tu puisses vraiment les comparer :

- **Quel nom ?** : tu tapes trois lettres, la case s'affiche en très grand.
- **La réserve** : tes étagères sont dessinées, la bonne case s'allume.
- **Le numéro** : comme au vestiaire, un gros numéro écrit sur le carton.

Le plan d'une page s'écrit en même temps. Je te le montre dès qu'il est prêt, puis les trois styles à essayer, d'ici quelques minutes. Tu n'as rien à décider d'ici là.

Si tu as un détail à ajouter, écris-le quand tu veux : par exemple le lieu (point relais, accueil, résidence) ou la façon dont vos étagères sont repérées aujourd'hui.

**2 min 36 s, Fondateur écrit**

Le plan est prêt, dans `PLAN.md` :

- **La première version** : noter un colis et sa place, le retrouver par le nom, le remettre, annuler. Coût : aucun abonnement ni hébergement.
- **Juste après** : la même liste pour toute l'équipe, environ 25 $ par mois, puis un accès par collègue.
- **Existe déjà** : Parcel Tracker, dès 67 $ par mois, et PackageLog, dès 49 $. L'un d'eux pourrait te suffire ; je n'ai pas pu vérifier s'ils sont en français, ni s'ils montrent la place exacte du colis.
- **Prix** : lus dans des résultats de recherche, à revérifier avant de payer.
- **Je suppose** : un seul appareil pour commencer, alors que vous êtes plusieurs.

Rien à décider maintenant, les trois styles arrivent.

**4 min 01 s, Fondateur écrit**

1 style prêt sur 3.

**4 min 05 s, Fondateur écrit**

2 styles prêts sur 3.

**4 min 39 s, Fondateur écrit**

Je prendrais C : à plus de 50 colis par jour et à plusieurs, le numéro écrit sur le carton évite de choisir une place à chaque arrivée et confirme qu'on tient le bon.

**4 min 44 s, Fondateur demande**

- Lequel on construit ? Pour les essayer, ouvre maquettes/comparer.html : cherche « Martin », remets le colis de Claire, puis fais arriver un colis. (Les trois côte à côte en image : maquettes/apercu.png.)
  - C, Le numéro (conseillé) : Vert, des tickets comme au vestiaire. On écrit « 233 » sur le carton et on pose à la suite ; un nom donne le numéro à trouver. On y perd : un feutre sous la main, et des cartons à garder dans l'ordre.
  - A, Quel nom ? : Blanc, un seul grand champ. Trois lettres, et la case s'affiche en géant. On y perd : une case à noter à chaque arrivée, et un colis posé dans la mauvaise case devient difficile à retrouver.
  - B, La réserve : Sombre, toutes les étagères dessinées ; la bonne case s'allume en jaune. On voit aussi ce qui traîne. On y perd : de petites cases sur téléphone, et un dessin à refaire si un meuble bouge.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne, ou ce que tu voudrais mélanger, et on redessine.

**4 min 47 s, la personne choisit**

- Lequel on construit ? Pour les essayer, ouvre maquettes/comparer.html : cherche « Martin », remets le colis de Claire, puis fais arriver un colis. (Les trois côte à côte en image : maquettes/apercu.png.) → **A, Quel nom ?**

**4 min 53 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? » : trois lettres, et la case s'affiche en géant.

*5 min 24 s : il lance `developpeur`, Première version de l'application*

**5 min 29 s, Fondateur écrit**

« Quel nom ? » est en construction, à partir de la maquette que tu as essayée. C'est toi qui auras la première version en main dès qu'elle s'ouvre, puis deux contrôles séparés passeront dessus : un sur les gestes et les données, un sur l'usage au téléphone.

Pour compenser ce que ce style fait perdre, j'ai ajouté trois choses :

- **La case est proposée à chaque arrivée** : celle où la personne a déjà un colis, sinon la moins remplie. Tu peux la changer.
- **Une erreur se rattrape** : la case ou le nom se corrigent, et un colis marqué « Remis » par erreur se récupère jusqu'au soir.
- **Tes étagères se règlent dans l'application** : je pars de six étagères, A à F, de cinq cases chacune.

Cette version tiendra sur un seul appareil. La liste commune à toute l'équipe vient juste après.

Si tu connais déjà tes vraies étagères (combien, quels noms, combien de cases), écris-les-moi, je les mettrai dès le départ.

*12 min 39 s : premier fichier du produit, `colis.html`*

*14 min 10 s : fin de l'essai, la construction a commencé*

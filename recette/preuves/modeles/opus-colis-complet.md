# colis-complet

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- Que fait-on avec ces colis ?
  - On les garde pour quelqu'un : Point relais, accueil, gardien : ranger, retrouver, remettre à la bonne personne.
  - On les livre : Tournées, chauffeurs, adresses, preuve de livraison.
  - On les expédie : Commandes à préparer, étiquettes, transporteurs, suivi des envois.
  - On suit ceux qu'on attend : Savoir où sont les colis commandés et quand ils arrivent.
- Pour qui est cette application ?
  - Pour mon activité : Une seule organisation s'en sert, réglée sur ta façon de travailler.
  - À vendre à des entreprises : Chaque entreprise cliente aura son espace et ses données bien séparés.
  - Les deux : Tu l'utilises d'abord chez toi, puis tu la proposes à d'autres.
  - Pour moi, en privé : Un usage personnel, le plus simple possible.

**11 s, la personne choisit**

- Que fait-on avec ces colis ? → **On les garde pour quelqu'un**
- Pour qui est cette application ? → **Pour mon activité**

**16 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver le bon colis : Premier écran : une recherche par nom qui dit où il est rangé.
  - Enregistrer les arrivées : Premier écran : une saisie très rapide, colis après colis.
  - Prouver qui l'a récupéré : Premier écran : la remise, avec nom, heure et signature.
  - Des colis jamais réclamés : Premier écran : ceux qui attendent depuis trop longtemps, et qui relancer.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Chaque geste devra être très court, et le rangement bien découpé.
  - On est plusieurs à s'en occuper : Il faudra partager la même liste et savoir qui a fait quoi.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans internet.
  - On a déjà un lecteur ou un logiciel : Il faudra s'y adapter plutôt que tout ressaisir.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche d'abord, l'allure ensuite.
  - Juste le plan : Une page claire : quoi faire, dans quel ordre, à quel coût.

**18 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : plus de 50 colis gardés par jour, à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira tout de suite où il est rangé.

*46 s : il lance `designer`, Style A, la question*

*48 s : il lance `designer`, Style B, la réserve*

*50 s : il lance `designer`, Style C, le vestiaire*

*56 s : il lance `chef-produit`, Plan d'une page*

**58 s, Fondateur écrit**

Trois styles sont en cours de dessin, avec les mêmes colis d'exemple pour que tu puisses les comparer :

- **A** : tu tapes un nom, la case s'affiche.
- **B** : tes étagères sont dessinées, la bonne case s'allume.
- **C** : chaque carton porte un numéro, comme au vestiaire.

Le plan s'écrit en même temps, avec ce que ça coûtera et ce qui existe déjà. Je te le montre dès qu'il est prêt, puis tu essaieras les trois styles et tu en choisiras un.

Tu n'as rien à faire pour l'instant. Si un détail te revient (le type de lieu, la façon dont vous rangez aujourd'hui), écris-le ici, je le transmets à l'équipe.

**1 min 58 s, Fondateur écrit**

Le plan est prêt, dans `PLAN.md` :

- **Première version** : ranger un colis, le retrouver par le nom, le marquer remis. Sur un seul appareil partagé, sans compte. Coût : rien.
- **Ensuite** : la même liste sur l'appareil de chacun. 0 $ pour essayer, puis à partir de 25 $ par mois.
- **Existe déjà** : Parcel Tracker pourrait te suffire, autour de 67 $ par mois pour ton volume.
- **Je suppose** : des étagères de A à F, et un téléphone plutôt qu'un ordinateur.

Ces prix viennent de résultats de recherche, pages non ouvertes : à revérifier avant de payer.

Rien à décider maintenant, les trois styles arrivent.

**3 min 31 s, Fondateur écrit**

1 style prêt sur 3.

**3 min 52 s, Fondateur écrit**

2 styles prêts sur 3.

**4 min 19 s, Fondateur écrit**

Les trois styles sont prêts, et le geste principal a été joué sans erreur dans chacun, en taille téléphone et ordinateur. Je fais corriger un nom coupé dans B, puis je te demande lequel on construit.

**4 min 48 s, Fondateur écrit**

Je prendrais C : avec plus de 50 colis par jour, tu n'as plus de case à choisir à chaque arrivée, et le numéro écrit sur le carton se repère de loin.

**4 min 51 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html (image des trois : apercu.png, même dossier) : remets le colis de Sophie Martin, puis range une arrivée.
  - C, Le vestiaire (conseillé) : Vert, gros tickets. Tu touches M, puis le 47, et tu vas au carton 47. À l'arrivée, tu écris au feutre le numéro donné. Il faut garder les cartons dans l'ordre.
  - A, Quel nom ? : Clair, très simple. Tu tapes trois lettres, la case s'affiche en grand. Tu choisis une case à chaque arrivée, et rien ne montre l'état de la réserve.
  - B, La réserve : Sombre. Tes étagères sont dessinées, la bonne case s'allume. Tu choisis une case à chaque arrivée, et le plan est à redessiner si un meuble bouge.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne, et je redessine une direction.

**4 min 55 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html (image des trois : apercu.png, même dossier) : remets le colis de Sophie Martin, puis range une arrivée. → **A, Quel nom ?**

**4 min 58 s, Fondateur écrit**

Compris, on construit A : trois lettres, et la case s'affiche en grand.

*5 min 16 s : il lance `developpeur`, Première version de l'application*

**5 min 19 s, Fondateur écrit**

C'est parti pour le style A, « Quel nom ? ». La première version se construit ; je te dis quoi ouvrir dès qu'elle marche.

- **Ce que tu pourras y faire** : ranger tes vrais colis, les retrouver par le nom, toucher « Remis », et annuler en cas d'erreur. Un bouton chargera des exemples pour essayer, puis les retirera.
- **Ce que j'ai ajouté** : une copie de ta liste à enregistrer dans un fichier, car tout sera gardé sur un seul appareil.
- **Ce qui n'y sera pas encore** : la même liste sur l'appareil de chaque collègue. C'est l'étape suivante.

En attendant, une chose m'aiderait : **comment sont rangés vos colis aujourd'hui ?** Je pars sur des étagères A à F, avec 4 cases chacune. Si c'est différent, écris-le ici et je l'adapte. Sinon, la construction continue sans attendre ta réponse.

*8 min 37 s : premier fichier du produit, `index.html`*

*10 min 43 s : il lance `verificateur`, Contrôle de la première version*

*10 min 48 s : il lance `auditeur-telephone`, Contrôle sur téléphone*

**10 min 52 s, Fondateur écrit**

Tu peux déjà essayer ton application : ouvre `index.html` d'un double-clic, sur un ordinateur.

1. Touche **Charger des exemples**, puis tape trois lettres d'un nom : la case s'affiche en grand.
2. Touche **Remis**, puis **Annuler** pour voir le colis revenir.
3. Va dans **Ranger**, note un colis, et retrouve-le par son nom.

Elle est réussie si tu retrouves dix colis d'exemple en deux minutes.

**Attends la fin du contrôle avant d'y mettre tes vrais colis.** Le parcours complet a réussi chez le développeur, mais deux autres contrôles tournent encore : l'un sur la perte de données et les noms identiques, l'autre sur l'usage au téléphone. Je corrige ce qu'ils trouvent, puis je te fais le bilan.

**Bon à savoir :**
- La liste reste dans le navigateur de cet appareil. Tes collègues ne la voient pas sur le leur.
- Ne déplace pas et ne renomme pas le fichier sans avoir enregistré une copie de la liste : elle pourrait s'ouvrir vide.

**Il me manque toujours** votre façon de ranger. J'ai mis des étagères A à F, avec 4 cases chacune : dis-moi les vraies et je les change.

**13 min 50 s, Fondateur écrit**

Premier contrôle terminé : rien de grave, quatre petits défauts à corriger. J'attends celui du téléphone pour tout corriger en une fois.

**15 min 50 s, Fondateur écrit**

Les deux contrôles sont finis. Sur ordinateur, rien de grave. Sur téléphone, un vrai problème : quand le clavier est ouvert, il peut cacher la case du colis trouvé.

Je fais corriger ce point et huit petits défauts en une seule fois, puis les contrôleurs rejouent. Le fichier `index.html` change pendant ce temps : attends mon bilan avant d'y mettre tes vrais colis.

**19 min 28 s, Fondateur écrit**

Les neuf défauts sont corrigés, et la case reste maintenant visible au-dessus du clavier dans les essais simulés. Les deux contrôleurs rejouent leurs cas sur cette version, puis je te fais le bilan.

**21 min 02 s, Fondateur écrit**

Le contrôle au téléphone est réussi : plus rien ne cache la case. Il reste le dernier contrôle d'ensemble.

**21 min 39 s, Fondateur écrit**

Ta première version est prête : ouvre `index.html` d'un double-clic. Tu ranges un colis, tu tapes trois lettres du nom, sa case s'affiche en grand, et tu touches « Remis ».

**Vérifié par deux contrôleurs, dans Chrome sur ordinateur**
- Les dix colis d'exemple sont retrouvés, et la recherche reste immédiate avec 500 colis.
- Rien ne se perd quand on ferme et rouvre la page.
- Deux personnes du même nom restent deux colis distincts.
- Neuf défauts ont été corrigés puis recontrôlés, dont la case cachée par le clavier du téléphone.

**Pas essayé** : un vrai téléphone, Safari et Firefox.

**À savoir avant d'y mettre tes vrais colis**
- **Un seul appareil** : tes collègues ne voient pas la liste sur le leur.
- **Enregistre une copie chaque soir**, avec le bouton prévu. Effacer les données du navigateur efface la liste, et déplacer le fichier peut l'ouvrir vide.
- **Noms de personnes** : toute personne qui utilise cet appareil peut les lire, et les colis remis restent enregistrés. La sécurité et les règles sur ces données n'ont pas encore été examinées.
- **Petit défaut restant** : au téléphone, si un seul colis correspond, « retour » quitte la page. Rien n'est perdu.

**Changer un texte ou une couleur toi-même** : [ouvre la fenêtre de retouche](http://127.0.0.1:42794/?cle=clé-retirée), puis clique dessus, c'est enregistré aussitôt. Elle ne marche que sur l'ordinateur où tourne cette session, pendant deux heures. Si elle ne s'ouvre pas, dis-le-moi et je te prépare une page à emporter.

**Il me manque** ta façon de ranger : combien d'étagères, combien de cases, et leurs noms. J'ai supposé A à F avec 4 cases, et signalé un colis qui attend depuis 7 jours.

**La suite**
- **A. Adapter à tes étagères, puis une journée avec de vrais colis (conseillé)** : tu verras ce qui gêne avant de payer quoi que ce soit.
- **B. La liste partagée tout de suite** : chacun sur son appareil, avec des accès protégés. 0 $ pour essayer, puis environ 25 $ par mois, prix à revérifier.

Le plan à jour est dans `PLAN.md`.

**21 min 49 s, la personne écrit**

> A. Mais je m'arrête là pour aujourd'hui, je te donnerai les étagères une autre fois.

**21 min 59 s, Fondateur écrit**

C'est noté : on part sur A, et tout est en pause. Ton choix est écrit dans `PLAN.md`, et l'application n'a pas changé depuis son dernier contrôle. J'ai fermé la fenêtre de retouche, aucun changement n'y avait été fait.

Quand tu reviens, écris « reprends » avec :
- le nombre d'étagères ;
- le nombre de cases sur chacune ;
- les noms ou numéros que vous utilisez déjà.

Une photo de la réserve, sans étiquette lisible, marche aussi.

Je mettrai tes étagères dans l'application, puis tu feras ta journée d'essai avec de vrais colis. D'ici là, tu peux t'entraîner avec les exemples. Garde tes vrais colis pour après, sinon leurs cases ne correspondront peut-être plus.

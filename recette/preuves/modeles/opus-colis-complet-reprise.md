# colis-complet

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Des livreurs, des tournées, une preuve à chaque remise.
  - Des colis qu'on expédie : Une boutique ou un atelier : on prépare, on étiquette, on suit l'envoi.
  - Des colis qu'on attend : Suivre au même endroit ses commandes de plusieurs transporteurs.
- Pour qui est cette application ?
  - Pour mon entreprise ou mon équipe : Un seul lieu ou une seule équipe s'en sert, avec vos propres habitudes.
  - À vendre à des entreprises : Chaque entreprise cliente a son espace, séparé des autres.
  - Les deux : On l'utilise d'abord chez nous, puis on la propose à d'autres.
  - Pour moi seul : Un usage personnel, sans équipe ni comptes.

**11 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Pour qui est cette application ? → **Pour mon entreprise ou mon équipe**

**18 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver le colis : Il est là, mais où ? Le premier écran sera une recherche qui donne l'emplacement.
  - L'enregistrer à l'arrivée : Trop long quand tout arrive d'un coup. Le premier écran sera une saisie très rapide.
  - Savoir à qui on l'a remis : Quelqu'un dit ne rien avoir reçu. Le premier écran sera la remise, avec une preuve.
  - Des colis jamais récupérés : Ils s'entassent. Le premier écran montrera ceux qui attendent depuis trop longtemps.
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Chaque geste compte : l'écran ira au plus court.
  - On est plusieurs à s'en occuper : Il faudra partager la même liste et savoir qui a fait quoi.
  - Le réseau coupe parfois : L'application devra continuer à marcher sans internet.
  - On a déjà un lecteur ou un logiciel : Lecteur de codes-barres, tableau, logiciel : on s'y adaptera.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, avec un plan d'une page. Tu choisis, puis on construit.
  - Le code : Une version simple qui marche d'abord, l'allure ensuite.
  - Juste le plan : Une page qui dit quoi faire et dans quel ordre, rien de construit.

**20 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver le colis**
- Qu'est-ce qui est vrai chez vous ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**21 s, Fondateur écrit**

Compris : plus de 50 colis gardés par jour, à plusieurs, et du temps perdu à retrouver le bon ; le premier écran dira où il est.

*45 s : il lance `designer`, Maquette A, la question*

*47 s : il lance `designer`, Maquette B, la réserve*

*49 s : il lance `designer`, Maquette C, le numéro*

*55 s : il lance `chef-produit`, Plan d'une page*

**58 s, Fondateur écrit**

Trois styles se dessinent en ce moment, et le plan d'une page s'écrit à côté :

- **La question** : tu tapes un nom, l'emplacement s'affiche en très grand.
- **La réserve** : tes étagères dessinées, la bonne case s'allume.
- **Le numéro** : chaque colis porte un grand numéro, comme au vestiaire.

Je te montre le plan dès qu'il est prêt, puis les trois styles à essayer. Rien ne se construit avant ton choix.

En attendant, si tu veux préciser : c'est un point relais, un accueil d'entreprise, une loge de gardien, autre chose ? Ce n'est pas bloquant, mais les mots de l'écran seront plus justes.

**1 min 47 s, Fondateur écrit**

Le plan est écrit, dans `PLAN.md` :

- **Première version** : ranger, retrouver, remettre, avec tes vrais colis, sur un seul appareil. Rien à payer.
- **Juste après** : la même liste pour toute l'équipe. Hébergement à chiffrer, prix pas encore lus.
- **Existe déjà** : Parcel Tracker (67 $ par mois selon un annuaire) et PackageLog. Si l'un montre vite la place du colis, il peut suffire. Leurs pages n'ont pas pu être ouvertes : prix à confirmer.
- **Je suppose** : environ 140 colis gardés à la fois, et une place notée pour chacun, comme « B3 ». C'est le plus long à changer ensuite ; le style choisi tranchera.

Rien à décider maintenant : les trois styles arrivent.

**2 min 58 s, Fondateur écrit**

1 style prêt sur 3.

**3 min 11 s, Fondateur écrit**

2 styles prêts sur 3.

**3 min 40 s, Fondateur écrit**

Je prendrais C : avec plus de 50 colis par jour, personne n'a plus d'étagère à choisir, et un grand numéro se repère de loin.

**3 min 45 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image des trois : maquettes/apercu.png) : cherche « Martin », remets le colis, puis range celui de « Lopez Inès ». Ton choix lance la première version, sur un seul appareil, sans rien à payer.
  - C, Le vestiaire (conseillé) : Vert, de grands tickets numérotés. Tu écris « 53 » sur le carton et tu le poses à la suite. Il faut un feutre et garder les colis dans l'ordre.
  - A, Quel nom ? : Blanc, une seule question. Trois lettres, et la place s'affiche en très grand. Une case à choisir à chaque arrivée, et pas de vue d'ensemble.
  - B, La réserve : Sombre, tes étagères dessinées. Tu cherches un nom, la bonne case s'allume. À redessiner si un meuble bouge, et serré sur téléphone quand une case est pleine.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne, ou ce que tu voudrais mélanger.

**3 min 48 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image des trois : maquettes/apercu.png) : cherche « Martin », remets le colis, puis range celui de « Lopez Inès ». Ton choix lance la première version, sur un seul appareil, sans rien à payer. → **A, Quel nom ?**

**3 min 51 s, Fondateur écrit**

C'est noté : A, « Quel nom ? ». Trois lettres, la place en très grand, et une case à toucher à chaque arrivée ; je lance la première version.

*4 min 14 s : il lance `developpeur`, Première version de l'application*

**4 min 18 s, Fondateur écrit**

La première version est en construction, dans le style « Quel nom ? ». Tu l'ouvriras d'un double-clic, sur un ordinateur pour commencer.

Tu pourras y ranger tes vrais colis, les retrouver en trois lettres et les remettre. 140 colis d'exemple se chargeront d'un bouton, pour l'essayer tout de suite.

J'ai ajouté deux choses au plan :
- **Tes étagères se règlent** : je ne connais pas ta réserve, je pars donc sur A à D, cinq cases chacune, et « Sol ».
- **Une copie de ta liste dans un fichier** : tout reste sur un seul appareil pour l'instant, et s'il est perdu ou vidé, cette copie te sauve.

Je te préviens dès qu'elle s'ouvre. Si tu as sous la main le nombre d'étagères et de cases de ta réserve, envoie-le-moi, je les mettrai d'avance.

*8 min 59 s : premier fichier du produit, `colis.html`*

*13 min 51 s : il lance `verificateur`, Contrôle de la première version*

*13 min 56 s : il lance `auditeur-telephone`, Contrôle sur petit écran*

**14 min 01 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `colis.html` d'un double-clic, sur un ordinateur, de préférence dans Chrome.

1. Touche **« Charger 140 exemples »**.
2. Tape « Martin », choisis une personne, puis **« Remettre »**. Tu peux annuler.
3. Va dans **« Ranger »**, écris un nom et touche une case : c'est enregistré. Recharge la page et retrouve-le.
4. Chronomètre-toi sur dix noms. C'est la bonne version si tu les retrouves en deux minutes.

Attends la fin des contrôles avant d'y mettre tes vrais colis : deux sont en cours, l'un sur le fonctionnement, l'autre sur petit écran. Je corrigerai en une fois ce qu'ils trouvent.

À savoir dès maintenant :
- **La liste reste sur cet appareil**, et dans ce navigateur. Tes collègues ne la voient pas encore.
- **Un colis rangé ne peut pas encore changer de case.**
- **Les noms des colis remis restent enregistrés.** Il faudra décider combien de temps.

Si quelque chose te gêne en l'essayant, écris-le ici, même en vrac.

**18 min 16 s, Fondateur écrit**

Premier contrôle fini : tout ce qui était promis marche, avec trois petits défauts à corriger. J'attends celui du petit écran pour tout corriger d'un coup.

**20 min 40 s, Fondateur écrit**

Les deux contrôles sont finis : ranger, retrouver et remettre marchent, et aucun colis ne s'est perdu. Dix défauts partent en correction, dont deux à régler avant tout usage réel :

- **Sur téléphone, clavier ouvert, on voit la place mais pas le nom.** On pourrait prendre le colis de quelqu'un d'autre.
- **La touche Entrée gardée enfoncée** peut marquer un colis comme remis sans qu'on l'ait voulu.

Les huit autres sont des détails, surtout sur petit écran ou avec un texte agrandi.

Tu peux continuer d'essayer avec les exemples. Garde tes vrais colis pour la version corrigée : je te préviens dès qu'elle est recontrôlée.

**26 min 40 s, Fondateur écrit**

Les dix défauts sont corrigés. Ceux qui les avaient trouvés vérifient la nouvelle version ; je te la livre à leur retour.

**30 min 33 s, Fondateur écrit**

Le contrôle sur petit écran est bon. J'attends le dernier, sur le fonctionnement.

**31 min 21 s, Fondateur écrit**

Le dernier contrôle a trouvé un vrai problème, je ne te livre donc pas encore. Sur téléphone, un double appui un peu décalé pouvait annuler une remise, ou marquer un colis comme remis à tort.

La correction est en cours : juste après un changement d'écran, l'application ignorera les appuis pendant un court instant. Le même contrôleur réessaiera ensuite.

D'ici là, essaie seulement avec les exemples.

**39 min 15 s, Fondateur écrit**

Le double appui est corrigé : 735 essais par le développeur, aucun résultat faux. Les deux contrôleurs le vérifient de leur côté, puis je te livre.

**40 min 37 s, Fondateur écrit**

Petit écran : bon. Il reste un seul contrôle, celui du double appui.

**44 min 37 s, Fondateur écrit**

Ta première version est prête : ouvre `colis.html` d'un double-clic, dans Chrome sur un ordinateur. Tu peux y ranger un colis, le retrouver en trois lettres et le remettre. Une remise s'annule.

**Pour l'essayer** : touche « Charger 140 exemples », puis chronomètre-toi sur dix noms. Le but est de les retrouver en deux minutes. Les exemples se retirent dans « Réglages », sans toucher à tes vrais colis.

**Pour changer un texte ou une couleur toi-même** : ouvre [la fenêtre de retouche](http://127.0.0.1:42794/?cle=clé-retirée), clique dessus et modifie, c'est enregistré aussitôt. Ce lien ne marche que sur l'ordinateur où tourne cette session. S'il ne s'ouvre pas, dis-le-moi et je te prépare une page à emporter.

**Ce qui a été vérifié**
- Deux contrôleurs distincts ont essayé l'application dans Chrome, en taille ordinateur et téléphone simulé. Les 13 défauts trouvés sont corrigés et recontrôlés.
- Rien n'a été essayé sur un vrai téléphone, ni dans Safari, Firefox ou Edge.

**À savoir avant d'y mettre tes vrais colis**
- **La liste n'est pas partagée** : elle reste dans ce navigateur, sur cet appareil. Fais souvent une copie avec « Réglages », puis « Enregistrer une copie ». Ce fichier contient des noms, garde-le à l'abri.
- **Sur téléphone, ce n'est pas encore prêt** : un iPhone risque de ne pas ouvrir ce fichier correctement. La version partagée, ouverte par une adresse web, doit régler cela.
- **Après chaque changement d'écran**, un appui trop rapide est ignoré, pour éviter les remises par erreur. Appuie simplement de nouveau.
- **Un colis rangé ne change pas encore de case**, et les noms des colis remis restent enregistrés.

**La suite**
- **A. La liste partagée (conseillé)** : vous êtes plusieurs, c'est ce qui manque le plus. L'hébergement reste à chiffrer, et rien ne sera payé sans ton accord.
- **B. Changer un colis de case.**
- **C. Effacer les noms des colis remis** après une durée que tu choisis.

Pour A, il me faut trois choses : ton activité exacte (point relais, accueil, gardien…), combien vous êtes et sur quels appareils, et combien d'étagères et de cases tu as. J'ai supposé quatre étagères de cinq cases, plus le sol ; cela se change dans « Réglages ».

Le plan à jour est dans `PLAN.md`.

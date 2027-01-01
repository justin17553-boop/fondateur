# colis-complet

Une conversation de la recette, jouée avec le paquet `5340c092399e…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on rend à la bonne personne.
  - Des colis qu'on livre : Tournées et livreurs : qui porte quoi, où, et la preuve de remise.
  - Des colis qu'on expédie : Boutique ou atelier : préparer, étiqueter, envoyer, suivre.
  - Des colis qu'on attend : Suivre ses commandes : où elles sont, quand elles arrivent.
- Pour qui est cette application ?
  - Mon entreprise : Un seul établissement, avec sa propre équipe.
  - À vendre à des entreprises : Plusieurs clients, chacun avec ses données séparées.
  - Les deux : D'abord chez moi, puis proposée à d'autres.
  - Moi seul ou mes proches : Un usage personnel, sans entreprise.

**11 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Pour qui est cette application ? → **Mon entreprise**

**12 s, Fondateur écrit**

Compris : des colis qu'on garde et qu'on rend, dans ton entreprise.

**15 s, Fondateur demande**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Premier écran : les colis qui attendent, et qui relancer.
  - Remis ? À qui ? Aucune trace : Premier écran : la remise, avec la preuve et l'historique.
  - L'enregistrement est trop long : Premier écran : saisir un colis qui arrive en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie doit être très rapide.
  - Plusieurs personnes s'en servent : Les mêmes colis visibles sur plusieurs appareils.
  - Le réseau coupe parfois : Il faudra continuer à travailler sans connexion.
  - Un lecteur ou logiciel déjà là : Lecteur de codes-barres ou outil à reprendre : dis lequel.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, puis tu en choisis un avant la construction.
  - Le code : Une version simple qui marche d'abord, le style ensuite.
  - Juste le plan : Une page qui dit ce qu'on construit, sans rien construire.

**19 s, la personne choisit**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, Plusieurs personnes s'en servent**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : plus de 50 colis par jour, à plusieurs, et du temps perdu à retrouver le bon. Le premier écran dira où il est rangé.

*39 s : il lance `designer`, Maquette A : la question*

*40 s : il lance `designer`, Maquette B : la réserve*

*41 s : il lance `designer`, Maquette C : le repère*

*45 s : il lance `chef-produit`, Plan d'une page des colis*

**46 s, Fondateur écrit**

Trois styles sont en cours de dessin, et le plan d'une page s'écrit en même temps :

- **A** : un champ « Quel nom ? », et tu tapes trois lettres.
- **B** : le plan de tes étagères, où la bonne case s'allume.
- **C** : un gros numéro écrit sur chaque carton.

Les noms et les colis des maquettes sont inventés. Tu n'as rien à faire pour l'instant : je reviens avec le plan, puis avec les trois styles à essayer.

**1 min 20 s, Fondateur écrit**

Le plan est prêt (`PLAN.md`) :

- **Première version** : noter l'arrivée et la place, retrouver par le nom, rendre. Sur un seul appareil.
- **Ensuite** : les mêmes colis sur les appareils de toute l'équipe.
- **Coût** : rien pour commencer, aucun téléchargement. Partage : peut-être dès 25 $ par mois (à vérifier).
- **Existe déjà** : PitneyTrack Inbound ; regarde-le, il pourrait te suffire.
- **Cher à changer** : ce partage ; à plusieurs, n'en fais pas ton registre avant.
- **Rien à décider maintenant** : les trois styles arrivent.

**1 min 45 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 55 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 37 s, Fondateur écrit**

Je fais corriger le style C : il montre 52 colis contre environ 120 pour les autres, et il faut les comparer au même volume.

**3 min 21 s, Fondateur écrit**

Je prendrais A : la place s'affiche en grand, sans rien écrire sur les cartons ni redessiner d'étagères, avec plus de 50 arrivées par jour.

**3 min 24 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », marque un colis « Rendu », puis ajoute une arrivée. (Aperçu en image : maquettes/apercu.png)
  - A, Quel nom ? (conseillé) : Fond clair. Tu tapes trois lettres, la place s'affiche. Tu perds la vue des étagères, et chaque arrivée a une case à respecter.
  - B, La réserve : Fond sombre. Tes étagères dessinées, la bonne case s'allume. Une case à valider à chaque arrivée, un plan à refaire si un meuble bouge.
  - C, Gros numéro : Fond vert. Un numéro écrit au feutre sur le carton, affiché en énorme. Il faut un feutre et numéroter chaque colis.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne, ou que tu ne peux pas ouvrir les maquettes.

**3 min 26 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », marque un colis « Rendu », puis ajoute une arrivée. (Aperçu en image : maquettes/apercu.png) → **A, Quel nom ? (conseillé)**

**3 min 29 s, Fondateur écrit**

C'est parti pour A : tu tapes un bout du nom, la place s'affiche. Je construis maintenant la première version, avec tes vrais colis enregistrés sur l'appareil.

*3 min 37 s : il lance `developpeur`, Construire la première version*

**3 min 40 s, Fondateur écrit**

La première version se construit avec le style A. Tu n'as rien à faire pour l'instant. Dès qu'elle s'ouvre, je te dis quoi essayer.

*4 min 16 s : premier fichier du produit, `index.html`*

*7 min 10 s : il lance `verificateur`, Contrôle de la première version*

*7 min 12 s : il lance `auditeur-telephone`, Essai comme sur un téléphone*

**7 min 14 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `index.html` sur un ordinateur, d'un double-clic.

1. Charge les exemples, ou note trois de tes colis avec leur place.
2. Ferme la page, rouvre-la, puis tape un bout d'un nom.
3. Marque un colis « Rendu », puis annule.

**L'objectif du plan :** avec les exemples chargés, retrouver dix colis en moins de deux minutes.

Elle fonctionne sur un seul appareil et n'a pas été essayée sur un vrai téléphone. N'en fais pas encore ton seul registre. Deux contrôles tournent encore.

**9 min 32 s, Fondateur écrit**

Un défaut à connaître pendant que tu l'essaies : un double appui peut marquer « Rendu » le mauvais colis, ou faire disparaître « Annuler ». Appuie une seule fois ; je le fais corriger dès que le second contrôle a rendu.

**11 min 12 s, Fondateur écrit**

Les deux contrôles ont rendu : le parcours demandé marche, mais l'essai façon téléphone a trouvé les deux défauts graves du double appui. Ils partent en correction avec les petits défauts qui gênent les gestes ; attends avant d'y noter de vrais colis.

**13 min 40 s, Fondateur écrit**

Les corrections sont faites. Les deux contrôleurs les rejouent avant que je te confirme que c'est bon.

**15 min 04 s, Fondateur écrit**

J'attends encore un contrôle, celui du double appui.

**16 min 11 s, Fondateur écrit**

Les doubles appuis sont réglés, rejoués et confirmés. Il reste deux gênes sur petit téléphone, le bouton « Rendu » ou le résultat cherché cachés : je les fais corriger.

**17 min 23 s, Fondateur écrit**

Les trois corrections sont faites. Dernier contrôle en cours sur cette version.

**18 min 20 s, Fondateur écrit**

J'attends le dernier rejeu sur petit téléphone, puis je te livre.

**18 min 52 s, Fondateur écrit**

La première version est prête, au style A : tu notes un colis à son arrivée, tu le retrouves en tapant un bout du nom, tu le rends. Ouvre `index.html` d'un double-clic.

**Pour l'essayer**
1. Charge les exemples et retrouve dix colis : l'objectif est d'y arriver en moins de deux minutes.
2. Retire les exemples, note trois vrais colis, ferme, rouvre et retrouve-les.

**Pour retoucher les textes et les couleurs**, la fenêtre est ouverte à cette adresse, sur cet ordinateur seulement : http://127.0.0.1:42794/?cle=clé-retirée

**Vérifié par deux contrôleurs qui n'ont pas écrit l'application :** les huit points attendus passent, dont la tenue avec 500 colis et l'écran de petit téléphone simulé. Les doubles appuis, qui pouvaient marquer « Rendu » le mauvais colis, sont corrigés et rejoués.

**Avant de t'en servir pour de vrai**
- **Tes collègues ne voient pas tes colis** : tout reste sur un seul appareil.
- **La liste peut se perdre** si l'appareil est vidé ou perdu : enregistre des copies.
- **Jamais essayée sur un vrai téléphone**, ni avec un lecteur d'écran.
- **Des noms de personnes sont enregistrés** : limite l'accès à l'appareil. Les règles sur les données personnelles n'ont pas été examinées.
- **Annuler un « Rendu »** reste possible jusqu'au suivant, tant que la page n'est pas rechargée.
- **Deux petits défauts restent :** une arrivée à moitié saisie se perd si la page se recharge, et le réglage de taille du texte du navigateur est sans effet.

Rien n'a été téléchargé, payé ni mis en ligne.

**La suite**
- **A (conseillé) :** tu l'essaies avec de vrais colis et tu me dis ce qui ralentit.
- **B :** le partage entre les appareils de l'équipe. Il faudra un service en ligne, peut-être payant, et ton accord avant tout.

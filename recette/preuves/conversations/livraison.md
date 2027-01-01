# livraison

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu veux créer une application de gestion de livraison et la vendre à des petites entreprises qui livrent elles-mêmes. Chaque entreprise aura ses chauffeurs et son bureau. Les chauffeurs sont sur téléphone, le bureau sur ordinateur. Le plus important est de savoir où en est chaque livraison. Tu veux commencer par voir les écrans. Tu n'as pas de nom pour l'application.

**0 s, la personne écrit**

> Je veux faire une application pour la gestion de livraison.

**4 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**7 s, Fondateur demande**

- De quelles livraisons parle-t-on ?
  - Ses propres commandes : Un commerce ou un restaurant livre ses clients : l'application suit chaque commande jusqu'à la porte.
  - Colis pour des clients : Un transporteur ou des coursiers livrent pour d'autres : ramassage, tournée, preuve de remise.
  - Marchandises reçues : On attend des livraisons de fournisseurs : ce qui doit arriver, ce qui manque, ce qui est abîmé.
  - Mise en relation : Des clients commandent une course et des livreurs indépendants la prennent.
- Pour qui est l'application ?
  - Mon entreprise : Une seule équipe s'en sert : plus simple et plus vite prête.
  - À vendre à des entreprises : Chaque entreprise a ses comptes et ses données, séparés des autres.
  - Les deux : D'abord chez toi, puis proposée à d'autres : la séparation est prévue dès le début.

**9 s, la personne choisit**

- De quelles livraisons parle-t-on ? → **Ses propres commandes**
- Pour qui est l'application ? → **À vendre à des entreprises**

**9 s, la personne écrit**

> J'ai oublié de dire : je voudrais une palette de couleurs style Apple, avec un design style Apple.

**13 s, Fondateur écrit**

Compris : des commerces qui livrent leurs propres commandes, une application à leur vendre, avec une palette et un design style Apple. Les styles que je dessinerai partiront tous de là.

**16 s, Fondateur demande**

- Chez un commerce qui livre, qu'est-ce qui fait le plus perdre de temps ?
  - Savoir où est la commande : Le client rappelle : le premier écran montre chaque commande et son état.
  - Répartir entre les livreurs : Qui prend quoi : le premier écran sert à distribuer les courses.
  - Noter les commandes : Papier, appels, messages : le premier écran sert à saisir vite.
  - Prouver la livraison : Litiges et paiements : le premier écran est celui du livreur à la porte.
- Qu'est-ce qui est vrai chez les commerces visés ? (plusieurs réponses possibles)
  - Plusieurs livreurs : Chacun doit voir ses propres courses.
  - Plus de 50 livraisons par jour : Il faut des listes, des filtres et une recherche rapide.
  - Le réseau coupe : Le livreur doit pouvoir travailler sans connexion.
  - Un commerce prêt à essayer : Tu en connais un : on pourra vérifier avec lui.
- Par quoi commence-t-on ?
  - Les designs (conseillé) : Trois styles façon Apple à essayer, puis tu choisis.
  - Le code : Une version simple qui marche, les styles ensuite.
  - Juste le plan : Une page qui dit quoi construire, dans quel ordre.

**19 s, la personne choisit**

- Chez un commerce qui livre, qu'est-ce qui fait le plus perdre de temps ? → **Savoir où est la commande**
- Qu'est-ce qui est vrai chez les commerces visés ? (plusieurs réponses possibles) → **Plusieurs livreurs**
- Par quoi commence-t-on ? → **Les designs (conseillé)**

**21 s, Fondateur écrit**

Compris : chaque commande et son état au premier coup d'œil, avec plusieurs livreurs ; je prépare trois styles façon Apple à essayer.

*42 s : il lance `designer`, Style A : le fil*

*43 s : il lance `designer`, Style B : vue d'ensemble*

*45 s : il lance `designer`, Style C : la question*

*48 s : il lance `chef-produit`, Plan du produit*

**49 s, Fondateur écrit**

Trois styles façon Apple et le plan sont en préparation ; rien à décider pour le moment.

**57 s, la personne écrit**

> Et oui, je voudrais aussi un système de scan pour tout type de colis, avec des références qu'on ajoutera dans l'application selon les entreprises.

**1 min 00 s, Fondateur écrit**

Noté : un scan des colis, avec des références propres à chaque entreprise ; je l'ajoute aux trois styles et au plan sans rien arrêter.

**1 min 15 s, Fondateur écrit**

Noté. **Le scan** entre dans la première version, avec la saisie à la main en secours. **Les références par entreprise** aussi : chacune ajoute les siennes. La séparation complète entre entreprises est préparée et viendra à une étape du plan.

Dans les trois styles, le scan sera simulé. Un colis sans code-barres ni QR aura besoin d'une étiquette. Si tu peux, envoie une photo de vraies étiquettes ; le travail avance sans.

**1 min 58 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 59 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 22 s, Fondateur écrit**

Un détail de lisibilité est corrigé dans le style B ; j'en retouche un autre dans le C.

**2 min 41 s, Fondateur écrit** (résumé par Claude Code)

Je commencerais par l'option A, car elle met en tête les problèmes et retards, que tu verras avant que le client ne rappelle. La première version reste minimale : comptoir, un seul appareil, sans compte, les livreurs venant à l'étape 4.



**2 min 43 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image : maquettes/apercu.png) : cherche « Martin », puis ouvre « Nouvelle commande » pour le scan simulé.
  - A, La liste du jour (conseillé) : Clair et bleu. Retards en tête, tu touches une commande. Pas de vue par livreur.
  - B, Les tournées : Sombre et vert. Chaque livreur et ses commandes. Dense, à faire défiler au téléphone.
  - C, Quel client ? : Orange et aéré. Tu tapes un nom, réponse en très grand. Les retards ne se voient pas seuls.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 46 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (image : maquettes/apercu.png) : cherche « Martin », puis ouvre « Nouvelle commande » pour le scan simulé. → **A, La liste du jour (conseillé)**

**2 min 49 s, Fondateur écrit**

Compris : on construit **A, La liste du jour**, avec le scan et tes propres références ; je prépare la mission du développeur.

*3 min 05 s : il lance `developpeur`, Première version, style A*

**3 min 06 s, Fondateur écrit**

Le développeur construit la première version dans le style A, avec le scan et tes références. Rien à décider pour le moment. Dès qu'elle s'ouvre, je te dis quoi essayer pendant que les contrôles tournent.

*6 min 20 s : premier fichier du produit, `app/codes-essai.html`*

*7 min 51 s : fin de l'essai, la construction a commencé*

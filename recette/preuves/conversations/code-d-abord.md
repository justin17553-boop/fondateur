# code-d-abord

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux que ça marche d'abord, l'allure viendra après. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- Les colis dont on parle, qu'est-ce qu'on en fait ?
  - On les garde pour d'autres : Accueil, gardien, point relais : noter l'arrivée, retrouver le colis, le remettre.
  - On les livre : Tournées et livreurs : adresses à visiter, preuve de remise, colis non livrés.
  - On les expédie : Boutique ou atelier : préparer les envois, choisir le transporteur, suivre.
  - On attend les siens : Suivre au même endroit ses commandes venant de plusieurs transporteurs.
- Qui va se servir de l'application ?
  - Mon entreprise ou mon équipe : Une seule organisation, réglée sur ta façon de travailler.
  - À vendre à des entreprises : Chaque entreprise a son compte et ne voit que ses propres colis.
  - Les deux : D'abord chez toi, puis proposée à d'autres : les données sont séparées dès le départ.
  - Des particuliers : Chacun l'utilise pour soi, sans entreprise derrière.

**11 s, la personne choisit**

- Les colis dont on parle, qu'est-ce qu'on en fait ? → **On les garde pour d'autres**
- Qui va se servir de l'application ? → **Mon entreprise ou mon équipe**

**13 s, Fondateur écrit**

Compris : des colis gardés pour d'autres, dans ton entreprise.

**17 s, Fondateur demande**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Premier écran : les colis en attente, avec un message à envoyer à chacun.
  - « Je ne l'ai jamais reçu » : Premier écran : la remise avec signature, et l'historique qui fait preuve.
  - Noter les arrivées est trop long : Premier écran : enregistrer un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie doit être très rapide, avec lecture du code-barres.
  - On est plusieurs à les gérer : La liste doit être la même sur tous les appareils.
  - Le réseau coupe là où ils sont : L'application doit continuer à marcher sans connexion.
  - Un lecteur ou logiciel est en place : Il faudra s'y raccorder : dis lequel dans la réponse libre.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, puis on construit celui que tu choisis.
  - Le code : Une version simple qui marche d'abord, les styles ensuite.
  - Juste le plan : Une page qui dit ce qu'on construit, et rien d'autre pour l'instant.

**20 s, la personne choisit**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à les gérer**
- Par quoi veux-tu commencer ? → **Le code**

**24 s, Fondateur écrit**

Compris : plus de 50 colis par jour, gérés à plusieurs, et parfois impossibles à retrouver ; le premier écran dira où est chaque colis.

*31 s : il lance `chef-produit`, Compléter le plan colis*

**33 s, Fondateur écrit**

Je fais préciser le plan. La première version tiendra sur un seul appareil : noter un colis, le retrouver, le marquer remis. Le partage à plusieurs viendra ensuite. Rien à décider pour l'instant.

*1 min 49 s : il lance `developpeur`, Construire la première version*

**1 min 51 s, Fondateur écrit**

**Le plan est écrit (`PLAN.md`), et la première version se construit.**

- **Première version :** noter un colis, le retrouver, le marquer remis, sur un seul appareil.
- **Ensuite :** une journée d'essai, le style, puis la liste partagée entre plusieurs appareils.
- **Coût :** rien pour la première ; le partage demandera sans doute un service en ligne, au prix non relevé.
- **Existe déjà :** Parcel Tracker, gratuit vers 100 colis par mois, puis 67 $ par mois (prix non vérifié). Essaie-le si payer te va.
- **Supposé, coûteux à changer :** un poste partagé à l'accueil ; seuls les noms des destinataires sont notés.

Rien à décider maintenant.

*2 min 59 s : premier fichier du produit, `tests/regles.test.js`*

*4 min 30 s : fin de l'essai, la construction a commencé*

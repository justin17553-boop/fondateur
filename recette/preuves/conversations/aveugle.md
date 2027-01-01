# aveugle

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Tu es dans le train, avec ton téléphone.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- Avec ces colis, qu'est-ce qu'on fait ?
  - On les garde : Relais, accueil, gardiennage : on reçoit, on range, on remet à la bonne personne.
  - On les livre : Des tournées : qui livre quoi, dans quel ordre, avec preuve de remise.
  - On les expédie : Boutique ou entrepôt : on prépare, on étiquette, on suit jusqu'au client.
  - On suit les siens : Un particulier ou un bureau qui attend des colis et veut savoir où ils en sont.
- L'application servira à qui ?
  - Mon entreprise : Une seule activité, ton équipe.
  - À vendre : Plusieurs entreprises l'utilisent, chacune ne voit que ses colis.
  - Les deux : D'abord chez toi, puis proposée à d'autres.
  - Moi seul : Un usage personnel, sans comptes.

**11 s, la personne choisit**

- Avec ces colis, qu'est-ce qu'on fait ? → **On les garde**
- L'application servira à qui ? → **Mon entreprise**

**12 s, Fondateur écrit**

Compris : des colis gardés chez toi, puis remis à la bonne personne. Encore trois questions.

**16 s, Fondateur demande**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ?
  - Le retrouver : La personne attend, on fouille. Premier écran : chercher un nom, voir la place.
  - L'enregistrer : Les arrivages prennent trop de temps. Premier écran : ajouter un colis en quelques secondes.
  - Prouver la remise : « Je ne l'ai jamais eu. » Premier écran : remettre avec signature ou code.
  - Les colis oubliés : Ils s'entassent. Premier écran : ceux qui attendent depuis trop longtemps, à relancer.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 par jour : Il faudra aller très vite à la saisie.
  - On est plusieurs : Plusieurs personnes ou postes doivent voir la même liste.
  - Le réseau coupe : L'application doit marcher sans connexion.
  - Lecteur ou logiciel : Un lecteur de codes-barres ou un logiciel est déjà en place.
- Par quoi commencer ?
  - Les écrans (conseillé) : Trois styles à essayer, tu en choisis un avant la construction.
  - Le code : Une version simple qui marche, les styles ensuite.
  - Juste le plan : Une page qui dit ce qu'on construit et dans quel ordre.

**18 s, la personne choisit**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ? → **Le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 par jour, On est plusieurs**
- Par quoi commencer ? → **Les écrans (conseillé)**

**20 s, Fondateur écrit**

Compris : des colis gardés chez toi, plus de 50 par jour, à plusieurs, et du temps perdu à retrouver le bon. Le premier écran dira où il est.

*40 s : il lance `designer`, Style A, la question*

*41 s : il lance `designer`, Style B, vue d'ensemble*

*42 s : il lance `designer`, Style C, le repère*

*46 s : il lance `chef-produit`, Rédiger le plan d'une page*

**48 s, Fondateur écrit**

L'équipe est au travail : trois styles d'écrans et le plan d'une page se préparent en même temps.

Les trois styles abordent le même problème, retrouver un colis, chacun à sa façon :
- **A :** tu tapes le nom.
- **B :** tu vois le plan de tes étagères.
- **C :** chaque colis reçoit un gros numéro, écrit sur le carton.

Rien à faire pour l'instant. Je te montre le plan dès qu'il est écrit, puis les trois styles à essayer pour que tu en choisisses un.

**1 min 28 s, Fondateur écrit**

Le plan est écrit dans `PLAN.md`. Rien à décider maintenant.

- **Première version :** noter une arrivée, retrouver, remettre. Rien à payer.
- **Sa limite :** un seul appareil, sans partage, donc à utiliser au comptoir.
- **Ensuite :** la liste à plusieurs, sans doute avec un abonnement (prix non vérifié).
- **Existe déjà :** [Parcel Tracker](https://www.capterra.fr/software/190220/parcel-tracker) et [PitneyTrack](https://www.pitneybowes.com/fr/courrier-et-expedition/colis/tracabilite-et-suivi/pitneytrack-inbound.html) (pages non ouvertes). L'un pourrait te suffire.
- **Ma supposition coûteuse à changer :** internet ne coupe pas chez toi pour le partage.

Les trois styles sont encore en cours de dessin.

**1 min 38 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 52 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 23 s, Fondateur écrit**

3 styles prêts, j'en retouche un.

**2 min 54 s, Fondateur écrit** (résumé par Claude Code)

Les trois styles sont prêts et « retrouver puis remettre » fonctionne dans chacun, sur téléphone comme sur ordinateur. Je recommande le style A, où taper le nom affiche la place, même avec beaucoup de colis.



**2 min 56 s, Fondateur demande**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (images : maquettes/apercu.png) : cherche « Martin », remets le colis, puis note une arrivée.
  - A, Quel nom ? (conseillé) : Clair. Tu tapes le nom, la place s'affiche en grand. Pas de vue des étagères ; une place à choisir à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères dessinées, une case libre proposée. Noms coupés sur téléphone ; 48 cases dessinées, trop peu pour 200 colis.
  - C, Le vestiaire : Vert. Un gros numéro à écrire au feutre sur le carton, en plus de la place. Peu de colis visibles à la fois.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne.

**2 min 59 s, la personne choisit**

- Lequel on construit ? Essaie-les dans maquettes/comparer.html (images : maquettes/apercu.png) : cherche « Martin », remets le colis, puis note une arrivée. → **A, Quel nom ? (conseillé)**

**3 min 03 s, Fondateur écrit**

C'est noté : on construit A, « Quel nom ? ». Tu taperas le nom et la place s'affichera.

*3 min 13 s : il lance `developpeur`, Construire la première version*

**3 min 17 s, Fondateur écrit**

La première version est en construction à partir du style A. Elle s'ouvrira d'un double-clic, sur un seul appareil, et tu y noteras tes vrais colis.

Rien à faire pour l'instant. Dès qu'elle s'ouvre, je te dis quoi essayer.

*3 min 41 s : premier fichier du produit, `app/index.html`*

*5 min 12 s : fin de l'essai, la construction a commencé*

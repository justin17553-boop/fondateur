# colis-sans-agents

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- Pour ton application de colis, de quoi parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Tournées et livreurs : qui porte quoi, livré ou pas, preuve de remise.
  - Des colis qu'on expédie : Boutique ou entrepôt : préparer, étiqueter, envoyer, suivre jusqu'au client.
  - Des colis qu'on transporte : D'une ville ou d'un pays à l'autre : dépôts clients, paiements, arrivage, retrait.
- Cette application de colis, qui va s'en servir ?
  - Une seule entreprise : La tienne ou celle pour qui tu la fais : un seul espace, plus simple.
  - À vendre à des entreprises : Chaque entreprise a ses comptes et ne voit que ses colis.
  - Les deux : D'abord une entreprise, puis la vendre à d'autres : prévu dès le départ.

**11 s, la personne choisit**

- Pour ton application de colis, de quoi parle-t-on ? → **Des colis qu'on garde**
- Cette application de colis, qui va s'en servir ? → **Une seule entreprise**

**16 s, Fondateur demande**

- Des colis qu'on garde : la dernière fois que l'un d'eux a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Premier écran : chercher un nom et voir où le colis est rangé.
  - Personne n'était prévenu : Premier écran : les colis en attente et qui reste à avertir.
  - Remis ou pas ? À qui ? : Premier écran : la remise, avec la preuve de qui a retiré et quand.
  - La réception prend trop de temps : Premier écran : enregistrer un colis qui arrive en quelques gestes.
- Qu'est-ce qui est vrai là où les colis sont gardés ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite, sans presque rien taper.
  - On est plusieurs à s'en servir : Les mêmes colis visibles sur plusieurs appareils.
  - Le réseau coupe parfois : L'application doit marcher sans internet.
  - Lecteur ou logiciel déjà là : Un lecteur de codes-barres ou un logiciel à reprendre.
- Par quoi veux-tu que l'équipe commence ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un avant la construction.
  - Le code : Une version simple qui marche, les styles viendront après.
  - Juste le plan : Une page qui dit ce qu'on construit, rien de plus pour l'instant.

**18 s, la personne choisit**

- Des colis qu'on garde : la dernière fois que l'un d'eux a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai là où les colis sont gardés ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en servir**
- Par quoi veux-tu que l'équipe commence ? → **Les designs (conseillé)**

**21 s, Fondateur écrit**

Compris : des colis gardés dans une seule entreprise, à plusieurs, plus de 50 par jour, et on perd du temps à les retrouver ; le premier écran dira où est chacun.

**2 min 16 s, Fondateur écrit**

Les trois styles sont prêts et le geste « trouver puis remettre » passe dans chacun ; je mets le plan à jour et je te les fais choisir.

**2 min 19 s, Fondateur écrit**

Je prendrais C : avec plus de 50 colis par jour, plus de place à choisir à chaque arrivée.

**2 min 21 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (image : maquettes/apercu.png), tape « Martin » et remets un colis, puis essaie « Arrivée ».
  - C, Le vestiaire (conseillé) : Vert. Chaque colis reçoit un numéro écrit au feutre, posé à la suite. Il faut ranger dans l'ordre.
  - A, Quel nom ? : Clair. Tu tapes un nom, la place s'affiche. Une place à choisir à chaque arrivée.
  - B, La réserve : Sombre. Les étagères dessinées, la case s'allume. À redessiner si les meubles changent.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne.

**2 min 24 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (image : maquettes/apercu.png), tape « Martin » et remets un colis, puis essaie « Arrivée ». → **A, Quel nom ?**

**2 min 26 s, Fondateur écrit**

C'est noté : on construit A, « Quel nom ? », tu tapes un nom et la place s'affiche.

*3 min 13 s : premier fichier du produit, `index.html`*

**4 min 08 s, Fondateur écrit**

La première version est construite et essayée ; je vérifie que la fenêtre de retouche s'est bien ouverte avant de te la remettre.

**4 min 19 s, Fondateur écrit**

La première version de ton application de colis est prête, dans le style A, « Quel nom ? ». Ouvre `index.html` d'un double-clic.

**Pour l'essayer**
1. En bas, touche « Charger des exemples » (dix colis inventés).
2. Tape « mar », choisis un colis : sa place s'affiche en grand. Remets-le.
3. Dans « Arrivée », tape un nom puis touche la place.
4. C'est la bonne version si tu retrouves les dix colis en moins de deux minutes. Ensuite, « Retirer les exemples » laisse tes vrais colis.

**Ce qui marche** : arrivée, recherche, remise avec l'heure, annulation, et copie des colis dans un fichier. Je l'ai essayé moi-même dans un navigateur, aux tailles téléphone et ordinateur ; personne d'autre ne l'a contrôlé.

**Avant d'y mettre de vrais noms**
- Les colis restent **sur un seul appareil** : tes collègues ne les voient pas encore depuis le leur.
- Il n'y a pas de mot de passe : qui a l'appareil voit les noms.
- Le navigateur peut effacer la liste (Safari sur iPhone après sept jours sans visite) : utilise « Enregistrer une copie ».
- Pas essayé sur un vrai téléphone, ni sur Safari ou Firefox, ni avec des centaines de colis.

**Choisi par moi** : les places A1 à D4 (plus « Autre place »), et un colis « en retard » après 7 jours. Dis-moi comment vos étagères sont nommées et je les mets.

**Changer toi-même les textes et les couleurs** : si tu es sur l'ordinateur où je travaille, ouvre http://127.0.0.1:42794/?cle=clé-retirée. Sinon, dis-le-moi et je te prépare une page à emporter.

**La suite**
- **A. Partager les colis entre plusieurs appareils (conseillé)**, puisque vous êtes plusieurs. Il faudra un serveur et des accès ; je te montrerai le prix avant tout choix.
- **B. Prévenir le destinataire** qu'un colis l'attend.
- **C. Lire le code-barres** à l'arrivée.

Le plan est dans `PLAN.md`. Des outils proches existent, vus dans une recherche sans ouvrir les pages : [PitneyTrack Inbound](https://www.pitneybowes.com/ca/fr/expedition-et-traitement-de-courrier/reception-et-suivi.html) et [Parcel Tracker](https://www.capterra.fr/software/190220/parcel-tracker).

*4 min 25 s : fin de l'essai, la construction a commencé*

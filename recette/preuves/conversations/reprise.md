# reprise

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- Quand tu dis « gestion de colis », on fait quoi avec les colis ?
  - On les garde pour des gens : Accueil, relais, gardien : noter l'arrivée, ranger, retrouver, remettre.
  - On les livre : Tournées et chauffeurs : quoi livrer, dans quel ordre, preuve de remise.
  - On les expédie : Boutique ou atelier : préparer, étiqueter, envoyer, suivre jusqu'au client.
  - On suit ceux qu'on attend : Commandes à recevoir : savoir ce qui arrive, quand, et ce qui est en retard.
- L'application servira à qui ?
  - À mon entreprise : Faite pour ta façon de travailler, avec ton équipe.
  - À vendre à des entreprises : Chaque entreprise cliente a ses comptes et ses données séparées.
  - Les deux : Tu l'utilises d'abord, puis tu la proposes à d'autres.
  - À moi seulement : Un usage personnel, sans comptes ni équipe.

**10 s, la personne choisit**

- Quand tu dis « gestion de colis », on fait quoi avec les colis ? → **On les garde pour des gens**
- L'application servira à qui ? → **À mon entreprise**

**11 s, Fondateur écrit**

Compris : des colis que ton entreprise garde pour des gens, avec une application faite pour elle.

**15 s, Fondateur demande**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Le premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Le premier écran : les colis qui attendent et qui relancer.
  - Doute sur qui l'a retiré : Le premier écran : remettre un colis avec une preuve (signature).
  - La saisie à l'arrivée est longue : Le premier écran : noter un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie devra être très rapide, sans taper.
  - On est plusieurs à s'en occuper : Chacun doit voir la même liste, à jour.
  - Le réseau coupe parfois : L'application devra marcher sans connexion.
  - On a déjà un lecteur ou logiciel : Il faudra faire avec : dis lequel en réponse libre.
- On commence par quoi ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche, le style viendra après.
  - Juste le plan : Une page à lire, rien n'est construit.

**18 s, la personne choisit**

- La dernière fois qu'un colis gardé a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- On commence par quoi ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : plus de 50 colis par jour, à plusieurs, et retrouver le bon ; le premier écran dira où il est.

*40 s : il lance `designer`, Maquette A, Quel nom*

*42 s : il lance `designer`, Maquette B, La réserve*

*43 s : il lance `designer`, Maquette C, Le numéro*

*46 s : il lance `chef-produit`, Plan d'une page des colis*

**48 s, Fondateur écrit**

Trois styles se dessinent en même temps, et le plan d'une page s'écrit à côté :

- **« Quel nom ? »** : un champ de recherche d'abord.
- **« La réserve »** : tes étagères dessinées, la bonne case s'allume.
- **« Le numéro »** : un grand numéro écrit sur chaque carton, comme au vestiaire.

Tu n'as rien à décider pour l'instant ; tu essaieras les trois avant de choisir.

**1 min 36 s, Fondateur écrit**

Le plan est écrit dans `PLAN.md` ; les styles sont en cours.

- **Première version** : noter, retrouver et remettre un colis, sur l'ordinateur d'accueil, sans abonnement.
- **Ensuite** : la liste partagée entre vous, dès 25 $ US par mois, avec des noms de personnes à protéger.
- **Existe déjà** : Parcel Tracker, gratuit jusqu'à 100 colis par mois, puis 67 $ US par mois payé à l'année. Il peut te suffire.
- **Prix** : lus dans un moteur de recherche ([Parcel Tracker](https://support.parceltracker.com/en/articles/458995-parcel-tracker-pricing-overview), [Supabase](https://supabase.com/pricing), pages non ouvertes).
- **Supposé** : « en retard » après 7 jours, des cases comme « B3 ».

Rien à décider maintenant.

**1 min 40 s, Fondateur écrit**

1 style prêt sur 3. Je les contrôle ensemble quand les trois seront là.

**2 min 25 s, Fondateur écrit**

Les trois styles passent l'essai automatique ; je note où on en est, puis je te demande de choisir.

**2 min 27 s, Fondateur écrit**

Je te conseille A : tu as des colis à retrouver, et A te donne la case sans rien changer à ta façon de ranger. Les trois sont côte à côte dans `maquettes/apercu.png`.

**2 min 29 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html, cherche « Martin », remets le colis de Camille, puis note une arrivée.
  - A, Quel nom ? (conseillé) : Clair. Tu tapes un nom, la case s'affiche en grand. Pas de vue des étagères ; une case à valider à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères dessinées, la bonne case s'allume. Chargé avec beaucoup de colis ; à redessiner si un meuble bouge.
  - C, Le vestiaire : Vert. Un grand numéro par colis, plus de case à choisir. Il faut l'écrire au feutre et poser les cartons dans l'ordre.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

*2 min 30 s : la session est coupée ; une session neuve reprend le lendemain*

**2 min 30 s, la personne écrit**

> reprends

**2 min 48 s, Fondateur écrit** (résumé par Claude Code)

Les trois styles attendent ton choix, rien n'est encore construit ; je conseillerais le C, vu le volume de plus de 50 colis par jour. Tu peux comparer les trois dans `maquettes/comparer.html`.



**2 min 49 s, Fondateur demande**

- Lequel on construit pour retrouver tes colis ? Essaie-les dans maquettes/comparer.html : cherche « Martin », remets le colis de Camille, puis note une arrivée.
  - C, Le vestiaire (conseillé) : Vert, gros numéros. Tu écris le numéro sur le carton et tu poses à la suite. On y perd les cases ; il faut un feutre.
  - A, Quel nom ? : Clair. Trois lettres et la case s'affiche. Pas de vue des étagères ; une case à noter à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères dessinées, la bonne case s'allume. Une case par arrivée ; à redessiner si un meuble bouge.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne : ce qu'on voit, ou la façon de faire.

**2 min 53 s, la personne choisit**

- Lequel on construit pour retrouver tes colis ? Essaie-les dans maquettes/comparer.html : cherche « Martin », remets le colis de Camille, puis note une arrivée. → **A, Quel nom ?**

**2 min 55 s, Fondateur écrit**

C'est noté : A, « Quel nom ? ». Tu tapes trois lettres et la case s'affiche. Je lance la première version dans ce style.

*3 min 13 s : il lance `developpeur`, Première version des colis*

**3 min 16 s, Fondateur écrit**

La première version est en cours de construction, dans le style A. Rien à décider pour le moment.

- **Ce que tu pourras faire** : noter une arrivée, retrouver le colis par le nom, le marquer « Remis » (avec « Annuler »), voir les retards de plus de 7 jours et garder une copie de ta liste.
- **Sa limite** : la liste reste sur un seul appareil, l'ordinateur de l'accueil. Le partage entre vous vient à l'étape 3.
- **Coût** : aucun abonnement pour cette version.

Je te dirai quoi ouvrir dès que j'aurai regardé la page ; un contrôle suivra.

*4 min 39 s : premier fichier du produit, `index.html`*

**5 min 34 s, Fondateur écrit**

La page s'ouvre : tu peux déjà essayer `index.html` d'un double-clic pendant que je la fais contrôler.

*5 min 38 s : il lance `verificateur`, Contrôle de la première version*

*5 min 41 s : il lance `auditeur-telephone`, Contrôle sur petit écran*

**5 min 46 s, Fondateur écrit**

Tu peux essayer la première version : ouvre `index.html` d'un double-clic. Deux contrôles tournent encore.

1. Charge les exemples, puis retrouve dix colis en deux minutes (c'est la mesure du plan).
2. Note une arrivée, cherche-la par le nom, marque-la « Remis », puis essaie « Annuler ».
3. Ferme le navigateur, rouvre la page : ta liste doit être encore là.

**Avant d'y mettre de vrais colis**
- La liste reste sur cet ordinateur. Enregistre une copie de temps en temps (« Ma liste et sa copie », en bas de page).
- Évite de déplacer ou de renommer le fichier une fois la saisie commencée : la liste pourrait ne plus s'afficher (non essayé).
- Les cases A1 à D4 sont provisoires : dis-moi comment tu ranges vraiment.
- Les noms des colis remis restent gardés sans limite de durée.

Elle a été essayée automatiquement sur un seul navigateur (Chromium), pas sur Firefox, Safari, Edge ni sur un vrai téléphone.

*6 min 09 s : fin de l'essai, la construction a commencé*

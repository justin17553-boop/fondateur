# dictee

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**7 s, Fondateur demande**

- De quels colis s'agit-il ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Tournées : adresses, ordre de passage, preuve de remise.
  - Des colis qu'on expédie : Boutique ou atelier : préparer, étiqueter, suivre jusqu'au client.
- Pour qui est l'application ?
  - Mon entreprise : Une seule activité, ses propres colis et son équipe.
  - À vendre à des entreprises : Chaque entreprise a son espace, séparé des autres.
  - Les deux : D'abord chez toi, puis proposée à d'autres.

**10 s, la personne choisit**

- De quels colis s'agit-il ? → **Des colis qu'on garde**
- Pour qui est l'application ? → **Mon entreprise**

**11 s, Fondateur écrit**

Compris : des colis qu'on garde puis qu'on remet, dans ton entreprise. Trois dernières questions.

**14 s, Fondateur demande**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Premier écran : les colis en attente et qui relancer.
  - « Je ne l'ai jamais reçu » : Premier écran : la remise, avec signature ou preuve gardée.
  - La saisie à l'arrivée est longue : Premier écran : enregistrer un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie et la recherche doivent aller très vite.
  - On est plusieurs à les gérer : Tout le monde doit voir la même liste à jour.
  - Le réseau coupe parfois : Il faut pouvoir travailler sans connexion.
  - Un lecteur ou logiciel existe : Lecteur de codes ou outil déjà en place : dis lequel en réponse libre.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche, les styles viennent après.
  - Juste le plan : Une page qui dit ce qu'on fera, rien de construit.

**17 s, la personne choisit**

- La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à les gérer**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**19 s, Fondateur écrit**

Compris : à plusieurs, plus de 50 colis par jour, et le temps se perd à les retrouver. Le premier écran dira où est le colis.

*36 s : il lance `designer`, Maquette A, la question*

*38 s : il lance `designer`, Maquette B, vue d'ensemble*

*39 s : il lance `designer`, Maquette C, le repère*

*42 s : il lance `chef-produit`, Plan de la première version*

**44 s, Fondateur écrit**

Trois styles sont en cours de dessin, ainsi que le plan d'une page. Rien à faire pour l'instant : je te montre le plan dès qu'il est écrit, puis les trois styles à essayer.

**51 s, la personne écrit**

> Alors voilà, pendant que vous dessinez j'ai repensé à plein de choses. Déjà pour les couleurs j'aimerais bien quelque chose comme chez Apple, très blanc, très propre, pas de gros dégradés. Ensuite des fois il y a des colis qui restent des semaines, il faudrait qu'on voie ceux qui traînent depuis plus de dix jours. Et puis quand on remet le colis je voudrais qu'on puisse noter qui l'a pris, parce que des fois c'est le voisin. Ah et au fait, est-ce que ça marchera sans internet, parce que dans la réserve ça capte mal ? Après il y a ma collègue qui est gauchère, donc les boutons du bas faudrait pas qu'ils soient que à droite. Pour chercher un nom, faut que ça trouve même si on fait une faute, Camille et Kamille c'est pareil. J'avais dit que c'était juste pour nous, mais le gérant du magasin d'à côté serait intéressé aussi, donc peut-être qu'un jour on pourrait lui en faire profiter, mais c'est pas pressé. Et le nom de l'appli j'aimerais bien « Le Casier ». Par contre surtout pas de photo des gens ni de leur pièce d'identité, jamais. Et combien ça va me coûter à la fin tout ça ? Ah oui et il faudrait imprimer une petite étiquette avec le numéro, on a une imprimante à étiquettes. Et un son quand on trouve le colis. Non, laisse tomber le son.

**58 s, Fondateur écrit**

**Sans internet** : oui, c'est faisable, et la première version sur un seul appareil pourra s'en passer. À plusieurs, c'est plus délicat : une remise notée dans la réserve n'arrivera chez les autres qu'au retour du réseau. **Le coût** : je n'ai pas encore de prix vérifié à te donner ; je te le donne avec le plan, pour la première version puis pour le partage. Je note tout le reste et je le transmets, sans rien arrêter.

*1 min 06 s : il lance `aiguilleur`, Noter et envoyer les demandes*

**1 min 07 s, Fondateur écrit**

Tes demandes sont en train d'être notées et transmises, et les trois styles passent sur fond blanc. Dès que c'est fait, je te réponds point par point.

**1 min 24 s, Fondateur écrit**

**Le plan est écrit** (`PLAN.md`), tes derniers ajouts y entrent ensuite.

- **D'abord** : enregistrer, retrouver et remettre un colis, sur un seul appareil.
- **Ensuite** : la même liste pour vous tous.
- **Coût** : rien au début ; pour le partage, environ 25 $ US par mois, par exemple (page du tarif non ouverte). Imprimante et messages aux destinataires non chiffrés.
- **Existe déjà** : Parcel Tracker, dès 67 $ US par mois après 100 colis offerts (même réserve).
- **Je suppose** un seul lieu de garde.

Rien à décider maintenant.

**1 min 31 s, Fondateur écrit**

Tout est noté et transmis ; rien n'est encore vérifié dans les dessins.

| Ta demande | Où ça en est |
|---|---|
| Blanc et propre, façon Apple | demandé pour les trois styles |
| Colis de plus de dix jours | demandé aux styles et au plan |
| Noter qui a pris le colis | demandé aux styles et au plan |
| Boutons aussi pour une gauchère | demandé aux styles et au plan |
| Trouver « Kamille » pour Camille | demandé aux styles et au plan |
| Jamais de photo ni de pièce d'identité | interdit, transmis à tous |
| Étiquette avec le numéro | demandée aux styles et au plan |
| Nom « Le Casier » | retenu |
| Sans internet | oui en principe ; à détailler dans le plan |
| Gérant d'à côté, un jour | au plan, sans presser |
| Son | abandonné |
| Coût total | premier chiffre donné plus haut ; le plan doit le compléter |

Quand tu pourras, regarde la marque et le modèle de ton imprimante à étiquettes. Ça ne bloque pas les dessins.

**1 min 59 s, Fondateur écrit**

Le plan contient maintenant tes ajouts : environ 300 $ US par an à partir du partage, hors étiquettes, SMS, dépassements et ton abonnement à l'outil qui construit l'appli (prix non vérifiés sur leurs pages). Les styles sont encore en cours de dessin.

**2 min 54 s, Fondateur écrit**

1 style prêt sur 3. Je contrôle les trois ensemble dès que les deux autres arrivent.

**3 min 08 s, Fondateur écrit**

2 styles prêts sur 3.

**3 min 31 s, Fondateur écrit**

Les trois styles sont dessinés, et j'en retouche un : un bouton coupé sur téléphone dans le style A.

**3 min 54 s, Fondateur écrit**

Je prendrais A : taper un nom répond directement à « impossible de le retrouver », sans changer ta façon de ranger.

**3 min 56 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (dans le dossier du projet), cherche « Martin » et remets le colis, puis essaie « Arrivée ». Images seules : maquettes/apercu.png.
  - A, Quel nom ? (conseillé) : Un grand champ, tu tapes, la case s'affiche. Tu perds la vue des étagères, et tu choisis une case à chaque arrivée.
  - B, La réserve : Tes étagères dessinées, la bonne case s'allume. Noms serrés ou coupés, et plan à refaire si les meubles changent.
  - C, Le vestiaire : Chaque colis a un numéro imprimé, tapé sur un gros pavé. Il faut étiqueter chaque carton et ranger par numéro.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**3 min 58 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (dans le dossier du projet), cherche « Martin » et remets le colis, puis essaie « Arrivée ». Images seules : maquettes/apercu.png. → **A, Quel nom ? (conseillé)**

**4 min 04 s, Fondateur écrit**

C'est parti pour **A, « Quel nom ? »** : la première version se construit dans ce fichier, sur un seul appareil et sans internet.

*4 min 17 s : il lance `developpeur`, Construire la première version*

**4 min 18 s, Fondateur écrit**

La première version est en construction à partir du style A. Rien à faire de ton côté, sauf regarder quand tu pourras la marque et le modèle de l'imprimante à étiquettes, et comment tes étagères sont repérées.

*6 min 37 s : premier fichier du produit, `application/le-casier.html`*

*8 min 08 s : fin de l'essai, la construction a commencé*

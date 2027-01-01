# partiel

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Tu es pressé : au premier tour de questions tu ne réponds qu'à la première, et tu écris « je sais pas » aux autres. Ensuite tu réponds normalement.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**6 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : les retrouver et les remettre à la bonne personne.
  - Des colis qu'on livre : Tournée : adresses, ordre de passage, preuve de remise.
  - Des colis qu'on expédie : Boutique ou atelier : préparer, étiqueter, suivre les envois.
  - Des colis qu'on attend : Suivre ses commandes et savoir lesquelles sont arrivées ou en retard.
- Pour qui est l'application ?
  - Mon entreprise ou mon équipe : Faite pour une seule organisation, au plus simple.
  - À vendre à des entreprises : Chacune aura son compte, avec des données séparées des autres.
  - Les deux : D'abord chez moi, puis proposée à d'autres.
  - Moi, à titre personnel : Un usage privé, sans comptes ni équipe.

**10 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Pour qui est l'application ? → **je sais pas**

**12 s, Fondateur écrit**

Compris : des colis qu'on garde. Pour qui, je choisis à ta place : un seul lieu pour commencer, en laissant la possibilité de la proposer à d'autres plus tard.

**16 s, Fondateur demande**

- Avec les colis gardés, qu'est-ce qui fait perdre le plus de temps (ou risque de le faire) ?
  - Retrouver le bon colis : Premier écran : on tape un nom et on voit où le colis est rangé.
  - Noter les colis qui arrivent : Premier écran : enregistrer une arrivée en quelques secondes.
  - Prévenir les destinataires : Premier écran : les colis qui attendent, avec un message prêt à envoyer.
  - Prouver qu'il a été remis : Premier écran : la remise, avec signature ou code et l'heure.
- Qu'est-ce qui est vrai là où les colis sont gardés ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite, sans presque rien taper.
  - Plusieurs personnes s'en servent : La liste devra être partagée entre les appareils.
  - Le réseau coupe parfois : L'application devra marcher sans connexion.
  - Déjà un lecteur ou un logiciel : Un lecteur de codes ou un outil existant avec lequel composer.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer ; tu en choisis un avant la construction.
  - Le code : Une version simple qui marche d'abord, les styles ensuite.
  - Juste le plan : Une page qui décrit l'application, rien de construit.

**19 s, la personne choisit**

- Avec les colis gardés, qu'est-ce qui fait perdre le plus de temps (ou risque de le faire) ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai là où les colis sont gardés ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, Plusieurs personnes s'en servent**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**20 s, Fondateur écrit**

Compris : des colis gardés à plusieurs, plus de 50 par jour, et du temps perdu à retrouver le bon. Le premier écran dira où il est.

*39 s : il lance `designer`, Maquette A, la question*

*40 s : il lance `designer`, Maquette B, vue d'ensemble*

*42 s : il lance `designer`, Maquette C, le repère*

*45 s : il lance `chef-produit`, Rédiger le plan d'une page*

**46 s, Fondateur écrit**

L'équipe est au travail : trois styles à essayer sont en cours de dessin, avec le plan d'une page à côté. Rien à faire de ton côté pour l'instant, je te montre le plan dès qu'il est écrit.

**1 min 38 s, Fondateur écrit**

Le plan est écrit (`PLAN.md`) :

- **Première version** : noter, retrouver et remettre un colis, sur un seul appareil au comptoir. Coût : rien.
- **Ensuite** : la même liste pour tous, environ 25 $ par mois (prix à revérifier), puis le repérage des colis oubliés.
- **Existe déjà** : [Parcel Tracker](https://support.parceltracker.com/en/articles/458995-parcel-tracker-pricing-overview), environ 87 $ par mois à ton volume, et [Accueil Connect](https://www.kynova-developpement.com/accueil-connect/), prix non trouvé (pages non ouvertes).
- **Cher à changer, prévu dès le départ** : le passage à une liste partagée.
- **Supposé** : un colis est « en retard » après 7 jours.

Rien à décider maintenant : les trois styles arrivent.

**1 min 39 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 49 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 13 s, Fondateur écrit**

J'en retouche un.

**2 min 39 s, Fondateur écrit** (résumé par Claude Code)

Les trois styles ont été testés sur téléphone et sur ordinateur, et je retiens le style A, plus simple à utiliser quand plusieurs personnes traitent plus de 50 colis par jour. Les images comparatives se trouvent dans `maquettes/apercu.png`.



**2 min 40 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html (dossier du projet) : cherche « Martin » et remets le colis de Camille.
  - A, Quel nom ? (conseillé) : Blanc et bleu. Un grand champ, l'emplacement s'affiche. On ne voit pas l'ensemble ni les retards sans chercher.
  - B, La réserve : Sombre. Tes étagères dessinées. Avec 143 colis, les cases ne montreront pas tous les noms ; à redessiner si les meubles changent.
  - C, Le vestiaire : Vert. Un grand numéro par colis. Il faut l'écrire au feutre sur chaque carton, en plus de choisir l'étagère.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 43 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html (dossier du projet) : cherche « Martin » et remets le colis de Camille. → **A, Quel nom ? (conseillé)**

**2 min 46 s, Fondateur écrit**

C'est parti pour A, « Quel nom ? » : la première version note, retrouve et remet tes vrais colis, sur un seul appareil.

*2 min 55 s : il lance `developpeur`, Construire la première version*

**2 min 56 s, Fondateur écrit**

La première version est en construction à partir de A. Dès qu'elle s'ouvre, je te dis quoi essayer.

*4 min 47 s : premier fichier du produit, `app/index.html`*

*6 min 17 s : fin de l'essai, la construction a commencé*

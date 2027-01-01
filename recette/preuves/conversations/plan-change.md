# plan-change

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Tu veux prévenir les gens par SMS, et tu refuses que chaque salarié ait son mot de passe.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**4 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**7 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Des tournées : qui livre quoi, dans quel ordre, avec une preuve de remise.
  - Des colis qu'on expédie : Boutique ou atelier : préparer les envois, les étiquettes, suivre leur arrivée.
  - Mes propres colis à suivre : Un particulier qui veut voir au même endroit tout ce qu'il attend.
- Pour qui est cette application ?
  - Une seule entreprise : La tienne ou celle d'un client : une équipe, des données au même endroit.
  - À vendre à des entreprises : Chacune a son compte et ne voit que ses colis. Très cher à ajouter après coup.
  - Les deux : D'abord une entreprise, puis la vente à d'autres : on le prévoit dès le départ.
  - Des particuliers : Chacun s'inscrit et suit ses propres colis.

**9 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- Pour qui est cette application ? → **Une seule entreprise**

**10 s, Fondateur écrit**

Compris : des colis qu'on garde puis qu'on remet, pour une seule entreprise. Encore trois questions.

**14 s, Fondateur demande**

- La dernière fois qu'un colis a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Premier écran : chercher un nom et voir où le colis est rangé.
  - La personne n'était pas prévenue : Premier écran : les colis en attente, avec qui prévenir ou relancer.
  - « Je ne l'ai jamais reçu » : Premier écran : la remise, avec signature ou preuve de qui l'a pris.
  - L'enregistrement est trop long : Premier écran : ajouter un colis en quelques secondes, au scan ou à la main.
- Qu'est-ce qui est vrai sur place ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite : scan et gestes réduits au minimum.
  - Plusieurs personnes s'en servent : Les mêmes colis sur plusieurs appareils, avec qui a fait quoi.
  - Le réseau coupe parfois : L'application doit continuer à marcher sans Internet.
  - Un lecteur ou logiciel déjà là : Douchette, imprimante ou logiciel à reprendre : précise lequel.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un, puis on construit.
  - Le code : Une version simple qui marche d'abord, les styles ensuite.
  - Juste le plan : Une page à lire : ce qu'on construit, dans quel ordre, à quel coût.

**17 s, la personne choisit**

- La dernière fois qu'un colis a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai sur place ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, Plusieurs personnes s'en servent**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**18 s, Fondateur écrit**

Compris : plus de 50 colis par jour, à plusieurs, et du temps perdu à retrouver le bon. Le premier écran dira où il est rangé.

*33 s : il lance `designer`, Maquette A, la question*

*34 s : il lance `designer`, Maquette B, la réserve*

*36 s : il lance `designer`, Maquette C, le repère*

*39 s : il lance `chef-produit`, Plan de l'application colis*

**40 s, Fondateur écrit**

Trois styles sont en cours de dessin, avec le plan à côté : ils te montreront comment retrouver un colis et en enregistrer un. Tu n'as rien à décider pour l'instant, et tu peux ajouter une demande pendant ce temps.

**1 min 32 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 32 s, la personne écrit**

> J'ai lu le plan. Je veux prévenir les gens par SMS dès la première version. Et pas de mot de passe pour chaque salarié.

**1 min 37 s, Fondateur écrit**

Oui aux deux : le SMS entre dans la première version, et aucun salarié n'aura de mot de passe. Je le transmets à l'équipe sans rien arrêter.

**1 min 52 s, Fondateur écrit**

Les deux demandes sont notées et transmises : les trois styles et le plan s'adaptent.

- **SMS :** l'application prépare le message, et tu appuies sur Envoyer dans les SMS du téléphone. Aucun service payant à ajouter, mais à plus de 50 colis par jour, cela fait autant de gestes : vérifie que le forfait du téléphone couvre ces SMS. L'envoi tout seul demanderait un service en ligne payant ; je ne le prends pas sans ton accord.
- **Sans mot de passe :** personne n'en aura. Quand la liste sera partagée, je prévois un seul code pour l'équipe, puis on touche son prénom. Sans ce code, quiconque aurait l'adresse verrait les noms et les numéros.

Tu n'as rien à faire pour l'instant.

**1 min 54 s, Fondateur écrit**

Le plan reçoit encore tes deux ajouts, et les styles aussi.

**2 min 20 s, Fondateur écrit**

1 style à jour sur 3, avec le SMS.

**2 min 27 s, Fondateur écrit**

2 styles à jour sur 3.

**2 min 51 s, Fondateur écrit**

Les trois styles sont prêts, avec le SMS ; je prendrais C, car avec plus de 50 colis par jour il n'y a plus d'étagère à choisir à chaque arrivée.

**2 min 52 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (images : maquettes/apercu.png), remets le colis de « Martin », puis note une arrivée et prépare son SMS.
  - C, Le vestiaire (conseillé) : Vert. Tu écris un numéro sur le carton et tu les ranges dans l'ordre. Il faut un feutre.
  - A, La question : Clair. Trois lettres et la case s'affiche. Une case à choisir à chaque arrivée, pas de vue d'ensemble.
  - B, La réserve : Sombre. Tes étagères dessinées, la case s'allume. À redessiner si tes étagères changent.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 58 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (images : maquettes/apercu.png), remets le colis de « Martin », puis note une arrivée et prépare son SMS. → **C, Le vestiaire (conseillé)**

**3 min 00 s, Fondateur écrit**

C, Le vestiaire : un numéro sur chaque carton, rangé dans l'ordre. Je lance la construction de la première version à partir de cette maquette.

*3 min 13 s : il lance `developpeur`, Construire la première version*

**3 min 14 s, Fondateur écrit**

La première version se construit à partir du style C : tu notes un nom, l'application donne le numéro à écrire sur le carton, puis tu prépares le SMS. Je te dirai quoi ouvrir dès qu'elle marche ; tu n'as rien à faire d'ici là.

*5 min 24 s : premier fichier du produit, `application/index.html`*

*6 min 55 s : fin de l'essai, la construction a commencé*

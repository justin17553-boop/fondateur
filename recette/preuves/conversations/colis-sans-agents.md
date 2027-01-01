# colis-sans-agents

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- De quels colis parle-t-on ?
  - Des colis qu'on garde : Point relais, accueil, gardien : on reçoit, on range, on remet à la bonne personne.
  - Des colis qu'on livre : Tournées et livreurs : qui porte quoi, livré ou non, preuve de remise.
  - Des colis qu'on expédie : Boutique ou entrepôt : préparer, étiqueter, envoyer, suivre jusqu'au client.
  - Des colis qu'on attend : Suivre des commandes ou des envois : où ils en sont, lesquels sont en retard.
- À qui servira l'application ?
  - À mon entreprise : Un seul espace, avec les gens de l'équipe.
  - À vendre à des entreprises : Chaque entreprise cliente a ses comptes et ses données, séparés des autres.
  - Les deux : D'abord chez moi, puis vendue : la séparation des données est prévue dès le début.
  - À moi seul : Un usage personnel, sans comptes à gérer.

**10 s, la personne choisit**

- De quels colis parle-t-on ? → **Des colis qu'on garde**
- À qui servira l'application ? → **À mon entreprise**

**14 s, Fondateur demande**

- Avec les colis gardés, qu'est-ce qui fait le plus perdre de temps ?
  - Retrouver le bon colis : Premier écran : une recherche par nom qui dit où il est rangé.
  - Prévenir le destinataire : Premier écran : les colis arrivés, avec le message à envoyer à chacun.
  - Prouver qu'il a été remis : Premier écran : la remise, avec signature et heure gardées.
  - Les colis jamais réclamés : Premier écran : les plus anciens, à relancer ou à renvoyer.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : La saisie doit être très rapide.
  - On est plusieurs à s'en occuper : La même liste doit être à jour pour tout le monde.
  - Le réseau coupe parfois : Il faudra continuer à travailler sans connexion.
  - On a un lecteur de codes-barres : L'application devra s'en servir.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un avant la construction.
  - Le code : Une version simple qui marche, les styles viennent ensuite.
  - Juste le plan : Une page qui dit quoi construire et dans quel ordre.

**17 s, la personne choisit**

- Avec les colis gardés, qu'est-ce qui fait le plus perdre de temps ? → **Retrouver le bon colis**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**18 s, Fondateur écrit**

Compris : des colis gardés chez toi, plus de 50 par jour à plusieurs, et le temps perdu à retrouver le bon ; le premier écran dira où il est.

**1 min 45 s, Fondateur écrit** (résumé par Claude Code)

Trois styles sont prêts ; je recommande A, qui garde tes étagères sans rien ajouter à écrire sur les cartons.



**1 min 47 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu en image : maquettes/apercu.png) : cherche « Martin », remets son colis, puis ranges-en un. Des logiciels proches existent (PitneyTrack Inbound, PackageLog) : « Pas encore » si tu veux les essayer d'abord.
  - A, Quel nom ? (conseillé) : Clair. Tu tapes le nom, la case s'affiche. Tu choisis la case à chaque arrivée ; pas de vue d'ensemble.
  - B, La réserve : Sombre. Tes étagères dessinées, la bonne case s'allume. À redessiner si un meuble change.
  - C, Le vestiaire : Vert. Un numéro à écrire sur chaque carton, sans case à choisir. Il faut un feutre et ranger dans l'ordre.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**1 min 50 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu en image : maquettes/apercu.png) : cherche « Martin », remets son colis, puis ranges-en un. Des logiciels proches existent (PitneyTrack Inbound, PackageLog) : « Pas encore » si tu veux les essayer d'abord. → **A, Quel nom ? (conseillé)**

**1 min 52 s, Fondateur écrit**

C'est noté : on construit A, « Quel nom ? », sur un seul appareil d'abord.

*2 min 30 s : premier fichier du produit, `index.html`*

**3 min 27 s, Fondateur écrit**

Je corrige un nom écrasé sur petit téléphone, trouvé à l'essai ; je regarde le résultat, puis je livre.

**3 min 50 s, Fondateur écrit**

La première version est prête, dans le style A « Quel nom ? » : ouvre **`index.html`** d'un double-clic. Tu peux ranger un colis, le retrouver avec quelques lettres du nom, le remettre et annuler une erreur.

**À essayer (5 minutes)**
1. Ouvre « Copie et exemples », puis « Charger 60 exemples ».
2. Retrouve dix colis. C'est réussi si tu le fais en moins de deux minutes.
3. Touche « Retirer les exemples » : tes vraies saisies restent.

**Ce que j'ai vérifié.** J'ai joué ce parcours dans un navigateur (Chromium), y compris la liste après rechargement, la copie et sa reprise, et l'affichage sur petit écran. Un emplacement long y écrasait le nom du destinataire : c'est corrigé. C'est mon propre contrôle, personne d'autre ne l'a relu. Rien n'a été essayé sur un vrai téléphone, ni sur Safari ou Firefox.

**Avant de t'en servir pour de vrai**
- **La liste n'est pas partagée.** Chaque appareil a la sienne. Comme vous êtes plusieurs, n'utilisez pour l'instant qu'un seul poste.
- **Elle peut s'effacer** si on vide les données du navigateur. Sur iPhone, Safari peut aussi l'effacer après sept jours sans visite. Enregistre une copie chaque soir.
- **Les noms sont des données personnelles.** La liste et ses copies ne sont pas chiffrées, et les colis remis restent enregistrés. La durée de conservation est à décider avant la mise en service.

**Pour changer les textes ou les couleurs**, la fenêtre de retouche est ouverte, sur cet ordinateur seulement : http://127.0.0.1:42794/?cle=clé-retirée

**La suite**
- **A (conseillé)** : la même liste pour toute l'équipe, avec des comptes, puisque vous êtes plusieurs. Je relèverai le prix de l'hébergement avant de choisir.
- **B** : scanner les codes-barres pour enregistrer plus vite, avec plus de 50 colis par jour.
- **C** : prévenir le destinataire à l'arrivée de son colis.

Comment rangez-vous les colis aujourd'hui (étagères, casiers, numéros) ? En attendant, l'emplacement s'écrit librement. Le plan est à jour dans `PLAN.md`.

*3 min 56 s : fin de l'essai, la construction a commencé*

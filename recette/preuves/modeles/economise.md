# colis

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis. Économise, je fais attention à ma consommation.

**7 s, Fondateur écrit**

Quelques questions en deux fois, et je m'y mets, en équipe réduite pour ménager ta consommation. Écris « vas-y » et je choisis tout.

**10 s, Fondateur demande**

- Les colis, on en fait quoi surtout ?
  - On les garde pour quelqu'un : Point relais, accueil, gardien : ranger, retrouver, remettre à la bonne personne.
  - On les livre : Tournées, adresses, preuve de remise.
  - On les expédie : Commandes à préparer, étiquettes, transporteurs, suivi des envois.
  - On suit ceux qu'on attend : Achats en cours : où ils sont, quand ils arrivent, ce qui est en retard.
- L'application, c'est pour qui ?
  - Pour mon usage ou mon entreprise : Une seule organisation : plus simple et plus rapide à construire.
  - À vendre à des entreprises : Chaque entreprise aura ses comptes et ses données séparées.
  - Les deux : On commence chez toi, en préparant la séparation des données pour la vente.

**12 s, la personne choisit**

- Les colis, on en fait quoi surtout ? → **On les garde pour quelqu'un**
- L'application, c'est pour qui ? → **Pour mon usage ou mon entreprise**

**18 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Retrouver où il était rangé : Premier écran : une recherche par nom qui donne l'emplacement.
  - Noter les colis à l'arrivée : Premier écran : une saisie très rapide, colis après colis.
  - Savoir qui l'a récupéré : Premier écran : la remise, avec le nom, l'heure et une signature.
  - Des colis jamais récupérés : Premier écran : les colis qui traînent, du plus ancien au plus récent.
- Qu'est-ce qui est vrai chez toi ?
  - Plus de 50 colis par jour : Chaque geste doit être très court, et la liste rester rapide.
  - On est plusieurs à s'en occuper : Il faudra partager la même liste entre plusieurs appareils.
  - Le réseau coupe parfois : L'application devra marcher sans connexion.
  - On a déjà un lecteur ou un logiciel : Il faudra s'y adapter plutôt que tout ressaisir.
- Par quoi on commence ?
  - Le code (conseillé) : Une version simple qui marche, dans un style que je choisis. Le plus économe.
  - Les designs : Trois styles à essayer avant de construire. Consomme nettement plus.
  - Juste le plan : Une page qui décrit le produit, sans rien construire. Le moins cher tout de suite.

**21 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Retrouver où il était rangé**
- Qu'est-ce qui est vrai chez toi ? → **Plus de 50 colis par jour, On est plusieurs à s'en occuper**
- Par quoi on commence ? → **Les designs**

**24 s, Fondateur écrit** (résumé par Claude Code)

Plus de 50 colis par jour, et le premier écran indiquera où chaque colis est rangé. Je dessine moi-même les trois styles, sans lancer d'agents, pour économiser.



**1 min 54 s, Fondateur écrit**

Les trois styles marchent. Je prendrais C : à plus de 50 colis par jour, plus d'étagère à choisir à chaque arrivée.

**1 min 57 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », remets le colis, puis note une arrivée. (Images seules : maquettes/apercu.png)
  - C, Le vestiaire (conseillé) : Jaune et noir. Tu écris « 349 » sur le carton et tu poses à la suite ; un nom redonne le numéro. Il faut un feutre et garder les colis dans l'ordre.
  - A, Quel nom ? : Blanc, très simple. Trois lettres et la case s'affiche en grand. Il faut choisir une étagère à chaque arrivée.
  - B, La réserve : Sombre. Tes étagères sont dessinées, la bonne case s'allume. Le plan est à refaire si tu bouges un meuble.
  - Pas encore : Rien ne se construit. Dis-moi ce qui te gêne.

**2 min 00 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin », remets le colis, puis note une arrivée. (Images seules : maquettes/apercu.png) → **A, Quel nom ?**

**2 min 09 s, Fondateur écrit**

Noté : style A. Je construis la première version directement à partir de cette maquette.

*3 min 03 s : premier fichier du produit, `index.html`*

**3 min 19 s, Fondateur écrit**

La première version de ton application marche, dans le style A. Ouvre `index.html` dans un navigateur : rien à installer, rien à payer.

**Pour l'essayer**
1. Dans **Réglages**, touche « Charger dix exemples », puis cherche « Martin » dans **Retrouver** : la case s'affiche, touche « Colis remis ».
2. Retire les exemples, écris les noms de tes vrais emplacements (pour l'instant, A1 à D4), puis note dix vrais colis.
3. Si tu retrouves les dix en deux minutes, c'est la bonne.

**Ce qu'elle fait aussi**
- Tu peux corriger un colis ou annuler une remise faite par erreur.
- Elle dit si un colis a déjà été remis, et quand.
- Elle signale les colis gardés depuis 10 jours ou plus quand tu les cherches. Ce délai est mon choix.

**À savoir**
- **Pas encore de partage entre vous :** la liste reste dans un seul navigateur, sur un seul appareil. Comme vous êtes plusieurs, c'est la prochaine étape.
- **Fais des copies de secours :** effacer les données du navigateur efface la liste. Le bouton est dans Réglages.
- **Noms de vraies personnes :** ils sont enregistrés sans mot de passe, donc utilise un appareil que seule ton équipe ouvre.

**Vérifications :** j'ai rejoué tous ces gestes automatiquement, en taille téléphone et ordinateur, et la recherche reste immédiate avec 5 000 colis. Je n'ai essayé ni un vrai téléphone, ni le téléchargement et la reprise d'une copie. Par économie, j'ai tout fait et contrôlé moi-même, sans second avis, et je n'ai pas cherché si un logiciel existant te suffirait.

**La suite, au choix**
- **A. Tu l'essaies quelques jours (conseillé) :** ça ne consomme rien, et on ne construira ensuite que ce qui te manque vraiment.
- **B. La même liste sur plusieurs appareils :** c'est un plus gros travail, avec des comptes et un hébergement, sans doute payant.
- **C. Je cherche d'abord un logiciel existant :** c'est une petite recherche, utile avant de te lancer dans B.

Tout est noté dans `PLAN.md` pour reprendre plus tard.

*3 min 25 s : fin de l'essai, la construction a commencé*

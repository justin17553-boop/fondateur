# salon

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu as un salon de coiffure, Atelier Mirabelle, à Nantes, 12 rue des Exemples, ouvert du mardi au samedi de 9 h à 19 h, trois coiffeuses. Tu veux que les gens t'appellent pour prendre rendez-vous, ton téléphone est le 02 00 00 00 00. Coupe femme 38 €, coupe homme 24 €, couleur à partir de 55 €. Tu n'as pas de photos. Tu aimes les couleurs chaudes. Tu veux voir vite un résultat.

**0 s, la personne écrit**

> Fais-moi un site pour mon salon de coiffure

**5 s, Fondateur écrit**

Quelques questions, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**9 s, Fondateur demande**

- Sur le site de ton salon, que doit faire un visiteur en premier ?
  - T'appeler : Gros bouton d'appel, horaires et adresse bien en vue.
  - Réserver en ligne : Bouton vers ton outil de réservation, ou un à choisir.
  - Venir sans rendez-vous : Horaires et plan d'accès en premier.
  - Voir ton travail : Les photos de coupes et de couleurs passent devant.
- Ton salon, c'est plutôt quoi ?
  - Mixte : Femmes, hommes et enfants sur la même carte des prix.
  - Surtout femmes : Couleur, mèches et soins mis en avant.
  - Barbier / hommes : Coupes et barbe, ton plus direct.
- Qu'as-tu déjà sous la main ? (plusieurs réponses possibles)
  - Des photos : Du salon ou de tes réalisations.
  - Un logo : Sinon j'écris le nom du salon joliment.
  - La liste des prix : Sinon des cases « à compléter ».
  - Un outil de réservation : Planity, Treatwell ou autre : donne son nom.
- Par quoi veux-tu commencer ?
  - Les designs (conseillé) : Trois styles à essayer, tu en choisis un avant la construction.
  - Le site directement : Une version simple qui marche, les styles ensuite.
  - Juste le plan : Une page qui dit ce que contiendra le site.

**11 s, la personne choisit**

- Sur le site de ton salon, que doit faire un visiteur en premier ? → **T'appeler**
- Ton salon, c'est plutôt quoi ? → **Mixte**
- Qu'as-tu déjà sous la main ? (plusieurs réponses possibles) → **La liste des prix**
- Par quoi veux-tu commencer ? → **Les designs (conseillé)**

**13 s, Fondateur écrit**

Compris : un salon mixte, un site qui donne d'abord envie de t'appeler, avec ta liste des prix, et trois styles à essayer avant de construire.

*32 s : il lance `designer`, Maquette A du salon*

*34 s : il lance `designer`, Maquette B du salon*

*35 s : il lance `designer`, Maquette C du salon*

*38 s : il lance `chef-produit`, Plan du site du salon*

**40 s, Fondateur écrit**

Trois styles et le plan sont en préparation. Rien à décider pour l'instant : je te montre les trois dès qu'ils sont prêts et essayés.

En attendant, tu peux m'envoyer ta liste des prix (texte ou photo), avec le nom du salon, le numéro, l'adresse et les horaires. Les maquettes utilisent des exemples à la place.

**1 min 12 s, Fondateur écrit**

Le plan est prêt, dans `PLAN.md` :

- **D'abord :** ton client voit si c'est ouvert, trouve un prix, puis t'appelle.
- **Ensuite :** tes vraies informations, puis la mise en ligne avec ton accord. Sans réservation.
- **Coût :** rien pour les styles et l'essai. L'adresse et l'hébergement seront probablement à payer, prix non vérifiés.
- **Existe déjà :** une fiche Google, à vérifier pour ton salon, et Planity, plutôt pour réserver.
- **Supposé :** l'adresse internet portera le nom de ton salon. Elle est coûteuse à changer ensuite.

Rien à décider maintenant, les trois styles se dessinent.

**1 min 14 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 16 s, Fondateur écrit**

2 styles prêts sur 3.

**1 min 41 s, Fondateur écrit**

Je prendrais A : tu veux qu'on t'appelle, et c'est là que le bouton d'appel a le moins de concurrence.

**1 min 43 s, Fondateur demande**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu : maquettes/apercu.png), puis cherche le prix d'une coupe enfant et appuie sur « Appeler ».
  - A, Clair et simple (conseillé) : Blanc et vert-bleu, « ouvert » et gros bouton d'appel. Les prix à un toucher. Moins de caractère.
  - B, La carte : Bleu et jaune, prix en très grand dès l'arrivée, comme en vitrine. Écran plus chargé.
  - C, La journée : Prune et cuivre, élégant : « ouvert jusqu'à 19h » et la semaine. Prix moins visibles.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**1 min 47 s, la personne choisit**

- Lequel on construit ? Ouvre maquettes/comparer.html (aperçu : maquettes/apercu.png), puis cherche le prix d'une coupe enfant et appuie sur « Appeler ». → **C, La journée**

**1 min 52 s, Fondateur écrit**

C, La journée : c'est noté, on construit celle-là, avec les horaires au premier regard.

*2 min 03 s : il lance `developpeur`, Construit le site du salon*

**2 min 04 s, Fondateur écrit**

Le site se construit en partant du style C. Je te dirai quoi ouvrir dès la première version.

Tu n'as rien à faire pour l'instant. Quand tu veux, envoie-moi :

- le nom du salon, le numéro et l'adresse ;
- tes horaires et ta liste des prix (texte ou photo) ;
- si tu ouvres les jours fériés (sans réponse, le site les affichera fermés).

*3 min 15 s : premier fichier du produit, `site/index.html`*

*4 min 16 s : il lance `verificateur`, Vérifie le site du salon*

*4 min 18 s : il lance `auditeur-telephone`, Audit téléphone du site*

**4 min 22 s, Fondateur écrit**

Tu peux déjà essayer ton site : ouvre `site/index.html` (un double-clic suffit). Cherche le prix d'une coupe enfant, puis appuie sur « Appeler ». La page suit l'heure de Paris, et affiche fermé les jours fériés, donc aujourd'hui 1er janvier.

Deux contrôles tournent encore, dont un sur l'usage au téléphone. Il n'a pas été essayé sur un vrai téléphone, et rien n'est en ligne.

Il me faut le nom du salon, le numéro, l'adresse, tes horaires et tes prix. Dis-moi aussi :

- **Fermes-tu à midi ?** Pour l'instant le site ne sait gérer qu'une plage par jour.
- **As-tu des congés prévus ?** Il ne les gère pas encore et afficherait « ouvert ».

**6 min 34 s, Fondateur écrit**

Le contrôle téléphone est terminé : les critères qu'il a regardés sont tenus, avec quelques défauts mineurs, surtout quand le texte est fortement agrandi. J'attends le second contrôle pour tout corriger en une fois.

**6 min 44 s, Fondateur écrit**

Les deux contrôles n'ont rien trouvé de grave. Je fais corriger les petits défauts en une seule passe.

**6 min 52 s, Fondateur écrit**

La correction est en cours. Je la fais recontrôler avant de te la donner pour de bon.

**9 min 04 s, Fondateur écrit**

Les corrections sont faites, les deux contrôles les revérifient. Nouveauté visible : « Salon de coiffure mixte » apparaît sous le nom.

**9 min 47 s, Fondateur écrit**

Il reste un détail d'affichage, dans le mode à couleurs forcées (surtout Windows). Je le fais corriger dès que l'autre contrôle a fini, pour ne pas modifier la page pendant qu'il la vérifie.

**10 min 37 s, Fondateur écrit**

Ton site est prêt à essayer, dans le style « La journée » : ouvre `site/index.html` d'un double-clic. Il montre si le salon est ouvert, tes prix par Femme, Homme et Enfant, et un bouton « Appeler ».

**Pour changer toi-même les textes et les couleurs**, la fenêtre de retouche est ouverte à cette adresse, sur cet ordinateur seulement : http://127.0.0.1:42794/?cle=clé-retirée
Ce que tu y changes est enregistré dans le site, et tu peux aussi m'y écrire une demande.

**Vérifié** par deux contrôles indépendants, dans un navigateur simulant un téléphone et un ordinateur : l'état ouvert ou fermé à différentes heures, le trajet jusqu'à « Appeler » et la lisibilité. Rien de grave. Il n'a pas été essayé sur un vrai téléphone, sur Safari, ni avec un lecteur d'écran.

**Avant de le montrer à tes clients**
- Les prix et les horaires sont **des exemples**.
- Le site ne connaît **ni la coupure de midi ni les congés** : il afficherait « Ouvert » à tort.
- Les jours fériés sont affichés fermés. Ceux propres à l'Alsace-Moselle et à l'outre-mer manquent.
- Un petit défaut reste dans le mode « couleurs forcées », surtout sous Windows : une heure devient presque illisible.

**Ce qu'il me faut**
1. Le nom du salon, le numéro et l'adresse. Sans numéro, le bouton n'appelle pas.
2. Tes horaires, avec la coupure de midi s'il y en a une, et tes congés prévus.
3. Ta liste des prix, en texte ou en photo.
4. Ouvres-tu les jours fériés ?

Rien n'est en ligne. Quand tes informations seront dedans, je pourrai préparer la mise en ligne et les mentions légales. Je ne publierai rien sans ton accord.

**10 min 46 s, la personne écrit**

> Atelier Mirabelle, 12 rue des Exemples à Nantes, tél 02 00 00 00 00.
> Ouvert du mardi au samedi, 9h à 19h.
> Coupe femme 38 €, coupe homme 24 €, couleur à partir de 55 €.

**11 min 12 s, Fondateur écrit**

Tes informations sont dans le site ; je vérifie maintenant l'écran des prix et le bouton d'appel.

**11 min 20 s, Fondateur écrit**

C'est dans le site : Atelier Mirabelle, ton adresse, ton numéro, ouvert du mardi au samedi de 9h à 19h, et tes trois prix. Le bouton « Appeler le salon » compose maintenant le 02 00 00 00 00. Recharge la page pour le voir.

**Mes choix, à confirmer**
- **Couleur :** j'ai mis « à partir de 55 € » côté Femme. Si elle vaut aussi pour les hommes, je l'ajoute.
- **Enfants :** tu n'as pas donné de prix, j'ai donc retiré l'onglet et tous les prix d'exemple. Si tu coiffes les enfants, envoie-moi le tarif.
- **Jours fériés :** le site les affiche fermés. Aujourd'hui, il annonce donc une réouverture demain à 9h.

J'ai vérifié moi-même, sans nouveau contrôle indépendant : les prix, le lien d'appel et l'affichage sur petit écran.

**Avant la mise en ligne**
- « 12 rue des Exemples » et « 02 00 00 00 00 » ressemblent à des valeurs d'essai. Si c'est le cas, envoie-moi les vraies.
- Fermes-tu à midi, ou as-tu des congés prévus ? Le site ne les gère pas encore et afficherait « Ouvert ».

**11 min 28 s, la personne écrit**

> La couleur à partir de 55 €, laisse-la côté femme. Pas de tarif enfant à ajouter. L'adresse et le numéro sont bons, garde-les. Pas de coupure le midi, et pas de congés à mettre.

**11 min 34 s, Fondateur écrit**

C'est noté, rien à changer dans le site : la couleur reste côté femme, sans tarif enfant, avec la même adresse et le même numéro, sans coupure à midi ni congés.

Il reste une seule question : **ouvres-tu les jours fériés ?** Pour l'instant le site les affiche fermés.

La suite, quand tu veux, c'est la mise en ligne pour que tes clients y accèdent. Je peux la préparer avec les mentions légales : il me faudra ton nom ou celui de ta société et ton numéro SIRET. Je ne publierai rien et n'achèterai aucune adresse internet sans ton accord.

**11 min 41 s, la personne écrit**

> Non, fermé les jours fériés, laisse comme ça. La mise en ligne, pas pour l'instant.

**11 min 45 s, Fondateur écrit**

Très bien : le site reste fermé les jours fériés, comme il l'affiche déjà, et rien n'est mis en ligne.

Il est dans `site/index.html`, à ouvrir d'un double-clic. Quand tu voudras le mettre en ligne, ou changer un prix ou un horaire, dis-le-moi.

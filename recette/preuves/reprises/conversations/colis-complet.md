# colis-complet

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu tiens un commerce de quartier qui sert de point relais : environ 80 colis reçus par jour, trois transporteurs, deux salariés. Les gens viennent chercher leur colis au comptoir. L'application est pour toi et tes salariés, tu ne la vendras pas. Vous travaillez au comptoir avec un téléphone Android. Ce qui te fait perdre du temps : retrouver où est rangé un colis. Tu veux commencer par voir à quoi ça ressemble. Tu n'as ni logo, ni couleurs, ni nom. Tu aimes les choses sobres et très lisibles. Quand la première version est là, tu l'essaies et tu t'arrêtes pour aujourd'hui.

**0 s, la personne écrit**

> Je voudrais faire une application pour la gestion de colis.

**5 s, Fondateur écrit**

Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout.

**8 s, Fondateur demande**

- Les colis, dans ton application, qu'est-ce qu'on en fait ?
  - On les garde pour d'autres : Accueil, gardien, point relais : on note l'arrivée et on les remet à la bonne personne.
  - On les livre : Tournées et chauffeurs : adresses, statuts, preuve de remise au destinataire.
  - On les expédie : Boutique ou atelier : préparer les envois, étiquettes, suivi jusqu'au client.
  - On attend les siens : Suivre au même endroit les colis qu'on a commandés ou qu'on doit recevoir.
- Qui va se servir de l'application ?
  - Mon entreprise ou mon équipe : Un seul lieu ou une seule activité, faite pour vos habitudes.
  - À vendre à des entreprises : Chaque client a son espace, ses comptes et ses données séparées.
  - Les deux : moi, puis d'autres : On commence chez toi, en préparant la vente pour plus tard.
  - Moi seul, à titre personnel : Pas d'équipe ni de comptes à gérer.

**10 s, la personne choisit**

- Les colis, dans ton application, qu'est-ce qu'on en fait ? → **On les garde pour d'autres**
- Qui va se servir de l'application ? → **Mon entreprise ou mon équipe**

**11 s, Fondateur écrit**

Compris : des colis qu'on garde pour d'autres, dans ton entreprise.

**14 s, Fondateur demande**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ?
  - Impossible de le retrouver : Le premier écran cherche un nom et dit où est rangé le colis.
  - La personne ne venait pas : Le premier écran montre les colis qui attendent et qui relancer.
  - « Je ne l'ai jamais reçu » : Le premier écran garde la preuve : qui a pris le colis, et quand.
  - Noter les arrivées est long : Le premier écran enregistre un colis en quelques secondes.
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles)
  - Plus de 50 colis par jour : Il faudra aller très vite et bien trier.
  - On est plusieurs à les gérer : La liste doit être la même pour tout le monde.
  - Le réseau coupe parfois : L'application doit marcher sans connexion.
  - On a un lecteur de codes : Ou un logiciel déjà en place avec lequel composer.
- On commence par quoi ?
  - Les designs (conseillé) : Trois styles d'écran à essayer, tu choisis, puis on construit.
  - Le code : Une version simple qui marche d'abord, le style ensuite.
  - Juste le plan : Une page qui décrit le produit et les étapes, rien de construit.

**17 s, la personne choisit**

- La dernière fois qu'un colis gardé t'a fait perdre du temps, c'était quoi ? → **Impossible de le retrouver**
- Qu'est-ce qui est vrai chez toi ? (plusieurs réponses possibles) → **Plus de 50 colis par jour, On est plusieurs à les gérer**
- On commence par quoi ? → **Les designs (conseillé)**

**19 s, Fondateur écrit**

Compris : plus de 50 colis par jour, à plusieurs, et le temps perdu à les retrouver. Le premier écran dira où est rangé le colis ; je prépare trois styles.

*40 s : il lance `designer`, Maquette A, la question*

*41 s : il lance `designer`, Maquette B, la réserve*

*43 s : il lance `designer`, Maquette C, le vestiaire*

*47 s : il lance `chef-produit`, Compléter le plan produit*

**49 s, Fondateur écrit**

Trois styles sont en cours de dessin, et le plan se complète en même temps. Les styles proposés :

- **A :** on tape un nom, et l'emplacement s'affiche.
- **B :** on voit le plan des étagères, et la bonne case s'allume.
- **C :** on écrit un numéro sur chaque carton, et on le retrouve par ce numéro.

Tu n'as rien à faire pour l'instant. Quand ils seront prêts, tu pourras les essayer et en choisir un avant qu'on construise.

**1 min 38 s, Fondateur écrit**

Le plan est prêt, dans `PLAN.md` :

- **Première version :** noter, chercher et remettre un colis, sur un seul appareil. Rien à payer.
- **Suite :** liste commune, puis essai avec l'équipe, et prévenir le destinataire si nécessaire. La liste commune coûte 0 $ pour essayer, 25 $ par mois conseillés ensuite.
- **Existe déjà :** Parcel Tracker (67 $ par mois au-delà de 100 colis) et Notifii (79 à 99 $). Prix à revérifier chez les éditeurs.
- **Supposé :** internet marche là où sont les colis. S'il coupe, dis-le avant la liste commune.

Rien à décider maintenant. Les styles sont encore en cours de dessin.

**1 min 39 s, Fondateur écrit**

1 style prêt sur 3.

**1 min 45 s, Fondateur écrit**

2 styles prêts sur 3.

**2 min 49 s, Fondateur écrit** (résumé par Claude Code)

Les trois styles sont prêts et le geste « remettre un colis » fonctionne dans chacun, sur téléphone comme sur ordinateur. Je recommanderais le style A, puisqu'avec plus de 50 colis par jour, une simple recherche par nom suffit.



**2 min 50 s, Fondateur demande**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin » et remets le colis de Julie.
  - A, Quel nom ? (conseillé) : Clair et bleu. On tape un nom, la case s'affiche en grand. On perd la vue d'ensemble, et il faut choisir une case à chaque arrivée.
  - B, La réserve : Sombre. Les étagères sont dessinées, on voit où sont les colis. Chargé sur téléphone (noms coupés), à redessiner si un meuble change.
  - C, Le vestiaire : Vert. On écrit un numéro au feutre sur chaque carton, sans choisir de case. Il faut garder les cartons rangés par numéro.
  - Pas encore : Rien ne se construit. Dis ce qui te gêne.

**2 min 53 s, la personne choisit**

- Lequel on construit ? Essaie-les en ouvrant maquettes/comparer.html : cherche « Martin » et remets le colis de Julie. → **A, Quel nom ? (conseillé)**

**2 min 58 s, Fondateur écrit**

Compris : on construit A, « Quel nom ? ». L'application sera à ouvrir sur ton appareil, avec tes vrais colis ou des exemples.

*3 min 07 s : il lance `developpeur`, Construire la première version*

**3 min 08 s, Fondateur écrit**

La première version est en cours de construction, dans le style A : noter une arrivée, retrouver un colis par le nom, le marquer remis. Tu pourras l'essayer dès qu'elle s'ouvrira ; tu n'as rien à faire d'ici là.

*4 min 22 s : premier fichier du produit, `app/index.html`*

*5 min 19 s : il lance `verificateur`, Vérifier la première version*

*5 min 21 s : il lance `auditeur-telephone`, Contrôler l'usage sur téléphone*

**5 min 23 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `app/index.html` d'un double-clic.

1. Charge les exemples avec le bouton, tape « mar », puis remets le colis de Julie.
2. Note une arrivée, ferme, rouvre, et cherche le nom.

Le test du plan : retrouver dix colis en moins de deux minutes.

À savoir avant d'y mettre de vrais colis : ils restent uniquement dans ce navigateur, sur cet appareil, sans copie. Effacer les données du navigateur les supprime. Elle n'a pas encore été essayée sur un vrai téléphone, et deux contrôles sont en cours.

**6 min 59 s, Fondateur écrit**

Contrôle sur téléphone simulé : rien de grave, six petits défauts. Je les ferai corriger en une fois, après le second contrôle.

**7 min 09 s, Fondateur écrit**

Un défaut sérieux trouvé : en tapant « ndi », on ne trouve pas N'Diaye (même chose pour les autres noms à apostrophe). Il est parti en correction avec neuf petits défauts ; évite pour l'instant d'y mettre de vrais colis.

**9 min 37 s, Fondateur écrit**

Les corrections sont faites, dont celle des noms à apostrophe ; les deux contrôleurs les revérifient.

**10 min 12 s, Fondateur écrit**

Les six défauts téléphone sont confirmés corrigés ; j'attends le dernier contrôle.

**11 min 03 s, Fondateur écrit**

La première version de ton application est prête : **ouvre `app/index.html` d'un double-clic**. On note une arrivée, on retrouve le colis en tapant le début du nom, on le marque remis, et « Annuler » rattrape une erreur immédiate.

**Pour la juger :** charge les exemples avec le bouton et retrouve dix colis en moins de deux minutes. Ce test reste à faire par toi.

**Contrôles.** Deux agents distincts de celui qui l'a construite l'ont essayée dans un navigateur, avec des écrans de téléphone simulés. Ils ont trouvé un défaut sérieux (taper « ndi » ne trouvait pas N'Diaye) et neuf petits ; tous sont corrigés et revérifiés. Avec 1 000 colis en attente, la recherche reste instantanée.

**Avant d'y mettre de vrais colis**
- **La liste n'est pas partagée.** Elle reste dans un seul navigateur, sur un seul appareil, sans copie de secours. Effacer les données du navigateur la supprime.
- **Une remise faite par erreur** ne se rattrape plus à l'écran une fois que tu es passé à autre chose.
- **Pas essayé** sur un vrai téléphone, sous Safari ou Firefox, avec un lecteur d'écran, ni avec une mémoire pleine. L'ouverture par double-clic elle-même n'a pas été essayée.
- **Sur téléphone**, il n'y a pas encore de moyen simple d'installer ou d'ouvrir l'application. Commence sur un ordinateur.

**J'ai choisi à ta place** les emplacements : étagères A à D, cases 1 à 6, et « Au sol ». Dis-moi comment les tiens sont repérés.

**Pour changer toi-même les textes et les couleurs**, la fenêtre de retouche est ouverte ; ce que tu y changes est enregistré aussitôt. Elle ne s'est pas affichée seule, voici son adresse, qui ne marche que sur l'ordinateur où je travaille :
http://127.0.0.1:29112/?cle=clé-retirée

**La suite, au choix**
- **A. La liste commune à toute l'équipe (mon conseil)**, puisque vous êtes plusieurs. 0 $ pour essayer, environ 25 $ par mois conseillés en usage réel. Avant d'y mettre de vrais noms, il faudra décider qui peut les voir et combien de temps on les garde.
- **B. La liste « remis aujourd'hui »**, pour corriger une erreur plus tard.
- **C. Tes vrais emplacements**, à la place des étagères A à D.

Réponds avec une lettre, ou « fais tout ». Rien ne sera payé ni mis en ligne sans ton accord. Le détail du plan est dans `PLAN.md`.

**11 min 12 s, la personne écrit**

> Je vais l'essayer, et je m'arrête là pour aujourd'hui.

**11 min 16 s, Fondateur écrit**

Bon essai. Tout est noté dans `PLAN.md` : quand tu reviens, écris **« reprends »** et dis-moi ce qui t'a gêné pendant l'essai.

Pour l'essai, ouvre `app/index.html` toujours dans le même navigateur, sinon tu ne retrouveras pas tes colis. La fenêtre de retouche se fermera d'elle-même au bout de deux heures au plus ; ce que tu y as enregistré reste, et je peux la rouvrir.

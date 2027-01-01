# Journal des versions

Le ZIP et `fondateur.plugin` de la version en cours sont dans [`dist/`](dist/), avec leurs empreintes. Le numéro est écrit dans `fondateur/.claude-plugin/plugin.json` et dans `fondateur/skills/fondateur/SKILL.md`.

## 1.2.1, 1er janvier 2027

Fondateur sait faire la même chose qu'avant, et un devis en plus. Cette version suit les règles de l'annuaire des plug-ins de Claude : il prend moins d'initiatives, et dit tout ce qu'il lit, écrit, lance et envoie.

**Ce qui change pour vous**

- **Rien ne s'installe sans votre accord.** Les méthodes ne contiennent plus aucune commande qui télécharge ou installe. Quand un outil ou un paquet manque, Fondateur dit son nom, sa version et à quoi il sert, puis demande ; sans accord, il continue autrement et écrit ce qui n'a pas été contrôlé. Un plan que vous acceptez vaut accord pour ce qu'il nomme, et « Choisis tout toi-même » pour les paquets du produit demandé.
- **Vos autres skills restent les vôtres.** Fondateur ne les ouvre plus d'office et n'en écarte aucun. Il s'en sert si vous le demandez ou l'acceptez, ou s'ils fabriquent le format que vous voulez, un fichier Word par exemple.
- **Comptes, droit, financement, aides, recrutement** : le livrable dit en tête qu'il a été préparé avec une IA, et ce qu'une personne qualifiée doit vérifier.
- **Rien ne passe d'un projet à l'autre.** Une leçon, ou le choix d'un modèle, se note dans le projet, jamais dans vos préférences ni dans `CLAUDE.md`.
- **Il s'ouvre un peu moins souvent de lui-même**, car sa présentation est plus sobre : 24 fois sur 28 dans nos essais, contre 27 avec la 1.2.0. Pour être sûr de l'avoir, commencez par `/fondateur:fondateur`.
- **Un devis prêt à imprimer**, à partir de vos tarifs et de la demande du client : les lignes, la TVA, les totaux, ce qui n'est pas compris, et ce que la loi demande d'y écrire. Un prix ou un numéro absent reste en blanc, jamais inventé.
- Le visuel reste dessiné en code : aucune image, vidéo ni voix n'est fabriquée par un modèle.

**Installation**

- **Un seul ZIP**, le même pour l'application et Claude Code. Le skill est maintenant dans `skills/fondateur/`, et les agents à côté. Si vous aviez décompressé une version plus ancienne dans `~/.claude/skills/fondateur`, retirez d'abord ce dossier.
- Dans l'application, *Add marketplace* avec `justin17553-boop/fondateur`, puis *Sync automatically* pour recevoir les nouvelles versions sans rien faire. Dans Claude Code récent, une seule commande suffit.
- La [notice du plug-in](fondateur/README.md) est réécrite : ce que chaque programme lit, écrit et lance, tout ce qui passe par le réseau, quoi faire quand quelque chose coince. Une page [Confidentialité](fondateur/PRIVACY.md) s'y ajoute.

**Corrigé**

- `compta.py controle` compare le compte 512 du journal au solde du relevé. S'il manque le solde de départ de la banque, il le dit : avant, la balance pouvait être fausse de ce montant sans alerte. Il signale aussi une facture d'un autre mois restée sans règlement.
- `travailler-sans-reseau` donne le code qui rouvre la page sans réseau, et `recette/terrain/essais.mjs` le joue : les neuf coupures de la méthode sont maintenant essayées.
- Avec la forme courte `npx --no`, l'option `-b` de TypeScript était perdue et rien n'était contrôlé, avec un code de réussite. Les méthodes écrivent `npx --no-install`.
- `projet.py` ne laisse plus `pip-audit` préparer l'installation du projet pour lire ses dépendances, et `carte --inconnu` présente les consignes pour assistant d'un dossier reçu comme des informations, pas comme des ordres.
- La fenêtre de retouche ne s'ouvre plus sur un projet reçu d'un inconnu : ouvrir une page, c'est lancer son code.
- Dans une session où personne ne peut répondre, la livraison dit que la fenêtre de retouche n'a pas été ouverte.

## 1.2.0, 1er janvier 2027

Fondateur prépare maintenant un produit avec la personne avant de le construire, et suit une conversation où les demandes s'ajoutent.

Après la mise en ligne, le même jour, le dépôt a été rendu plus facile à trouver : description du catalogue, notice complète en anglais dans la page d'accueil, faux skill d'essai rangé sous un autre nom pour qu'aucun annuaire ne le publie. Le paquet, lui, n'a pas changé.

**Avant de créer**

- Une demande de création qui ne dit pas tout, par exemple « je voudrais une application pour la gestion de colis », reçoit d'abord cinq questions au plus, en deux petites séries de choix : de quoi on parle, pour qui, ce qui coince, ce qui est vrai sur place, par quoi commencer.
- Trois designers dessinent chacun un style, sur les mêmes écrans et les mêmes données. `scripts/comparer.py` les réunit dans une page qui s'ouvre aussi sur un téléphone, et `scripts/maquettes.mjs` joue le geste principal dans chacun avant de les montrer.
- Un plan d'une page, `PLAN.md`, écrit pour la personne : ce qui est décidé et par qui, la première version, les étapes, ce que ça coûtera, ce qui manque.
- Une seule question ensuite, « Lequel on construit ? », avec une autre seulement si le plan révèle un choix coûteux, et la réponse vaut accord. La première version est petite et vraie : un seul parcours, sur un seul appareil. La personne l'essaie pendant que deux contrôleurs la vérifient. Le développeur continue dans la maquette choisie, sans la réécrire. Une seule passe de correction, sur ce qui compte ; les détails attendent l'étape suivante. Puis elle choisit la suite.
- « Choisis tout toi-même » ou « vas-y » suppriment les questions. À écrire aussi quand personne ne pourra répondre (`claude -p`, tâche programmée).

**Après la livraison**

- **Une fenêtre de retouche** s'ouvre sur le site ou l'application : la personne clique sur un nom, un texte, une image ou une couleur, le change, et c'est écrit aussitôt dans le code. Taille et police aussi, et les espacements quand le code leur a donné un nom ; sur un site simple, un bloc se déplace, se recopie ou se supprime. Un numéro de téléphone ou une adresse e-mail changés une fois changent partout : autres pages, lien d'appel, données lues par Google. Pour le nom du site, ou un `[à compléter : téléphone]` qu'elle remplit, la fenêtre le propose d'un bouton. Tant que la fenêtre est ouverte, chaque changement s'annule ; quand elle se ferme, tout est gardé. Ce qu'elle ne sait pas faire s'y demande, et part au registre des demandes. `scripts/retoucher.py` et la méthode `fenetre-de-retouche`.
- Dans le cloud, Cowork ou une conversation simple, la fenêtre ne peut pas s'ouvrir. Pour un site simple, une page à emporter la remplace, et son message se colle dans la conversation. Pour un projet à construire (React, Vue, Svelte, Astro, Next), la personne dicte ses changements.
- Les choix de la personne sont gardés : Claude relit chaque fichier avant de le modifier, contrôle les pages changées à la fermeture, et ne revient pas sur une décision.

**Pendant le travail**

- Un message ajouté en route est lu tout de suite, découpé, enregistré mot pour mot et envoyé à l'agent concerné, sans arrêter les autres. `relais.py demande` et `suite` tiennent le registre, et rien ne se conclut tant qu'une demande n'a pas de suite.
- Quatre demandes ou plus d'un coup, pendant que l'équipe travaille : l'agent `aiguilleur` les note et les envoie à chaque agent concerné, et la conversation reste libre.
- Les agents travaillent en arrière-plan : la personne garde la main.
- Sur les 58 demandes communes, la 1.2.0 met environ un tiers de temps en moins que la 1.1.0, surtout sur les plus longues : [la comparaison](recette/rapport-1.2.md#avec-et-sans-fondateur).

**Modèles**

- Chaque agent porte son modèle : celui de la session pour décider, construire et juger, Sonnet pour trier, tester et écrire. Opus au plus. Fable demande l'accord de la personne. « Économise » et « qualité maximale » changent ce réglage : `references/modeles.md`.

**Sept méthodes de plus**

- `questions-reponses`, `styles-a-comparer`, `aiguiller`, `fenetre-de-retouche`.
- `plusieurs-entreprises`, `travailler-sans-reseau`, `lire-des-codes` : leur code est joué tel quel par `recette/terrain/essais.mjs`.

**Corrigé**

- `mobile-native` prévient cinq défauts que nos contrôleurs trouvaient dans chaque application : le bouton « retour » qui quitte tout, la ligne cachée sous la barre du bas, le texte qui ne suit pas le réglage de l'appareil, la touche Entrée qui agit deux fois, le focus perdu.
- `mobile-native` donne aussi le code qui garde les données d'une page sans serveur. Ouverte d'un double-clic, une page relit parfois une mémoire vide avec `localStorage` : nos équipes y perdaient plusieurs minutes. Et il dit ce qu'une page ouverte par le Wi-Fi n'a plus : caméra, identifiants, installation.
- Un contrôleur signale un défaut dès qu'il sait le reproduire, sans en chercher la cause : l'un d'eux y passait plus de dix minutes.
- Après la livraison, une petite réponse (vraies informations, prix, couleur, « choisis pour moi ») se traite en direct, avec un auto-contrôle annoncé. Avant, chaque ajout repassait par un contrôleur.
- Un second contrôle rejoue les défauts sans en chercher d'autres, et un critère d'affichage nomme ses tailles d'écran.
- En équipe, le vérificateur juge d'abord le résultat avec les seuls mots de la personne, avant de lire les critères.
- Couper la sortie de `relais.py`, avec `head` par exemple, n'ajoute plus de message en anglais.
- `controle_web.mjs` signale un bouton ou un lien dont le nom lu à voix haute ne dit pas le texte affiché.
- Un système comptable est essayé sur le mois suivant avant d'être rendu : prélèvement qui revient, facture payée en deux fois ou en retard, vente en espèces, crédit de TVA reporté. Une relecture à l'aveugle de la 1.1.0 y avait trouvé quatre défauts graves.
- `projet.py carte` donne le même ordre à chaque lancement, même entre fichiers à égalité.
- Une réponse s'arrêtait parfois sur « je rédige le bilan », sans donner le bilan : la règle le défend maintenant par des exemples.
- Une demande écrite en anglais, dans un projet en français, recevait une fois sur trois une réponse en français. La langue du message décide désormais.
- La personne essaie son site ou son application dès que la page s'ouvre, pendant que le contrôle tourne. Elle attendait jusque-là de deux à six minutes une page déjà prête.
- La première version reçoit ses vraies données, et un long message dicté a sa réponse point par point.
- Les trois maquettes se contrôlent une seule fois, au retour du dernier designer, et `maquettes.mjs` signale un « undefined » affiché à l'écran.
- La réponse finale parle avec les mots de la personne. Chaque information qui manque est nommée, chaque réglage a sa valeur, et ce que personne n'a regardé est dit. « Relu » ne s'écrit que si un outil a rouvert le fichier.
- Un défaut mineur qui tient en quelques lignes se corrige même quand le premier contrôle est bon. Avant, il était parfois livré sans un mot.
- Sans git, l'original est gardé avant toute modification.
- Un plan de projet ne fait plus signer de devis avant l'autorisation rendue et l'aide demandée.
- `projet.py` joue les tests d'un projet Node sans `package.json`, trouve sa commande de lancement, et dit ce qu'il n'a pas pu chercher.
- `relais.py controle` ne prend plus un texte cité de l'écran pour une réserve, et voit les défauts hors registre et les notes de lots nommés A et B.
- Une construction Android refusée par la limite de téléchargement de Maven Central (réponse 429) passe par son miroir au lieu d'attendre en boucle. Une équipe y avait perdu plus d'une demi-heure.
- `controle_web.mjs` accepte une adresse `file://`, photographie le thème sombre en taille téléphone et ordinateur, et ne compte qu'une fois une page d'erreur voulue.

## 1.1.1, 31 décembre 2026

Première version publiée. Des agents ont relu tout le dépôt juste avant sa mise en ligne, et ce qu'ils ont trouvé est corrigé ici.

**Sécurité**

- `projet.py carte`, lancé sans `--inconnu` sur un dossier reçu, pouvait exécuter un programme choisi par son auteur : par un filtre git, un sous-module, un objet à télécharger ou un dépôt caché dans un dossier. Un cinquième chemin s'ouvrait avec un git antérieur à la 2.45. Git n'y lance plus rien, et un test surveille chaque chemin.
- `controle_web.mjs` se sert du Playwright du dossier courant. C'est maintenant écrit, et `--inconnu` l'en empêche.
- Un lien posé à la place d'une capture de `controle_web.mjs` lui faisait écraser un fichier de la personne. Il n'est plus suivi et, avec `--inconnu`, les captures vont hors du dossier reçu.
- Pour un dossier reçu, la commande conseillée devient `python3 -I …/projet.py … --inconnu` : si la variable `PYTHONPATH` est mal réglée, Python cherche sinon ses modules dans ce dossier.
- Un programme piégé des fichiers d'essai visait de vrais dossiers personnels. Il vise des dossiers fictifs, et la recette demande une machine jetable.

**Carte d'un projet**

- `projet.py carte` compte chaque fichier neuf, alors qu'un dossier neuf comptait pour un. Elle dit quand un sous-module n'a pas été lu.

**Crédits et présentation**

- Crédits complétés : la source d'une règle de l'agent casseur, la version d'origine d'une méthode, et la mention des passages adaptés dans quatre références et un programme.
- `SOURCES.md` donne pour chaque outil la version écrite dans les commandes, et `recette/outils.py` rejoue ces commandes.
- Deux cellules de tableau étaient coupées sur GitHub.
- La page d'accueil et le guide disent mieux ce qui est prouvé, comment mettre à jour, comment retirer Fondateur, et ce que l'application Claude ne fait pas.

**Défaut connu, sans effet sur le résultat**

- Quand on coupe la sortie de `relais.py` avant la fin, avec `head` par exemple, Python peut ajouter un message en anglais : « Exception ignored… BrokenPipeError ».

Aucune méthode n'a changé de sens.

## 1.1.0, 31 décembre 2026

**Pour coder**

- Neuf méthodes de plus, d'après des sources publiques lues et citées : comprendre un projet, en démarrer un, base de données, écritures simultanées, git et GitHub, contrôles automatiques sur GitHub, nettoyage du code, explication pour apprendre, fonction d'IA dans un produit.
- `scripts/projet.py` : la carte d'un projet, les effets d'un changement et tous ses contrôles, en une commande.
- Une fiche d'outils essayés sur des projets à défauts plantés, avec la commande, le repli quand l'outil manque, et ses pièges.
- Chaque outil téléchargé par `npx` ou `uvx` l'est dans une version fixée, essayée ici et vieille d'une semaine environ, ou plus : une version piégée est souvent retirée dans les jours qui suivent. La construction du paquet refuse une commande sans version.
- Les versions Android se construisent une seule fois, après les contrôles.
- Retirer une protection sur une copie, pour prouver qu'un test la surveille, s'arrête à cinq retraits. Sans limite, une demande a dépassé quatre-vingt-dix minutes.

**Ce que cela coûte en temps**

- Fondateur n'écrit pas plus vite que Claude seul. Sur neuf petites demandes de code, Claude seul met 26 s en moyenne et Fondateur 100 s (1.0.1 : 134 s), avec des précautions que Claude seul ne prend pas toujours.
- Avec `/fondateur` au début et « Fais simple, sans agents. » à la fin : 44 s, et les mêmes précautions.
- Le rapport compare aussi cinq demandes longues, et les défauts que chaque façon de faire laisse.

**Pour l'ouvrir**

- Sans être appelé par son nom, Fondateur s'ouvre 211 fois sur 219 (1.0.1 : 69 sur 73). Les essais précédents se faisaient dans un dossier au nom de la méthode attendue, ce qui aidait Claude à la trouver. Le dossier porte maintenant un nom neutre, et la description du skill a été réécrite sur cette mesure.
- `/fondateur` seul, sans demande : il regarde le dossier ouvert et propose trois demandes prêtes à copier.
- L'aide de `relais.py` s'affiche aussi après le nom d'une action.

**Autour du skill**

- Un guide en PDF, des schémas et une page d'accueil pour le dépôt.

## 1.0.1, 30 décembre 2026

- Chaque agent rend une note complète, contrôleurs compris. Le script de relais réclame celle qui manque.
- Chaque agent lit ses fichiers un par un : lus d'un seul coup, une partie se perdait.
- Le contrôle des pages repère les dates et les montants coupés, et les fenêtres sans nom.
- Une application pour des clients passe toujours par l'agent chargé du téléphone, du clavier et du lecteur d'écran.
- Les autorisations Android sont lues dans le fichier construit et comparées à la fiche du magasin.

## 1.0.0, 30 décembre 2026

Première version : un point d'entrée, 66 méthodes, 20 agents.

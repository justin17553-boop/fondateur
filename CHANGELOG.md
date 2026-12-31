# Journal des versions

Les deux ZIP et `fondateur.plugin` de la version en cours sont dans [`dist/`](dist/), avec leurs empreintes. Le numéro est écrit dans `fondateur/.claude-plugin/plugin.json` et dans `fondateur/SKILL.md`.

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

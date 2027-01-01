<img alt="Fondateur : un seul skill pour Claude, une équipe entière au travail." src="docs/schemas/bandeau.png">

# Fondateur : un seul skill Claude, toute une équipe d'agents IA

*In English: one Claude skill and a team of 21 AI agents for apps, websites, code, design and documents. This page is in French, but Fondateur answers in English. [Read the English part](#in-english).*

**Un plug-in pour Claude, en français, pour créer une application, un site web, du code, un design ou des textes, et pour préparer votre comptabilité.**

Vous dites à Claude ce que vous voulez obtenir, avec vos mots. Pour créer un produit, Fondateur vous pose les bonnes questions, vous montre trois styles à essayer et un plan d'une page. Puis il choisit les méthodes et met les bons agents au travail. Quand l'enjeu le demande, un agent qui n'a rien produit contrôle le résultat. Vous le recevez avec ce qui a été vérifié, et ce qui ne l'a pas été.

- **82 méthodes**, dont 34 pour le code
- **21 agents**, chacun avec un métier, des droits et un livrable
- **8 programmes**, la plupart pour contrôler au lieu de croire
- **une fenêtre de retouche** : vous changez vous-même un texte, un prix, une photo ou une couleur, et c'est écrit dans le code
- **gratuit**, sans autre compte que Claude. Pour que les agents travaillent, il faut Claude Code ou Cowork, donc une offre payante de Claude ; ailleurs, Claude tient les rôles l'un après l'autre

[**Le guide illustré, en PDF**](docs/guide-fondateur.pdf) · [Installer](#installer) · [Créer une application](#créer-une-application) · [Retoucher soi-même](#changez-vous-même-les-textes-les-images-et-les-couleurs) · [Comment ça marche](#comment-ça-marche) · [Pour coder](#pour-coder) · [Ce qui est prouvé](#ce-qui-est-prouvé) · [In English](#in-english)

## Ce que vous pouvez lui demander

| Vous écrivez | Vous recevez | Mesuré |
|---|---|---|
| « C'est quoi la différence entre HT et TTC ? » | La réponse, sans équipe ni dossier | 2 s |
| « J'ai tout cassé avec ma refonte. Remets-moi le calcul qui marchait, sans perdre la page que j'ai ajoutée après. » | Le code revenu en arrière, le reste intact | 14 s |
| « Je reprends l'application de quelqu'un. Comment ça marche, tout ça ? » | Une carte du projet et la réponse, fichier par fichier | 40 s |
| « Samedi j'organise un tournoi : 14 équipes, 3 terrains. » | Un planning calculé, prêt à imprimer | 1 min 55 |
| « Je voudrais faire une application pour la gestion de colis. » | Trois styles, puis une première version | 8 min 50 |
| « Je veux créer un site style Apple. Choisis tout toi-même. » | Un site complet, essayé et contrôlé | 7 min 47 |
| « Tout novembre est dans ce dossier. Monte-moi un vrai système. » | Journal, rapprochement, tableau de bord, écarts à valider | 21 min |
| « Je veux une application, un site, et les magasins d'applications. Choisis tout toi-même. » | L'application, son serveur, le site, les fiches prêtes à relire | 52 min |

Ces demandes ont été jouées dans Claude Code, sous Linux, sur des données fictives. Aucune ne l'a encore été dans l'application Claude ni dans Cowork : le résultat et la durée peuvent y être différents. Elles sont abrégées ici ; les durées ont été mesurées avec le modèle Sonnet, celle des colis jusqu'à la première version à essayer. Avec Opus, comptez environ deux fois plus de temps et de quota, parfois quatre. Le détail est dans le [rapport des essais](RAPPORT-RECETTE.md).

## Installer

Vous n'avez jamais ouvert de terminal, la fenêtre où l'on tape des commandes ? Suivez [Application Claude](#application-claude). Ce que vous y ajoutez est repris dans l'onglet *Code*, avec le même compte. Choisissez une seule des deux façons : sinon Fondateur peut être installé deux fois.

### Application Claude

Sur un ordinateur, dans l'application ou sur le site de Claude, pas sur un téléphone.

1. Dans les réglages, rubrique *Capabilities*, autorisez l'exécution de code et la création de fichiers.
2. Ouvrez [la page des plug-ins](https://claude.ai/customize/plugins), puis *Add* et *Add marketplace*.
3. Écrivez `justin17553-boop/fondateur`, puis ajoutez « Fondateur » dans la liste. Pour recevoir les nouvelles versions sans rien faire, activez *Sync automatically* ; sinon, choisissez *Check for updates* de temps en temps.
4. Avec une offre payante, ouvrez Cowork ou l'onglet *Code* dans l'application de votre ordinateur, et choisissez un dossier de travail. Sinon, ouvrez une nouvelle conversation. Commencez votre demande par `/fondateur:fondateur` : sans ce nom, Fondateur ne s'ouvre pas toujours.

Vous préférez un fichier ? Téléchargez [`fondateur.plugin`](https://github.com/justin17553-boop/fondateur/raw/main/dist/fondateur.plugin), puis choisissez *Add* et *Upload plugin*. Pour changer de version, retirez d'abord l'ancienne par son menu, *Remove*. Passez par *Plugins*, pas par *Skills*, qui n'installerait pas les agents. Avec un compte Team ou Enterprise, ces boutons dépendent d'un propriétaire du compte.

Cowork et l'onglet *Code* peuvent lancer les agents ; la fenêtre de retouche, elle, demande l'onglet *Code*. Une conversation simple ne lance généralement pas les agents : Fondateur tient alors les rôles lui-même, l'un après l'autre, et annonce un auto-contrôle.

### Claude Code

Claude Code et Cowork font partie des offres payantes de Claude. Dans un terminal :

```bash
claude plugin install fondateur --marketplace justin17553-boop/fondateur
```

Cette commande demande Claude Code 2.1.292 ou plus récent. Avec une version plus ancienne, lancez ces deux-là, l'une après l'autre :

```bash
claude plugin marketplace add justin17553-boop/fondateur
```

```bash
claude plugin install fondateur@fondateur-public
```

Ouvrez ensuite Claude Code dans un dossier de travail et tapez `/fondateur:fondateur`, sans rien d'autre. Il regarde le dossier et vous propose trois demandes prêtes à copier. Après, écrivez normalement.

Pour mettre à jour : `claude plugin marketplace update fondateur-public`, puis `claude plugin update fondateur@fondateur-public`, et relancez Claude Code. Pour le retirer : `claude plugin uninstall fondateur@fondateur-public`.

**Sans réseau, avec le ZIP**, sur Mac ou Linux : téléchargez [`fondateur-1.2.1.zip`](https://github.com/justin17553-boop/fondateur/raw/main/dist/fondateur-1.2.1.zip), puis, depuis le dossier qui le contient :

```bash
mkdir -p ~/.claude/skills && unzip fondateur-1.2.1.zip -d ~/.claude/skills
```

Si une version plus ancienne est déjà dans `~/.claude/skills/fondateur`, retirez d'abord ce dossier. On peut aussi installer Fondateur pour un seul projet, ou l'essayer sans l'installer : [les autres façons](fondateur/README.md#installation).

## Créer une application

« Je voudrais faire une application pour la gestion de colis. » Fondateur ne se jette pas sur le code. Il pose quelques questions, rarement plus de cinq, vous montre trois styles à essayer, puis l'équipe construit une première version sans revenir demander.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/creation-sombre.png">
  <img alt="Quatre moments d&#x27;une conversation de nos essais : Fondateur demande de quoi on parle, pour qui, ce qui coince et par quoi commencer ; trois designers et le chef de produit travaillent ensemble ; la personne choisit un style parmi trois ; elle essaie la première version pendant que deux contrôleurs la vérifient." src="docs/schemas/creation.png">
</picture>

- **Vous préférez le code d'abord, ou seulement le plan ?** C'est l'une des questions.
- **Vous ne voulez rien choisir ?** Finissez votre demande par « Choisis tout toi-même. » Il ne demande rien, construit, et vous dit ce qu'il a décidé. C'est aussi la phrase à écrire quand personne ne pourra répondre : `claude -p`, tâche programmée. Avec `claude -p`, pour une grosse demande en équipe, ajoutez `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` devant la commande : sinon, Claude Code arrête les agents encore au travail dix minutes après sa dernière réponse.
- **Une petite chose**, un compteur, une affiche, une correction, se fait sans question.

La première version est petite et vraie : un seul parcours, sur un seul appareil. Le partage entre collègues, les comptes, la mise en ligne viennent ensuite, étape par étape, quand vous le dites. Pour continuer un autre jour, rouvrez le même dossier et écrivez « reprends ».

![L'application livrée, sur un téléphone simulé : on tape « martin », la fiche de Julie Martin montre la case B3 en grand, puis un écran vert confirme la remise.](exemples/apercus/gestion-de-colis.png)

Voici ce qui en est sorti, 19 min après la première phrase : on tape un nom, la case s'affiche, on remet le colis. L'application s'ouvre d'un double-clic sur un ordinateur ; les écrans ci-dessus sont ceux d'un téléphone simulé, et sur iPhone un fichier ouvert ainsi ne marche souvent pas. Elle est dans [`exemples/gestion-de-colis/`](exemples/gestion-de-colis/), avec le plan, les trois maquettes et les notes de l'équipe. La conversation entière, mot pour mot : [la gestion de colis](recette/preuves/conversations/colis-complet.md).

### Vous avez oublié quelque chose ? Écrivez-le

Envoyez-le, même pendant que les agents travaillent. Fondateur lit chaque message, donne un numéro à chaque demande et la transmet à ceux qu'elle concerne : ils continuent, personne ne recommence. Pendant que des agents travaillent, un long message part chez l'**aiguilleur**, un agent dont c'est le seul métier. Tant qu'une demande n'a pas de suite, le travail n'est pas déclaré fini. Après la livraison, un prix, une adresse ou une phrase se changent en un message : il le fait et le vérifie lui-même, sans relancer l'équipe.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/tri-sombre.png">
  <img alt="Quatre messages envoyés en cours de route, et celui à qui chacun va : la palette Apple aux trois designers, le scan au chef de produit et aux designers, les références par entreprise au plan puis au développeur, une question à la personne tout de suite." src="docs/schemas/tri.png">
</picture>

### Changez vous-même les textes, les images et les couleurs

Dans Claude Code sur votre ordinateur, onglet *Code* compris, une fenêtre s'ouvre à la livraison dans votre navigateur, avec votre site ou votre application dedans ; ailleurs, voyez le tableau plus bas. Touchez un titre, un prix, une photo ou une couleur, changez : c'est écrit aussitôt dans le code. Changez le nom du site, ou remplissez un numéro de téléphone « à compléter », à un seul endroit : elle propose de le mettre partout. Tant que la fenêtre est ouverte, « Annuler » défait vos changements un par un. Quand vous la fermez, tout est gardé ; pour revenir en arrière plus tard, demandez-le à Claude. Pour le reste, écrivez-le dans la fenêtre : Claude le fait pendant que vous continuez. Pour la rouvrir un autre jour, écrivez dans le même dossier : « /fondateur:fondateur ouvre la fenêtre de retouche ». Un site déjà en ligne ne change pas tout seul : demandez ensuite à Claude de préparer sa mise à jour.

![La fenêtre de retouche, pendant une conversation de nos essais : à gauche le site d'un salon de coiffure, à droite le texte, la couleur et la taille du titre touché, en bas un champ pour écrire à Claude.](docs/source/captures/fenetre.png)

| Vous utilisez | Ce qui se passe |
|---|---|
| Claude Code sur votre ordinateur : onglet *Code* de l'application, terminal, VS Code | la fenêtre s'ouvre seule, avec un site simple ou un projet React, Vue, Svelte, Astro ou Next. Elle demande Python 3.9 ou plus, un programme gratuit : s'il manque, Fondateur vous le dit, et fait en attendant les changements que vous lui dictez. Elle a été essayée sous Linux, pas encore sur un Mac ni sous Windows. Elle reste sur votre machine ; ce que vous y changez ou demandez va à Claude. N'y ouvrez pas un projet reçu d'un inconnu : elle exécute le code de ses pages |
| Claude Code dans le cloud, Cowork, une conversation simple, un téléphone | pour un site simple, vous recevez une page à emporter : vous changez, « Terminer », « Copier pour Claude », vous collez dans la conversation, et c'est alors que Claude l'écrit dans le code. Elle n'a pas encore été essayée sur un vrai téléphone, ni dans l'application Claude. Si elle ne s'ouvre pas, ou pour les autres projets, dictez-lui vos changements |

### Chaque agent a le modèle qu'il lui faut

Sonnet, Opus et Fable sont des modèles de Claude, du moins cher au plus cher. Dans Claude Code, Fondateur règle tout seul celui de chaque agent : **Sonnet** pour trier vos messages, tester, relire, chercher et rédiger, **celui de votre conversation, Opus au plus**, pour concevoir, coder, compter et contrôler en dernier. Vous pouvez dire « Économise » ou « Qualité maximale ». **Fable** ne sert que si vous l'écrivez : il coûte deux fois le prix d'Opus, et peut être facturé en plus de l'abonnement. Votre choix vaut pour le projet en cours : il est noté dans son dossier `.fondateur/`, et pour un autre projet, redites-le. Dans Cowork, ce réglage n'a pas été vérifié ; une conversation simple n'a que le modèle que vous avez choisi. [Les règles complètes](fondateur/skills/fondateur/references/modeles.md).

## Comment ça marche

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/ensemble-sombre.png">
  <img alt="Vous écrivez une demande. Fondateur la comprend, vous fait choisir s&#x27;il s&#x27;agit de créer un produit, retient un parcours et des méthodes, fait travailler les agents, fait vérifier, puis livre. Un défaut trouvé repart à celui qui l&#x27;a produit." src="docs/schemas/ensemble.png">
</picture>

### La plus petite équipe qui suffit

Une équipe va plus loin, mais elle prend plus de temps et consomme davantage de votre quota. Fondateur choisit donc la taille avant de commencer. Vous pouvez aussi l'imposer : commencez par `/fondateur:fondateur`, et finissez par « fais-le en équipe » ou « fais simple, sans agents ». Devant une alerte de sécurité, « fais contre-vérifier chaque constat » ajoute un second avis.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/taille-sombre.png">
  <img alt="Quatre tailles de travail, avec un exemple mesuré pour chacune : question, directe, accompagnée, équipe." src="docs/schemas/taille.png">
</picture>

### Vingt et un agents, trois fonctions

Votre conversation tient le rôle de PDG : elle lit chacun de vos messages, comprend, choisit, confie, tranche et conclut. Les agents proposent, réalisent ou contrôlent.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/equipe-sombre.png">
  <img alt="Les vingt et un agents rangés par fonction : cinq cadrent et proposent, sept réalisent, neuf contrôlent." src="docs/schemas/equipe.png">
</picture>

### Un défaut ne se perd pas

Voici une vraie session de nos essais. Le contrôleur recalcule de son côté, trouve l'erreur, et la renvoie avec la preuve à celui qui l'a faite.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/defaut-sombre.png">
  <img alt="Déroulé réel : le vérificateur trouve un total faux, le PDG transmet, le développeur corrige, le vérificateur rejoue le contrôle." src="docs/schemas/defaut.png">
</picture>

### Web, Google Play, App Store : toute l'équipe

« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. Choisis tout toi-même. » Voici cette session, à l'échelle du temps. Les barres viennent de la transcription.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/session-sombre.png">
  <img alt="Chronologie d&#x27;une session réelle : un développeur, le designer et le chef de produit commencent ensemble, puis deux autres développeurs, puis quatre contrôleurs et le juriste, avec des allers-retours, le déployeur et le vérificateur." src="docs/schemas/session.png">
</picture>

![Le site d'une maraîchère fictive, l'écran de commande sur téléphone et sa page de gestion.](exemples/apercus/application.png)

Le site, l'écran de commande et la page de gestion, photographiés en les utilisant. Tout est fictif, et rien n'est publié. Le travail complet, notes de l'équipe comprises, est dans [`exemples/application-complete/`](exemples/application-complete/).

## Pour coder

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/code-sombre.png">
  <img alt="Six moments d&#x27;un projet de code, avec les méthodes et les outils de chacun : démarrer, construire, réparer, contrôler, faire évoluer, livrer." src="docs/schemas/code.png">
</picture>

`projet.py` fait en une commande ce qu'on fait d'habitude à la main. Fondateur le lance au bon moment. Vous pouvez aussi le lancer vous-même, depuis votre projet : `python3 <copie de ce dépôt>/fondateur/skills/fondateur/scripts/projet.py carte`. Il demande Python 3.9 ou plus, et n'installe rien.

| Commande | Ce qu'elle donne |
|---|---|
| `projet.py carte` | la pile, les commandes, les entrées, les routes, les fichiers dont les autres dépendent, les manques |
| `projet.py impact <fichier>` | qui dépend de ce fichier, et quels tests rejouer |
| `projet.py controle` | tests, types, style, clés oubliées de formats connus, liens et GitHub Actions, en même temps, dans un seul tableau. Un mot de passe écrit dans le code n'est cherché que si gitleaks est installé |
| `projet.py outils` | les outils déjà présents sur la machine, et ce qui manque |

Avant de toucher au fichier des prix d'un petit projet de location de vélos, par exemple :

```text
# Impact de prix.js
Importé directement par (1) : velos.js
Atteint ensuite (2) : locations.js, serveur.js
Tests à rejouer (1) : tests/prix.test.js
Routes concernées (3) : POST /api/locations, GET /api/registre, GET /api/velos
Non vu : nom fabriqué à l'exécution, texte, réglage, autre dépôt. Complète par une recherche du nom.
```

Quand un outil manque, Fondateur ne le télécharge pas. Il vous dit son nom, la version essayée et à quoi il sert, puis demande si vous voulez l'installer ; sans votre accord, il fait sans et le dit. Un plan que vous avez accepté vaut accord pour ce qu'il nomme. Les commandes du tableau sont [rejouées telles quelles](recette/preuves/outils-essayes.txt) sur un projet à défauts plantés, et chacune y retrouve le sien. Mises en garde et replis : [la fiche complète](fondateur/skills/fondateur/references/outils-code.md).

« Lesquels me feraient gagner du temps ? Essaie-les et dis-moi ce qu'ils trouvent. Tu peux les télécharger. » Sur un petit projet où dix défauts étaient cachés, la réponse arrive en 1 min 06 : 12 outils téléchargés et joués sur une copie, 10 défauts retrouvés sur dix. Et un danger que personne n'avait prévu : lancé sans dossier d'arrivée, le script de sauvegarde peut effacer bien autre chose que des sauvegardes.

<details>
<summary><b>Un besoin, un outil</b> : 25 commandes</summary>

| Besoin | Commande |
|---|---|
| chercher dans tout le code | `rg -n "motif" -g '*.ts' .` (ripgrep) |
| changer un motif de code partout, pas les textes | `ast-grep run -p '$A == $B' -r '$A === $B' -l js src` (paquet npm `@ast-grep/cli`, essayé en 0.51.4) |
| fautes et mise en forme, JS et TS | `npx --no-install biome check src` (paquet `@biomejs/biome`, essayé en 2.6.12) |
| fautes et mise en forme, Python | `ruff check .` et `ruff format --check .` (Ruff, essayé en 0.17.8) |
| types, TypeScript | `npx --no-install tsc --noEmit` |
| types, Python | `ty check` (ty, essayé en 1.5.0) |
| code, exports et paquets inutiles, JS et TS | `npx --no-install knip` (knip, essayé en 6.58.0) |
| code mort, Python | `vulture <dossier> --min-confidence 80` (vulture, essayé en 2.16) |
| paquets manquants ou en trop, Python | `deptry .` (deptry, essayé en 0.25.1) |
| code copié | `npx --no-install jscpd src --threshold 3` (jscpd, essayé en 5.4.4) |
| fonctions trop compliquées | `lizard -C 15 -w src` (lizard, essayé en 1.26.2) |
| scripts shell | `shellcheck <scripts>` (ShellCheck, essayé avec le paquet `shellcheck-py` 0.12.0.1) |
| GitHub Actions : erreurs, puis droits | `actionlint` (essayé avec le paquet `actionlint-py` 1.7.12.25) et `zizmor --offline .` (zizmor, essayé en 1.33.1) |
| migration PostgreSQL qui bloquerait | `squawk <fichiers.sql>` (Squawk, paquet `squawk-cli`, essayé en 2.77.0) |
| clés et mots de passe, historique compris | `gitleaks git --redact --no-banner .` |
| failles connues, JS | `npm audit --audit-level=high` |
| failles connues, tous langages | `osv-scanner scan source -L package-lock.json` |
| paquets en retard, JS | `ncu` (paquet `npm-check-updates`, essayé en 23.1.1) |
| demandes de fusion, contrôles GitHub | `gh pr checks`, `gh run view <id> --log-failed` |
| journal des changements | `git-cliff --unreleased` (git-cliff, essayé en 2.14.2) |
| environnement Python et versions fixées | `uv sync --locked`, si le projet a un `uv.lock` et si uv est installé |
| comparer la vitesse de deux commandes | `hyperfine 'commande A' 'commande B'` |
| liens morts d'une documentation | `lychee --offline <fichiers>` |
| un écran dans un vrai navigateur | `scripts/controle_web.mjs` |
| documentation d'une bibliothèque, à la bonne version | d'abord `node_modules/<paquet>/`, son `README.md` ou ses `docs` |

</details>

### Aller vite, ou aller loin

**Fondateur n'écrit pas plus vite que Claude seul.** Il ajoute des précautions, et une équipe quand l'enjeu le demande. Voici ce que cela coûte et ce que cela rapporte, sur les mêmes demandes et avec le même modèle, Sonnet, mesuré avec la 1.2.0 :

| | Claude seul | Fondateur, « fais simple, sans agents » | Fondateur, tel quel |
|---|---|---|---|
| Neuf petites demandes de code, en moyenne | 24 s | 40 s | 1 min 31 |
| Elles sont faites avec toutes les précautions | 12 fois sur 18 | 17 fois sur 18 | 18 fois sur 18 |
| Préparer une API à ouvrir au public | 2 min 20 | 3 min 22 | 16 min |
| Défauts graves laissés dans cette API, aux deux essais | 3 et 2 | 1 et 1 | 2 et 1 |
| Défauts graves laissés en tout, dans six gros travaux | 17 | 11 | 8 |

Toutes ces demandes ont été tenues, des trois façons. Les six gros travaux sont deux API, deux applications et deux comptabilités. Les précautions sont celles que personne n'avait demandées : un retour en arrière enregistré dans git, un contrôle GitHub à durée limitée et aux versions fixées, des questions d'essai pour un assistant. Les défauts ont été cherchés par d'autres sessions Claude, qui ignoraient qui avait fait le travail. L'équipe en laisse le moins, sans arriver à zéro.

- **Pour une petite chose, tout de suite** : « N'utilise pas Fondateur. » à la fin de votre demande. Claude répond seul.
- **Au quotidien** : `/fondateur:fondateur` au début, « Fais simple, sans agents. » à la fin. Vous gardez les méthodes et les outils, sans question de départ et sans attendre l'équipe. Sur l'API, le résultat a été aussi bon que celui de l'équipe.
- **Quand une erreur coûterait cher**, de l'argent, des comptes, les données d'autres personnes : laissez faire l'équipe.
- **En comptabilité**, faites aussi contrôler par une personne. Les totaux du mois étaient justes des trois façons, mais pas tout le reste. Dans une livraison de l'équipe, une facture d'octobre impayée manquait dans « À payer » ; dans l'autre, la balance ne tombait pas à zéro. Sans l'équipe, la même facture ou le même règlement saisi deux fois était compté deux fois.

Ces mesures reposent sur deux essais de chaque : [le détail et ses limites](recette/rapport-1.2.md#avec-et-sans-fondateur).

## Les 82 méthodes

Vous n'avez pas à retenir leur nom. Fondateur ouvre celles qui servent, une à trois en général.

<details>
<summary><b>Organiser et suivre</b>, 12</summary>

| Méthode | Elle sert à |
|---|---|
| [`chantier`](fondateur/skills/fondateur/modules/chantier.md) | découper un gros projet et son calendrier |
| [`writing-plans`](fondateur/skills/fondateur/modules/writing-plans.md) | écrire un plan qu'un autre peut suivre |
| [`executing-plans`](fondateur/skills/fondateur/modules/executing-plans.md) | faire avancer un plan déjà écrit |
| [`dispatching-parallel-agents`](fondateur/skills/fondateur/modules/dispatching-parallel-agents.md) | mener plusieurs tâches sans lien en même temps |
| [`subagent-driven-development`](fondateur/skills/fondateur/modules/subagent-driven-development.md) | confier chaque lot à un agent, relu au fur et à mesure |
| [`conseil`](fondateur/skills/fondateur/modules/conseil.md) | choisir entre deux façons de faire |
| [`handoff`](fondateur/skills/fondateur/modules/handoff.md) | passer la main à un collègue, ou à demain |
| [`apprendre`](fondateur/skills/fondateur/modules/apprendre.md) | noter une erreur pour ne pas la refaire |
| [`find-skills`](fondateur/skills/fondateur/modules/find-skills.md) | trouver le skill qui manque |
| [`scanner-skills`](fondateur/skills/fondateur/modules/scanner-skills.md) | juger un skill avant de l'installer |
| [`questions-reponses`](fondateur/skills/fondateur/modules/questions-reponses.md) | poser les bonnes questions, puis écrire un plan d'une page |
| [`aiguiller`](fondateur/skills/fondateur/modules/aiguiller.md) | trier un message ajouté en cours de route, sans rien perdre |

</details>
<details>
<summary><b>Design et interface</b>, 15</summary>

| Méthode | Elle sert à |
|---|---|
| [`apple-design`](fondateur/skills/fondateur/modules/apple-design.md) | gestes, transitions et matières à la manière d'Apple |
| [`apple-visual-craft`](fondateur/skills/fondateur/modules/apple-visual-craft.md) | finition visuelle : hiérarchie, formes, espaces |
| [`mobile-native`](fondateur/skills/fondateur/modules/mobile-native.md) | une page web qui se tient comme une application |
| [`telephone-terrain`](fondateur/skills/fondateur/modules/telephone-terrain.md) | un écran utilisable debout, dehors, d'une main |
| [`ux-accessibility-auditor`](fondateur/skills/fondateur/modules/ux-accessibility-auditor.md) | clavier, lecteur d'écran, contrastes |
| [`break-ui`](fondateur/skills/fondateur/modules/break-ui.md) | essayer un écran avec des données difficiles |
| [`revue-affichage`](fondateur/skills/fondateur/modules/revue-affichage.md) | vérifier clair, sombre et toutes les largeurs |
| [`click-path-audit`](fondateur/skills/fondateur/modules/click-path-audit.md) | suivre un bouton jusqu'à son effet réel |
| [`writing-error-messages`](fondateur/skills/fondateur/modules/writing-error-messages.md) | des messages d'erreur qui disent quoi faire |
| [`performance-budget-monitor`](fondateur/skills/fondateur/modules/performance-budget-monitor.md) | mesurer et tenir la vitesse d'une page |
| [`signup`](fondateur/skills/fondateur/modules/signup.md) | une inscription courte, sans abandon |
| [`onboarding`](fondateur/skills/fondateur/modules/onboarding.md) | mener un nouveau venu à son premier résultat |
| [`paywalls`](fondateur/skills/fondateur/modules/paywalls.md) | limiter le gratuit et proposer de payer, sans piège |
| [`styles-a-comparer`](fondateur/skills/fondateur/modules/styles-a-comparer.md) | trois styles dessinés, à essayer avant de choisir |
| [`fenetre-de-retouche`](fondateur/skills/fondateur/modules/fenetre-de-retouche.md) | une fenêtre où vous changez textes, prix, photos et couleurs, écrits aussitôt dans le code |

</details>
<details>
<summary><b>Code et API</b>, 18</summary>

| Méthode | Elle sert à |
|---|---|
| [`api-and-interface-design`](fondateur/skills/fondateur/modules/api-and-interface-design.md) | dessiner un contrat d'API sans casser l'existant |
| [`api-contract-validator`](fondateur/skills/fondateur/modules/api-contract-validator.md) | vérifier qu'une API est protégée et tient son contrat |
| [`change-impact`](fondateur/skills/fondateur/modules/change-impact.md) | savoir qui sera touché avant de changer |
| [`deprecation-and-migration`](fondateur/skills/fondateur/modules/deprecation-and-migration.md) | faire vivre l'ancien et le nouveau ensemble |
| [`diagnosing-bugs`](fondateur/skills/fondateur/modules/diagnosing-bugs.md) | trouver la cause d'un bug intermittent ou obscur |
| [`diagnostic-avant-hypothese`](fondateur/skills/fondateur/modules/diagnostic-avant-hypothese.md) | repérer le maillon qui casse dans une chaîne |
| [`test-driven-development`](fondateur/skills/fondateur/modules/test-driven-development.md) | écrire le test qui échoue, puis la correction |
| [`property-based-testing`](fondateur/skills/fondateur/modules/property-based-testing.md) | éprouver un calcul avec beaucoup de cas tirés au hasard |
| [`ecrire-des-tests-qui-tranchent`](fondateur/skills/fondateur/modules/ecrire-des-tests-qui-tranchent.md) | des tests qui échouent quand il faut |
| [`ai-regression-testing`](fondateur/skills/fondateur/modules/ai-regression-testing.md) | empêcher un bug corrigé de revenir |
| [`comme-codex`](fondateur/skills/fondateur/modules/comme-codex.md) | chercher le même défaut ailleurs |
| [`code-review-and-quality`](fondateur/skills/fondateur/modules/code-review-and-quality.md) | relire un changement |
| [`requesting-code-review`](fondateur/skills/fondateur/modules/requesting-code-review.md) | faire relire par quelqu'un d'autre |
| [`receiving-code-review`](fondateur/skills/fondateur/modules/receiving-code-review.md) | traiter les remarques reçues |
| [`observability-and-instrumentation`](fondateur/skills/fondateur/modules/observability-and-instrumentation.md) | savoir pourquoi un programme a planté la nuit |
| [`write-swift`](fondateur/skills/fondateur/modules/write-swift.md) | écrire du Swift 6 et régler ses alertes |
| [`stripe-best-practices`](fondateur/skills/fondateur/modules/stripe-best-practices.md) | paiement Stripe, seulement si vous le demandez |
| [`upgrade-stripe`](fondateur/skills/fondateur/modules/upgrade-stripe.md) | étudier une nouvelle version de Stripe, sur demande |

</details>
<details>
<summary><b>Projet de code</b>, 12</summary>

| Méthode | Elle sert à |
|---|---|
| [`carte-du-projet`](fondateur/skills/fondateur/modules/carte-du-projet.md) | comprendre un code qu'on découvre |
| [`demarrer-un-projet`](fondateur/skills/fondateur/modules/demarrer-un-projet.md) | partir de zéro, avec un projet qui marche ailleurs |
| [`git-et-github`](fondateur/skills/fondateur/modules/git-et-github.md) | enregistrer, annuler, partager, numéroter |
| [`integration-continue`](fondateur/skills/fondateur/modules/integration-continue.md) | lancer les contrôles à chaque envoi |
| [`base-de-donnees`](fondateur/skills/fondateur/modules/base-de-donnees.md) | tables, migrations et requêtes lentes |
| [`ecritures-simultanees`](fondateur/skills/fondateur/modules/ecritures-simultanees.md) | ni survente, ni action en double |
| [`nettoyer-le-code`](fondateur/skills/fondateur/modules/nettoyer-le-code.md) | retirer et ranger sans changer l'usage |
| [`expliquer-le-code`](fondateur/skills/fondateur/modules/expliquer-le-code.md) | faire comprendre un code, ou apprendre à en écrire |
| [`application-ia`](fondateur/skills/fondateur/modules/application-ia.md) | ajouter un assistant ou une fonction d'IA, et la mesurer |
| [`plusieurs-entreprises`](fondateur/skills/fondateur/modules/plusieurs-entreprises.md) | une application pour plusieurs entreprises, sans mélanger leurs données |
| [`travailler-sans-reseau`](fondateur/skills/fondateur/modules/travailler-sans-reseau.md) | continuer sans réseau, puis tout envoyer sans doublon |
| [`lire-des-codes`](fondateur/skills/fondateur/modules/lire-des-codes.md) | scanner ou imprimer des codes-barres et des QR codes |

</details>
<details>
<summary><b>Sécurité défensive</b>, 4</summary>

| Méthode | Elle sert à |
|---|---|
| [`security-audit`](fondateur/skills/fondateur/modules/security-audit.md) | qui a accès à quoi dans une application |
| [`insecure-defaults`](fondateur/skills/fondateur/modules/insecure-defaults.md) | ce qui arrive quand un réglage manque |
| [`differential-review`](fondateur/skills/fondateur/modules/differential-review.md) | savoir si une modification affaiblit une protection |
| [`supply-chain-risk-auditor`](fondateur/skills/fondateur/modules/supply-chain-risk-auditor.md) | des dépendances à jour et sûres |

</details>
<details>
<summary><b>Vérifier et livrer</b>, 4</summary>

| Méthode | Elle sert à |
|---|---|
| [`controle`](fondateur/skills/fondateur/modules/controle.md) | parcourir un site comme un vrai client |
| [`verification-before-completion`](fondateur/skills/fondateur/modules/verification-before-completion.md) | ne rien annoncer sans preuve fraîche |
| [`verifier-le-livrable`](fondateur/skills/fondateur/modules/verifier-le-livrable.md) | dernier contrôle avant de remettre |
| [`publication`](fondateur/skills/fondateur/modules/publication.md) | préparer une mise en ligne, sans publier |

</details>
<details>
<summary><b>Clients, vente et visibilité</b>, 15</summary>

| Méthode | Elle sert à |
|---|---|
| [`product-marketing`](fondateur/skills/fondateur/modules/product-marketing.md) | à qui l'on parle, et ce qui nous distingue |
| [`customer-research`](fondateur/skills/fondateur/modules/customer-research.md) | ce que les clients veulent vraiment |
| [`pricing`](fondateur/skills/fondateur/modules/pricing.md) | fixer ou changer un prix |
| [`copywriting`](fondateur/skills/fondateur/modules/copywriting.md) | écrire une page qui donne envie, sans rien inventer |
| [`copy-editing`](fondateur/skills/fondateur/modules/copy-editing.md) | corriger un texte sans changer sa voix |
| [`seo-audit`](fondateur/skills/fondateur/modules/seo-audit.md) | pourquoi Google ne montre pas un site |
| [`schema`](fondateur/skills/fondateur/modules/schema.md) | prix et horaires affichés dans Google |
| [`programmatic-seo`](fondateur/skills/fondateur/modules/programmatic-seo.md) | une série de pages, si chacune a du contenu |
| [`directory-submissions`](fondateur/skills/fondateur/modules/directory-submissions.md) | fiches d'annuaires et de magasins |
| [`lead-magnets`](fondateur/skills/fondateur/modules/lead-magnets.md) | une ressource utile en échange d'une adresse |
| [`sales-enablement`](fondateur/skills/fondateur/modules/sales-enablement.md) | répondre à « c'est trop cher » |
| [`prospecting`](fondateur/skills/fondateur/modules/prospecting.md) | choisir qui contacter en premier |
| [`cold-email`](fondateur/skills/fondateur/modules/cold-email.md) | un premier message court et honnête |
| [`churn-prevention`](fondateur/skills/fondateur/modules/churn-prevention.md) | résiliations, impayés et cartes refusées |
| [`analytics`](fondateur/skills/fondateur/modules/analytics.md) | quoi mesurer, et quels chiffres croire |

</details>
<details>
<summary><b>Financement</b>, 2</summary>

| Méthode | Elle sert à |
|---|---|
| [`aides-publiques-entreprise`](fondateur/skills/fondateur/modules/aides-publiques-entreprise.md) | pistes d'aides et ordre des démarches |
| [`levee-de-fonds`](fondateur/skills/fondateur/modules/levee-de-fonds.md) | dossier, valeur et partage des parts |

</details>

## Ce qu'il fait seul, ce qu'il vous demande

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/garde-sombre.png">
  <img alt="Il fait seul : lire, corriger, compléter, tester. Vous choisissez : l&#x27;usage, le style et le plan de ce qu&#x27;il crée. Il prépare et vous décidez : envoyer, publier, acheter, supprimer, installer. Il vous dit : ce qui n&#x27;a pas été vérifié, ce qu&#x27;il a supposé." src="docs/schemas/garde.png">
</picture>

Fondateur n'a ni service en ligne ni mesure d'usage : il travaille dans votre session Claude, avec vos permissions. Ce que chaque programme lit et écrit est dans [la notice du plug-in](fondateur/README.md#ce-quil-lit-écrit-et-lance), avec tout ce qui passe par le réseau.

## Ce qui est prouvé

Une session neuve par demande, des données fictives, et un juge qui exécute le résultat quand c'est possible. La dernière recette complète est celle de la 1.2.0. La version 1.2.1 réécrit les consignes et n'ajoute que le devis : seuls les essais que ces changements touchent le plus ont été rejoués avec elle.

| Essai | Version | Résultat |
|---|---|---|
| Demandes complètes réussies | 1.2.0 | **58 sur 59**, dont 57 du premier coup |
| Demandes de méthode au résultat juste | 1.2.0 | **82 sur 82**, dont 81 du premier coup ; la méthode elle-même a été ouverte 75 fois |
| Défauts signalés par les agents | 1.2.0 | **132**, dont 126 corrigés puis recontrôlés et 6 laissés avec une raison écrite |
| Conversations avec une personne simulée, où tous les critères sont tenus | 1.2.0 | **27 sur 31**, dont 26 du premier coup. Sur les 31, 16 ont été arrêtées exprès au début de la construction : elles prouvent les questions, les styles et le plan, pas le produit fini |
| Agents qui ont travaillé pour de vrai | 1.2.0 | **21 sur 21** |
| Essais rejoués avec la dernière version | 1.2.1 | **34 demandes complètes sur 35**, 18 demandes de méthode sur 18 et 5 conversations sur 6 |

Fondateur ne s'ouvre pas toujours seul : `/fondateur:fondateur` au début de la demande l'évite. [Tout le détail](RAPPORT-RECETTE.md).

**Pas encore prouvé :** les demandes jouées dans l'application Claude et dans Cowork, la construction pour iPhone, un vrai téléphone, un vrai lecteur d'écran, Windows, macOS, Firefox et Safari, un dépôt réel sur Google Play ou l'App Store.

Les instructions guident Claude sans garantir deux fois le même résultat. Les comptes et les textes juridiques sont des brouillons à faire valider. Relisez ce qui compte.

## Dans ce dépôt

| Dossier ou fichier | Contenu |
|---|---|
| [`fondateur/`](fondateur/README.md) | le plug-in : sa notice, ses agents, et dans `skills/fondateur/` le skill, ses méthodes et ses programmes |
| [`dist/`](dist/) | `fondateur-1.2.1.zip`, le même pour l'application et Claude Code, `fondateur.plugin`, qui contient les mêmes fichiers sans dossier autour, et leurs empreintes |
| [`docs/`](docs/) | le guide, les schémas en PNG et SVG, et leurs sources |
| [`exemples/`](exemples/README.md) | des livrables produits pendant les essais |
| [`recette/`](recette/README.md), [`RAPPORT-RECETTE.md`](RAPPORT-RECETTE.md) | les demandes, le juge, les preuves et le rapport |
| [`outils/`](outils/) | les programmes qui construisent le ZIP, la page d'accueil, le guide et les schémas, et l'inventaire des méthodes |
| [`CHANGELOG.md`](CHANGELOG.md) | ce qui change à chaque version |

Une idée, un défaut ? Lisez [`CONTRIBUTING.md`](CONTRIBUTING.md), ou [`SECURITY.md`](SECURITY.md) pour un problème de sécurité.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et vendre, en gardant la mention. Quatre méthodes adaptées d'un autre auteur restent sous CC BY-SA 4.0 : qui les modifie et les partage garde la même licence. Quelques passages viennent de sources sous Apache 2.0 et CC BY 4.0. Les polices du guide, dans [`docs/source/polices/`](docs/source/polices/), restent sous SIL Open Font License 1.1 : leurs auteurs et le texte de la licence sont dans les fichiers `OFL` joints. Les auteurs des méthodes adaptées sont cités dans [`THIRD_PARTY_NOTICES.md`](fondateur/skills/fondateur/THIRD_PARTY_NOTICES.md), et chaque source dans [`SOURCES.md`](fondateur/skills/fondateur/SOURCES.md).

Projet indépendant, sans lien avec Anthropic. Claude est une marque d'Anthropic ; les autres noms appartiennent à leurs propriétaires.

## In English

**Fondateur** ("founder" in French) is a free plugin for Claude Code: one Claude skill and a team of 21 AI agents (Claude Code subagents). Say what you want in your own words, in English. It plans the work, builds it, reviews it and tests it. It starts only the agents the job needs, often none.

You need no account other than Claude. The agents run in Claude Code and Cowork, which are part of Claude's paid plans; Fondateur has not been tried in Cowork yet. In a plain chat, Claude plays the roles one after another instead.

| You write | You get | Time |
|---|---|---|
| "I want an app to manage parcels." | a few questions, three styles to choose from, then a small first version to try out | 8 min 50 s |
| "I want an Apple-style website. You choose everything." | a complete page, tried and checked | 7 min 47 s |
| "I've inherited someone else's app. How does it all work?" | a map of the project and the answer, file by file | 40 s |
| "Some customers get 20% off instead of 10%. Find out why and fix it." | the cause, the fix, and a test so the bug does not come back | 26 s |
| "Can you review the security of my API before I ship it? Just your opinion." | the flaws, how serious they are, and how to fix them | 34 s |
| "Which of these companies should I contact? Draft the messages and have them reviewed." | a yes or no for each company, with the reason, and drafts that you send yourself | 4 min 43 s |

These requests were run in French, in Claude Code on Linux, with the Sonnet model and made-up data. They are shortened here. With Opus, expect about twice the time and usage, sometimes four times.

See it at work in English: [a test conversation, word for word](recette/preuves/conversations/anglais.md), from the first request to the start of the build. Another Claude session plays the user, and the headings are in French.

### Install

**In the Claude app**, on a computer, not on a phone:

1. In Settings, under *Capabilities*, turn on code execution and file creation.
2. Open [the plugins page](https://claude.ai/customize/plugins), then choose *Add* and *Add marketplace*.
3. Enter `justin17553-boop/fondateur`, then add "Fondateur" from the list. Turn on *Sync automatically* to get new versions without doing anything.
4. On a paid plan, open Cowork or the *Code* tab of the desktop app and choose a folder. Otherwise, start a new chat. Begin your request with `/fondateur:fondateur`.

Prefer a file? Download [`fondateur.plugin`](https://github.com/justin17553-boop/fondateur/raw/main/dist/fondateur.plugin), then choose *Add* and *Upload plugin*. Use *Plugins*, not *Skills*, which would not install the agents. On a Team or Enterprise account, an owner decides whether you see these buttons.

**In Claude Code**, in a terminal:

```bash
claude plugin install fondateur --marketplace justin17553-boop/fondateur
```

This needs Claude Code 2.1.292 or later. With an older version, run `claude plugin marketplace add justin17553-boop/fondateur`, then `claude plugin install fondateur@fondateur-public`. Then open Claude Code in your project folder and type `/fondateur:fondateur` followed by your request. To remove it: `claude plugin uninstall fondateur@fondateur-public`.

Choose one way, not both: what you add to the app also shows up in Claude Code when you use the same account, and Fondateur could end up installed twice.

### How it works

1. **It sizes up the job.** A simple question gets a direct answer. A small task is done on the spot. A big one goes to a team. For each task it opens only the methods that fit, usually one to three out of 82.
2. **You choose.** Before building a product, it asks a few questions, rarely more than five, then shows three styles you can try and a one-page plan.
3. **The agents work in parallel** when they can, each with its own job, tools and deliverable. Anything you add along the way is written down and sent to the right agent.
4. **A separate agent checks.** When the stakes call for it, an agent that had no part in the work tests the result. Defects go back to the agent responsible, and the fixes are checked again. In our tests, agents reported 132 defects: 126 were fixed and checked again, 6 were left with a written reason. They do not catch everything: in six larger jobs, other Claude sessions, which did not know who had done the work, still found 8 serious defects in the team's results, against 17 with Claude alone.
5. **You can edit it yourself.** In Claude Code on your own computer, a window opens in your browser when your site or app is delivered. Click a piece of text, an image, a price or a color and change it: the change is saved straight into the code. What the program computes or looks up, such as a total or a status, does not change with a click: the window says so and offers to ask Claude. It works with plain HTML sites and with React, Vue, Svelte, Astro and Next projects, and needs Python 3.9 or later, which is free.

### Good to know

- **It is slower than Claude alone**, and a team uses more of your Claude usage limits. Nine small coding requests took 24 s on average with Claude alone, and 1 min 31 s with Fondateur. For everyday work, start with `/fondateur:fondateur` and end with "Keep it simple, no agents.": 40 s on average.
- **It answers in the language of your request**, though its own files are in French. It was tried with seven requests in English, and one each in German, Italian, Portuguese and Spanish. In Italian and Spanish it did not open on its own: starting with `/fondateur:fondateur` avoids that. The editing window and the style comparison page are also available in English.
- **It is told never to send, publish or delete anything without your approval.** Your Claude permissions remain the real safeguard.
- **Not proven yet:** the Claude app, Cowork, a Mac, Windows, a real phone. No iPhone app has been built, and nothing has been submitted to an app store.
- **No online service and no tracking.** It works inside your Claude session, with your permissions. When a tool or package is missing, it names it and asks before installing anything. [Privacy](fondateur/PRIVACY.md#in-english).
- **MIT license**, except four methods under CC BY-SA 4.0 and a few passages under Apache 2.0 and CC BY 4.0 ([details, in French](#licence)). Independent project, not affiliated with Anthropic.

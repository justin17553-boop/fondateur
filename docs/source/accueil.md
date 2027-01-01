{{image bandeau Fondateur : un seul skill pour Claude, une équipe entière au travail.}}

# Fondateur : un seul skill Claude, toute une équipe d'agents IA

*In English: one Claude skill and a team of {{nombre agents}} AI agents for apps, websites, code, design and documents. This page is in French, but Fondateur answers in English. [Read the English part](#in-english).*

**Un plug-in pour Claude, en français, pour créer une application, un site web, du code, un design ou des textes, et pour préparer votre comptabilité.**

Vous dites à Claude ce que vous voulez obtenir, avec vos mots. Pour créer un produit, Fondateur vous pose les bonnes questions, vous montre trois styles à essayer et un plan d'une page. Puis il choisit les méthodes et met les bons agents au travail. Quand l'enjeu le demande, un agent qui n'a rien produit contrôle le résultat. Vous le recevez avec ce qui a été vérifié, et ce qui ne l'a pas été.

- **{{nombre methodes}} méthodes**, dont {{nombre code}} pour le code
- **{{nombre agents}} agents**, chacun avec un métier, des droits et un livrable
- **{{nombre scripts}} programmes**, la plupart pour contrôler au lieu de croire
- **une fenêtre de retouche** : vous changez vous-même un texte, un prix, une photo ou une couleur, et c'est écrit dans le code
- **gratuit**, sans autre compte que Claude. Pour que les agents travaillent, il faut Claude Code ou Cowork, donc une offre payante de Claude ; ailleurs, Claude tient les rôles l'un après l'autre

[**Le guide illustré, en PDF**](docs/guide-fondateur.pdf) · [Installer](#installer) · [Créer une application](#créer-une-application) · [Retoucher soi-même](#changez-vous-même-les-textes-les-images-et-les-couleurs) · [Comment ça marche](#comment-ça-marche) · [Pour coder](#pour-coder) · [Ce qui est prouvé](#ce-qui-est-prouvé) · [In English](#in-english)

## Ce que vous pouvez lui demander

{{demandes-md}}

Ces demandes ont été jouées dans Claude Code, sous Linux, sur des données fictives. Aucune ne l'a encore été dans l'application Claude ni dans Cowork : le résultat et la durée peuvent y être différents. Elles sont abrégées ici ; les durées ont été mesurées avec le modèle Sonnet, celle des colis jusqu'à la première version à essayer. Avec Opus, comptez environ deux fois plus de temps et de quota, parfois quatre. Le détail est dans le [rapport des essais](RAPPORT-RECETTE.md).

## Installer

Vous n'avez jamais ouvert de terminal, la fenêtre où l'on tape des commandes ? Suivez [Application Claude](#application-claude). Ce que vous y ajoutez est repris dans l'onglet *Code*, avec le même compte. Choisissez une seule des deux façons : sinon Fondateur peut être installé deux fois.

### Application Claude

Sur un ordinateur, dans l'application ou sur le site de Claude, pas sur un téléphone.

1. Dans les réglages, rubrique *Capabilities*, autorisez l'exécution de code et la création de fichiers.
2. Ouvrez [la page des plug-ins](https://claude.ai/customize/plugins), puis *Add* et *Add marketplace*.
3. Écrivez `{{depot}}`, puis ajoutez « Fondateur » dans la liste. Pour recevoir les nouvelles versions sans rien faire, activez *Sync automatically* ; sinon, choisissez *Check for updates* de temps en temps.
4. Avec une offre payante, ouvrez Cowork ou l'onglet *Code* dans l'application de votre ordinateur, et choisissez un dossier de travail. Sinon, ouvrez une nouvelle conversation. Commencez votre demande par `/fondateur:fondateur` : sans ce nom, Fondateur ne s'ouvre pas toujours.

Vous préférez un fichier ? Téléchargez [`fondateur.plugin`](https://github.com/{{depot}}/raw/main/dist/fondateur.plugin), puis choisissez *Add* et *Upload plugin*. Pour changer de version, retirez d'abord l'ancienne par son menu, *Remove*. Passez par *Plugins*, pas par *Skills*, qui n'installerait pas les agents. Avec un compte Team ou Enterprise, ces boutons dépendent d'un propriétaire du compte.

Cowork et l'onglet *Code* peuvent lancer les agents ; la fenêtre de retouche, elle, demande l'onglet *Code*. Une conversation simple ne lance généralement pas les agents : Fondateur tient alors les rôles lui-même, l'un après l'autre, et annonce un auto-contrôle.

### Claude Code

Claude Code et Cowork font partie des offres payantes de Claude. Dans un terminal :

```bash
claude plugin install fondateur --marketplace {{depot}}
```

Cette commande demande Claude Code 2.1.292 ou plus récent. Avec une version plus ancienne, lancez ces deux-là, l'une après l'autre :

```bash
claude plugin marketplace add {{depot}}
```

```bash
claude plugin install fondateur@fondateur-public
```

Ouvrez ensuite Claude Code dans un dossier de travail et tapez `/fondateur:fondateur`, sans rien d'autre. Il regarde le dossier et vous propose trois demandes prêtes à copier. Après, écrivez normalement.

Pour mettre à jour : `claude plugin marketplace update fondateur-public`, puis `claude plugin update fondateur@fondateur-public`, et relancez Claude Code. Pour le retirer : `claude plugin uninstall fondateur@fondateur-public`.

**Sans réseau, avec le ZIP**, sur Mac ou Linux : téléchargez [`fondateur-{{version}}.zip`](https://github.com/{{depot}}/raw/main/dist/fondateur-{{version}}.zip), puis, depuis le dossier qui le contient :

```bash
mkdir -p ~/.claude/skills && unzip fondateur-{{version}}.zip -d ~/.claude/skills
```

Si une version plus ancienne est déjà dans `~/.claude/skills/fondateur`, retirez d'abord ce dossier. On peut aussi installer Fondateur pour un seul projet, ou l'essayer sans l'installer : [les autres façons](fondateur/README.md#installation).

## Créer une application

« Je voudrais faire une application pour la gestion de colis. » Fondateur ne se jette pas sur le code. Il pose quelques questions, rarement plus de cinq, vous montre trois styles à essayer, puis l'équipe construit une première version sans revenir demander.

{{image creation Quatre moments d'une conversation de nos essais : Fondateur demande de quoi on parle, pour qui, ce qui coince et par quoi commencer ; trois designers et le chef de produit travaillent ensemble ; la personne choisit un style parmi trois ; elle essaie la première version pendant que deux contrôleurs la vérifient.}}

- **Vous préférez le code d'abord, ou seulement le plan ?** C'est l'une des questions.
- **Vous ne voulez rien choisir ?** Finissez votre demande par « Choisis tout toi-même. » Il ne demande rien, construit, et vous dit ce qu'il a décidé. C'est aussi la phrase à écrire quand personne ne pourra répondre : `claude -p`, tâche programmée. Avec `claude -p`, pour une grosse demande en équipe, ajoutez `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` devant la commande : sinon, Claude Code arrête les agents encore au travail dix minutes après sa dernière réponse.
- **Une petite chose**, un compteur, une affiche, une correction, se fait sans question.

La première version est petite et vraie : un seul parcours, sur un seul appareil. Le partage entre collègues, les comptes, la mise en ligne viennent ensuite, étape par étape, quand vous le dites. Pour continuer un autre jour, rouvrez le même dossier et écrivez « reprends ».

![L'application livrée, sur un téléphone simulé : on tape « martin », la fiche de Julie Martin montre la case B3 en grand, puis un écran vert confirme la remise.](exemples/apercus/gestion-de-colis.png)

Voici ce qui en est sorti, {{instant colis-complet livraison}} après la première phrase : on tape un nom, la case s'affiche, on remet le colis. L'application s'ouvre d'un double-clic sur un ordinateur ; les écrans ci-dessus sont ceux d'un téléphone simulé, et sur iPhone un fichier ouvert ainsi ne marche souvent pas. Elle est dans [`exemples/gestion-de-colis/`](exemples/gestion-de-colis/), avec le plan, les trois maquettes et les notes de l'équipe. La conversation entière, mot pour mot : [la gestion de colis](recette/preuves/conversations/colis-complet.md).

### Vous avez oublié quelque chose ? Écrivez-le

Envoyez-le, même pendant que les agents travaillent. Fondateur lit chaque message, donne un numéro à chaque demande et la transmet à ceux qu'elle concerne : ils continuent, personne ne recommence. Pendant que des agents travaillent, un long message part chez l'**aiguilleur**, un agent dont c'est le seul métier. Tant qu'une demande n'a pas de suite, le travail n'est pas déclaré fini. Après la livraison, un prix, une adresse ou une phrase se changent en un message : il le fait et le vérifie lui-même, sans relancer l'équipe.

{{image tri Quatre messages envoyés en cours de route, et celui à qui chacun va : la palette Apple aux trois designers, le scan au chef de produit et aux designers, les références par entreprise au plan puis au développeur, une question à la personne tout de suite.}}

### Changez vous-même les textes, les images et les couleurs

Dans Claude Code sur votre ordinateur, onglet *Code* compris, une fenêtre s'ouvre à la livraison dans votre navigateur, avec votre site ou votre application dedans ; ailleurs, voyez le tableau plus bas. Touchez un titre, un prix, une photo ou une couleur, changez : c'est écrit aussitôt dans le code. Changez le nom du site, ou remplissez un numéro de téléphone « à compléter », à un seul endroit : elle propose de le mettre partout. Tant que la fenêtre est ouverte, « Annuler » défait vos changements un par un. Quand vous la fermez, tout est gardé ; pour revenir en arrière plus tard, demandez-le à Claude. Pour le reste, écrivez-le dans la fenêtre : Claude le fait pendant que vous continuez. Pour la rouvrir un autre jour, écrivez dans le même dossier : « /fondateur:fondateur ouvre la fenêtre de retouche ». Un site déjà en ligne ne change pas tout seul : demandez ensuite à Claude de préparer sa mise à jour.

![La fenêtre de retouche, pendant une conversation de nos essais : à gauche le site d'un salon de coiffure, à droite le texte, la couleur et la taille du titre touché, en bas un champ pour écrire à Claude.](docs/source/captures/fenetre.png)

| Vous utilisez | Ce qui se passe |
|---|---|
| Claude Code sur votre ordinateur : onglet *Code* de l'application, terminal, VS Code | la fenêtre s'ouvre seule, avec un site simple ou un projet React, Vue, Svelte, Astro ou Next. Elle demande Python 3.9 ou plus, un programme gratuit : s'il manque, Fondateur vous le dit, et fait en attendant les changements que vous lui dictez. Elle a été essayée sous Linux, pas encore sur un Mac ni sous Windows. Elle reste sur votre machine ; ce que vous y changez ou demandez va à Claude. N'y ouvrez pas un projet reçu d'un inconnu : elle exécute le code de ses pages |
| Claude Code dans le cloud, Cowork, une conversation simple, un téléphone | pour un site simple, vous recevez une page à emporter : vous changez, « Terminer », « Copier pour Claude », vous collez dans la conversation, et c'est alors que Claude l'écrit dans le code. Elle n'a pas encore été essayée sur un vrai téléphone, ni dans l'application Claude. Si elle ne s'ouvre pas, ou pour les autres projets, dictez-lui vos changements |

### Chaque agent a le modèle qu'il lui faut

Sonnet, Opus et Fable sont des modèles de Claude, du moins cher au plus cher. Dans Claude Code, Fondateur règle tout seul celui de chaque agent : **Sonnet** pour trier vos messages, tester, relire, chercher et rédiger, **celui de votre conversation, Opus au plus**, pour concevoir, coder, compter et contrôler en dernier. Vous pouvez dire « Économise » ou « Qualité maximale ». **Fable** ne sert que si vous l'écrivez : il coûte deux fois le prix d'Opus, et peut être facturé en plus de l'abonnement. Votre choix vaut pour le projet en cours : il est noté dans son dossier `.fondateur/`, et pour un autre projet, redites-le. Dans Cowork, ce réglage n'a pas été vérifié ; une conversation simple n'a que le modèle que vous avez choisi. [Les règles complètes](fondateur/skills/fondateur/references/modeles.md).

## Comment ça marche

{{image ensemble Vous écrivez une demande. Fondateur la comprend, vous fait choisir s'il s'agit de créer un produit, retient un parcours et des méthodes, fait travailler les agents, fait vérifier, puis livre. Un défaut trouvé repart à celui qui l'a produit.}}

### La plus petite équipe qui suffit

Une équipe va plus loin, mais elle prend plus de temps et consomme davantage de votre quota. Fondateur choisit donc la taille avant de commencer. Vous pouvez aussi l'imposer : commencez par `/fondateur:fondateur`, et finissez par « fais-le en équipe » ou « fais simple, sans agents ». Devant une alerte de sécurité, « fais contre-vérifier chaque constat » ajoute un second avis.

{{image taille Quatre tailles de travail, avec un exemple mesuré pour chacune : question, directe, accompagnée, équipe.}}

### Vingt et un agents, trois fonctions

Votre conversation tient le rôle de PDG : elle lit chacun de vos messages, comprend, choisit, confie, tranche et conclut. Les agents proposent, réalisent ou contrôlent.

{{image equipe Les vingt et un agents rangés par fonction : cinq cadrent et proposent, sept réalisent, neuf contrôlent.}}

### Un défaut ne se perd pas

Voici une vraie session de nos essais. Le contrôleur recalcule de son côté, trouve l'erreur, et la renvoie avec la preuve à celui qui l'a faite.

{{image defaut Déroulé réel : le vérificateur trouve un total faux, le PDG transmet, le développeur corrige, le vérificateur rejoue le contrôle.}}

### Web, Google Play, App Store : toute l'équipe

« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. Choisis tout toi-même. » Voici cette session, à l'échelle du temps. Les barres viennent de la transcription.

{{image session Chronologie d'une session réelle : un développeur, le designer et le chef de produit commencent ensemble, puis deux autres développeurs, puis quatre contrôleurs et le juriste, avec des allers-retours, le déployeur et le vérificateur.}}

![Le site d'une maraîchère fictive, l'écran de commande sur téléphone et sa page de gestion.](exemples/apercus/application.png)

Le site, l'écran de commande et la page de gestion, photographiés en les utilisant. Tout est fictif, et rien n'est publié. Le travail complet, notes de l'équipe comprises, est dans [`exemples/application-complete/`](exemples/application-complete/).

## Pour coder

{{image code Six moments d'un projet de code, avec les méthodes et les outils de chacun : démarrer, construire, réparer, contrôler, faire évoluer, livrer.}}

`projet.py` fait en une commande ce qu'on fait d'habitude à la main. Fondateur le lance au bon moment. Vous pouvez aussi le lancer vous-même, depuis votre projet : `python3 <copie de ce dépôt>/fondateur/skills/fondateur/scripts/projet.py carte`. Il demande Python 3.9 ou plus, et n'installe rien.

| Commande | Ce qu'elle donne |
|---|---|
| `projet.py carte` | la pile, les commandes, les entrées, les routes, les fichiers dont les autres dépendent, les manques |
| `projet.py impact <fichier>` | qui dépend de ce fichier, et quels tests rejouer |
| `projet.py controle` | tests, types, style, clés oubliées de formats connus, liens et GitHub Actions, en même temps, dans un seul tableau. Un mot de passe écrit dans le code n'est cherché que si gitleaks est installé |
| `projet.py outils` | les outils déjà présents sur la machine, et ce qui manque |

Avant de toucher au fichier des prix d'un petit projet de location de vélos, par exemple :

```text
{{sortie impact}}
```

Quand un outil manque, Fondateur ne le télécharge pas. Il vous dit son nom, la version essayée et à quoi il sert, puis demande si vous voulez l'installer ; sans votre accord, il fait sans et le dit. Un plan que vous avez accepté vaut accord pour ce qu'il nomme. Les commandes du tableau sont [rejouées telles quelles](recette/preuves/outils-essayes.txt) sur un projet à défauts plantés, et chacune y retrouve le sien. Mises en garde et replis : [la fiche complète](fondateur/skills/fondateur/references/outils-code.md).

« Lesquels me feraient gagner du temps ? Essaie-les et dis-moi ce qu'ils trouvent. Tu peux les télécharger. » Sur un petit projet où dix défauts étaient cachés, la réponse arrive en {{duree outils}} : {{mesure outils_joues}} outils téléchargés et joués sur une copie, {{mesure outils_trouves}} défauts retrouvés sur dix. Et un danger que personne n'avait prévu : lancé sans dossier d'arrivée, le script de sauvegarde peut effacer bien autre chose que des sauvegardes.

{{liste-outils}}

### Aller vite, ou aller loin

**Fondateur n'écrit pas plus vite que Claude seul.** Il ajoute des précautions, et une équipe quand l'enjeu le demande. Voici ce que cela coûte et ce que cela rapporte, sur les mêmes demandes et avec le même modèle, Sonnet, mesuré avec la 1.2.0 :

{{vitesse-md}}

Toutes ces demandes ont été tenues, des trois façons. Les six gros travaux sont deux API, deux applications et deux comptabilités. Les précautions sont celles que personne n'avait demandées : un retour en arrière enregistré dans git, un contrôle GitHub à durée limitée et aux versions fixées, des questions d'essai pour un assistant. Les défauts ont été cherchés par d'autres sessions Claude, qui ignoraient qui avait fait le travail. L'équipe en laisse le moins, sans arriver à zéro.

- **Pour une petite chose, tout de suite** : « N'utilise pas Fondateur. » à la fin de votre demande. Claude répond seul.
- **Au quotidien** : `/fondateur:fondateur` au début, « Fais simple, sans agents. » à la fin. Vous gardez les méthodes et les outils, sans question de départ et sans attendre l'équipe. Sur l'API, le résultat a été aussi bon que celui de l'équipe.
- **Quand une erreur coûterait cher**, de l'argent, des comptes, les données d'autres personnes : laissez faire l'équipe.
- **En comptabilité**, faites aussi contrôler par une personne. Les totaux du mois étaient justes des trois façons, mais pas tout le reste. Dans une livraison de l'équipe, une facture d'octobre impayée manquait dans « À payer » ; dans l'autre, la balance ne tombait pas à zéro. Sans l'équipe, la même facture ou le même règlement saisi deux fois était compté deux fois.

Ces mesures reposent sur deux essais de chaque : [le détail et ses limites](recette/rapport-1.2.md#avec-et-sans-fondateur).

## Les {{nombre methodes}} méthodes

Vous n'avez pas à retenir leur nom. Fondateur ouvre celles qui servent, une à trois en général.

{{liste-methodes}}

## Ce qu'il fait seul, ce qu'il vous demande

{{image garde Il fait seul : lire, corriger, compléter, tester. Vous choisissez : l'usage, le style et le plan de ce qu'il crée. Il prépare et vous décidez : envoyer, publier, acheter, supprimer, installer. Il vous dit : ce qui n'a pas été vérifié, ce qu'il a supposé.}}

Fondateur n'a ni service en ligne ni mesure d'usage : il travaille dans votre session Claude, avec vos permissions. Ce que chaque programme lit et écrit est dans [la notice du plug-in](fondateur/README.md#ce-quil-lit-écrit-et-lance), avec tout ce qui passe par le réseau.

## Ce qui est prouvé

Une session neuve par demande, des données fictives, et un juge qui exécute le résultat quand c'est possible. La dernière recette complète est celle de la 1.2.0. La version {{version}} réécrit les consignes et n'ajoute que le devis : seuls les essais que ces changements touchent le plus ont été rejoués avec elle.

| Essai | Version | Résultat |
|---|---|---|
| Demandes complètes réussies | 1.2.0 | **{{total ok}} sur {{total n}}**, dont {{total ok1}} du premier coup |
| Demandes de méthode au résultat juste | 1.2.0 | **{{total justes}} sur {{total methodes}}**, dont {{total justes1}} du premier coup ; la méthode elle-même a été ouverte {{total lus1}} fois |
| Défauts signalés par les agents | 1.2.0 | **{{total defauts_total}}**, dont {{total defauts_corriges}} corrigés puis recontrôlés et {{total defauts_tranches}} laissés avec une raison écrite |
| Conversations avec une personne simulée, où tous les critères sont tenus | 1.2.0 | **{{total conv_ok}} sur {{total conv}}**, dont {{total conv_ok1}} du premier coup. Sur les {{total conv}}, {{total conv_arretees}} ont été arrêtées exprès au début de la construction : elles prouvent les questions, les styles et le plan, pas le produit fini |
| Agents qui ont travaillé pour de vrai | 1.2.0 | **{{total agents_vus}} sur {{nombre agents}}** |
| Essais rejoués avec la dernière version | {{version}} | **{{correctif ok}} demandes complètes sur {{correctif n}}**, {{correctif justes}} demandes de méthode sur {{correctif met}} et {{correctif conv_ok}} conversations sur {{correctif conv}} |

Fondateur ne s'ouvre pas toujours seul : `/fondateur:fondateur` au début de la demande l'évite. [Tout le détail](RAPPORT-RECETTE.md).

**Pas encore prouvé :** les demandes jouées dans l'application Claude et dans Cowork, la construction pour iPhone, un vrai téléphone, un vrai lecteur d'écran, Windows, macOS, Firefox et Safari, un dépôt réel sur Google Play ou l'App Store.

Les instructions guident Claude sans garantir deux fois le même résultat. Les comptes et les textes juridiques sont des brouillons à faire valider. Relisez ce qui compte.

## Dans ce dépôt

| Dossier ou fichier | Contenu |
|---|---|
| [`fondateur/`](fondateur/README.md) | le plug-in : sa notice, ses agents, et dans `skills/fondateur/` le skill, ses méthodes et ses programmes |
| [`dist/`](dist/) | `fondateur-{{version}}.zip`, le même pour l'application et Claude Code, `fondateur.plugin`, qui contient les mêmes fichiers sans dossier autour, et leurs empreintes |
| [`docs/`](docs/) | le guide, les schémas en PNG et SVG, et leurs sources |
| [`exemples/`](exemples/README.md) | des livrables produits pendant les essais |
| [`recette/`](recette/README.md), [`RAPPORT-RECETTE.md`](RAPPORT-RECETTE.md) | les demandes, le juge, les preuves et le rapport |
| [`outils/`](outils/) | les programmes qui construisent le ZIP, la page d'accueil, le guide et les schémas, et l'inventaire des méthodes |
| [`CHANGELOG.md`](CHANGELOG.md) | ce qui change à chaque version |

Une idée, un défaut ? Lisez [`CONTRIBUTING.md`](CONTRIBUTING.md), ou [`SECURITY.md`](SECURITY.md) pour un problème de sécurité.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et vendre, en gardant la mention. Quatre méthodes adaptées d'un autre auteur restent sous CC BY-SA 4.0 : qui les modifie et les partage garde la même licence. Quelques passages viennent de sources sous Apache 2.0 et CC BY 4.0. Les polices du guide, dans [`docs/source/polices/`](docs/source/polices/), restent sous SIL Open Font License 1.1 : leurs auteurs et le texte de la licence sont dans les fichiers `OFL` joints. Les auteurs des méthodes adaptées sont cités dans [`THIRD_PARTY_NOTICES.md`](fondateur/skills/fondateur/THIRD_PARTY_NOTICES.md), et chaque source dans [`SOURCES.md`](fondateur/skills/fondateur/SOURCES.md).

Projet indépendant, sans lien avec Anthropic. Claude est une marque d'Anthropic ; les autres noms appartiennent à leurs propriétaires.

## In English

**Fondateur** ("founder" in French) is a free plugin for Claude Code: one Claude skill and a team of {{nombre agents}} AI agents (Claude Code subagents). Say what you want in your own words, in English. It plans the work, builds it, reviews it and tests it. It starts only the agents the job needs, often none.

You need no account other than Claude. The agents run in Claude Code and Cowork, which are part of Claude's paid plans; Fondateur has not been tried in Cowork yet. In a plain chat, Claude plays the roles one after another instead.

| You write | You get | Time |
|---|---|---|
| "I want an app to manage parcels." | a few questions, three styles to choose from, then a small first version to try out | {{mesuree-en conversation colis-complet}} |
| "I want an Apple-style website. You choose everything." | a complete page, tried and checked | {{mesuree-en site}} |
| "I've inherited someone else's app. How does it all work?" | a map of the project and the answer, file by file | {{mesuree-en carte-du-projet}} |
| "Some customers get 20% off instead of 10%. Find out why and fix it." | the cause, the fix, and a test so the bug does not come back | {{mesuree-en diagnostic}} |
| "Can you review the security of my API before I ship it? Just your opinion." | the flaws, how serious they are, and how to fix them | {{mesuree-en securite}} |
| "Which of these companies should I contact? Draft the messages and have them reviewed." | a yes or no for each company, with the reason, and drafts that you send yourself | {{mesuree-en prospection-complete}} |

These requests were run in French, in Claude Code on Linux, with the Sonnet model and made-up data. They are shortened here. With Opus, expect about twice the time and usage, sometimes four times.

See it at work in English: [a test conversation, word for word](recette/preuves/conversations/anglais.md), from the first request to the start of the build. Another Claude session plays the user, and the headings are in French.

### Install

**In the Claude app**, on a computer, not on a phone:

1. In Settings, under *Capabilities*, turn on code execution and file creation.
2. Open [the plugins page](https://claude.ai/customize/plugins), then choose *Add* and *Add marketplace*.
3. Enter `{{depot}}`, then add "Fondateur" from the list. Turn on *Sync automatically* to get new versions without doing anything.
4. On a paid plan, open Cowork or the *Code* tab of the desktop app and choose a folder. Otherwise, start a new chat. Begin your request with `/fondateur:fondateur`.

Prefer a file? Download [`fondateur.plugin`](https://github.com/{{depot}}/raw/main/dist/fondateur.plugin), then choose *Add* and *Upload plugin*. Use *Plugins*, not *Skills*, which would not install the agents. On a Team or Enterprise account, an owner decides whether you see these buttons.

**In Claude Code**, in a terminal:

```bash
claude plugin install fondateur --marketplace {{depot}}
```

This needs Claude Code 2.1.292 or later. With an older version, run `claude plugin marketplace add {{depot}}`, then `claude plugin install fondateur@fondateur-public`. Then open Claude Code in your project folder and type `/fondateur:fondateur` followed by your request. To remove it: `claude plugin uninstall fondateur@fondateur-public`.

Choose one way, not both: what you add to the app also shows up in Claude Code when you use the same account, and Fondateur could end up installed twice.

### How it works

1. **It sizes up the job.** A simple question gets a direct answer. A small task is done on the spot. A big one goes to a team. For each task it opens only the methods that fit, usually one to three out of {{nombre methodes}}.
2. **You choose.** Before building a product, it asks a few questions, rarely more than five, then shows three styles you can try and a one-page plan.
3. **The agents work in parallel** when they can, each with its own job, tools and deliverable. Anything you add along the way is written down and sent to the right agent.
4. **A separate agent checks.** When the stakes call for it, an agent that had no part in the work tests the result. Defects go back to the agent responsible, and the fixes are checked again. In our tests, agents reported {{total defauts_total}} defects: {{total defauts_corriges}} were fixed and checked again, {{total defauts_tranches}} were left with a written reason. They do not catch everything: in six larger jobs, other Claude sessions, which did not know who had done the work, still found {{graves equipe}} serious defects in the team's results, against {{graves seul}} with Claude alone.
5. **You can edit it yourself.** In Claude Code on your own computer, a window opens in your browser when your site or app is delivered. Click a piece of text, an image, a price or a color and change it: the change is saved straight into the code. What the program computes or looks up, such as a total or a status, does not change with a click: the window says so and offers to ask Claude. It works with plain HTML sites and with React, Vue, Svelte, Astro and Next projects, and needs Python 3.9 or later, which is free.

### Good to know

- **It is slower than Claude alone**, and a team uses more of your Claude usage limits. Nine small coding requests took {{moyenne-en seul}} on average with Claude alone, and {{moyenne-en défaut}} with Fondateur. For everyday work, start with `/fondateur:fondateur` and end with "Keep it simple, no agents.": {{moyenne-en rapide}} on average.
- **It answers in the language of your request**, though its own files are in French. It was tried with seven requests in English, and one each in German, Italian, Portuguese and Spanish. In Italian and Spanish it did not open on its own: starting with `/fondateur:fondateur` avoids that. The editing window and the style comparison page are also available in English.
- **It is told never to send, publish or delete anything without your approval.** Your Claude permissions remain the real safeguard.
- **Not proven yet:** the Claude app, Cowork, a Mac, Windows, a real phone. No iPhone app has been built, and nothing has been submitted to an app store.
- **No online service and no tracking.** It works inside your Claude session, with your permissions. When a tool or package is missing, it names it and asks before installing anything. [Privacy](fondateur/PRIVACY.md#in-english).
- **MIT license**, except four methods under CC BY-SA 4.0 and a few passages under Apache 2.0 and CC BY 4.0 ([details, in French](#licence)). Independent project, not affiliated with Anthropic.

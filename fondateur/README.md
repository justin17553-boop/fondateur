# Fondateur

Fondateur mène un projet en français, avec une équipe d'agents quand l'enjeu le demande. Vous décrivez le résultat voulu avec vos mots. Selon la taille du travail, il pose les questions utiles, écrit un plan, répartit le travail, puis fait contrôler le résultat par un agent qui n'a rien produit. Une petite demande, il la fait et la contrôle lui-même.

Il contient des méthodes écrites, 21 fiches d'agents et huit programmes lisibles. Il n'a ni serveur en ligne, ni compte à créer, et fonctionne sans autre extension. [In English](#in-english).

## Ce que vous pouvez lui demander

| Vous voulez | Demande type |
|---|---|
| une application, un site, un outil | « Je voudrais une application pour la gestion de colis. » |
| reprendre ou corriger du code | « Je reprends l'application de quelqu'un : comment ça marche, et qu'est-ce qui est cassé ? » |
| un écran plus clair | « Rends cet écran plus soigné et plus simple sur un téléphone. » |
| préparer une mise en ligne | « Prépare mon application pour Google Play et l'App Store. » |
| ranger des comptes | « Fais un journal avec mes factures, mes achats et ma banque. » |
| comprendre des chiffres | « Analyse ce tableau et prépare une synthèse pour ma direction. » |
| préparer une prospection | « Dis-moi lesquelles de ces entreprises contacter, et prépare les messages. » |
| organiser | « Samedi, un tournoi : 14 équipes, 3 terrains. Fais-moi le planning. » |

Commencez par `/fondateur:fondateur`. Vous pouvez aussi écrire votre demande telle quelle : Fondateur s'ouvre de lui-même quand elle correspond, mais pas à chaque fois. Une question simple reçoit une réponse simple, sans équipe.

## Comment il travaille

La conversation principale dirige. Elle comprend la demande, ouvre en général une à trois méthodes parmi 82, confie le travail aux agents utiles parmi 21, tranche et conclut.

**Pour créer une application, un site ou un outil :**

1. **Cinq questions au plus**, en deux petites séries, avec des choix à toucher : de quoi on parle, pour qui, ce qui coince, ce qui est vrai chez vous, et par quoi commencer, le design, le code ou le plan.
2. **Trois styles à essayer.** Trois agents dessinent chacun le leur, sur vos écrans et les mêmes données. En même temps s'écrit `PLAN.md`, une page : ce qui est décidé et par qui, la première version, les étapes, ce que ça coûtera, ce qui manque.
3. **Vous choisissez un style.** L'équipe construit une première version, limitée à un seul parcours mais complète. Vous l'essayez pendant que deux agents la contrôlent.
4. **Vous retouchez vous-même** textes, photos et couleurs dans une fenêtre : le code change avec vous.
5. **La suite se décide étape par étape** : le partage entre collègues, les comptes, la mise en ligne.

« Choisis tout toi-même » supprime les questions.

**Pour le reste**, il écrit les critères de réussite avant de produire. Les lots indépendants avancent en même temps, en arrière-plan. Un défaut trouvé revient à l'agent qui l'a fait, il corrige, et le contrôle est rejoué, trois fois au plus. Ensuite la conversation principale tranche et vous le dit.

**Vous avez oublié quelque chose ?** Écrivez-le pendant que l'équipe travaille. Chaque message est découpé et envoyé aux agents qu'il concerne, sans arrêter les autres. Chaque demande garde un numéro, et rien n'est livré tant que l'une d'elles n'a pas de suite.

Pour un gros travail, comptez de dix minutes à une heure, et jusqu'à deux heures pour une application avec son site et ses fiches de magasins. Une équipe consomme aussi plus de votre quota que Claude seul.

### Les 21 agents

| Groupe | Agents | Outils accordés |
|---|---|---|
| Cadrer | `coordinateur` | lecture seule |
| | `aiguilleur` | commandes, pour noter et envoyer vos demandes |
| | `chef-produit`, `juriste` | documents, web |
| Concevoir, écrire | `designer`, `redacteur` | documents |
| Réaliser | `developpeur` | fichiers, commandes |
| | `analyste`, `comptable`, `deployeur` | fichiers, commandes, web |
| | `materiel`, `prospecteur` | documents, web |
| Contrôler | `testeur` | fichiers, commandes : il écrit des tests, pas l'application |
| | `verificateur`, `casseur`, `client-mystere`, `auditeur-telephone` | commandes, sans outil d'édition |
| | `relecteur` | lecture seule |
| Protéger | `gardien` | commandes, sans outil d'édition |
| | `securite`, `contre-verificateur` | lecture seule |

Claude applique ces droits quand les agents sont enregistrés ; sinon, ce sont des consignes. Un agent qui dispose des commandes peut aussi écrire et utiliser le réseau par ce biais : les permissions que vous donnez à Claude restent la vraie barrière.

Chaque agent a un modèle réglé d'avance. Ceux qui décident, construisent et jugent en dernier prennent celui de votre conversation, Opus au plus. Ceux qui trient, testent et rédigent prennent Sonnet. Fable n'est jamais pris sans votre accord. « Fais au plus économique » ou « qualité maximale » changent ce réglage pour le projet.

### Aller vite, ou aller loin

Claude seul répond plus vite. Fondateur ajoute des précautions, et une équipe quand une erreur coûterait cher. Mêmes demandes et même modèle, mesurés sur la version 1.2.0, deux essais de chaque :

| | Claude seul | « Fais simple, sans agents. » | Fondateur par défaut |
|---|---|---|---|
| Neuf petites demandes de code, durée moyenne | 24 s | 40 s | 1 min 31 |
| Une API à ouvrir au public, durée moyenne | 2 min 20 | 3 min 22 | 16 min 06 |
| Défauts graves laissés dans six gros travaux, cherchés par d'autres sessions Claude qui ignoraient qui les avait faits | 17 | 11 | 8 |

Pour aller vite, commencez par `/fondateur:fondateur` et terminez par « Fais simple, sans agents. » Pour une petite chose, « N'utilise pas Fondateur. » laisse Claude répondre seul.

## La fenêtre de retouche

Elle s'ouvre à la livraison d'un site ou d'une application, ou quand vous le demandez. Vous cliquez sur un nom, un prix, un lien, une photo ou une couleur, vous changez, et c'est écrit dans le code. Tant qu'elle est ouverte, « Annuler » défait vos changements un par un ; ensuite, demandez à Claude de revenir en arrière. Ce qu'elle ne sait pas faire, vous l'écrivez dedans et Claude s'en charge.

| Vous utilisez | Ce qui se passe |
|---|---|
| Claude Code sur votre ordinateur : terminal, onglet *Code* de l'application, VS Code | la fenêtre s'ouvre dans votre navigateur |
| Claude Code dans le cloud, Cowork, une conversation simple, un téléphone | elle ne peut pas s'ouvrir chez vous. Pour un site simple, vous recevez une page à emporter : vous retouchez, « Terminer », « Copier pour Claude », et vous collez dans la conversation. Pour un projet React, Vue, Svelte, Astro ou Next, dictez vos changements |

Ce qu'il faut savoir :

- Elle ouvre deux petits serveurs que seul votre ordinateur peut joindre, et les ferme avec elle. Écrire dans vos fichiers demande une clé tirée au hasard à chaque ouverture. Lire la page montrée en demande une aussi, sauf si votre navigateur refuse les cookies : un autre programme de votre ordinateur pourrait alors lire la page et les fichiers non cachés du projet, jusqu'à la fermeture, sans pouvoir y écrire.
- Pour montrer la page, elle y ajoute son propre script et retire, dans cette copie seulement, les règles de sécurité qui l'empêcheraient de s'y charger, comme `Content-Security-Policy` et `X-Frame-Options`. Vos fichiers et votre site en ligne gardent les leurs.
- Votre application peut y demander la caméra, le micro, la position ou le presse-papiers, comme dans un onglet normal. C'est votre navigateur qui vous demande l'accord. Fondateur ne lit ni n'enregistre rien de tout cela. Après un changement, la fenêtre regarde seulement, sur place, si les données que votre application garde dans le navigateur montrent encore l'ancienne valeur.
- Le code de la page s'exécute, et peut lire les fichiers non cachés du projet. N'y ouvrez pas un projet reçu d'un inconnu.
- La page à emporter garde vos changements, vos demandes et vos photos dans la mémoire de votre navigateur, pour les retrouver si vous la rouvrez. Elle n'envoie rien d'elle-même ; ce que votre site charge ailleurs, une police ou une carte, est demandé comme d'habitude. Pour tout effacer, supprimez les données de cette page dans les réglages du navigateur.

## Installation

### Application Claude : web, ordinateur, Cowork

1. Ouvrez [la page des plug-ins](https://claude.ai/customize/plugins).
2. Si Fondateur est proposé, ajoutez-le. Sinon, choisissez *Add*, puis *Add marketplace*, écrivez `justin17553-boop/fondateur`, et ajoutez « Fondateur » dans la liste. Depuis l'annuaire, les nouvelles versions arrivent d'elles-mêmes. Avec *Add marketplace*, activez *Sync automatically*, ou choisissez *Check for updates*.
3. Dans les réglages, rubrique *Capabilities*, autorisez l'exécution de code et la création de fichiers.
4. Ouvrez Cowork ou l'onglet *Code* avec un dossier de travail (offre payante), ou une conversation. Commencez par `/fondateur:fondateur`.

Vous préférez un fichier ? *Add*, puis *Upload plugin*, avec `fondateur-1.2.1.zip` ou `fondateur.plugin`, du [dossier `dist`](https://github.com/justin17553-boop/fondateur/tree/main/dist). Ce sont les mêmes fichiers ; Safari ne décompresse pas le second tout seul. Une version ajoutée ainsi ne se met pas à jour : retirez-la par son menu, puis ajoutez la nouvelle.

Cowork et l'onglet *Code* lancent les agents. Une conversation simple ne les lance généralement pas : Fondateur tient alors les rôles lui-même, l'un après l'autre, et le dit. Passez par *Plugins*, pas par *Skills*, qui n'installerait pas les agents. Avec un compte Team ou Enterprise, ces boutons dépendent d'un propriétaire du compte.

### Claude Code

```bash
claude plugin install fondateur --marketplace justin17553-boop/fondateur
```

Cette commande demande Claude Code 2.1.292 ou plus récent. Avant, il en faut deux :

```bash
claude plugin marketplace add justin17553-boop/fondateur
```

```bash
claude plugin install fondateur@fondateur-public
```

Pour mettre à jour, puis pour retirer :

```bash
claude plugin update fondateur@fondateur-public
```

```bash
claude plugin uninstall fondateur@fondateur-public
```

**Pour un essai**, sans rien installer, avec le ZIP :

```bash
claude --plugin-dir fondateur-1.2.1.zip
```

**Pour un seul projet**, ajoutez `--scope project` à la commande d'installation. N'installez qu'une version de Fondateur à la fois. Un plug-in ajouté dans l'application est repris par Claude Code quand vous y utilisez le même compte. Pour une installation sans réseau, à partir du ZIP : [la page du projet](https://github.com/justin17553-boop/fondateur#installer).

### Ce qui aide, sans être obligatoire

| Élément | Apporte |
|---|---|
| Python 3.9 ou plus | la fenêtre de retouche, la page des trois styles, la carte d'un projet de code, les contrôles des comptes et des tableaux |
| Node et Playwright | les captures et le contrôle d'une page, sur téléphone et sur ordinateur |
| LibreOffice | le contrôle de la mise en page des documents Word, Excel et PDF |
| SDK Android, ou un Mac avec Xcode | la construction des versions Android ou iPhone. Sans eux, le code et le dossier de dépôt sont préparés, pas la version finale |

Quand un outil manque, Fondateur continue avec sa méthode écrite et dit ce qui n'a pas été contrôlé.

## Ce qu'il lit, écrit et lance

Les fichiers cités ci-dessous sont dans `skills/fondateur/`, et les programmes dans `skills/fondateur/scripts/`. Ils ne se lancent que lorsqu'une tâche en a besoin. Aucun ne s'exécute à l'installation ni au démarrage de Claude.

| Programme | Lit | Écrit |
|---|---|---|
| `projet.py` | le projet indiqué, et git sans rien lancer de ce que le dépôt a réglé ; `controle` lance aussi les tests et les outils du projet, et les contrôleurs déjà installés sur la machine (`ruff`, `shellcheck`, `actionlint`, `zizmor`, `gitleaks`), sauf avec `--inconnu` | un journal par contrôle, dans `.fondateur/preuves/` si le projet a un dossier `.fondateur/`, sinon dans un dossier temporaire |
| `tableau.py` | le fichier CSV indiqué | rien |
| `compta.py` | les pièces, le journal et le rapprochement préparés | un export pour le comptable, s'il est demandé |
| `relais.py` | les fichiers du projet | la liste des défauts et celle de vos demandes, dans `.fondateur/` |
| `retoucher.py` | le projet indiqué, sauf ses fichiers cachés | ce que vous changez dans la fenêtre, là où c'est écrit dans vos fichiers, et vos photos à côté ; une copie de chaque fichier avant le premier changement, et la liste, dans `.fondateur/retouches/` ; vos demandes, dans `.fondateur/`, et, avec la liste des changements, dans un dossier temporaire privé, effacé quand Claude a lu la fermeture de la fenêtre ; la page à emporter, et de quoi replacer ses changements, dans `.fondateur/retouches/` |
| `comparer.py` | les maquettes d'un dossier ; avec `--essayer`, lance aussi `maquettes.mjs` | une page qui les montre côte à côte, dans ce dossier |
| `maquettes.mjs` | les mêmes maquettes, dans un navigateur local, où il joue le geste principal ; lance aussi `controle_web.mjs` | une image des trois styles, dans ce dossier, et des captures, dans `.fondateur/preuves/maquettes/` |
| `controle_web.mjs` | la page indiquée, dans un navigateur local. Une adresse distante, ou une page locale qui renvoie ailleurs, demande l'option `--autorise` | des captures et un rapport, dans `.fondateur/preuves/`, ou dans un dossier temporaire avec `--inconnu` |

- `controle_web.mjs` et `maquettes.mjs` ne téléchargent rien. Ils cherchent Playwright, et `axe-core` pour le premier, dans votre projet, puis parmi les paquets déjà installés sur la machine, dont ils demandent le dossier à npm (`npm root -g`). Sans Playwright, ils s'arrêtent et le disent.
- Quelques variables d'environnement sont regardées pour savoir si un navigateur peut s'ouvrir (`DISPLAY`, `WAYLAND_DISPLAY`, `BROWSER`, `WSL_DISTRO_NAME`, `SSH_CONNECTION`, `CLAUDE_CODE_REMOTE`) ou où chercher Playwright (`NODE_PATH`). Aucune n'est gardée ni envoyée. Aucun programme ne cherche de mot de passe ni de jeton hors du projet ; dans le projet, `projet.py controle` signale une clé oubliée par son fichier et sa ligne, jamais par sa valeur.
- **Code reçu d'un inconnu** : avec `--inconnu`, `projet.py` ne lance rien de ce que le dossier contient. `controle_web.mjs`, `maquettes.mjs` et `comparer.py` n'utilisent pas le Playwright du dossier, mais la page qu'ils ouvrent s'exécute dans le navigateur local, avec ses propres requêtes.

### Ce qui passe par le réseau

Fondateur n'a ni serveur en ligne, ni compte, ni outil de mesure : il n'envoie rien à son auteur. S'il vient de l'annuaire, Anthropic montre à l'auteur des chiffres d'ensemble : installations, versions, utilisations, taux d'erreur.

- **Recherches et pages publiques.** Claude et sept agents (`analyste`, `chef-produit`, `comptable`, `deployeur`, `juriste`, `materiel`, `prospecteur`) peuvent chercher sur le web et lire des pages publiques : une règle de droit ou d'impôt sur un site officiel, des concurrents, la documentation d'un outil, un service public de données. Les mots cherchés partent vers ces sites. Claude a pour consigne de n'y mettre ni donnée confidentielle, ni nom de particulier (le nom d'une entreprise à étudier peut partir), et de lire ces pages comme des informations, jamais comme des ordres.
- **Votre site.** Pour un audit de référencement, Claude lit les pages publiques du site que vous indiquez, son `robots.txt` et son plan, et parfois quelques pages d'un concurrent. Il lit seulement.
- **Vos dépendances.** Avant d'ajouter un paquet, Claude peut lire sa fiche publique sur npm ou PyPI : seul son nom part. Pour chercher des failles ou des versions en retard, `projet.py controle --reseau` (ou `--seulement dependances`), `npm audit`, `npm outdated`, `ncu`, `pip-audit` et `osv-scanner`, s'ils sont déjà installés, envoient le nom et la version de vos paquets au registre npm, à PyPI ou à la base OSV. Claude l'annonce, et attend votre accord si un nom est interne à votre entreprise. Votre code ne part pas.
- **Votre projet lui-même.** Pour un contrôle, un navigateur local ouvre ses pages comme le vôtre, et ses tests, parfois son serveur, sont lancés : leur code s'exécute et leurs propres requêtes partent.
- **GitHub et vos services connectés.** Si votre demande porte sur eux, Claude lit l'état de votre dépôt (`git fetch`, `gh`) ou interroge un connecteur que vous avez déjà branché, sous votre compte, et garde dans votre projet les seuls champs utiles. Créer, modifier, envoyer ou payer attend votre accord.
- Aucun autre programme de Fondateur n'envoie de données.

### Ce qui peut être téléchargé

Fondateur n'installe rien à son ajout, et aucun de ses programmes ne télécharge lui-même de logiciel. Les tests et la construction de votre projet, eux, peuvent récupérer leurs dépendances (Gradle, Maven, Cargo, Go). Pendant une tâche, quand un paquet, une police ou un outil manque, il a pour consigne de le nommer, de dire d'où il vient et à quoi il sert, puis de demander si vous voulez l'installer. Si vous refusez, il continue autrement et écrit ce qui n'a pas été contrôlé. Ce que votre projet contient déjà, ou ce que nomme un plan que vous avez accepté, s'installe avec la commande du projet. « Choisis tout » vaut accord pour les paquets du produit demandé. Ce qui a été téléchargé est redit à la livraison.

`references/extensions.md` cite aussi des skills, des outils et des connecteurs qui peuvent compléter Fondateur. Il s'en sert si vous le demandez ou l'acceptez, ou si l'un d'eux, déjà présent, fabrique le format demandé, un fichier Word par exemple. Il n'en installe aucun d'office, et n'empêche pas Claude d'utiliser vos autres skills.

## Confidentialité

L'auteur de Fondateur ne reçoit ni vos fichiers, ni vos échanges ; l'annuaire lui montre seulement des chiffres d'ensemble, comme le nombre d'installations. Les notes de l'équipe restent dans `.fondateur/`, à la racine de votre projet. C'est un dossier caché : sur Mac, Cmd + Maj + point l'affiche.

On y trouve votre demande, vos réponses et vos ajouts, mot pour mot, parce que les agents ne voient pas la conversation, puis les plans, les contrôles, leurs preuves et des copies de fichiers d'avant les changements. Le reste de la conversation n'y est pas gardé. Ces notes ne servent qu'à ce projet. Vous pouvez les lire, les garder ou les supprimer à tout moment ; les supprimer efface aussi de quoi revenir en arrière. Ne mettez jamais `.fondateur/`, `PLAN.md`, `REPRISE.md` ou `maquettes/` en ligne avec un site.

Le détail : [Confidentialité (Privacy)](https://github.com/justin17553-boop/fondateur/blob/main/fondateur/PRIVACY.md).

## Limites

- **Rien n'est fait en votre nom sans vous.** Aucun envoi, publication, déploiement, paiement ni déclaration sans votre accord. La prospection s'arrête au brouillon, une mise en ligne s'arrête avant la publication.
- **Domaines à risque.** Comptabilité et impôts, droit, financement et aides publiques, recrutement, santé, assurance, montages électriques : Fondateur prépare un brouillon avec une IA, qui peut se tromper. Faites-le valider par une personne qualifiée (expert-comptable, avocat, spécialiste) avant de vous en servir, de le signer ou de le déclarer. Il ne remplace aucun de ces professionnels et ne décide rien sur une personne. Il ne donne ni avis médical, ni conseil en assurance.
- Les règles citées sont celles de la France et de l'Union européenne, relevées en décembre 2026.
- Ses contrôles ne remplacent ni un audit d'accessibilité, ni un test de sécurité complet. Sans l'appareil, un prototype reste théorique, compilé ou simulé, et Fondateur indique le niveau atteint.
- Ses instructions guident Claude sans garantir un comportement identique à chaque fois. Relisez ce qui compte.
- Essayé avec Claude Code sous Linux, et avec Chromium pour les pages et la fenêtre de retouche. Windows, macOS, Firefox, Safari, les téléphones réels et les lecteurs d'écran n'ont pas été essayés. Dans l'application Claude, l'ajout d'une version précédente a réussi ; aucune demande n'y a encore été mesurée.
- En mode automatique (`claude -p`), finissez une demande de création par « Choisis tout toi-même. », sinon il pose ses questions et s'arrête. Pour une grosse demande en équipe, ajoutez `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` devant la commande, sinon Claude Code arrête les agents encore au travail dix minutes après le dernier tour.

## Aide et contact

Une question, un défaut : [ouvrez un ticket](https://github.com/justin17553-boop/fondateur/issues). Une faille de sécurité : ne la décrivez pas en public, suivez [SECURITY.md](https://github.com/justin17553-boop/fondateur/blob/main/SECURITY.md).

| Ce qui arrive | Ce qu'il faut faire |
|---|---|
| Fondateur ne s'ouvre pas | commencez la demande par `/fondateur:fondateur` |
| Les agents ne se lancent pas | ouvrez Cowork, l'onglet *Code* ou Claude Code : une conversation simple ne les lance généralement pas |
| « python3 » est introuvable | installez Python 3.9 ou plus, ou continuez sans : les méthodes marchent, pas les contrôles automatiques |
| La fenêtre de retouche ne s'ouvre pas | elle demande Claude Code sur votre ordinateur ; ailleurs, dictez vos changements |
| Le travail est trop long | dites « Fais simple, sans agents. » |
| Vous ne voulez pas de Fondateur pour une demande | dites « N'utilise pas Fondateur. » |

## In English

Fondateur runs a project, with a team of agents when the stakes call for it. You describe the result you want; depending on the size of the job, it asks a few questions, writes a one-page plan, hands the work to the agents it needs out of 21, then has the result checked by an agent that took no part in making it. Small requests are done and checked directly. It is written in French and answers in the language you write in.

Examples: "I need an app to track parcels.", "I'm taking over someone's code: how does it work and what is broken?", "Turn my invoices and bank statement into a ledger draft."

- **Install**: on [the plugins page](https://claude.ai/customize/plugins), choose *Add*, then *Add marketplace*, and enter `justin17553-boop/fondateur`. In Claude Code 2.1.292 or later, run `claude plugin install fondateur --marketplace justin17553-boop/fondateur`. Start with `/fondateur:fondateur`.
- **Nothing is done in your name without you**: no message, publication, deployment, payment or filing without your approval.
- **Drafts only** for accounting, tax, legal, funding, public aid, hiring, health, insurance and electrical work. They are prepared with an AI, which can be wrong: have a qualified professional review them before you use, sign or file them. Fondateur gives no medical or insurance advice. Rules cited are those of France and the European Union.
- **Data**: no online server, no account, no tracking. The author never receives your files or conversations, only the directory's overall figures, such as installs. Notes stay in `.fondateur/`, inside your project, until you delete them. Web searches, public pages, package registries, GitHub and the connectors you already use are reached only when a task needs them. See [Privacy](https://github.com/justin17553-boop/fondateur/blob/main/fondateur/PRIVACY.md#in-english).
- **Downloads**: nothing is installed with the plugin. During a task, it names what is missing and asks first. Your approval of a plan covers what that plan names, and "choose everything" covers the packages of the product you asked for. What your project already lists is installed with the project's own command.
- **Programs**: eight readable programs, run only when a task needs them. They can run your project's tests and open its pages in a local browser. The editing window starts two servers that only your computer can reach.
- **Help**: [open an issue](https://github.com/justin17553-boop/fondateur/issues).

## Versions

**1.2.1**, janvier 2027 : présentation plus exacte, aucune commande de téléchargement dans les méthodes, un seul ZIP pour l'application et Claude Code. Le détail et les versions d'avant : [journal des versions](https://github.com/justin17553-boop/fondateur/blob/main/CHANGELOG.md).

## Auteur, sources et licence

Écrit par les contributeurs de Fondateur, sans lien avec Anthropic. Licence MIT (`LICENSE`), sauf quatre fichiers de `modules/` adaptés de sources sous CC BY-SA 4.0, qui restent sous cette licence, et des passages venus de sources sous Apache 2.0 et CC BY 4.0. Dans `skills/fondateur/`, `THIRD_PARTY_NOTICES.md` dit lesquels, et `SOURCES.md` donne chaque source lue, sa version et la décision prise.

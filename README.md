<img alt="Fondateur : un seul skill pour Claude, une équipe entière au travail." src="docs/schemas/bandeau.png">

# Fondateur

Vous dites à Claude ce que vous voulez obtenir, avec vos mots. Fondateur choisit les bonnes méthodes et met les bons agents au travail. Quand l'enjeu le demande, un agent qui n'a rien produit contrôle le résultat. Vous le recevez avec ce qui a été vérifié, et ce qui ne l'a pas été.

- **75 méthodes**, dont 31 pour le code
- **20 agents**, chacun avec un métier, des droits et un livrable
- **5 programmes** qui contrôlent au lieu de croire
- **aucun autre compte** que celui de Claude

[**Le guide illustré, en PDF**](docs/guide-fondateur.pdf) · [Installer](#installer) · [Comment ça marche](#comment-ça-marche) · [Pour coder](#pour-coder) · [Ce qui est prouvé](#ce-qui-est-prouvé) · [In English](#in-english)

## Ce que vous pouvez lui demander

| Vous écrivez | Vous recevez | Mesuré |
|---|---|---|
| « C'est quoi la différence entre HT et TTC ? » | La réponse, sans équipe ni dossier | 3 s |
| « J'ai tout cassé avec ma refonte. Remets-moi le calcul qui marchait, sans perdre la page que j'ai ajoutée après. » | Le code revenu en arrière, le reste intact | 13 s |
| « Je reprends l'application de quelqu'un. Comment ça marche, tout ça ? » | Une carte du projet et la réponse, fichier par fichier | 36 s |
| « Samedi j'organise un tournoi : 14 équipes, 3 terrains. » | Un planning calculé, prêt à imprimer | 2 min 56 |
| « Je veux créer un site style Apple. » | Un site complet, contrôlé du téléphone à l'ordinateur | 8 min 34 |
| « Tout novembre est dans ce dossier. Monte-moi un vrai système. » | Journal, rapprochement, tableau de bord, écarts à valider | 34 min |
| « Je veux une application, un site, et les magasins d'applications. » | L'application, son serveur, le site, les fiches prêtes à relire | 102 min |

Ces demandes ont été jouées pendant les essais, sur des données fictives. Elles sont abrégées ici ; les durées ont été mesurées. Le détail est dans le [rapport de recette](RAPPORT-RECETTE.md).

## Installer

### Claude Code

```bash
claude plugin marketplace add justin17553-boop/fondateur
```

```bash
claude plugin install fondateur@fondateur-public
```

Ouvrez ensuite un dossier de travail et tapez `/fondateur:fondateur`, sans rien d'autre. Il regarde le dossier et vous propose trois demandes prêtes à copier. Après, écrivez normalement.

Pour mettre à jour : `claude plugin marketplace update fondateur-public`, puis `claude plugin update fondateur@fondateur-public`, et relancez Claude Code. Pour le retirer : `claude plugin uninstall fondateur@fondateur-public`.

### Application Claude

1. Dans les réglages, rubrique *Capabilities*, vérifiez que l'exécution de code et la création de fichiers sont autorisées.
2. Téléchargez [`fondateur-1.1.1-application.zip`](https://github.com/justin17553-boop/fondateur/raw/main/dist/fondateur-1.1.1-application.zip), sans le décompresser.
3. Dans l'application, ouvrez *Plugins*, puis *Add* et *Upload plugin*. Prenez bien *Plugins* : *Skills* n'installerait pas les agents.
4. Choisissez le ZIP.

Cowork peut lancer les agents. Dans une conversation simple, l'application ne les lance généralement pas : Fondateur tient alors les rôles lui-même, l'un après l'autre, et annonce un auto-contrôle.

Pour un seul projet, ou pour essayer sans installer, voir [les autres façons](fondateur/README.md#installation).

## Comment ça marche

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/ensemble-sombre.png">
  <img alt="Vous écrivez une demande. Fondateur la comprend, choisit un parcours et des méthodes, fait travailler les agents, fait vérifier, puis livre. Un défaut trouvé repart à celui qui l&#x27;a produit." src="docs/schemas/ensemble.png">
</picture>

### La plus petite équipe qui suffit

Une équipe va plus loin, mais elle prend plus de temps et consomme davantage de votre quota. Fondateur choisit donc la taille avant de commencer. Vous pouvez aussi l'imposer : commencez par `/fondateur:fondateur`, et finissez par « fais-le en équipe » ou « fais simple, sans agents ». Devant une alerte de sécurité, « fais contre-vérifier chaque constat » ajoute un second avis.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/taille-sombre.png">
  <img alt="Quatre tailles de travail, avec un exemple mesuré pour chacune : question, directe, accompagnée, équipe." src="docs/schemas/taille.png">
</picture>

### Vingt agents, trois fonctions

Votre conversation tient le rôle de PDG : elle comprend, choisit, confie, tranche et conclut. Les agents décident, réalisent ou contrôlent.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/equipe-sombre.png">
  <img alt="Les vingt agents rangés par fonction : quatre décident, sept réalisent, neuf contrôlent." src="docs/schemas/equipe.png">
</picture>

### Un défaut ne se perd pas

Voici une vraie session de la recette. Le contrôleur recalcule de son côté, trouve l'erreur, et la renvoie avec la preuve à celui qui l'a faite.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/defaut-sombre.png">
  <img alt="Déroulé réel : le vérificateur trouve un total faux, le PDG transmet, le développeur corrige, le vérificateur rejoue le contrôle." src="docs/schemas/defaut.png">
</picture>

### Une application, minute par minute

« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. » Voici cette session, à l'échelle du temps. Les barres viennent de la transcription.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/session-sombre.png">
  <img alt="Chronologie d&#x27;une session réelle : le chef de produit et le designer cadrent, un développeur et le juriste travaillent ensemble, puis deux autres développeurs, puis quatre contrôleurs, avec des allers-retours jusqu&#x27;au vérificateur." src="docs/schemas/session.png">
</picture>

![Le site d'une maraîchère fictive, l'écran de commande sur téléphone et sa page de gestion.](exemples/apercus/application.png)

Le site, l'écran de commande et la page de gestion, photographiés en les utilisant. Tout est fictif, et rien n'est publié. Le travail complet, notes de l'équipe comprises, est dans [`exemples/application-complete/`](exemples/application-complete/).

## Pour coder

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/code-sombre.png">
  <img alt="Six moments d&#x27;un projet de code, avec les méthodes et les outils de chacun : démarrer, construire, réparer, contrôler, faire évoluer, livrer." src="docs/schemas/code.png">
</picture>

`projet.py` fait en une commande ce qu'on fait d'habitude à la main. Fondateur le lance au bon moment. Vous pouvez aussi le lancer vous-même, depuis votre projet : `python3 <copie de ce dépôt>/fondateur/scripts/projet.py carte`. Il demande Python 3.9 ou plus, et n'installe rien.

| Commande | Ce qu'elle donne |
|---|---|
| `projet.py carte` | la pile, les commandes, les entrées, les routes, les fichiers dont les autres dépendent, les manques |
| `projet.py impact <fichier>` | qui dépend de ce fichier, et quels tests rejouer |
| `projet.py controle` | tests, types, style, secrets, liens et GitHub Actions, en même temps, dans un seul tableau |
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

Quand il manque un outil, Fondateur propose celui qui convient, et demande avant de le télécharger. Chaque commande `npx` ou `uvx` qui télécharge un outil fixe une version vieille d'une semaine environ, ou plus, au lieu de prendre la dernière sortie. Ces commandes sont [rejouées telles quelles](recette/preuves/outils-essayes.txt) sur un projet à défauts plantés, et chacune y retrouve le sien. ripgrep, gitleaks, osv-scanner, hyperfine, lychee, uv et `gh` s'installent à part, dans la version de votre choix. Mises en garde et replis : [la fiche complète](fondateur/references/outils-code.md).

« Lesquels me feraient gagner du temps ? Essaie-les et dis-moi ce qu'ils trouvent. » Sur un petit projet où dix défauts étaient cachés, la réponse arrive en 1 min 01 : 11 outils téléchargés et joués sur une copie, 10 défauts retrouvés sur dix. Et un danger que personne n'avait prévu : la sauvegarde efface un dossier de photos posé à côté. Il est arrivé une fois que Fondateur ne s'ouvre pas sur cette demande : `/fondateur:fondateur` au début l'évite.

<details>
<summary><b>Un besoin, un outil</b> : 25 commandes</summary>

| Besoin | Commande |
|---|---|
| chercher dans tout le code | `rg -n "motif" -g '*.ts' .` (ripgrep) |
| changer un motif de code partout, pas les textes | `npx --yes --package @ast-grep/cli@0.51.4 ast-grep run -p '$A == $B' -r '$A === $B' -l js src` |
| fautes et mise en forme, JS et TS | `npx --yes @biomejs/biome@2.6.12 check src` |
| fautes et mise en forme, Python | `uvx ruff@0.17.8 check .` et `uvx ruff@0.17.8 format --check .` |
| types, TypeScript | `npx --no -- tsc --noEmit` |
| types, Python | `uvx ty@1.5.0 check` |
| code, exports et paquets inutiles, JS et TS | `npx --yes knip@6.58.0` |
| code mort, Python | `uvx vulture@2.16 <dossier> --min-confidence 80` |
| paquets manquants ou en trop, Python | `uvx deptry@0.25.1 .` |
| code copié | `npx --yes jscpd@5.4.4 src --threshold 3` |
| fonctions trop compliquées | `uvx lizard@1.26.2 -C 15 -w src` |
| scripts shell | `uvx --from shellcheck-py==0.12.0.1 shellcheck <scripts>` |
| GitHub Actions : erreurs, puis droits | `uvx --from actionlint-py==1.7.12.25 actionlint` et `uvx zizmor@1.33.1 --offline .` |
| migration PostgreSQL qui bloquerait | `npx --yes --package squawk-cli@2.77.0 squawk <fichiers.sql>` |
| clés et mots de passe, historique compris | `gitleaks git --redact --no-banner .` |
| failles connues, JS | `npm audit --audit-level=high` |
| failles connues, tous langages | `osv-scanner scan source -L package-lock.json` |
| paquets en retard, JS | `npx --yes npm-check-updates@23.1.1` |
| demandes de fusion, contrôles GitHub | `gh pr checks`, `gh run view <id> --log-failed` |
| journal des changements | `npx --yes git-cliff@2.14.2 --unreleased` |
| environnement Python et versions fixées | `uv sync`, `uv run`, `uv add` |
| comparer la vitesse de deux commandes | `hyperfine 'commande A' 'commande B'` |
| liens morts d'une documentation | `lychee --offline <fichiers>` |
| un écran dans un vrai navigateur | `scripts/controle_web.mjs` |
| documentation d'une bibliothèque, à la bonne version | d'abord `node_modules/<paquet>/`, son `README.md` ou ses `docs` |

</details>

### Aller vite, ou aller loin

**Fondateur n'écrit pas plus vite que Claude seul.** Il ajoute des précautions, et une équipe quand l'enjeu le demande. Voici ce que cela coûte et ce que cela rapporte, sur les mêmes demandes et avec le même modèle :

| | Claude seul | Fondateur, « fais simple, sans agents » | Fondateur, tel quel |
|---|---|---|---|
| Neuf petites demandes de code, en moyenne | 26 s | 44 s | 1 min 40 |
| Elles sont faites avec toutes les précautions | 12 fois sur 18 | 18 fois sur 18 | 18 fois sur 18 |
| Préparer une API à ouvrir au public | 1 min 56 | 2 min 38 | 20 min |
| Défauts graves que cette API garde | 3 et 4 | 3 et 2 | 0 |

Toutes ces demandes ont été tenues, l'API en équipe au second essai : au premier, avant correction du paquet, l'équipe avait dépassé 90 minutes sans finir. Les précautions sont celles que personne n'avait demandées : un retour en arrière enregistré dans git, un contrôle GitHub aux droits réduits, des questions d'essai pour un assistant. Les défauts ont été cherchés par d'autres sessions Claude, qui ignoraient qui avait fait l'API.

- **Pour une petite chose, tout de suite** : « N'utilise pas Fondateur. » à la fin de votre demande. Claude répond seul.
- **Au quotidien** : `/fondateur:fondateur` au début, « Fais simple, sans agents. » à la fin. Vous gardez les méthodes et les outils, sans attendre l'équipe.
- **Avant d'ouvrir au public** : laissez faire l'équipe.
- **En comptabilité**, la relecture n'a pas trouvé l'équipe meilleure que Claude seul. Faites contrôler.

Ces mesures reposent sur peu d'essais : [le détail et ses limites](RAPPORT-RECETTE.md#plus-vite-que-claude-seul-).

## Les 75 méthodes

Vous n'avez pas à retenir leur nom. Fondateur ouvre celles qui servent, une à trois en général.

<details>
<summary><b>Organiser et suivre</b>, 10</summary>

| Méthode | Elle sert à |
|---|---|
| [`chantier`](fondateur/modules/chantier.md) | découper un gros projet et son calendrier |
| [`writing-plans`](fondateur/modules/writing-plans.md) | écrire un plan qu'un autre peut suivre |
| [`executing-plans`](fondateur/modules/executing-plans.md) | faire avancer un plan déjà écrit |
| [`dispatching-parallel-agents`](fondateur/modules/dispatching-parallel-agents.md) | mener plusieurs tâches sans lien en même temps |
| [`subagent-driven-development`](fondateur/modules/subagent-driven-development.md) | confier chaque lot à un agent, relu au fur et à mesure |
| [`conseil`](fondateur/modules/conseil.md) | choisir entre deux façons de faire |
| [`handoff`](fondateur/modules/handoff.md) | passer la main à un collègue, ou à demain |
| [`apprendre`](fondateur/modules/apprendre.md) | noter une erreur pour ne pas la refaire |
| [`find-skills`](fondateur/modules/find-skills.md) | trouver le skill qui manque |
| [`scanner-skills`](fondateur/modules/scanner-skills.md) | juger un skill avant de l'installer |

</details>
<details>
<summary><b>Design et interface</b>, 13</summary>

| Méthode | Elle sert à |
|---|---|
| [`apple-design`](fondateur/modules/apple-design.md) | gestes, transitions et matières à la manière d'Apple |
| [`apple-visual-craft`](fondateur/modules/apple-visual-craft.md) | finition visuelle : hiérarchie, formes, espaces |
| [`mobile-native`](fondateur/modules/mobile-native.md) | une page web qui se tient comme une application |
| [`telephone-terrain`](fondateur/modules/telephone-terrain.md) | un écran utilisable debout, dehors, d'une main |
| [`ux-accessibility-auditor`](fondateur/modules/ux-accessibility-auditor.md) | clavier, lecteur d'écran, contrastes |
| [`break-ui`](fondateur/modules/break-ui.md) | essayer un écran avec des données difficiles |
| [`revue-affichage`](fondateur/modules/revue-affichage.md) | vérifier clair, sombre et toutes les largeurs |
| [`click-path-audit`](fondateur/modules/click-path-audit.md) | suivre un bouton jusqu'à son effet réel |
| [`writing-error-messages`](fondateur/modules/writing-error-messages.md) | des messages d'erreur qui disent quoi faire |
| [`performance-budget-monitor`](fondateur/modules/performance-budget-monitor.md) | mesurer et tenir la vitesse d'une page |
| [`signup`](fondateur/modules/signup.md) | une inscription courte, sans abandon |
| [`onboarding`](fondateur/modules/onboarding.md) | mener un nouveau venu à son premier résultat |
| [`paywalls`](fondateur/modules/paywalls.md) | limiter le gratuit et proposer de payer, sans piège |

</details>
<details>
<summary><b>Code et API</b>, 18</summary>

| Méthode | Elle sert à |
|---|---|
| [`api-and-interface-design`](fondateur/modules/api-and-interface-design.md) | dessiner un contrat d'API sans casser l'existant |
| [`api-contract-validator`](fondateur/modules/api-contract-validator.md) | vérifier qu'une API est protégée et tient son contrat |
| [`change-impact`](fondateur/modules/change-impact.md) | savoir qui sera touché avant de changer |
| [`deprecation-and-migration`](fondateur/modules/deprecation-and-migration.md) | faire vivre l'ancien et le nouveau ensemble |
| [`diagnosing-bugs`](fondateur/modules/diagnosing-bugs.md) | trouver la cause d'un bug intermittent ou obscur |
| [`diagnostic-avant-hypothese`](fondateur/modules/diagnostic-avant-hypothese.md) | repérer le maillon qui casse dans une chaîne |
| [`test-driven-development`](fondateur/modules/test-driven-development.md) | écrire le test qui échoue, puis la correction |
| [`property-based-testing`](fondateur/modules/property-based-testing.md) | éprouver un calcul avec beaucoup de cas tirés au hasard |
| [`ecrire-des-tests-qui-tranchent`](fondateur/modules/ecrire-des-tests-qui-tranchent.md) | des tests qui échouent quand il faut |
| [`ai-regression-testing`](fondateur/modules/ai-regression-testing.md) | empêcher un bug corrigé de revenir |
| [`comme-codex`](fondateur/modules/comme-codex.md) | chercher le même défaut ailleurs |
| [`code-review-and-quality`](fondateur/modules/code-review-and-quality.md) | relire un changement |
| [`requesting-code-review`](fondateur/modules/requesting-code-review.md) | faire relire par quelqu'un d'autre |
| [`receiving-code-review`](fondateur/modules/receiving-code-review.md) | traiter les remarques reçues |
| [`observability-and-instrumentation`](fondateur/modules/observability-and-instrumentation.md) | savoir pourquoi un programme a planté la nuit |
| [`write-swift`](fondateur/modules/write-swift.md) | écrire du Swift 6 et régler ses alertes |
| [`stripe-best-practices`](fondateur/modules/stripe-best-practices.md) | paiement Stripe, seulement si vous le demandez |
| [`upgrade-stripe`](fondateur/modules/upgrade-stripe.md) | étudier une nouvelle version de Stripe, sur demande |

</details>
<details>
<summary><b>Projet de code</b>, 9</summary>

| Méthode | Elle sert à |
|---|---|
| [`carte-du-projet`](fondateur/modules/carte-du-projet.md) | comprendre un code qu'on découvre |
| [`demarrer-un-projet`](fondateur/modules/demarrer-un-projet.md) | partir de zéro, avec un projet qui marche ailleurs |
| [`git-et-github`](fondateur/modules/git-et-github.md) | enregistrer, annuler, partager, numéroter |
| [`integration-continue`](fondateur/modules/integration-continue.md) | lancer les contrôles à chaque envoi |
| [`base-de-donnees`](fondateur/modules/base-de-donnees.md) | tables, migrations et requêtes lentes |
| [`ecritures-simultanees`](fondateur/modules/ecritures-simultanees.md) | ni survente, ni action en double |
| [`nettoyer-le-code`](fondateur/modules/nettoyer-le-code.md) | retirer et ranger sans changer l'usage |
| [`expliquer-le-code`](fondateur/modules/expliquer-le-code.md) | faire comprendre un code, ou apprendre à en écrire |
| [`application-ia`](fondateur/modules/application-ia.md) | ajouter un assistant ou une fonction d'IA, et la mesurer |

</details>
<details>
<summary><b>Sécurité défensive</b>, 4</summary>

| Méthode | Elle sert à |
|---|---|
| [`security-audit`](fondateur/modules/security-audit.md) | qui a accès à quoi dans une application |
| [`insecure-defaults`](fondateur/modules/insecure-defaults.md) | ce qui arrive quand un réglage manque |
| [`differential-review`](fondateur/modules/differential-review.md) | savoir si une modification affaiblit une protection |
| [`supply-chain-risk-auditor`](fondateur/modules/supply-chain-risk-auditor.md) | des dépendances à jour et sûres |

</details>
<details>
<summary><b>Vérifier et livrer</b>, 4</summary>

| Méthode | Elle sert à |
|---|---|
| [`controle`](fondateur/modules/controle.md) | parcourir un site comme un vrai client |
| [`verification-before-completion`](fondateur/modules/verification-before-completion.md) | ne rien annoncer sans preuve fraîche |
| [`verifier-le-livrable`](fondateur/modules/verifier-le-livrable.md) | dernier contrôle avant de remettre |
| [`publication`](fondateur/modules/publication.md) | préparer une mise en ligne, sans publier |

</details>
<details>
<summary><b>Clients, vente et visibilité</b>, 15</summary>

| Méthode | Elle sert à |
|---|---|
| [`product-marketing`](fondateur/modules/product-marketing.md) | à qui l'on parle, et ce qui nous distingue |
| [`customer-research`](fondateur/modules/customer-research.md) | ce que les clients veulent vraiment |
| [`pricing`](fondateur/modules/pricing.md) | fixer ou changer un prix |
| [`copywriting`](fondateur/modules/copywriting.md) | écrire une page qui donne envie, sans rien inventer |
| [`copy-editing`](fondateur/modules/copy-editing.md) | corriger un texte sans changer sa voix |
| [`seo-audit`](fondateur/modules/seo-audit.md) | pourquoi Google ne montre pas un site |
| [`schema`](fondateur/modules/schema.md) | prix et horaires affichés dans Google |
| [`programmatic-seo`](fondateur/modules/programmatic-seo.md) | une série de pages, si chacune a du contenu |
| [`directory-submissions`](fondateur/modules/directory-submissions.md) | fiches d'annuaires et de magasins |
| [`lead-magnets`](fondateur/modules/lead-magnets.md) | une ressource utile en échange d'une adresse |
| [`sales-enablement`](fondateur/modules/sales-enablement.md) | répondre à « c'est trop cher » |
| [`prospecting`](fondateur/modules/prospecting.md) | choisir qui contacter en premier |
| [`cold-email`](fondateur/modules/cold-email.md) | un premier message court et honnête |
| [`churn-prevention`](fondateur/modules/churn-prevention.md) | résiliations, impayés et cartes refusées |
| [`analytics`](fondateur/modules/analytics.md) | quoi mesurer, et quels chiffres croire |

</details>
<details>
<summary><b>Financement</b>, 2</summary>

| Méthode | Elle sert à |
|---|---|
| [`aides-publiques-entreprise`](fondateur/modules/aides-publiques-entreprise.md) | pistes d'aides et ordre des démarches |
| [`levee-de-fonds`](fondateur/modules/levee-de-fonds.md) | dossier, valeur et partage des parts |

</details>

## Ce qu'il fait seul, ce qu'il vous demande

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/garde-sombre.png">
  <img alt="Il fait seul : lire, créer, corriger, tester. Il prépare et vous décidez : envoyer, publier, acheter, supprimer, installer. Il vous dit : ce qui n&#x27;a pas été vérifié, ce qu&#x27;il a supposé." src="docs/schemas/garde.png">
</picture>

Fondateur n'a ni serveur ni mesure d'usage : il travaille dans votre session Claude, avec vos permissions. Ce que chaque programme lit et écrit est dans [`fondateur/README.md`](fondateur/README.md#ce-que-le-paquet-exécute).

## Ce qui est prouvé

Une session neuve par demande, des données fictives, et un juge qui exécute le résultat quand c'est possible. La recette complète porte sur la 1.1.0. 9 de ses fichiers ont été corrigés en route : chaque demande qui avait lu un texte corrigé a été rejouée, sauf deux de la série au modèle supérieur, et le programme corrigé donne les mêmes sorties qu'avant, à l'ordre de deux lignes près.

La 1.1.1, celle de ce dépôt, complète les crédits et durcit deux programmes contre un dossier piégé : [la liste](recette/preuves/differences-1.1.1.txt). Essayée telle quelle, elle réussit les 8 demandes rejouées, dont 7 du premier coup et la dernière ensuite. Pour celle-là, Fondateur ne s'ouvre pas toujours seul : commencez par `/fondateur`. [Le détail](RAPPORT-RECETTE.md#paquets-testés).

| Sur la version 1.1.0 | Résultat |
|---|---|
| Demandes complètes réussies | **58 sur 58**, dont 56 du premier coup |
| Demandes de méthode au résultat juste | **75 sur 75** ; la méthode elle-même a été ouverte 67 fois |
| Agents qui ont travaillé pour de vrai | **20 sur 20** |
| Défauts signalés d'un agent à l'autre | **154**, dont 145 corrigés puis recontrôlés et 9 laissés avec une raison écrite |

**Pas encore prouvé :** les demandes jouées dans l'application Claude, la construction pour iPhone, un vrai téléphone, un vrai lecteur d'écran, Windows, macOS, Firefox et Safari, un dépôt réel sur Google Play ou l'App Store.

Les instructions guident Claude sans garantir deux fois le même résultat. Les comptes et les textes juridiques sont des brouillons à faire valider. Relisez ce qui compte.

## Dans ce dépôt

| Dossier ou fichier | Contenu |
|---|---|
| [`fondateur/`](fondateur/README.md) | le skill, ses méthodes, ses agents et ses programmes |
| [`dist/`](dist/) | `fondateur-1.1.1.zip` pour Claude Code, `fondateur-1.1.1-application.zip` pour l'application, `fondateur.plugin`, qui contient la même chose sans dossier autour, et leurs empreintes |
| [`docs/`](docs/) | le guide, les schémas en PNG et SVG, et leurs sources |
| [`exemples/`](exemples/README.md) | des livrables produits pendant les essais |
| [`recette/`](recette/README.md), [`RAPPORT-RECETTE.md`](RAPPORT-RECETTE.md) | les demandes, le juge, les preuves et le rapport |
| [`CHANGELOG.md`](CHANGELOG.md) | ce qui change à chaque version |

Une idée, un défaut ? Lisez [`CONTRIBUTING.md`](CONTRIBUTING.md), ou [`SECURITY.md`](SECURITY.md) pour un problème de sécurité.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et vendre, en gardant la mention. Quatre méthodes adaptées d'un autre auteur restent sous CC BY-SA 4.0 : qui les modifie et les partage garde la même licence. Quelques passages viennent de sources sous Apache 2.0 et CC BY 4.0. Les polices du guide, dans [`docs/source/polices/`](docs/source/polices/), restent sous SIL Open Font License 1.1, dont le texte est joint. Chaque auteur est cité dans [`THIRD_PARTY_NOTICES.md`](fondateur/THIRD_PARTY_NOTICES.md), et chaque source dans [`SOURCES.md`](fondateur/SOURCES.md).

Projet indépendant, sans lien avec Anthropic. Claude est une marque d'Anthropic ; les autres noms appartiennent à leurs propriétaires.

## In English

**Fondateur** ("founder" in French) is one Claude skill that runs a whole team. Say what you want in your own words. It picks among 75 methods, puts the right agents to work out of 20 and, when the stakes call for it, has the result checked by an agent that did not build it. You get it with what was verified and what was not. It never sends, publishes or deletes anything without your approval. It is slower than Claude alone: it trades time for care, and you choose how much.

The files are written in French; it answers in the language of your request. Install it with the two commands above, then type `/fondateur:fondateur`.

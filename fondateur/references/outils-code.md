# Outils du code : le bon, au bon moment

But : ne pas refaire à la main ce qu'un outil fait en une seconde, et ne pas croire un outil qui se trompe. Un outil par besoin, essayé le 31/12/2026 sur des projets à défauts plantés, sauf mention « non essayé ».

**Présent, sers-t'en. Absent, demande** : `npx` et `uvx` téléchargent l'outil sans l'ajouter au projet ; dis à la livraison ce qui a été téléchargé. Rien d'indispensable : la dernière colonne du §2 donne le repli.

**Garde la version écrite dans la commande.** Sans elle, `npx` et `uvx` prennent la dernière parue, même piégée une heure plus tôt. Celles d'ici ont été essayées. Pour une plus récente, choisis-la parue depuis une semaine au moins : `npm view <paquet> time --json`, ou l'historique sur pypi.org.

## 1. Déjà dans Fondateur, sans rien télécharger

`python3 <dossier Fondateur>/scripts/projet.py …`, Python 3.9 ou plus. Rien n'est modifié ni envoyé.

| Commande | Quand | Ce qu'elle évite |
|---|---|---|
| `carte <projet>` | une fois, en arrivant dans un code existant | vingt lectures pour trouver l'entrée, les commandes et les fichiers centraux ; donne sa sortie aux rôles |
| `impact <fichier>… --dossier <projet>` | avant de modifier un fichier partagé | l'écran oublié ; elle nomme les tests à rejouer |
| `controle <projet>` | **avant** la première modification, puis avant de livrer | de lancer un par un tests, types, style, format, scripts, secrets : tout part en même temps |
| `outils <projet>` | un contrôle manque | de proposer un outil déjà là |

- `controle` joue ce que le projet possède déjà, plus un contrôle intégré : fichier illisible, marqueur de fusion oublié, import vers un fichier absent ou à la mauvaise majuscule, clé en clair, lien mort. « NON JOUÉ » et « VIDE » (zéro test) ne sont pas des réussites.
- Tests longs : `--seulement integre,types,style` pendant le travail, le tout à la fin. Chaque contrôle a 100 secondes (`--delai`) : au-delà de deux minutes en tout, lance en arrière-plan.
- **Dossier reçu ou téléchargé : `python3 -I <dossier Fondateur>/scripts/projet.py … --inconnu`.** Sans `--inconnu`, `controle` lance les commandes du projet, donc le code de son auteur ; `-I` empêche Python de prendre un module dans le dossier courant. `controle_web.mjs` et `comparer.py --essayer` ont la même option : sans elle, ils lancent le Playwright du dossier courant.
- `--reseau` cherche aussi les failles connues : la liste des paquets part au registre.

## 2. Un besoin, un outil

| Besoin | Commande | À savoir | Sans lui |
|---|---|---|---|
| chercher dans tout le code | `rg -n "motif" -g '*.ts' .` (ripgrep) | **écris toujours le dossier**, même `.` (§3) ; respecte `.gitignore` : ajoute `-uu` pour tout voir | `git grep -n` |
| changer un motif de code partout, pas les textes | `npx --yes --package @ast-grep/cli@0.51.4 ast-grep run -p '$A == $B' -r '$A === $B' -l js src` | montre seulement ; `-U` écrit | à la main, fichier par fichier |
| fautes et mise en forme, JS et TS | `npx --yes @biomejs/biome@2.6.12 check src` | `--write` corrige ; garde ESLint et Prettier si le projet les a | `node --check` |
| fautes et mise en forme, Python | `uvx ruff@0.17.8 check .` et `uvx ruff@0.17.8 format --check .` | `--fix` corrige | `python3 -m compileall -q .` |
| types, TypeScript | `npx --no -- tsc --noEmit` | §3 : les deux tirets, et `references` dans `tsconfig.json` | rien |
| types, Python | `uvx ty@1.5.0 check` | rapide, encore jeune ; garde mypy ou pyright si le projet les a | rien |
| code, exports et paquets inutiles, JS et TS | `npx --yes knip@6.58.0` | une liste à examiner, pas à effacer | `git grep` par nom |
| code mort, Python | `uvx vulture@2.16 <dossier> --min-confidence 80` | accuse les routes et les fonctions appelées par un cadre | `git grep` par nom |
| paquets manquants ou en trop, Python | `uvx deptry@0.25.1 .` | | manifeste et imports |
| code copié | `npx --yes jscpd@5.4.4 src --threshold 3` | sans `--threshold`, code 0 même avec des copies | |
| fonctions trop compliquées | `uvx lizard@1.26.2 -C 15 -w src` | une trentaine de langages | plus de 50 lignes |
| scripts shell | `uvx --from shellcheck-py==0.12.0.1 shellcheck <scripts>` | GPL-3.0 : s'utilise, ne se recopie pas dans un produit | `bash -n` |
| GitHub Actions : erreurs, puis droits | `uvx --from actionlint-py==1.7.12.25 actionlint` et `uvx zizmor@1.33.1 --offline .` | l'un ne remplace pas l'autre | `projet.py controle` |
| migration PostgreSQL qui bloquerait | `npx --yes --package squawk-cli@2.77.0 squawk <fichiers.sql>` | ne connaît pas la taille des tables | `modules/base-de-donnees.md` §3 |
| clés et mots de passe, historique compris | `gitleaks git --redact --no-banner .` | programme à télécharger ; sa sortie complète nomme les auteurs | `projet.py controle` : fichiers actuels seulement |
| failles connues, JS | `npm audit --audit-level=high` | demande un fichier de verrouillage ; envoie la liste des paquets | |
| failles connues, tous langages | `osv-scanner scan source -L package-lock.json` | §3 : « 0 » sans réseau ne veut rien dire | |
| paquets en retard, JS | `npx --yes npm-check-updates@23.1.1` | montre seulement ; `-u` écrit | `npm outdated` |
| demandes de fusion, contrôles GitHub | `gh pr checks`, `gh run view <id> --log-failed` | non essayé : demande le compte de l'utilisateur ; créer ou fusionner attend son accord | site de GitHub |
| journal des changements | `npx --yes git-cliff@2.14.2 --unreleased` | un brouillon, à réécrire pour les utilisateurs | `git log --oneline` |
| environnement Python et versions fixées | `uv sync`, `uv run`, `uv add` | remplace pip, venv et pyenv | `python3 -m venv` |
| comparer la vitesse de deux commandes | `hyperfine 'commande A' 'commande B'` | programme à télécharger | `time`, cinq fois |
| liens morts d'une documentation | `lychee --offline <fichiers>` | sans `--offline`, il visite chaque site | `projet.py controle` |
| un écran dans un vrai navigateur | `scripts/controle_web.mjs` | `web.md` | |
| documentation d'une bibliothèque, à la bonne version | d'abord `node_modules/<paquet>/`, son `README.md` ou ses `docs` | context7, non essayé, envoie la question à un service | site officiel, à la bonne version |

Les familles suivantes s'ajoutent au projet, donc seulement si on le demande : tests d'API (Hurl, non essayé), crochets avant enregistrement (lefthook), règles de dépendance entre dossiers (dependency-cruiser).

## 3. Quand l'outil dit « tout va bien » à tort

Tous constatés ici :

- **`node --test tests/`** échoue sous Node 22 : le dossier est pris pour un fichier. `node --test` seul trouve les tests.
- **`tsc --noEmit`** ne contrôle **rien** quand `tsconfig.json` ne contient que des `references`, comme dans un projet Vite neuf. Il faut `npx --no -- tsc -b --noEmit`.
- **`npx --no` suivi directement de `tsc -b --noEmit`** finit avec le code 0 sans rien contrôler : une option placée juste après le nom de la commande est lue par `npx`. Écris `npx --no -- <commande> <options>`, avec les deux tirets.
- **`rg` sans dossier**, dans une session sans clavier, attend un texte qui ne viendra pas : la commande reste bloquée jusqu'au délai.
- **osv-scanner** sans accès à sa base affiche une erreur, puis « 0 vulnérabilité ». Hors ligne : `osv-scanner scan source --offline-vulnerabilities --download-offline-databases -L package-lock.json`, en laissant passer le premier téléchargement.
- **npm-check-updates** hors ligne finit avec le code 0.
- **repomix**, qui réunit un projet en un seul fichier, a laissé passer une clé dans son propre contrôle de secrets : relis le fichier avant de le donner à quelqu'un.
- **typos** corrige l'anglais, pas le français.
- **Le nom du paquet n'est pas toujours celui de la commande.** `squawk` vient du paquet `squawk-cli`, `actionlint` d'`actionlint-py`, `shellcheck` de `shellcheck-py` : écris la forme complète du tableau. Un nom deviné peut appartenir à n'importe qui.

Un outil n'est cru qu'après avoir trouvé un défaut que tu as planté sur une copie.

## 4. L'ordre qui fait gagner du temps

1. `carte`, une fois. `controle` : l'état de départ, qui dit ce qui était **déjà** rouge.
2. `impact` sur le fichier à modifier. Un test qui échoue, puis la correction.
3. Pendant le travail, seulement les tests concernés. À la fin, `controle` en entier.
4. Ce qui ne dépend de rien se lance ensemble : recherches, lectures, contrôles, agents. Deux agents qui écrivent : une copie de travail chacun, `modules/git-et-github.md` §2.
5. Un outil utile deux fois mérite une ligne dans le manifeste du projet, à version fixée, et dans le contrôle automatique : propose-le, une fois, à la livraison.

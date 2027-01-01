# integration-continue : les contrôles se jouent seuls à chaque envoi

**Ouvre ce module quand** on veut que les vérifications tournent sans y penser : « teste automatiquement à chaque modification », « mets en place GitHub Actions », « c'est rouge sur GitHub mais ça marche chez moi », « déploie tout seul après les tests ».
**Entrées** : le projet et ses commandes, l'hébergeur du code, ce qui doit bloquer une fusion. **Livrable** : le fichier de contrôle, essayé ici, avec la liste de ce que seul l'utilisateur peut régler et ce qui reste « non joué sur GitHub ».
**Équipe** : `deployeur` choisit ce qui tourne et quand, `developpeur` écrit et essaie, `gardien` contrôle les droits et les fuites.

## 1. Partir des commandes du projet

`python3 <dossier Fondateur>/scripts/projet.py carte <projet>` donne les commandes et leur origine. L'atelier lance **les mêmes** que la personne : une commande qui n'existe que sur GitHub n'est vérifiée par personne. Un projet sans test : ajoute d'abord un vrai test ; un contrôle vide rassure à tort.

Autre hébergeur : même contenu, autre fichier. GitLab `.gitlab-ci.yml`, Bitbucket `bitbucket-pipelines.yml`, Forgejo et Gitea `.gitea/workflows/`.

## 2. Le fichier

`.github/workflows/controle.yml`, accepté sans remarque par `actionlint` et `zizmor` :

```yaml
name: Contrôle
on:
  push: { branches: [main] }
  pull_request:
permissions: {}
concurrency:
  group: controle-${{ github.ref }}
  cancel-in-progress: true
defaults:
  run: { shell: bash }
jobs:
  controle:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    permissions: { contents: read }
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with: { persist-credentials: false }
      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
        with: { node-version-file: .nvmrc, cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npm test
      - run: npm run build
```

Python : remplace la partie Node par `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2`, puis `uv sync --locked`, `.venv/bin/ruff check .`, `.venv/bin/pytest`.

Empreintes relevées le 31/12/2026. Pour une plus récente : `git ls-remote --tags https://github.com/actions/checkout 'v7*'`. Une étiquette annotée a deux lignes : prends celle qui finit par `^{}`. Garde la version en commentaire, le robot de mise à jour s'en sert.

| Réglage | Sans lui |
|---|---|
| `permissions: {}` en haut, le minimum par tâche | un script du projet peut écrire dans le dépôt |
| `persist-credentials: false` | le jeton reste dans le dossier, lisible par chaque paquet installé |
| action fixée par son **empreinte complète** | une étiquette se déplace : le code lancé demain n'est pas celui d'aujourd'hui |
| `pull_request`, jamais `pull_request_target` avec le code reçu | un inconnu lance son code avec tes secrets |
| texte venu d'un inconnu (`github.event.*.title`, nom de branche) passé par `env:`, jamais dans `run:` | un titre de ticket devient une commande |
| `timeout-minutes`, `concurrency` avec annulation | une tâche bloquée consomme des heures |
| `npm ci`, `uv sync --locked` | d'autres versions que chez toi |
| `shell: bash` | la panne d'une commande avant une barre verticale passe inaperçue |

## 3. Aller vite

Rapide d'abord : le style avant les tests, les tests avant la construction. Tests longs : plusieurs tâches en parallèle, sans dépendre l'une de l'autre. Le cache de l'action d'installation suffit : ne garde pas `node_modules`. Un résultat lourd (capture, rapport) se dépose avec `if: failure()` et trois jours de conservation. Vise moins de cinq minutes : au-delà, on ne l'attend plus.

## 4. « Rouge là-bas, vert ici »

Lis la **première** erreur : `gh run list --limit 5`, puis `gh run view <id> --log-failed`. Causes, de la plus fréquente à la plus rare :

1. fichier oublié : il existe chez toi, `git status` le montre non suivi ou ignoré ;
2. majuscule : `./Prix` trouve `prix.js` sur Mac et Windows, pas sur Linux (`projet.py controle` le voit) ;
3. autre version de Node ou de Python ; fichier de verrouillage pas à jour ;
4. variable d'environnement absente, ou `CI=true` qui change les avertissements en erreurs ;
5. fuseau horaire (UTC là-bas), langue, ordre des tests, port déjà pris.

Reproduis dans une copie neuve, hors du projet : `git worktree add --detach <dossier neuf>`, qui n'y pose que les fichiers enregistrés. Mêmes versions, `CI=true TZ=UTC`, mêmes commandes. Ensuite, retire-la : `git worktree remove --force <dossier neuf>`.

## 5. Déployer après les contrôles

Tâche séparée, avec `needs: controle`, sur la branche principale seulement, dans un `environment` protégé où une personne approuve. **On déploie exactement ce qui a été testé** : dépose le paquet construit et son empreinte, reprends-le, ne le reconstruis pas. Pas d'annulation en cours de déploiement (`cancel-in-progress: false`). Préfère l'identité fournie par GitHub (OIDC) à une clé gardée en secret. Le premier lancement est manuel, avec l'accord de l'utilisateur : `modules/publication.md`.

## 6. Mises à jour

Un seul robot. `.github/dependabot.yml` : une fois par semaine, versions mineures groupées, et `cooldown: { default-days: 7 }`, car une version piégée est souvent retirée dans les jours qui suivent.

## Contrôle

- `python3 <dossier Fondateur>/scripts/projet.py controle <projet> --seulement integre,github` : rien à signaler. Avec les outils déjà installés : `actionlint` (essayé en 1.7.12) et `zizmor --offline .` (essayé en 1.33.1), code 0. S'il en manque un, demande à la personne si elle veut l'installer ; sinon, écris « non contrôlé » avec le nom de l'outil.
- Chaque `run:` a tourné ici, dans l'ordre, sur une copie neuve et avec la version annoncée.
- **Test faussé exprès sur une copie : la commande finit en erreur.** Ni `|| true`, ni `continue-on-error`, ni « 0 test ».
- Aucun secret dans le fichier ; ceux dont il a besoin sont listés par leur nom, avec l'endroit où les poser.
- Le bilan écrit « essayé ici, pas encore joué sur GitHub » tant qu'aucune exécution n'a été vue là-bas.

*Adapté de `github-actions-workflow-pro` (Bret Fisher, MIT) et de `setup-ci` (subinium/vibesubin, MIT), voir `THIRD_PARTY_NOTICES.md`.*

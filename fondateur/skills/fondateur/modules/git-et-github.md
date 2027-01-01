# git-et-github : garder une trace, revenir en arrière, publier une version

**Ouvre ce module quand** on parle d'enregistrer, d'annuler ou de partager du code : « enregistre mon travail », « fais une branche », « j'ai un conflit », « j'ai tout cassé, reviens en arrière », « prépare la demande de fusion », « sors une nouvelle version ».
**Entrées** : le dépôt, ce que la personne veut garder ou retrouver, les habitudes déjà visibles dans l'historique. **Livrable** : un historique propre, avec la liste de ce qui a été enregistré, envoyé ou laissé, et le geste inverse de chaque geste.
**Équipe** : `deployeur` décide ce qui part et le numéro de version, `developpeur` exécute, `verificateur` relit l'état du dépôt.

**Trois états, jamais confondus** : enregistré (`commit`, sur cette machine), envoyé (`push`, visible par d'autres), fusionné. Enregistre si on te l'a demandé ou si le projet travaille ainsi. **Envoyer, ouvrir une demande de fusion, fusionner, poser une étiquette publique : montre la commande exacte et attends l'accord.**

## 1. Avant tout geste

```bash
git status --short --branch; git stash list; git log --oneline -8; git remote -v; git worktree list
```

Un travail en cours que tu n'as pas fait appartient à quelqu'un : ne le mélange pas, ne le range pas ailleurs, demande. Les huit derniers messages montrent la langue et la forme attendues : suis-les.

## 2. Un sujet, une branche, des enregistrements courts

- Branche depuis la version à jour : `git fetch && git switch -c fix/total-arrondi origin/main`. Préfixes courants : `feat/`, `fix/`, `docs/`, `chore/`.
- **Ajoute les fichiers par leur nom**, jamais `git add -A` à l'aveugle : il emporte essais, journaux et `.env`. Puis relis ce qui part : `git diff --staged`.
- Un secret oublié ? `python3 <dossier Fondateur>/scripts/projet.py controle . --seulement integre,secrets`. Déjà enregistré, il est à **remplacer** chez son fournisseur : l'effacer du fichier ne suffit pas.
- Message : ce qui change et pourquoi, en une ligne de 70 caractères au plus. Sans habitude visible : `fix: arrondi du total avec remise`.
- À plusieurs sessions sur le même dépôt, une copie de travail chacune : `git worktree add ../projet-fix -b fix/x origin/main`. La réserve (`git stash`) est commune à toutes : ne t'en sers pas.

## 3. Revenir en arrière

| Situation | Geste | Son inverse |
|---|---|---|
| dernier enregistrement à refaire, **pas envoyé** | `git reset --soft HEAD~1` : le travail reste | `git reset --soft ORIG_HEAD` |
| enregistrement **déjà envoyé** à annuler | `git revert <id>` : il ajoute l'annulation | `git revert` de l'annulation |
| un fichier comme il était | `git restore --source=<id> -- <fichier>` | aucun si la version actuelle n'est pas enregistrée |
| enregistré sur la mauvaise branche, pas envoyé | `git switch -c feat/x`, puis `git branch -f main origin/main` | `git branch -f main feat/x` |
| « j'ai perdu mon travail » enregistré | `git reflog`, puis `git branch retrouve <id>` | supprimer la branche |
| fusion ou rebase mal parti | `git merge --abort`, `git rebase --abort` | recommencer |

Un travail jamais enregistré ne se retrouve pas : avant un geste risqué, enregistre-le sur une branche ou copie le dossier.

**Ces commandes détruisent.** N'en lance aucune sans l'accord de la personne, après lui avoir montré ce qui disparaîtra (`git status`, `git clean -nd`) : `reset --hard`, `clean -fd`, `checkout -- .`, `restore .`, `branch -D`, `stash drop`, `push --force`, et toute réécriture d'un historique partagé. `push --force-with-lease` refuse d'écraser le travail d'un autre : c'est le seul admis, sur ta branche, jamais sur la principale.

## 4. Un conflit

1. Regarde les trois versions : `git show :1:<f>` (ancêtre), `:2:<f>`, `:3:<f>`. **Pendant un `rebase`, `ours` désigne la branche sur laquelle tu te poses, et `theirs` ton propre travail** : l'inverse d'une fusion. Choisir « ours » d'office efface alors ce que tu voulais garder.
2. Comprends les deux intentions (`git log --merge -p -- <f>` pendant une fusion), puis écris une version qui les respecte toutes les deux.
3. `git diff --check` ne trouve plus de marqueur, les tests des **deux** côtés passent.
4. Fichier de verrouillage en conflit : ne le corrige pas à la main. Règle le manifeste, puis relance l'installation.

## 5. Demande de fusion

Petite, à jour, relisible en dix minutes. Texte : **ce qui change, pourquoi, comment le vérifier, risque et retour arrière**, une capture si un écran change. `gh pr create --draft` après l'accord ; `gh pr checks` pour l'état ; `gh run view <id> --log-failed` pour la cause d'un échec.

- Un contrôle **ignoré** (« skipped ») n'est pas un contrôle réussi.
- Un test instable se rejoue **une** fois. S'il passe alors, c'est un défaut à noter, pas une réussite.
- Remarques reçues : `modules/receiving-code-review.md`. Fusion par « squash » si le projet n'a pas d'autre habitude.

## 6. Sortir une version

1. Branche principale à jour, contrôles réussis **sur cet enregistrement-là**.
2. Numéro : correction → `1.4.3` ; ajout compatible → `1.5.0` ; ce qui marchait ne marche plus → `2.0.0`.
3. Journal pour les utilisateurs, pas une copie des messages. Brouillon : `git-cliff --unreleased` si git-cliff est déjà installé (essayé en 2.14.2), sinon `git log --oneline <dernière étiquette>..HEAD`. S'il manque et que la personne publie souvent, demande-lui si elle veut l'installer.
4. **Tous** les endroits qui portent le numéro changent dans un même enregistrement : `git grep -n -F "1.4.2"`.
5. `git tag -a v1.4.3 -m "…"`, puis l'envoi, avec accord.
6. **Une étiquette publiée ne se déplace jamais** : quelqu'un l'a déjà téléchargée. Une erreur se corrige par une version de plus.

## Contrôle

- `git log --stat origin/main..HEAD` ne montre que les fichiers du sujet ; `git status` est vide, ou chaque reste est expliqué.
- `python3 <dossier Fondateur>/scripts/projet.py controle .` passe sur la branche finale, pas seulement avant le conflit.
- Après un retour arrière : la chose à retrouver est ouverte et relue, et rien d'autre n'a disparu (comparaison avec l'état noté au §1).
- Le bilan dit pour chaque enregistrement : local, envoyé ou fusionné.
- Aucune commande de la liste « détruisent » n'a tourné sans accord écrit dans la conversation.

*Adapté de `ship-cycle` (subinium/vibesubin, MIT) ; liste des commandes qui détruisent d'après `cc-safety-net` (kenryu42, MIT). Voir `THIRD_PARTY_NOTICES.md`.*

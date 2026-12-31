# ai-regression-testing : un test qui ne répète pas l'erreur de celui qui a codé

**Ouvre ce module quand** on dit « ce bug est revenu », « c'était corrigé et ça recasse », ou quand du code écrit ou corrigé par un agent va être livré sans qu'un test indépendant tienne le défaut fermé.
**Entrées** : le symptôme, la règle ou le contrat, la version d'avant et la version corrigée. **Livrable** : un test rangé dans la suite du projet, la source de sa valeur attendue, et la preuve qu'il échoue avant et passe après.
**Équipe** : `testeur` décide ce qui doit rester vrai et écrit le test, `casseur` essaie de le tromper. Ni l'un ni l'autre n'a écrit la correction.

Celui qui écrit le code puis le relit porte la même idée fausse dans les deux gestes : « ça a l'air correct », et le défaut reste. Un test de non-régression (il empêche un défaut de revenir) ne vaut que s'il vient d'ailleurs.

## 1. Séparer les sources

Le `testeur` reçoit le symptôme, la règle et la façon de lancer le programme. Il ne reçoit **ni** la correction, **ni** son explication, **ni** la sortie actuelle. Il écrit d'abord ce qui doit être vrai, et n'ouvre le code qu'ensuite, pour brancher le test.

| D'où vient la valeur attendue | Ce qu'elle prouve |
|---|---|
| Règle écrite : contrat, brief, barème | beaucoup : cite-la |
| Calcul à la main, ou par un autre outil | beaucoup : laisse le calcul en commentaire |
| Ancienne version jugée bonne | un peu : elle fige aussi ses défauts |
| Sortie du code à tester, recopiée | **rien** : le code fait ce qu'il fait |

Pas de règle écrite ? Pose la question au rôle qui la connaît avant d'écrire le test.

## 2. Viser les angles morts

Commence là où un défaut a été trouvé, car ils reviennent par familles, puis là où une erreur coûterait cher. Ne vise pas un pourcentage de couverture.

| Angle mort | Exemple | Ce que le test exige |
|---|---|---|
| Deux chemins, un seul corrigé (le plus fréquent) | démonstration et réel, création et modification, web et mobile | les **mêmes** exigences sur chacun |
| Champ ajouté à la réponse, oublié dans la requête à la base | la page affiche toujours « non renseigné » | présent, **et** avec la bonne valeur |
| Erreur affichée, anciennes données restées | la liste de l'onglet précédent sous le message | liste vidée, ou marquée périmée |
| Affichage en avance, sans retour | la ligne disparaît alors que le serveur a refusé | elle réapparaît |
| Type forcé qui cache un vide | un « texte » qui vaut `null` | le cas vide a son propre résultat |
| Test affaibli pour passer au vert | vérification retirée, test sauté, tolérance élargie | rien : relis les tests modifiés, §5 |

Pour l'oubli dans la requête, nomme la colonne ajoutée. `SELECT *` fait passer le test, mais expose aussi toutes les colonnes à venir.

## 3. Écrire le test

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { lirePanier } from '../src/panier.js';
// BUG-014 : la remise de 10 % disparaissait quand le panier était relu depuis la base.
const cas = [                                          // attendu calculé à la main, en centimes
  { id: 'fictif-1', lignes: 1, attendu: 7200 },        // 2 x 40,00 = 80,00 ; moins 10 %
  { id: 'fictif-2', lignes: 2, attendu: 2250 }];       // 15,00 + 10,00 = 25,00 ; moins 10 %
for (const source of ['memoire', 'base'])              // les deux chemins, la même exigence
  for (const { id, lignes, attendu } of cas)
    test(`BUG-014 remise gardée, ${id} lu en ${source}`, async () => {
      const panier = await lirePanier(id, { source });
      assert.equal(panier.lignes.length, lignes);      // témoin : le cas n'est pas vide
      assert.equal(panier.totalCentimes, attendu);
    });
```

- Le nom porte la référence du défaut et le symptôme, pas la solution.
- Deux exemples au moins : avec un seul, une valeur écrite en dur passerait.
- Le test juge le **résultat visible** (réponse, fichier, écran), pas la façon de l'obtenir.
- Horloge, hasard et réseau sont fixés. Quelques secondes au plus : un test lent finit par ne plus être lancé.
- Le « réel » se joue contre une base locale ou un faux service écrit d'après son contrat.

## 4. Prouver qu'il voit le défaut

À lancer en une seule commande, car la variable ne passe pas à la suivante :

```bash
AVANT="$(mktemp -d)/avant"
git worktree add --detach "$AVANT" <version d'avant la correction>
mkdir -p "$AVANT/tests" && cp tests/bug-014.test.js "$AVANT/tests/"
(cd "$AVANT" && node --test tests/bug-014.test.js); echo "avant : code $?"    # attendu : 1, avec « 8000 !== 7200 »
node --test tests/bug-014.test.js; echo "après : code $?"                     # attendu : 0
git worktree remove --force "$AVANT"
```

L'échec doit nommer le symptôme. « Module introuvable » est la mauvaise raison : la copie n'a pas les dépendances, relie-les (`ln -s "$PWD/node_modules" "$AVANT/"`, dans la même commande). Sans historique, remets le défaut à la main dans une copie.

Puis le `casseur`, sur une copie, une altération à la fois : corriger un seul des deux chemins, rendre une liste vide, écrire la bonne valeur en dur, inverser une comparaison. Chacune doit faire échouer un test. Une altération qui passe est un trou : le `testeur` complète, sans regarder la correction. La méthode détaillée est dans `modules/ecrire-des-tests-qui-tranchent.md`.

## 5. Écarter les tests qui trompent

| Piège | Remède |
|---|---|
| `if (liste.length > 0) { … }` : vert quand la liste est vide | exige d'abord la taille |
| Présence du champ vérifiée, pas sa valeur | compare la valeur |
| Mode démonstration forcé dans les réglages de test | le vrai chemin n'est jamais joué : ajoute-le |
| Faux service qui rend ce que le code espère | écris-le d'après la documentation du service |
| Instantané (sortie enregistrée) mis à jour d'office | lis la différence avant d'accepter |
| Test modifié avec le code, par la même main | `git diff <avant> -- tests/` relu par le `casseur` |

Un mode démonstration qui accepte une identité par simple en-tête ne doit jamais pouvoir s'allumer en service : vérifie qu'il est refusé avec les réglages réels.

## 6. Garder l'ordre

Tests et construction d'abord, relecture ensuite. S'ils échouent, la relecture attend : un défaut trouvé par la machine ne demande aucun jugement. Chaque défaut corrigé laisse un test ; quand la correction touche une action partagée, passe aussi par `modules/comme-codex.md`.

Hors du code, même principe : un contrôle de tableau compare à un total refait par une autre voie, jamais à la cellule qu'il surveille.

## Contrôle

- Le test échoue sur la version d'avant avec un message qui cite le symptôme, et passe sur la corrigée ; les deux sorties sont gardées.
- Chaque valeur attendue a sa source à côté d'elle : règle citée ou calcul refait.
- Les chemins sont listés et chacun apparaît dans les tests joués ; le nombre de tests joués est donné.
- Au moins trois altérations essayées, avec le nombre détecté ; les survivantes sont expliquées.
- Aucun test n'a été retiré, sauté ni assoupli depuis la version d'avant.
- L'auteur du test n'est pas l'auteur de la correction ; sinon, écris « auto-contrôle ».

*Adapté de `ai-regression-testing` (Affaan Mustafa, MIT), voir `THIRD_PARTY_NOTICES.md`.*

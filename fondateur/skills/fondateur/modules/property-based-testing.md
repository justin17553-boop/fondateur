# property-based-testing : vérifier une règle sur des centaines de cas générés

**Ouvre ce module quand** un calcul, un tri, un import, une conversion ou un contrôle de saisie doit rester juste pour **toutes** les entrées, quand on dit « ça marche avec mes exemples, mais avec le reste ? », ou quand un test de ce type échoue et qu'on ne sait pas qui a tort.
**Entrées** : la fonction, ce qu'elle promet (consigne, documentation, types), l'outil de test du projet. **Livrable** : des tests qui énoncent une règle et la rejouent sur des centaines de cas, la liste des règles tenues, et chaque échec réduit au plus petit cas avec son verdict.
**Équipe** : `testeur` choisit la règle et écrit les tests, `casseur` les éprouve en abîmant le code sur une copie. Un défaut trouvé dans le code part chez `developpeur`.

Un test par l'exemple vérifie un point. Une **propriété** énonce une règle vraie pour toutes les entrées ; un **générateur** fabrique les cas et cherche celui qui la casse. Cela ne vaut que si le code porte une telle règle. Sinon, garde des exemples et dis-le : c'est un résultat valable.

## 1. Choisir la règle

| Règle | Forme | Exemple fictif |
|---|---|---|
| Aller-retour | `lire(ecrire(x)) == x` | un journal exporté puis réimporté est identique |
| Référence | `nouveau(x) == ancien(x)` | calcul réécrit plus vite, mêmes totaux |
| Répétition sans effet | `f(f(x)) == f(x)` | importer deux fois le même relevé n'ajoute rien |
| Invariant (vrai avant et après) | `debit == credit` | toute écriture, quelle que soit la pièce |
| Facile à vérifier | `est_trie(trier(x))` | liste triée, avec les mêmes éléments qu'au départ |
| Ordre indifférent | `f(a, b) == f(b, a)` | fusionner deux relevés |
| Regroupement indifférent | `f(f(a, b), c) == f(a, f(b, c))` | additionner par jour puis par mois |
| Élément neutre | `f(x, vide) == x` | ajouter un fichier vide |

Force croissante : ne plante pas, garde le type, invariant, répétition sans effet, aller-retour ou référence. Prends la plus forte que le code **promet**. « Ne plante pas » seul justifie rarement le travail.

## 2. Rendre la règle accessible

Souvent la règle existe, mais le rangement du code la cache. Propose un de ces gestes, nomme la règle qu'il débloque, et laisse l'utilisateur décider. `developpeur` le fait, pas toi :

1. séparer le calcul des lectures et des écritures (base, fichier, réseau), le plus rentable ;
2. ajouter l'inverse qui manque, un `lire` pour un `ecrire`, même s'il ne sert qu'au test ;
3. construire une valeur structurée, puis la mettre en texte, au lieu de coller des morceaux de texte ;
4. renvoyer une nouvelle valeur au lieu de modifier celle reçue ;
5. passer la limite en paramètre : le générateur pourra l'amener à 0, à 1 et au maximum.

Ne le propose pas pour gagner seulement « ne plante pas », ni si une interface publique casse. S'il faut tout réorganiser, dis-le une fois. Après un geste, relance les tests existants.

## 3. Écrire le test

```python
from hypothesis import example, given, settings, strategies as st

@given(total=st.integers(0, 10_000_000), parts=st.integers(1, 48))
@example(total=0, parts=1)
@example(total=100, parts=3)
@settings(max_examples=200, deadline=None)
def test_repartir_ne_perd_aucun_centime(total, parts):
    r = repartir(total, parts)          # montants en centimes entiers
    assert sum(r) == total
    assert len(r) == parts and max(r) - min(r) <= 1
```

```js
import * as fc from 'fast-check';
const ligne = fc.record({ piece: fc.uuid(), centimes: fc.integer() });
test("importer deux fois n'ajoute rien", async () => {
  await fc.assert(fc.property(fc.array(ligne), (lignes) => {
    const une = importer([], lignes);
    assert.deepEqual(importer(une, lignes), une);
  }), { numRuns: 200, examples: [[[]]] });
});
```

- **Contrainte dans le générateur**, pas dans un filtre : `st.integers(min_value=1)`, pas `assume(x > 0)`. Le filtre sert seulement à relier deux valeurs déjà tirées.
- **Bords épinglés** : vide, un seul élément, tous identiques, zéro, négatif, maximum représentable. `@example` les rejoue à chaque passage.
- **Nombre de cas** : 10 pendant l'écriture, 200 avant de livrer, 1 000 la nuit. `deadline=None` si la fonction travaille vraiment, sinon une machine lente fait échouer un code juste.
- **Chemin d'erreur** : donne un contenu quelconque à un lecteur de fichier. Attendu : il réussit ou lève **l'erreur documentée**, jamais une autre, jamais un blocage.

## 4. Repérer un test qui ne prouve rien

| Défaut | Gravité | Signe |
|---|---|---|
| Toujours vrai | critique | `assert r == r` |
| À vide | critique | un filtre rejette presque tout ou se contredit ; l'alerte `filter_too_much` a été éteinte |
| Jamais attendu | critique | `fc.assert` sans `await` : depuis la version 5 de fast-check, le test passe avant la fin du contrôle |
| Rien n'est comparé | haute | la fonction est appelée, puis plus rien |
| Calcul recopié | haute | `assert ajouter(a, b) == a + b` |
| Règle trop faible | moyenne | la longueur est vérifiée, pas l'ordre |
| Trop peu de cas | basse | `max_examples=5` |

Dans le suivi (`references/relais.md` §6), critique et haute s'écrivent `grave`, moyenne et basse `mineur`.

Exception : `f(x) == f(x)` est un vrai test si le résultat peut dépendre de l'heure, d'un hachage ou de l'ordre d'un ensemble. Signale aussi l'égalité exacte entre nombres à virgule.

## 5. Un échec : qui a tort ?

L'outil réduit le cas au plus simple (`total=100, parts=3`). Épingle-le avant toute correction. Puis cherche ce que le code promet, dans cet ordre d'autorité : règle extérieure (format, norme), types, documentation, tests existants, nom de la fonction (indice faible).

| Constat | Verdict et suite |
|---|---|
| une promesse écrite est violée | **code faux** : cas réduit et phrase citée, à `developpeur` |
| le cas viole une condition écrite, ou n'existe pas en vrai | **générateur trop large** : le resserrer |
| la règle contredit la documentation ou le type | **règle fausse** : la corriger |
| ce bord n'a jamais été décidé (arrondi, date vide) | **contrat ambigu** : poser la question |
| une fonction voisine fait autrement | **à signaler**, avec le doute |

Donne aussi les cas incertains. Reviennent souvent : caractère spécial isolé, très petit nombre (`1e-320`), dernier élément perdu.

## 6. Prendre l'outil du projet

Python : Hypothesis. JavaScript et TypeScript : fast-check. Java : jqwik. C# : FsCheck. Kotlin : Kotest. Go : rapid. Rust : proptest. Ruby : PropCheck. Jamais un second outil à côté du premier. Si le projet n'en a pas, c'est une dépendance de plus : propose-la une fois, avec la règle précise, et attends l'accord. Sans accord : une boucle de 200 tirages à graine fixe et notée, plus les bords épinglés. On y perd la réduction du cas.

## Contrôle

- Sur une copie, `casseur` abîme le code (signe inversé, dernière ligne oubliée, arrondi changé) : chaque altération fait rougir au moins une règle, ou elle est expliquée.
- Le nombre de cas joués est montré : `pytest --hypothesis-show-statistics`, ou un compteur dans la règle.
- Chaque règle cite la promesse d'où elle vient (phrase ou `fichier:ligne`).
- Chaque échec a son cas réduit, épinglé, et un verdict du tableau 5.
- Les tests qui existaient avant passent toujours.

*Adapté de `property-based-testing` (Trail of Bits), traduit et condensé. Ce fichier reste sous licence CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.fr), voir `THIRD_PARTY_NOTICES.md`.*

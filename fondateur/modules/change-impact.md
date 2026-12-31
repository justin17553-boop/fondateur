# change-impact : recenser les consommateurs et les effets voisins

**Ouvre ce module quand** on demande « si je change ça, qu'est-ce qui casse ? », « renomme cette colonne », « passe le tarif à 55 € partout », ou quand la modification touche ce que d'autres utilisent : fonction partagée, champ d'API, base de données, connexion, colonne d'un tableau, modèle de document, prix.
**Entrées** : le changement voulu, le projet ou les fichiers. **Livrable** : une carte d'impact avec ses preuves, la liste de ce qui doit rester identique, puis l'écart entre l'impact prévu et la modification réelle.
**Équipe** : `coordinateur` dresse la carte et fixe le périmètre, `developpeur` modifie, `testeur` rejoue les consommateurs et compare au prévu.

Un consommateur est tout ce qui lit, recopie ou calcule à partir de la chose changée : un programme, une formule, un document, une personne. La carte se dresse **en lecture seule**, avant la première modification.

## 1. Nommer le changement

Écris une ligne : `<chose> : de <avant> à <après>, à partir de <quand>`. Puis classe-la.

| Nature | Exemple | Danger |
|---|---|---|
| Nom ou place | la colonne `nom` devient `nom_complet` | panne visible chez ceux qui lisent l'ancien nom |
| Forme | un texte devient un nombre, `JJ/MM` devient `AAAA-MM-JJ` | panne, ou valeur mal lue |
| Sens | `prix` passe de hors taxes à toutes taxes, même nom | **rien ne casse, tout devient faux** |
| Comportement | tri, arrondi, délai, texte d'une erreur | ceux qui s'y fiaient sans l'avoir dit |

Un changement de sens prend un nouveau nom : c'est la seule façon de voir qui n'a pas suivi.

## 2. Chercher les consommateurs, preuve à l'appui

Pars d'une recherche, jamais de ta mémoire ni du nom des dossiers. Le `coordinateur` n'a pas de terminal : il lit et cherche, et le `developpeur` lance pour lui les commandes et le script ci-dessous.

| Ce qui change | Où chercher |
|---|---|
| Fonction, composant, réglage | imports, appels, réexportations, tests, tâches planifiées, fichiers générés |
| Champ ou route d'API | clients web et mobile, versions d'application déjà installées, webhooks (appels venus d'un autre service), scripts |
| Table ou colonne de base | requêtes, vues, déclencheurs, exports, cache, outils d'analyse |
| Colonne ou feuille d'un tableau | formules, plages nommées, tableaux croisés, graphiques, validations, mises en forme, macros, autres classeurs, export relu ailleurs |
| Modèle de document | champs de fusion, automatisme qui le remplit, traductions, exemplaires déjà remis |
| Tarif, taux, règle | page de prix, devis en cours, factures récurrentes, paiement en ligne, calcul de marge, e-mails types, contrats signés |

```bash
git grep --untracked -nwE "prix_ht|prixHt|PRIX_HT"      # le nom et ses variantes d'écriture
git grep --untracked -nE "[\"']prix_|_ht[\"']"          # noms fabriqués : "prix_" + type
git log --oneline -S"prix_ht"               # depuis quand, et pourquoi
```

Un classeur `.xlsx` est une archive de fichiers XML. Ce script y cherche formules, noms, graphiques, validations, mises en forme et sources de tableaux croisés, avec la cellule quand il y en a une :

```python
# python3 -I script.py classeur.xlsx 'Tarifs|\bC\$?[0-9]'
import re, sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
motif = (r'(?:<c r="(\w+)"[^>]*>)?<(?:\w+:)?(?:f|formula\w*|definedName)\b[^>]*>([^<]+)<'
         r'|<worksheetSource ([^>]*)')
for nom in z.namelist():
    if nom.endswith('.xml'):
        for m in re.finditer(motif, z.read(nom).decode('utf-8', 'replace')):
            trouve = m[2] or m[3]
            if re.search(sys.argv[2], trouve): print(nom, m[1] or '-', trouve)
```

`xl/workbook.xml` donne le nom des feuilles, dans l'ordre. Dans sa propre feuille, une formule ne cite pas le nom de la feuille : cherche aussi la lettre de colonne. Une formule recopiée vers le bas peut n'apparaître qu'une fois.

**Ce qu'aucune recherche ne montre** : un nom fabriqué pendant l'exécution, un autre dépôt, un outil sans code, une requête enregistrée, une personne qui recopie le chiffre. Demande-le, ou note `non vérifié`.

## 3. Passer les six questions

1. **Appelants** : qui l'utilise, et qui utilise ceux-là ? Remonte de deux niveaux.
2. **Données** : que deviennent les lignes anciennes, l'historique, le cache ? Une facture d'hier garde-t-elle le taux d'hier ?
3. **Échanges** : quel fichier, message ou service transporte cette valeur ? Qui l'écrit, qui la lit ?
4. **Preuves** : quel test ou quel chiffre dira que c'est juste ? Lequel ne doit surtout pas bouger ?
5. **Documents** : aide, conditions de vente, mentions, modèles.
6. **Mise en service** : dans quel ordre, avec quelle période commune, comment revenir, qu'est-ce qui ne se rattrape pas ?

## 4. Écrire la carte

| N° | Consommateur | Preuve | Effet | À faire | Contrôle | État |
|---|---|---|---|---|---|---|
| I1 | facture mensuelle | `facture.py:42` | lit l'ancien nom | adapter | facture fictive recalculée | confirmé |
| I2 | tableau de marge | feuille « Marge », C2:C40 | prend un prix TTC pour un prix HT | corriger la formule | total de mars refait à la main | confirmé |
| I3 | application déjà installée | versions en service inconnues | champ absent | garder l'ancien champ | appel avec l'ancienne version | non vérifié |

`confirmé` : vu dans un fichier. `probable` : déduit, dis de quoi. `non vérifié` : pas pu regarder. Ajoute dessous **« Ne doit pas changer »** : devis signés, factures émises, totaux des mois clos. C'est la liste de contrôle du `testeur`.

Petit changement : cinq lignes dans ta réponse suffisent. En équipe, la carte va dans `.fondateur/00-cadrage.md` (`references/relais.md`). N'ouvre pas un document de plus que personne ne tiendra à jour.

## 5. Décider

| Constat | Décision |
|---|---|
| Consommateurs tous connus et modifiables ensemble | tout change dans le même lot |
| Un consommateur hors de ta main (client, application installée, fichier déjà envoyé) | l'ancien et le nouveau coexistent : `modules/deprecation-and-migration.md` |
| Données transformées, connexion, paiement, échange avec l'extérieur | retour arrière écrit **et essayé sur une copie** avant de commencer ; s'il manque, c'est bloquant |
| Un `non vérifié` touche de l'argent, un accès ou des données | lève le doute ou pose la question, ne parie pas |

## 6. Comparer au prévu, après coup

`git diff --stat <départ>`, où `<départ>` est le commit d'avant le travail, donne les fichiers touchés ; `git status --short -uall` y ajoute les nouveaux (`??`). Rapproche ces deux listes de la carte.

- **Touché, absent de la carte** : modification inutile à retirer, ou impact oublié à ajouter et à contrôler.
- **Dans la carte, ni touché ni contrôlé** : travail non fini.
- **Ancien nom** : relance la recherche du §2. Il ne reste que les mentions voulues.
- **Provisoire** : chaque bout de code temporaire ou colonne en double a une condition de retrait.
- **Problème de départ** : il est résolu, et pas seulement « la commande est passée ».

Hors code, compare deux copies nourries des mêmes données fictives, avant et après : seuls les résultats annoncés ont bougé.

## Contrôle

- Chaque ligne de la carte renvoie à un `fichier:ligne`, à une cellule ou à une réponse reçue, sinon elle porte `non vérifié`.
- La recherche de l'ancien nom, relancée après la modification, ne rend que des mentions expliquées.
- Chaque fichier des deux listes du §6 correspond à une ligne de la carte.
- Un consommateur direct et un indirect ont été rejoués et rendent le résultat attendu.
- Chaque élément de « Ne doit pas changer » rend la même valeur avant et après, sur la même entrée.
- Le retour arrière a été joué sur une copie, ou l'effet irréversible est nommé en tête de la remise.

*Adapté de `change-impact` (Affaan Mustafa, MIT), voir `THIRD_PARTY_NOTICES.md`.*

# Données et tableurs

## 1. Regarder avant de calculer

Repère : ce que représente une ligne, unités, période, colonnes clés (sont-elles vraiment uniques ?), valeurs manquantes, bouche-trous (0, -1, 9999, « N/A »), doublons, dates futures, textes dans les colonnes de nombres, formats de date, lignes de total mêlées aux données.

```bash
python3 <dossier Fondateur>/scripts/tableau.py profil donnees.csv
python3 <dossier Fondateur>/scripts/tableau.py agrege donnees.csv --groupe region --valeur ca --fonction somme
```

Le script lit CSV et TSV sans dépendance, reconnaît `1 234,56` et `1,234.56`, et s'arrête quand un format est ambigu, qu'une ligne est irrégulière ou que des devises sont mélangées. Pour un classeur `.xlsx`, sers-toi du moyen déjà disponible dans la session pour ce format, ou d'une bibliothèque déjà installée, par exemple openpyxl. Sinon, demande un export CSV.

Pièges propres aux classeurs : feuilles et colonnes masquées, nombres stockés en texte (une somme les ignore sans prévenir), ligne de total mêlée aux données, formule dont la valeur enregistrée est périmée.

**Relire un classeur reçu**, cinq défauts que l'œil manque : somme qui s'arrête une ligne trop tôt, total qui additionne aussi des sous-totaux, nombre tapé à la main au milieu de formules, formule différente de ses voisines, total des lignes différent du total des colonnes. Compare une cellule à celles qui font **le même travail**, puis trie : erreur, voulu, à confirmer. Une ligne de total diffère normalement de ses voisines.

**Classeur que tu livres** : de vraies formules, recalculées et sans erreur, les hypothèses dans leur propre feuille, et une feuille « Contrôles » dont chaque ligne rend VRAI ou FAUX. Regarde son rendu : colonnes coupées, pages vides à l'impression.

Garde l'original intact. Écris chaque nettoyage : règle appliquée et nombre de lignes touchées.

## 2. Analyser

Reformule la question en mesure précise : numérateur, dénominateur, filtre, période. Garde la requête ou le script qui produit chaque chiffre.

Erreurs fréquentes :

- jointure qui duplique des lignes : compare le nombre de lignes avant et après ;
- moyenne de moyennes : repars des lignes, ou pondère ;
- période incomplète comparée à une période complète ;
- pourcentage sans sa base, ou base qui change en route ;
- « vide » confondu avec « zéro » : une donnée absente se dit, elle ne compte pas pour 0 ;
- export coupé ou réponse limitée : elle ne décrit que sa tranche, compare au nombre total annoncé ;
- total repris d'une étape précédente et divisé par un périmètre plus étroit ;
- corrélation racontée comme une cause ;
- petit effectif : montre le nombre, évite le pourcentage.

## 3. Vérifier par un second chemin

Recalcule les chiffres cités autrement : autre outil, autre découpage, ou total égal à la somme des parties. Relire la même formule ne compte pas. Si les deux chemins diffèrent, cherche la cause avant de livrer.

Si l'analyse doit être partagée ou servir à décider, relis la synthèse avant de la remettre ; en équipe, c'est le travail du `verificateur`. À contrôler : la réponse porte sur la question posée, le périmètre et les dates sont écrits, chaque pourcentage a sa base, les chiffres cités sont retrouvés par un second calcul, les graphiques ne trompent pas, les limites sont dites. La personne demande ou accepte un skill de relecture : sers-t'en en plus.

## 4. Rédiger la synthèse

1. La réponse, en une ou deux phrases avec les chiffres décisifs.
2. Un tableau ou un graphique utile. Axe des barres à zéro, unités visibles, source.
3. Ce que les données ne permettent pas de dire.
4. Anomalies et traitement choisi.

Chaque chiffre du texte existe dans les calculs, avec le même arrondi. Sépare le constat de l'interprétation. Ne complète pas une donnée manquante par une valeur plausible.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `analytics.md` | chiffres d'audience, plan de mesure |
| `property-based-testing.md` | import ou calcul à éprouver |
| `base-de-donnees.md` | des données qui doivent durer : tables, règles, requêtes |
| `customer-research.md` | textes libres : avis, réponses ouvertes |

*Liste des erreurs fréquentes et contrôle avant partage adaptés en partie de validate-data (Anthropic, Apache-2.0), voir `THIRD_PARTY_NOTICES.md`.*

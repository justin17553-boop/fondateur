# deprecation-and-migration : remplacer l'ancien sans couper personne

**Ouvre ce module quand** on dit « supprime l'ancienne version », « renomme cette colonne alors que le site tourne », « on change d'outil », « arrête cette fonction », ou quand l'ancien et le nouveau doivent vivre ensemble un moment.
**Entrées** : ce qui part, ce qui le remplace, la carte des consommateurs (`modules/change-impact.md`), une mesure d'usage. **Livrable** : un plan de transition par étapes, avec les versions compatibles, le retour arrière essayé, l'avis aux utilisateurs en brouillon et la condition de retrait, écrite dans un fichier du projet, pas dans ta mémoire.
**Équipe** : `coordinateur` décide du niveau et du calendrier, `developpeur` écrit les étapes, `testeur` joue chaque étape avec l'ancien et le nouveau.

Rien ne part en production d'ici : migrations, envois et suppressions sont préparés, essayés sur une copie, montrés, puis attendent l'accord.

## 1. Décider

| Question | Oui | Non, ou on ne sait pas |
|---|---|---|
| L'ancien rend-il un service que rien d'autre ne rend ? | garde-le et confie-le à quelqu'un | continue |
| Un remplaçant couvre-t-il les usages essentiels, et a-t-il servi pour de vrai ? | continue | construis-le d'abord, n'annonce rien |
| Sait-on qui s'en sert, et combien de fois ? | continue | mesure : journaux, recherche dans le code, comptes actifs. Sans mesure, pas de retrait |
| Le garder deux ans coûte-t-il plus que le passage (failles, pannes, double travail) ? | continue | laisse-le, sans rien y ajouter |

| Niveau | Quand | À fournir |
|---|---|---|
| Conseillé, par défaut | l'ancien est stable, rien ne presse | avertissement et guide, sans date ferme |
| Obligatoire | faille, blocage, entretien intenable | date de retrait, guide, outil de passage, aide |

Celui qui retire l'ancien fait passer ses utilisateurs, ou leur garde une compatibilité. Annoncer une date et les laisser se débrouiller n'est pas une migration.

Du code sans responsable, sans modification depuis six mois, aux tests en échec, mais encore utilisé ne reste pas en l'état : un responsable, ou un plan de retrait.

## 2. Choisir la forme de la transition

| Forme | Quand | Retour arrière |
|---|---|---|
| **Adaptateur** : l'ancienne entrée appelle le nouveau | beaucoup d'appelants, ou hors de ta main | rebrancher l'ancien derrière la même entrée |
| **Paliers** : 0, 10, 50, 100 % du trafic | service fréquenté, erreurs mesurées | redescendre d'un palier |
| **Interrupteur** : un réglage choisit l'ancien ou le nouveau, compte par compte | essai avec quelques comptes | couper l'interrupteur |
| **Élargir puis réduire** | colonne, table, format de fichier | §3 |
| **Double tenue** : les deux outils remplis en parallèle | changement de logiciel ou de tableur | l'ancien est resté à jour |

Un même compte reste toujours du même côté : tirage sur son identifiant, pas au hasard à chaque visite. Écris avant de commencer le seuil qui fait redescendre, par exemple « deux fois plus d'erreurs pendant cinq minutes ».

## 3. Données : élargir, copier, réduire

Renommer une colonne d'un coup casse : pendant la mise en service, l'ancien et le nouveau code tournent ensemble, et l'un des deux cherche une colonne absente. Exemple, `nom` devient `nom_complet` :

| Étape, mise en service à part | Base | Code | Retour arrière |
|---|---|---|---|
| 1. Élargir | ajoute `nom_complet`, vide autorisé | inchangé | retirer la colonne vide |
| 2. Écrire aux deux | inchangée | écrit les deux, lit `nom` | code de l'étape 1 |
| 3. Copier l'existant | copie `nom` par lots | inchangé | rien à défaire |
| 4. Lire le nouveau | inchangée | lit `nom_complet`, écrit les deux | code de l'étape 2 : `nom` est resté à jour |
| 5. Cesser d'écrire l'ancien | **avant** : `nom` accepte le vide, s'il était obligatoire | n'écrit plus `nom` | recopier `nom_complet` vers `nom` partout où ils diffèrent, puis code de l'étape 4 |
| 6. Réduire | supprime `nom`, seule, plus tard | ne cite plus `nom` | aucun sans sauvegarde |

L'étape 2 est en service partout avant la 3 : sinon, une ligne créée pendant la copie n'aurait jamais sa nouvelle valeur. S'il reste un écart après la copie, une ancienne version écrit encore : trouve-la avant de recommencer.

```sql
-- Étape 3, à relancer jusqu'à 0 ligne touchée (PostgreSQL, SQLite ; MySQL s'écrit autrement)
UPDATE clients SET nom_complet = nom WHERE id IN
  (SELECT id FROM clients WHERE nom_complet IS NULL AND nom IS NOT NULL ORDER BY id LIMIT 1000);
-- Avant l'étape 4, doit rendre 0
SELECT count(*) FROM clients WHERE nom_complet IS DISTINCT FROM nom;
```

- Ajouter peut aller avec n'importe quelle mise en service. Supprimer ou renommer part **seul**, après.
- Chaque étape a sa commande de retour (`down`), **jouée** sur une copie. Un `down` rend la forme, pas le contenu : après une suppression il recrée une colonne vide. Sauvegarde donc ce qui part, et essaie la restauration.
- Une seule mise à jour sur des millions de lignes bloque la table : lots, pauses, durée mesurée sur une copie de même taille.
- **PostgreSQL, grosse table.** Rapide : ajouter une colonne vide ou avec une valeur par défaut fixe, retirer une colonne, ajouter une contrainte `NOT VALID` puis la valider à part. Long et bloquant : changer un type (sauf agrandir un `varchar`), valeur par défaut calculée pour chaque ligne (`gen_random_uuid()`), `SET NOT NULL` sans contrainte équivalente déjà validée, index sans `CONCURRENTLY` (qui se lance hors transaction).
- Même un geste rapide attend la fin des requêtes en cours, et toutes les suivantes attendent derrière lui : pose `SET lock_timeout = '5s'` et recommence, plutôt que de laisser la file s'allonger.

Même marche pour un tableau : nouvelle colonne à côté, remplie et comparée, formules basculées, ancienne colonne masquée un mois, puis retirée.

## 4. Vérifier que les versions cohabitent

| | Base de l'étape précédente | Base de cette étape |
|---|---|---|
| Code précédent | l'état actuel | **doit passer** : c'est la situation pendant la mise en service |
| Code nouveau | passe, ou l'ordre « base d'abord » est écrit | **doit passer** |

La même grille vaut pour un client et un serveur. Une application mobile installée reste un « code précédent » pendant des mois : l'ancien contrat vit tant que la mesure montre un appel. Une API annonce la fin par ses en-têtes et par `deprecated: true` dans son contrat (forme fixée par les RFC 9745 et 8594, à vérifier sur rfc-editor.org) :

```http
Deprecation: @1798761600
Sunset: Wed, 30 Jun 2027 23:59:59 GMT
```

La première date, en secondes depuis 1970, dit quand l'ancien est déconseillé ; la seconde, quand il pourra cesser de répondre.

## 5. Préparer l'avis

```
BROUILLON - NON ENVOYÉ
Fin de [ancien]. Remplaçant : [nouveau].
Date de retrait : [aucune pour l'instant | date], parce que [raison vérifiable].
Ce qui change pour vous : [effet concret].
À faire : 1. … 2. … 3. Pour vérifier : [geste ou commande].
Si vous ne faites rien : [effet exact, à partir de quand].
Aide : [contact].
```

## 6. Retirer

1. L'usage mesuré est nul sur un cycle complet : un mois, ou une clôture annuelle si l'ancien y sert.
2. **Coupure d'essai** : l'ancien répond une erreur claire qui nomme le remplaçant. Un geste le rallume. Attends les réactions.
3. Sauvegarde ce qui part, essaie la restauration.
4. Retire le code, puis ses tests, ses réglages, sa documentation, et enfin les avis de fin.

## Contrôle

- À chaque étape, les tests du code précédent et du code nouveau passent sur la même copie de la base.
- La requête de comparaison rend 0 avant de lire la nouvelle colonne.
- Le `down` de chaque étape a été joué sur une copie ; la restauration de la sauvegarde aussi, avec le nombre de lignes retrouvées.
- L'usage nul cite sa source et sa période. Sinon, le plan porte « non mesuré » et s'arrête avant le retrait.
- Après le retrait, la recherche de l'ancien nom ne rend plus que l'historique.
- Aucune suppression, migration réelle ni annonce n'a été lancée : le plan donne la commande exacte et attend l'accord.

*Adapté de `deprecation-and-migration` (Addy Osmani, MIT) ; opérations rapides ou bloquantes de PostgreSQL d'après `pg-aiguide` (Timescale, Apache-2.0). Voir `THIRD_PARTY_NOTICES.md`.*

# ecrire-des-tests-qui-tranchent : prouver que le test voit bien le défaut

**Ouvre ce module quand** un test vient d'être écrit pour un défaut, quand « tous les tests passent » mais que le problème est là, ou quand on doute qu'un contrôle serve à quelque chose.
**Entrées** : le défaut connu, la version corrigée, le test ou le contrôle. **Livrable** : la preuve que le contrôle échoue sur l'ancien défaut, passe sur la correction, et ne réagit pas à autre chose.
**Équipe** : `casseur` éprouve le test, `developpeur` ou `testeur` l'améliore, `verificateur` rejoue.

Un test qui n'a jamais échoué ne prouve rien. Un test qui échoue pour une autre raison trompe.

## 1. Remettre le défaut

Sur une **copie** du projet, jamais sur l'original : reviens à la ligne fautive, ou réintroduis exactement l'erreur. Une seule modification.

## 2. Exiger trois résultats

| Version | Attendu | Ce que ça prouve |
|---|---|---|
| avec le défaut | le test **échoue**, avec un message qui nomme le défaut | il le voit |
| corrigée | il passe | il ne réclame pas autre chose |
| corrigée, puis une ligne sans rapport changée | il passe | il n'est pas collé à la forme du code |

Lis le message d'échec. « Attendu 4 310,00, obtenu 4 550,00 » tranche. « Module introuvable », un délai dépassé ou une faute de frappe sont des échecs **pour la mauvaise raison** : corrige le test et recommence.

## 3. Déplacer le défaut d'un cran

Le test doit aussi attraper les cousins proches. Sur la copie, une à la fois : inverse une comparaison (`<` en `<=`), enlève une condition, oublie un signe, renvoie une valeur vide, saute la dernière ligne, change l'arrondi. Cinq à dix altérations, sur ce qui coûterait le plus cher, avec les seuls tests concernés ; la suite entière ne tourne qu'une fois, à la fin. Compte :

`<n> altérations essayées, <m> détectées`

Chaque altération survivante est soit un trou à couvrir, soit un changement sans effet (dis pourquoi).

## 4. Repérer les faux contrôles

- Le résultat attendu est calculé par la fonction testée.
- Tout est simulé, y compris ce qu'on voulait vérifier.
- Aucune comparaison : « ça ne plante pas ».
- L'erreur est avalée (`try` vide, `|| true`, code de retour ignoré).
- Le test est sauté, filtré, ou le fichier n'est pas ramassé par l'outil : vérifie le **nombre** de tests joués.
- Il passe seul et échoue avec les autres, ou l'inverse : état partagé.

## 5. Hors du code

Même démarche pour un contrôle de tableau, une règle de rapprochement ou une relecture : glisse une erreur connue dans une copie (une ligne en double, un montant faux de 0,01, une date hors période) et vérifie que le contrôle la signale, elle et rien d'autre.

## Contrôle

- Les trois résultats du tableau sont montrés, avec la commande et le message.
- L'échec porte bien sur le défaut visé.
- Le compte des altérations détectées est donné, survivantes expliquées.
- L'original n'a pas changé : son empreinte est la même avant et après.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé.*

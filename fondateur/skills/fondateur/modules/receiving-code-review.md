# receiving-code-review : traiter des retours sans corriger à l'aveugle

**Ouvre ce module quand** on dit « voilà les retours », « corrige ce qu'ils ont signalé », « le client a fait des remarques », ou quand un `relecteur` ou un `verificateur` rend ses constats.
**Entrées** : les remarques complètes, la version exacte qu'elles visent, la demande d'origine. **Livrable** : un tableau où chaque remarque a son essai, sa décision et sa preuve, les corrections faites, et des réponses prêtes à relire.
**Équipe** : `developpeur` reproduit, juge et corrige. `relecteur` contrôle que chaque remarque a sa suite. Pour un texte ou un tableau, celui qui l'a produit prend la place de `developpeur`. Une remarque qui change ce que l'utilisateur a demandé remonte au PDG (la session principale).

Une remarque est une hypothèse, même quand elle vient d'un expert. Elle se vérifie avant de se corriger.

## 1. Tout lire avant de toucher

1. Lis toutes les remarques jusqu'au bout : la dernière éclaire parfois la première.
2. Numérote-les `R1`, `R2`… Une phrase qui demande deux choses fait deux lignes.
3. Redis chacune en une phrase vérifiable : « le total doit inclure les lignes masquées ».
4. Retrouve la version visée. Si le fichier a changé depuis, vois si la remarque tient encore.
5. Une remarque obscure reçoit une question précise. Seules celles qui en dépendent attendent ; les autres avancent.

## 2. Reproduire

Refais le geste qui montre le défaut, sans rien modifier, et garde le résultat.

| Résultat | Suite |
|---|---|
| Reproduit | corrige, en partant de cette preuve |
| Non reproduit | dis ce que tu as essayé, sur quelle version, avec quelles données, et demande le détail qui manque. Ne change rien « au cas où » |
| Vrai, mais voulu | cite le critère ou la décision. Si la décision paraît mauvaise, fais-la remonter |
| Faux | donne la preuve en une ligne |
| Invérifiable ici | dis ce qui manque : appareil, accès, donnée réelle |

## 3. Juger la correction proposée

Cinq questions, surtout si la remarque vient de quelqu'un qui connaît peu le projet :

1. Est-ce juste pour **ce** projet et ses versions ?
2. Qu'est-ce que cela casserait ? Cherche qui s'en sert.
3. L'état actuel a-t-il une raison ? Regarde l'historique, les commentaires, les décisions.
4. Est-ce vrai partout : autre navigateur, téléphone, anciens fichiers ?
5. L'auteur avait-il tout le contexte ?

« Fais-le proprement », « ajoute une vraie gestion de… » : cherche d'abord qui utilise cette partie. Si personne ne s'en sert, propose de la retirer plutôt que de la perfectionner, et attends l'accord. Une remarque qui contredit une décision de l'utilisateur ne s'applique pas sans lui.

## 4. Corriger dans l'ordre

1. Ce qui bloque ou met en danger ; puis le simple (faute, lien, nom) ; puis le complexe.
2. Une remarque à la fois : preuve qui échoue, correction, preuve qui passe, puis tous les tests. Méthode dans `modules/test-driven-development.md`.
3. Cherche le même défaut ailleurs avec `modules/comme-codex.md`.
4. Pour un texte ou une mise en page, garde l'avant et l'après.
5. Rien d'autre ne change en passant. Une idée d'amélioration se note, elle ne se glisse pas.

## 5. Répondre avec des faits

| Cas | Réponse |
|---|---|
| Corrigé | « R1 : corrigé dans `src/dates.py:8`. Le 30 février est refusé, test ajouté. » |
| Non reproduit | « R5 : non reproduit sur la version du 12 mars, avec Firefox et un panier de 3 articles. Quel navigateur utilisais-tu ? » |
| Contesté | « R3 : deux fichiers d'import utilisent encore l'ancien format, `src/import.py:14`. Le retirer les casserait. Je propose de le garder. » |
| Tu t'étais trompé | « R3 : vérifié, tu avais raison, ces fichiers ne servent plus. Je retire. » |

N'approuve pas avant d'avoir vérifié : « tu as tout à fait raison » n'apprend rien à personne. Pour un client, un avis public ou un dépôt partagé, prépare la réponse et attends l'accord avant l'envoi.

## 6. Tenir le tableau

| N° | Remarque | Essai | Décision | Preuve |
|---|---|---|---|---|
| R1 | une date impossible passe | `valider("2026-02-30")` rend `[]` : reproduit | corrigé | `test_date_impossible`, rouge puis vert |
| R2 | le total du tableau est faux | lignes additionnées : 12 400 ; affiché : 12 040 : reproduit | formule de la ligne 14 corrigée | écart 0 |
| R3 | retirez l'ancien format | deux imports l'utilisent | contesté, remonté au PDG | `src/import.py:14` |
| R4 | le ton est trop froid | aucun essai possible | question : quel passage, pour quel lecteur ? | en attente |

R2 et R4 montrent que la méthode vaut aussi pour un tableau et un texte.

Entre rôles de Fondateur, les défauts et leurs nouveaux contrôles se suivent comme l'indique `references/relais.md`. Ce tableau sert aux retours venus de l'extérieur.

## Contrôle

`relecteur` prend les remarques d'origine, l'écart (tout ce qui a changé) et les traces d'essai, puis vérifie que :

- Le tableau a autant de lignes que de demandes reçues, les demandes doubles comprises.
- Chaque « corrigé » a deux traces : l'échec avant, la réussite après, celle-ci plus récente que la dernière modification.
- Chaque « contesté » ou « non reproduit » cite un fichier et une ligne, une commande ou une décision écrite.
- Chaque changement de l'écart se rattache à une remarque ; aucun autre n'a été ajouté.
- Tous les tests, ou tous les contrôles du document, ont été rejoués après la dernière correction.
- Aucune réponse n'est partie sans accord.

*Adapté de `receiving-code-review` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

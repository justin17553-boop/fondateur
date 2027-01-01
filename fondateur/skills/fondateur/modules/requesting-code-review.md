# requesting-code-review : demander une relecture indépendante et ciblée

**Ouvre ce module quand** on dit « fais relire », « je veux un deuxième avis », « c'est bon pour livrer ? », ou quand un travail important se termine, avant une fusion, un envoi ou une mise en ligne.
**Entrées** : la demande, les critères, la version exacte et son état de départ, les preuves déjà jouées. **Livrable** : un dossier de relecture d'une page, puis des constats classés et un verdict.
**Équipe** : le PDG (la session principale) prépare le dossier et décide des suites, `relecteur` lit sans avoir rien produit, `verificateur` joue les constats bloquants.

Le relecteur juge le travail, pas tes intentions. Donne-lui des faits et des questions : la demande, les réponses de la personne, le plan accepté. Jamais le reste de la conversation ni ton avis sur la qualité.

## 1. Quand demander, et à qui

| Moment | Qui |
|---|---|
| Fin d'un lot dans un plan | `relecteur`, sur l'écart de ce lot |
| Avant de livrer, fusionner ou publier | `relecteur` sur l'ensemble, puis `verificateur` |
| Mot de passe, droits, paiement, donnée personnelle | `relecteur`, et `securite` en plus |
| Blocage après deux essais | un `relecteur` neuf, avec la liste de ce qui a été tenté |
| Avant une grosse réorganisation | `relecteur`, pour connaître l'état de départ |
| Un mot ou un réglage changé | personne : le contrôle habituel suffit |

## 2. Enregistrer l'écart

`relecteur` lit des fichiers mais ne lance pas de commande. Prépare-lui l'écart, c'est-à-dire tout ce qui a changé **depuis le début du travail**, et pas depuis le dernier enregistrement : un lot enregistré en trois fois (trois commits) et comparé à `HEAD~1`, l'avant-dernier, n'est relu qu'au tiers. `<départ>` est le numéro du commit noté avant de commencer.

```bash
mkdir -p .fondateur/preuves
git diff <départ> > .fondateur/preuves/ecart-lot-2.txt
git status --short -uall   # les lignes « ?? » : fichiers nouveaux, absents de git diff, même dans un dossier nouveau
```

Nomme les fichiers `??` dans le dossier, sauf `.fondateur/`. Sans dépôt git, compare deux versions comme l'explique `modules/code-review-and-quality.md`.

## 3. Écrire le dossier

Une page, dans la mission elle-même :

```
Objet : le panier accepte un code de remise.
Demandé : C2 « un code valable baisse le total ». C3 « un code inconnu est refusé avec un message ».
Version lue : empreinte 3f9c1a2b7d604e18. Départ : commit 1a2b3c4.
Écart : .fondateur/preuves/ecart-lot-2.txt. Nouveaux : src/remise.py, tests/test_remise.py.
À regarder de près :
1. L'arrondi va-t-il toujours en faveur du client, même sur 1 centime ?
2. Que voit la personne si le fichier des codes est absent ?
Hors sujet : la page de paiement, prévue au lot 4.
Preuves jouées : .fondateur/preuves/tests.txt, 8 passed.
Rendre : constats classés, réponses aux questions, points écartés avec la raison, fichiers lus et non lus, verdict. Lecture seule.
```

Le même dossier pour un budget : « Écart : onglet Charges, lignes 12 à 30. À regarder de près : 1. Les charges sociales sont-elles comptées deux fois ? 2. Le loyer commence-t-il bien en avril, comme le bail ? »

## 4. Poser des questions qui aident

| Vague | Ciblée |
|---|---|
| « C'est bien ? » | « Un code en minuscules est-il accepté ? » |
| « Regarde la sécurité » | « Un client connecté peut-il lire la facture d'un autre en changeant le numéro dans l'adresse ? » |
| « Relis le texte » | « Un chiffre de la page 3 contredit-il le tableau de la page 7 ? » |

Tire-les de trois endroits : ce qui t'a fait hésiter, ce qu'aucun test ne couvre, ce qui coûterait le plus si c'était faux. Cinq au plus. Si tu n'en as pas, écris « relecture générale » : une question inventée détourne l'attention.

N'écris pas « normalement tout est bon », « ne signale pas… » ni « c'est mineur ». Ces phrases effacent des constats avant qu'ils existent.

## 5. Ce que le relecteur rend

- Il lit tout l'écart lui-même et ne modifie rien. Ce qu'il faudrait essayer, il le décrit : `verificateur` ou `testeur` le jouera.
- Il répond à chaque question numérotée, puis signale le reste avec le format de `modules/code-review-and-quality.md`.
- Il juge aussi ce que la demande ne dit pas : ce qui gênerait une personne raisonnable est un constat. Le silence de la demande n'est pas une permission.
- Il liste les **points écartés**, un par ligne, avec la raison. Rien ne disparaît sans trace.
- Il nomme les fichiers lus et ceux qu'il n'a pas ouverts.
- Il cite une ou deux réussites précises : elles aident à croire le reste.
- Il conclut par **prêt**, **prêt après corrections** (lesquelles) ou **pas prêt**, avec une phrase de raison.

## 6. Traiter le retour

1. Lis tout, points écartés compris. Si l'un d'eux gênerait une personne, remets-le dans les constats.
2. Les constats vont tels quels à celui qui a produit. Il les reproduit avant de corriger (`modules/receiving-code-review.md`).
3. Un constat contesté se tranche par un essai ou une ligne de fichier, pas par l'assurance de l'un ou de l'autre. Il reste dans le rapport, avec sa réponse.
4. Après correction, `verificateur` joue le geste de chaque constat bloquant et doit obtenir l'attendu.
5. La nouvelle relecture porte sur le constat, sa correction et ce qu'elle pouvait casser, pas sur tout le travail.

Qui écrit à qui, combien d'essais, où les noter : `references/relais.md`, « Défaut trouvé ».

Un constat bloquant arrête la suite. « À corriger » se traite dans la même passe, ou porte ta décision écrite.

## Contrôle

- L'empreinte écrite dans le dossier est celle du projet au début **et** à la fin de la relecture : rien n'a bougé.
- L'écart annoncé contient tous les fichiers de `git diff --name-only <départ>` et toutes les lignes `??`.
- Le relecteur n'a produit aucun des fichiers relus.
- Le rapport répond à chaque question numérotée et nomme les fichiers non lus.
- Chaque constat bloquant porte le résultat de l'essai fait par `verificateur`.
- Le verdict est l'une des trois formules, et il s'accorde avec les constats encore ouverts.

*Adapté de `requesting-code-review` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

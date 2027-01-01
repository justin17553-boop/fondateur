# apprendre : garder la leçon d'une erreur vérifiée

**Ouvre ce module quand** une erreur a coûté du temps et pourrait revenir, quand une croyance s'est révélée fausse, ou quand on dit « note-le pour la prochaine fois », « ne refais plus ça ».
**Entrées** : le problème **résolu et vérifié**, sa cause, sa preuve. **Livrable** : la leçon rangée sous la forme la moins chère qui empêche le retour ; à défaut, une fiche dans le `CARNET.md` du projet s'il existe, sinon dans `.fondateur/CARNET.md`.
**Équipe** : le PDG décide et écrit, `developpeur` pose le garde-fou s'il y en a un, `verificateur` confirme qu'il se déclenche.

## 1. Mérite-t-elle d'être gardée ?

Trois oui, sinon n'écris rien et dis pourquoi :

1. Le problème est **résolu et la correction rejouée**. Une piste n'est pas une leçon.
2. Quelqu'un qui arrive dans le projet referait **probablement** la même erreur en lisant seulement les fichiers actuels.
3. La refaire coûterait cher : données, argent, réputation, demi-journée perdue.

Un détail lisible dans le code, une préférence passagère ou une évidence n'ont pas leur place.

## 2. Choisir la forme la moins chère

Prends la première qui suffit :

| Forme | Quand |
|---|---|
| Rendre l'erreur impossible | un type, une contrainte, un champ requis, un format imposé |
| Un test ou une règle automatique | l'erreur se détecte par une commande |
| Une ligne dans la consigne du projet, avec l'accord de l'utilisateur | la règle vaut pour tous et tient en une phrase |
| Une fiche du carnet | il faut du contexte pour comprendre |

Une leçon confiée à la seule mémoire se perd. Une règle qui échoue bruyamment ne se perd pas.

## 3. Écrire la fiche

```
## <date> : <la règle, en une phrase à l'impératif>
- Symptôme : ce qu'on voyait, avec le message exact
- Croyance fausse : ce qu'on pensait
- Cause : ce qui se passait vraiment, `fichier:ligne`
- Preuve : la commande ou la mesure qui l'a montré
- Garde-fou : test, règle ou contrôle posé, et comment il se déclenche
- Vaut tant que : la condition qui rendra cette fiche inutile
```

Une fiche par leçon. Avant d'écrire, cherche une fiche proche : **corrige-la** plutôt que d'en ajouter une. Ni nom de personne, ni secret, ni donnée de client.

## 4. S'en resservir

Au début d'une reprise ou d'un travail voisin, lis le carnet et cite dans le cadrage les fiches qui s'appliquent. Une fiche contredite par les fichiers actuels est corrigée ou supprimée tout de suite : une règle périmée trompe plus qu'une absence.

Si la leçon concerne la façon de travailler de Fondateur, elle reste dans le projet. Ne modifie ni ce skill, ni les réglages, ni les consignes générales de l'utilisateur sans son accord.

## 5. Répondre

La fiche écrite, il ne reste qu'un message, et il dit tout : la règle notée et son fichier, le garde-fou, ce qui reste à faire.

> C'est noté dans `.fondateur/CARNET.md` : les dates du relevé se lisent jour puis mois. Un test échoue si l'ordre s'inverse : `python3 -m unittest`. Il reste une chose : l'export de mars date d'avant la correction, relance-le.

N'annonce pas ce que tu vas signaler : signale-le.

## Contrôle

- La correction a été rejouée avant l'écriture ; la preuve est citée.
- Le garde-fou, essayé sur l'ancienne erreur, échoue ; sur la version corrigée, il passe.
- La fiche tient en une règle, une cause, une preuve, et dit quand elle cesse de valoir.
- Pas de doublon ni de donnée personnelle dans le carnet.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Critère de sélection et choix de la forme la moins chère inspirés de `ce-compound` (Every, MIT), voir `THIRD_PARTY_NOTICES.md`.*

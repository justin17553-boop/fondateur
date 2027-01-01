# subagent-driven-development : un agent par lot, relu avant le suivant

**Ouvre ce module quand** on dit « mets quelqu'un sur chaque morceau », « fais relire au fur et à mesure », ou quand un plan contient des lots séparés dont une erreur coûterait cher.
**Entrées** : un plan en lots (`modules/writing-plans.md`), les critères, un projet dont l'état de départ est connu. **Livrable** : des lots réalisés et relus un par un, leurs notes, les défauts suivis jusqu'à leur nouveau contrôle, puis un contrôle de l'ensemble.
**Équipe** : le PDG (la session principale) attribue et tranche, `developpeur` réalise un lot, `relecteur` le relit, `verificateur` contrôle l'ensemble à la fin. Hors du code, `redacteur`, `analyste`, `comptable` ou `prospecteur` réalise.

Un agent neuf ne voit que ce qu'on lui donne : il reste concentré, et le relecteur n'hérite pas de ses certitudes. En échange, tout ce qui manque à la mission manquera au résultat.

## 1. Choisir le bon mode

| Situation | Mode |
|---|---|
| Un seul lot, ou des lots très liés | `modules/executing-plans.md` : un réalisateur, un contrôle à la fin |
| Lots séparés, longs ou à risque | ce module ; l'un après l'autre s'ils dépendent l'un de l'autre |
| La même petite retouche dans plusieurs fichiers | un seul agent et une seule relecture pour le groupe |
| Lots sans rien en commun, et du temps à gagner | `modules/dispatching-parallel-agents.md`, puis une relecture par lot |
| Sous-agents impossibles ici | tiens les rôles l'un après l'autre : c'est un auto-contrôle, à nommer ainsi |

## 2. Avant le premier lot

- Relis le plan face à la demande. Cherche deux lots qui se contredisent, et un lot qui impose ce qu'une relecture refuserait : un test qui ne vérifie rien, un passage recopié. Tranche, ou pose toutes les questions en une seule fois.
- Note l'état de départ : numéro du commit (le dernier état enregistré par git), ou archive des fichiers (`.fondateur/preuves/avant-<lot>.zip`). Chaque lot aura le sien.
- Branches et commits : suis l'usage du projet, avec accord.

## 3. Écrire la mission

Le format est dans `references/relais.md`. Ajoute cinq choses :

1. **La place du lot**, en une phrase : « Lot 2 sur 4 : la remise, que le panier du lot 1 appellera. »
2. **Sa fiche** : le nom des deux parties de `.fondateur/plan.md` à lire, « Contraintes communes » et « Lot 2 ». C'est la seule source des valeurs exactes. Ne les retape pas dans la mission : deux versions finissent par diverger.
3. **Ce que les lots précédents ont produit** : noms, formes, unités.
4. **Les décisions prises depuis** sur les points flous.
5. **Le retour attendu** : la note du lot, puis en quelques lignes le statut, le contrôle joué avec son résultat, les doutes.

Ne lui demande ni de suivre le plan entier ni de lire l'historique. L'agent ne lance pas d'autres agents. Écris-lui aussi : « Pose tes questions avant de commencer. Si tu bloques, arrête-toi et dis pourquoi : un travail faux coûte plus cher qu'un lot non fait. »

## 4. Lire le retour

| Retour | Geste |
|---|---|
| Fini | fais relire |
| Fini, avec des doutes | lis-les. S'ils touchent l'exactitude ou le périmètre, règle-les avant la relecture |
| Il manque une information | donne-la et reprends le même agent |
| Bloqué | change quelque chose : le contexte, la taille du lot ou le plan. Relancer la même mission à l'identique ne sert à rien |
| Rien, ou une erreur de lancement | l'agent n'a pas travaillé : relance une fois, puis dis-le |

## 5. Faire relire

`relecteur` reçoit trois choses : la fiche, la note et l'écart, c'est-à-dire tout ce qui a changé depuis le départ **du lot**. Enregistre cet écart dans un fichier, car il ne lance pas de commande (`modules/requesting-code-review.md`, partie 2). Il rend deux verdicts séparés :

- **Conformité à la fiche** : ce qui manque, ce qui est en trop, ce qui a été compris de travers.
- **Qualité** : la méthode de `modules/code-review-and-quality.md`.

| Règle | Pourquoi |
|---|---|
| La note est une déclaration | « j'ai retiré cette protection, c'était plus simple » n'efface pas le constat |
| N'oriente pas la lecture | « ne signale pas ceci » ou « mineur au plus » efface un constat avant qu'il existe. Laisse-le venir, juge-le ensuite |
| « Non vérifiable ici » te revient | tu vois le reste du projet : vérifie avant de fermer le lot |
| Un défaut imposé par le plan reste un défaut | tu choisis entre le plan et le constat, et tu l'écris |

## 6. Corriger

1. Les constats partent mot pour mot à l'agent qui a produit. Il les reproduit, corrige, rejoue le contrôle et met sa note à jour.
2. La nouvelle relecture porte sur le constat, sa correction et ce qu'elle pouvait casser, pas sur tout le lot.
3. Un défaut mineur se corrige dans la même passe. Trouvé à partir du second passage, il est noté et n'arrête pas la suite.
4. Deux essais manqués sur le même défaut : relis la fiche et le plan avant le troisième, l'erreur vient peut-être de là. Si l'agent tourne en rond, confie ce dernier essai à un autre, avec la liste de ce qui a été tenté. Suivi et limite d'essais : `references/relais.md`.
5. Tu ne corriges pas à la place de l'agent : tu ne pourrais plus juger.

## 7. Fermer, puis passer au suivant

Un lot est clos quand les deux verdicts sont bons, ou quand chaque constat restant porte ta décision et sa raison. Un lot qui en dépend ne part qu'après. Transmets les questions restées dans la note au rôle nommé.

Après le dernier lot, `verificateur` contrôle l'ensemble face à la demande d'origine, aux réponses et au plan accepté : des lots justes un par un peuvent mal s'emboîter. Donne-lui aussi les défauts mineurs reportés et les décisions prises en route, puis recopie-les dans le bilan. S'il trouve plusieurs défauts, fais une seule mission de correction groupée.

**Exemple sans code.** Lot 2 : cinq fiches de sociétés fictives. `prospecteur` les rédige, chaque fait avec sa source. `relecteur` reçoit les fiches et les sources : « Conformité : la fiche 4 n'a pas de date de consultation. Qualité : fiche 3, effectif 40, la source dit 14. » `prospecteur` corrige ces deux points, `relecteur` revoit ces deux points, le lot 3 commence.

## Contrôle

- Chaque lot a sa partie dans le plan, sa note et deux verdicts écrits.
- Pour chaque lot, le relecteur n'est pas celui qui a produit.
- Les noms, formes et valeurs livrés sont ceux de la fiche, à l'identique.
- `python3 <dossier Fondateur>/scripts/relais.py etat <projet>` ne montre ni défaut grave ouvert ni question sans réponse.
- Aucun lot n'a commencé avant la clôture de ceux dont il dépend.
- Le contrôle final porte sur l'ensemble et date d'après la dernière correction ; le bilan cite les mineurs reportés et les décisions.

*Adapté de `subagent-driven-development` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

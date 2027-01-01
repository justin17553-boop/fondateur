# nettoyer-le-code : retirer et ranger sans rien changer pour l'utilisateur

**Ouvre ce module quand** le code gêne ceux qui y travaillent : « c'est devenu un bazar », « enlève ce qui ne sert plus », « ce fichier fait 2 000 lignes », « simplifie sans rien casser », « c'est copié partout », « on n'ose plus y toucher ».
**Entrées** : le projet, la partie concernée, les tests et la façon de les lancer. **Livrable** : une liste courte triée par utilité, puis les nettoyages retenus, un genre à la fois, avec la preuve que rien n'a changé pour l'utilisateur.
**Équipe** : `developpeur` établit la liste et nettoie, `testeur` compare avant et après.

Nettoyer n'ajoute rien et ne corrige rien. Un défaut trouvé en route se note à part et se corrige à part : mélangés, plus personne ne sait ce qui a changé quoi.

## 1. Regarder sans toucher

`python3 <dossier Fondateur>/scripts/projet.py carte <projet>` donne les fichiers très longs, les plus souvent modifiés et ceux dont les autres dépendent. **Ce qui coûte, c'est compliqué ET souvent modifié** : un vieux fichier laid que personne n'ouvre attendra.

| Cherche | Outil déjà installé (version essayée). Absent : demande à la personne si elle veut l'installer | Sans outil |
|---|---|---|
| fichiers, exports, paquets inutiles (JS, TS) | `npx --no-install knip` (6.58.0) | `git grep -n "<nom>"` |
| fonctions mortes (Python) | `vulture <dossier> --min-confidence 80` (2.16) | idem |
| paquets Python inutiles ou manquants | `deptry .` (0.25.1) | manifeste et imports |
| copies | `npx --no-install jscpd <dossier> --threshold 3` (5.4.4) | `git grep` sur une ligne caractéristique |
| fonctions compliquées | `lizard -C 15 -w <dossier>` (1.26.2) | plus de 50 lignes, plus de 3 niveaux |

`--threshold` est nécessaire : sans lui, `jscpd` trouve les copies et finit quand même avec le code 0. Hors du champ : migrations, code fabriqué, données d'essai, bibliothèques recopiées.

Rends **dix points au plus**, du plus utile au moins utile : où, ce que ça coûte, geste, risque.

## 2. Rien n'est « inutile » d'office

| Confiance | Indices | Conduite |
|---|---|---|
| haute | aucun usage, rien d'indirect possible | retire |
| moyenne | cité seulement par ses tests, ou par la documentation | demande si la fonction est attendue ; retire le tout, ou rien |
| basse | exporté par une bibliothèque, route, commande, tâche planifiée, modèle de page, chargé par son nom | garde, sauf preuve d'usage nul |

Un outil accuse à tort ce que le cadre appelle lui-même : une route Flask ou FastAPI paraît morte. Cherche aussi le nom **en morceaux** (`"on" + nom`), dans les réglages, les modèles et la base. Et `git log -S"<nom>" --oneline` dit pourquoi c'était là.

## 3. Une base verte, sinon rien

1. Tests, types et style passent **avant**. Note le nombre de tests. S'ils échouent déjà, c'est le premier sujet, pas celui-ci.
2. La partie visée n'a pas de test : écris-en qui figent le comportement **actuel**, bizarreries comprises. Une sortie enregistrée (fichier produit, réponse d'API, écran) comparée après coup en vaut souvent dix.
3. Travaille sur une branche. Une copie de travail neuve n'a ni dépendances ni `.env` : un échec là n'est pas un défaut du code.

## 4. Un genre de geste par enregistrement

Dans cet ordre : **supprimer**, **déplacer**, **renommer**, **simplifier**. Les fichiers que personne n'importe d'abord, le cœur en dernier : `projet.py impact <fichier>` donne qui dépend de quoi et les tests à rejouer. Contrôles après chaque geste, enregistrement si tout passe ; sinon reviens en arrière au lieu de réparer par-dessus.

**Prouver un déplacement.** Les lignes déplacées doivent être les mêmes ; seuls les imports et exports apparaissent :

```bash
diff <(git show HEAD:src/prix.js | sort) <(cat src/prix.js src/remise.js | sort)
```

**Renommer un motif partout**, sans toucher aux textes ni aux commentaires, avec ast-grep déjà installé (paquet npm `@ast-grep/cli`, essayé en 0.51.4) : `ast-grep run -p 'ancien($$$A)' -r 'nouveau($$$A)' -l js src` montre, `-U` écrit. S'il manque, demande à la personne si elle veut l'installer. Sinon, `git grep -n "ancien("` donne les endroits, textes et commentaires compris : change-les un par un en relisant chacun.

**Simplifier une fonction.** Sorties anticipées à la place des `if` imbriqués, un bloc commenté devient une fonction qui porte ce nom, une longue suite de cas devient une table. Trois copies identiques se réunissent ; deux qui se ressemblent peuvent attendre. Le but est qu'on la comprenne en une lecture : la même complication rangée dans cinq fonctions d'une ligne n'a rien simplifié, ni une expression « maligne » qui fait baisser le compteur.

## 5. S'arrêter

Le périmètre demandé, pas le projet entier. Pas de changement de technologie, de style ou de nom « tant qu'on y est ». Ce qui reste va dans la liste, avec sa raison.

## Contrôle

- Même nombre de tests qu'au départ, moins ceux de la fonction retirée, nommés ; aucun test modifié pour passer.
- Sortie enregistrée avant et après : identiques. Une page : même aspect et mêmes parcours.
- Noms exportés et routes comparés avant et après : tout écart est voulu et écrit.
- Le programme se **construit** et démarre depuis une copie neuve : un fichier retiré à tort manque souvent là, pas dans les tests.
- Le bilan donne lignes, fichiers et paquets retirés, complexité avant et après, et ce qui n'a pas été touché.

*Adapté de `fight-repo-rot` et `refactor-verify` (subinium/vibesubin, MIT) ; repères de complexité d'après `cyclomatic-complexity` (saurabhkumar8112, Apache-2.0). Voir `THIRD_PARTY_NOTICES.md`.*

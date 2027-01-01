# executing-plans : dérouler un plan jusqu'au bout sans perdre le fil

**Ouvre ce module quand** on dit « vas-y, suis le plan », « continue le plan », « on en était au lot 3 », et qu'un plan écrit existe.
**Entrées** : le plan, la demande d'origine, les critères, les notes des lots déjà faits. **Livrable** : les lots faits et prouvés, une note par lot qui permet de reprendre, la liste des décisions prises en route.
**Équipe** : le PDG (la session principale) décide, `developpeur` déroule les lots l'un après l'autre, `verificateur` contrôle l'ensemble à la fin. Pour un tableau ou un dossier, `comptable`, `analyste` ou `redacteur` prend la place de `developpeur`.

Un seul réalisateur garde tout en tête : c'est le mode le plus rapide. Il y manque un regard neuf à chaque lot. La preuve par lot, la note et le contrôle final compensent. Lots nombreux ou erreur coûteuse : préfère `modules/subagent-driven-development.md`.

## 1. Avant le premier lot

1. Lis la demande, les réponses de la personne, puis le plan, en entier. S'ils se contredisent, ce qu'elle a dit en dernier l'emporte.
2. Cherche ce qui est déjà fait. Un lot dont la note, dans `.fondateur/lots/`, est `pret` ne se refait pas : reprends au premier lot sans note `pret`. `python3 <dossier Fondateur>/scripts/relais.py etat <projet>` en donne la liste. Les notes d'un autre plan ne te concernent pas.
3. Confronte les lots : pour chacun qui attend quelque chose d'un autre, écris ce que l'un produit, ce que l'autre attend, puis « accord » ou la décision prise.
4. Lance les contrôles existants. Tu connais ainsi l'état de départ, échecs anciens compris.
5. Garde de quoi comparer et revenir en arrière. Avec git (l'historique des versions), note le numéro du commit de départ, le dernier état enregistré. Sans git, archive d'abord les fichiers à modifier (`.fondateur/preuves/avant.zip`). Suis l'usage du projet pour les branches et les commits, et demande l'accord avant d'en créer.

## 2. Pour chaque lot

Relis sa fiche dans le plan, même si tu crois la connaître : la mémoire garde l'idée et perd les valeurs. Déroule les étapes dans l'ordre. À chaque vérification, lis la sortie et compare-la à « Attendu ».

| Tu constates | Geste |
|---|---|
| Conforme | étape suivante |
| Le travail est faux | trouve la cause (`modules/diagnosing-bugs.md`). N'arrange pas la sortie pour qu'elle ressemble à l'attendu |
| Le plan est faux : il contredit la demande, un nom ne correspond pas, la commande ne peut pas marcher | prends le plus petit changement qui respecte la demande, écris la décision, continue |
| Un test passe avant que le travail existe | il ne vérifie pas ce qu'il annonce : corrige-le d'abord |

## 3. Fermer un lot

Quatre conditions, constatées pendant ce lot. S'il en manque une, le lot n'est pas fini.

- Chaque preuve nommée dans la fiche a été jouée et sa sortie lue.
- Le dernier passage est réussi : la commande rend le code de retour 0, sa façon d'annoncer la réussite, ou le total égale le relevé.
- Chaque « Attendu » a été comparé à un résultat réel.
- Chaque écart avec le plan est écrit comme une décision.

## 4. Écrire la note tout de suite

La mémoire d'une longue conversation se résume et se perd ; le fichier reste. Le format de la note est dans `references/relais.md`. Quatre sortes de lignes y servent plus que les autres :

```
Preuve : `python3 -m pytest -q` : 8 passed, code 0.
Accord : reçoit `total_panier` du lot 1, en centimes des deux côtés.
Décision : le plan arrondit au plus proche, la demande dit « en faveur du client » : arrondi inférieur. Si c'est faux : une ligne et un test à changer.
Mineur, reporté : le message d'erreur ne dit pas où trouver un code valable.
```

Hors du code, même forme : « Preuve : somme de `montant_ht` 48210.00, égale au relevé ; 3 doublons retirés, listés dans `donnees/ecarts.csv`. »

Une décision qui change un critère ou un autre lot remonte au PDG avant de continuer. Il l'inscrit sous `## Décisions` du cadrage.

## 5. Continuer, ou s'arrêter

On t'a demandé de dérouler le plan : ne demande pas « je continue ? » entre deux lots. Un doute ordinaire se tranche et s'écrit. Cinq cas seulement t'arrêtent :

1. un geste irréversible ou destructeur ;
2. un point sensible : secret, droit d'accès, donnée personnelle réelle, paiement ;
3. un effet hors du projet : envoi, publication, mise en ligne, fusion dans une branche partagée, installation sur la machine ;
4. un plan si faux que toute suite serait un pari ;
5. une étape que la personne a demandé à voir avant la suite : « montre-moi les écrans avant le programme ».

Pose alors la question exacte et avance sur les lots qui n'en dépendent pas.

## 6. Finir

1. Joue les vérifications générales du plan, celles qui n'appartiennent à aucun lot.
2. Le PDG lance `verificateur` avec le plan et les lignes « Décision », pour qu'il puisse les contester. Mission, empreinte et boucle de correction : `references/relais.md`.
3. Classe chaque défaut selon ce qu'une personne subirait. « La demande n'en parlait pas » ne rend pas un défaut mineur.
4. Corrige-les en une seule passe, chacun à partir d'une preuve qui échoue (`modules/test-driven-development.md`), puis fais-les rejouer par `verificateur`. Un mineur trouvé à partir du second passage se liste sans être corrigé.
5. Dans le bilan, recopie **toutes** les décisions, avec leur coût si elles sont fausses, puis tous les « mineur, reporté ». Une décision laissée dans une note reste ignorée de l'utilisateur.

## Contrôle

- Chaque lot du plan a sa note, avec la commande ou le calcul joué et son résultat.
- La preuve du dernier lot, relancée, rend le résultat noté.
- Chaque différence entre le plan et le livrable a une ligne « Décision », reprise dans le bilan.
- Les fichiers modifiés depuis l'état de départ sont ceux du plan ou d'une décision, et aucun autre.
- Un lecteur qui n'a que le plan et les notes sait dire quel lot vient ensuite.
- Aucun commit, branche, envoi ni installation sans accord.

*Adapté de `executing-plans` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

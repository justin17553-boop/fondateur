# dispatching-parallel-agents : lancer plusieurs agents sans qu'ils se gênent

**Ouvre ce module quand** on dit « fais tout en même temps », « va plus vite », « occupe-toi des trois à la fois », ou quand plusieurs tâches semblent n'avoir aucun lien.
**Entrées** : la liste des tâches, les fichiers et les données que chacune touche, les critères. **Livrable** : une vague de tâches vraiment indépendantes, puis leurs résultats réunis et contrôlés ensemble.
**Équipe** : `coordinateur` remplit la grille d'indépendance, le PDG (la session principale) lance les agents et réunit les résultats, `verificateur` contrôle l'ensemble.

Deux agents lancés ensemble ne voient pas ce que fait l'autre. S'ils touchent la même chose, le dernier qui écrit efface l'autre, sans message d'erreur.

## 1. Vaut-il le coup ?

| Situation | Choix |
|---|---|
| Deux tâches ou plus, sans lien, assez longues pour occuper un agent | en parallèle, après la grille |
| Plusieurs pannes qui ont peut-être la même cause | cherche la cause d'abord : une correction peut tout réparer |
| On ne sait pas encore ce qui est cassé | un seul agent explore |
| Une tâche attend le résultat d'une autre | l'une après l'autre |
| Quelques minutes de travail | fais-le directement |
| Aucun agent ne peut être lancé ici | l'une après l'autre, dans l'ordre que donne la grille |

## 2. La grille d'indépendance

Pour **chaque paire** de tâches, réponds aux six questions. Un seul « oui » suffit à les lier.

| Terrain | Elles se gênent si… | Pour lever le lien |
|---|---|---|
| Fichiers | elles écrivent le même fichier, y compris un fichier commun : réglages, liste des dépendances, traductions, sommaire | confie ce fichier à une seule tâche, ou traite-le avant |
| Données | l'une modifie ce que l'autre lit : base, tableau source, jeu d'essai | une copie par tâche, la source en lecture seule |
| Ports et machine | même port (l'adresse locale d'un serveur), même base locale, même compte d'essai, même dossier de sortie | un port libre, un compte et un dossier par tâche : `sortie/a`, `sortie/b` |
| Décisions | elles choisiraient chacune la même chose : un nom de champ, une couleur, un ton, un prix, une date | décide avant, écris-le dans le cadrage ; trois maquettes à comparer reçoivent au contraire une direction chacune (`modules/styles-a-comparer.md` §2) |
| Résultats | l'une a besoin de ce que l'autre produit | l'une après l'autre, ou fige le format de ce qui passe entre elles et travaille sur un exemple |
| Cause | un même défaut expliquerait les deux | cherche la cause d'abord |

Verdict par paire : **indépendantes**, **indépendantes après** un geste nommé, ou **l'une après l'autre**. Les deux premiers cas forment une vague, une fois le geste fait.

| Paire | Terrain commun | Verdict |
|---|---|---|
| page d'accueil et export CSV | fichier : l'export ajoute une bibliothèque à `package.json`, que la page modifie aussi | indépendantes après cet ajout, fait d'avance avec accord |
| étude des concurrents et budget | décision : les deux fixent le prix | indépendantes après « prix : 49 €, hypothèse » dans le cadrage |
| budget et résumé du dossier | résultat : le résumé cite le budget | l'une après l'autre |

Écris aussi, pour chaque tâche, une ligne `Écrit :` dans `.fondateur/plan.md`, avec chaque fichier qu'elle modifiera entre accents graves, jamais un dossier entier. Cette commande doit rester muette :

```bash
grep '^Écrit' .fondateur/plan.md | grep -o '`[^`]*`' | sort | uniq -d
```

Elle lit tout le plan : un fichier qu'un lot écrit après un autre y ressort aussi, c'est permis entre deux vagues, jamais dans la même.

## 3. Écrire les missions

Le format est dans `references/relais.md`. Quatre points font la différence :

| Point | Faible | Solide |
|---|---|---|
| Périmètre | « répare les tests » | « répare `tests/test_export.py` : 3 échecs, messages joints » |
| Contexte | « il y a un souci de total » | le message exact, les noms, ce qui a déjà été tenté |
| Limites | rien | « n'écris que `src/export.py` et son test, sur un port à toi. S'il faut toucher autre chose, arrête-toi et dis-le » |
| Retour | « dis-moi quand c'est fait » | « la cause, le changement, les fichiers écrits, la commande et son résultat » |

Pour une panne, ajoute : « N'augmente pas un délai et ne désactive pas un test pour qu'il passe : trouve la cause. »

## 4. Lancer

Lance tous les agents de la vague **dans le même message** : un lancement par message les fait travailler l'un après l'autre. Pendant ce temps, ne touche pas à leurs fichiers. Les contrôleurs partent ensuite, avec l'identifiant de ceux qui ont produit.

## 5. Au retour, sept gestes

1. **Compte.** Un résultat par agent lancé. S'il en manque un, sa tâche n'est pas faite : relance celle-là seule.
2. **Lis** chaque retour en entier, surtout ce qui n'a pas été fait.
3. **Compare** les fichiers réellement modifiés à la liste annoncée. Un fichier en trop s'ouvre et s'explique.
4. **Confronte les décisions** : noms, unités, dates, montants, ton. Chaque agent peut avoir raison seul et contredire l'autre.
5. **Réunis** dans l'ordre des dépendances. Deux versions du même passage : ne choisis pas au hasard, fais reprendre le responsable sur la version réunie.
6. **Contrôle le tout ensemble** : tous les tests, le total du dossier, le parcours complet. Chaque morceau a été essayé seul, jamais l'ensemble.
7. **Sonde** un élément par agent, toi-même : une erreur de méthode se répète partout.

Calcule ensuite l'empreinte et lance `verificateur`. Un défaut revient à l'agent dont la tâche l'a produit.

**Exemple sans code.** Trois agents préparent le marché, le budget et le calendrier d'un dossier. Au retour, le marché parle de 200 clients la première année, le budget en compte 120. Aucun ne s'est trompé : la décision manquait. Le PDG tranche, l'inscrit dans le cadrage, fait reprendre le chapitre concerné, puis relit les trois ensemble.

## Contrôle

- La grille donne un verdict pour chaque paire de la vague : 3 tâches font 3 paires, 4 en font 6.
- La commande `uniq -d` n'affiche rien.
- Il y a autant de résultats que de lancements, et chaque absent est nommé.
- Les fichiers modifiés sont ceux des listes, ou l'écart est expliqué.
- Le contrôle complet a été lancé après la réunion, pas seulement chez chaque agent.
- Un même nom, une même date, un même montant ont la même valeur dans toutes les parties.

*Adapté de `dispatching-parallel-agents` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

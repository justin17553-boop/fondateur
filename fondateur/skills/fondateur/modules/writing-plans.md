# writing-plans : un plan que quelqu'un d'autre peut suivre

**Ouvre ce module quand** on dit « détaille le plan avant de commencer », « écris-moi les étapes », « quelqu'un d'autre va s'en charger », ou quand plusieurs morceaux d'un travail doivent s'emboîter.
**Entrées** : la demande, les critères déjà posés, l'existant (projet, fichiers, règlement à respecter). **Livrable** : un plan en lots, où chaque lot a ses critères, ses interfaces, ses dépendances et sa preuve.
**Équipe** : `coordinateur` découpe et rédige, `relecteur` cherche les trous. Le coordinateur est en lecture seule : le PDG (la session principale) enregistre son texte tel quel.

Le lecteur du plan connaît son métier mais n'a pas suivi la conversation. Il ne peut pas deviner tes décisions : quels fichiers, quels noms, quelles valeurs, quelle preuve. Le plan contient ces décisions, et rien d'autre. Pour un projet à plusieurs métiers, `modules/chantier.md` pose d'abord les grands lots et les jalons.

## 1. Cadrer avant de découper

- **Un plan par ensemble autonome.** Une boutique et un outil de suivi des stocks font deux plans. Chacun finit par quelque chose qui marche seul.
- **Contraintes communes.** Versions, délais, plafonds, formats, mots imposés : recopie leurs valeurs exactes, une par ligne, en tête du plan sous `## Contraintes communes`. Elles valent pour tous les lots.
- **Carte des fichiers.** Liste ceux que tu crées, modifies ou supprimes, avec un seul rôle chacun. Ce qui change ensemble reste ensemble. Dans un projet existant, suis son rangement.
- **Où écrire.** Les critères et le tableau des lots (numéro, exécutant, contrôleur, dépendances) restent dans `.fondateur/00-cadrage.md`, où le contrôle automatique les lit (`references/relais.md`). Le détail des lots va dans `.fondateur/plan.md`, une partie `### Lot n` par lot. Un second plan dans le même projet **continue la numérotation** : une ancienne note `lots/2-…` ferait croire le nouveau lot 2 terminé.

## 2. Découper en lots

Un lot est le plus petit morceau qui a sa propre preuve et qui mérite une relecture.

| Question | Décision |
|---|---|
| Pourrait-on accepter l'un et refuser l'autre ? | oui : deux lots ; non : un seul |
| Est-ce une préparation (réglage, dossier, notice) ? | dans le lot qui en a besoin, pas à part |
| Se vérifie-t-il sans attendre le suivant ? | non : coupe autrement |
| Traverse-t-il tout le système, même très mince ? | oui : c'est le premier lot de code |

Pour chaque lot, nomme ceux dont il dépend. Deux lots sans lien pourront avancer ensemble si la grille de `modules/dispatching-parallel-agents.md` le confirme.

## 3. Figer les interfaces

Une interface est ce qui passe d'un lot à l'autre. Celui qui fait le lot 3 ne lira pas le lot 1 : donne-lui le nom exact, la forme et l'unité.

| Ce qui passe | À écrire |
|---|---|
| Fonction | nom, paramètres et types, valeur rendue, unité, erreur levée |
| API (échange entre deux programmes) | adresse, méthode, champs, codes de réponse |
| Tableau | fichier, colonnes, format des dates, séparateur décimal, ce qui rend une ligne unique |
| Document | parties, chiffres repris et leur source, ton |
| Règle | la règle retenue et qui peut la changer |

## 4. Écrire une fiche par lot

```markdown
### Lot 2 : appliquer un code de remise
Couvre : C2, C3. Dépend de : lot 1.
Lit : `donnees/codes.csv`, sans le modifier.
Écrit : `src/remise.py`, `tests/test_remise.py`.
Reçoit : `total_panier(articles) -> int`, en centimes (lot 1).
Produit : `appliquer_remise(total: int, code: str) -> int`, en centimes, jamais sous 0 ; code inconnu : erreur `CodeInconnu`.
1. Crée l'erreur `CodeInconnu`, la fonction vide, qui rend `total`, et deux tests : `appliquer_remise(999, "DIX")` rend 899 ; `appliquer_remise(1000, "XYZ")` lève `CodeInconnu`.
2. Lance `python3 -m pytest tests/test_remise.py -q`. Attendu : 2 échecs, sur ces valeurs.
3. Écris la fonction. Taux lus dans `donnees/codes.csv` (`DIX` : 10 %), arrondi en faveur du client.
4. Relance. Attendu : « 2 passed », puis tous les tests du projet réussis.
```

Le même format sans code :

```markdown
### Lot 1 : factures nettes de l'année
Couvre : C1. Dépend de : rien.
Lit : `sources/factures.csv`, sans le modifier.
Écrit : `donnees/factures-nettes.csv`, `donnees/ecarts.csv`.
Produit : une ligne par numéro de facture ; colonnes `facture`, `date` (AAAA-MM-JJ), `montant_ht` (euros, point décimal, deux décimales).
1. Retire les numéros en double. Attendu : 3 lignes retirées, listées dans `donnees/ecarts.csv`.
2. Additionne `montant_ht`. Attendu : 48210.00, le total du relevé fourni.
```

## 5. Dire juste assez

Une étape est une action dont on voit le résultat. Elle est bien écrite quand il n'y a qu'une façon raisonnable de la faire.

| Étape | Contient | Ne contient pas |
|---|---|---|
| Preuve | le cas et la valeur attendue, exacte | « écrire les tests utiles » |
| Réalisation | nom, forme, fichier, valeurs imposées | le travail lui-même, sauf calcul ou texte imposé |
| Vérification | la commande ou le geste, et ce qu'on doit voir | « vérifier que ça marche » |
| Renvoi | le lot et sa ligne « Produit » | « comme au lot 2 » |

Deux excès à corriger : la ligne qui ne décide rien, et le plan plus long que ce qu'il fait produire.

## 6. Chercher ce que la demande ne dit pas

Écris les situations, cinq au plus, que la demande sous-entend, qu'aucune preuve ne couvre et qui gêneraient une vraie personne : champ vide, doublon, montant négatif, fichier de l'an dernier, deux personnes à la fois. Une ligne chacune : la situation, puis ce qu'une personne raisonnable attendrait. Ajoute la preuve au lot concerné. Rien trouvé après recherche : écris-le aussi.

## 7. Relire, puis choisir la suite

`coordinateur` relit son plan face à la demande et corrige. `relecteur` joue ensuite le contrôle ci-dessous.

| Plan | Exécution |
|---|---|
| court, ou lots très liés | `modules/executing-plans.md` : un réalisateur, un contrôle à la fin |
| long, lots séparés, erreur coûteuse | `modules/subagent-driven-development.md` : un agent par lot, relu avant le suivant |

`PLAN.md` est la page que la personne accepte (`modules/questions-reponses.md` §4) ; ce plan-ci est pour l'équipe : accepté là, il ne se fait pas valider une seconde fois ici. Sinon, montre-le et attends l'accord si l'utilisateur a demandé un plan, ou si la suite engage de l'argent, des données réelles ou un geste difficile à défaire. Sinon, avance et annonce tes hypothèses.

## Contrôle

- Chaque critère est couvert par un lot, chaque lot sert un critère.
- Chaque nom écrit dans « Reçoit » figure à l'identique dans le « Produit » d'un lot précédent. `calculer_remise` d'un côté, `appliquer_remise` de l'autre : défaut.
- Chaque vérification donne une commande ou un geste, **et** le résultat attendu.
- La recherche `à préciser|à définir|si besoin|cas limites|etc\.` dans `.fondateur/plan.md` ne rend aucune ligne.
- Les dépendances ne tournent pas en rond et le premier lot de code traverse le système.
- Essai du lot isolé : `relecteur` lit une seule fiche, prise au hasard, et écrit ce qu'il produirait : noms, formes, valeurs, preuve. Chaque chose qu'il doit deviner est un trou du plan.

*Adapté de `writing-plans` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

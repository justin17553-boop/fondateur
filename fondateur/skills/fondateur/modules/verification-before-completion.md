# verification-before-completion : pas de « c'est fait » sans preuve fraîche

**Ouvre ce module quand** tu t'apprêtes à écrire « c'est fait », « corrigé », « ça marche », ou quand on demande « tu es sûr ? », « tu as vraiment testé ? ».
**Entrées** : le brouillon du bilan, les critères, la version exacte à livrer. **Livrable** : un tableau affirmation, preuve, statut, puis un bilan qui ne dit que ce qui est prouvé.
**Équipe** : le PDG (la session principale) passe d'abord ses propres affirmations au crible. Ensuite `verificateur`, qui n'a rien produit, rejoue les preuves.

Une affirmation est prouvée quand un geste précis a été joué sur la version livrée, après la dernière modification, et que son résultat a été lu en entier. Tout le reste est « non vérifié », même si c'est probable.

## 1. Relever les affirmations

Relis ton brouillon et souligne chaque phrase qui décrit un état : « les tests passent », « le total est juste », « compatible mobile », « rien n'a été envoyé ». Compte aussi les sous-entendus : « Parfait ! », « livré », « il ne reste plus qu'à… ».

Mots d'alerte : devrait, normalement, semble, sans doute, a priori. Chacun signale une preuve qui manque.

## 2. Exiger la bonne preuve

| Affirmation | Preuve suffisante | Ne suffit pas |
|---|---|---|
| Les tests passent | la sortie complète de tous les tests : 0 échec, code de retour 0 (la commande annonce sa réussite) | un passage d'hier, un seul fichier de tests |
| Le programme se construit | la commande de construction, code de retour 0 | l'analyse du style est bonne |
| Le défaut est corrigé | le geste qui le montrait, refait : il a disparu | le code a changé |
| Le test protège du retour | rouge sans la correction, vert avec | vert une fois |
| L'agent a terminé | l'écart lu et son contrôle rejoué | son compte rendu |
| La demande est remplie | chaque critère vérifié, un par un | les tests passent |
| Le total est juste | recalculé par un autre chemin, écart 0 | la formule est là |
| Le document est prêt | ouvert dans son format final, chaque page regardée | le fichier existe |
| Rien n'est parti | les envois, publications et achats faits, un par un : aucun | l'intention de ne rien envoyer |

## 3. Vérifier la fraîcheur

Une preuve se périme dès qu'un de ces éléments change après elle : le contenu, les données d'entrée, un réglage, une dépendance, l'appareil visé, le critère lui-même. « Je n'ai changé qu'une ligne » la périme aussi.

Range l'heure, la version et le résultat dans le même fichier. La version est l'empreinte, un code court calculé sur les fichiers du projet :

```bash
mkdir -p .fondateur/preuves
{ date -u; python3 <dossier Fondateur>/scripts/relais.py empreinte .
  python3 -m pytest -q; echo "code de retour : $?"; } > .fondateur/preuves/tests.txt 2>&1
```

Juste avant de conclure, relance `relais.py empreinte .` : la valeur doit être celle du fichier de preuve. Sans ce script, cherche les fichiers modifiés après la preuve ; caches mis à part, la liste doit être vide :

```bash
find . -type f -newer .fondateur/preuves/tests.txt -not -path './.fondateur/*' -not -path './.git/*'
```

Deux pièges. `commande | tail -5` rend le code de `tail`, pas celui de la commande : lis le code avant de couper la sortie. Et une sortie coupée peut cacher les échecs : lis la fin **et** le compte total.

## 4. Donner un statut

| Statut | Quand | Écris |
|---|---|---|
| prouvé | preuve fraîche et conforme | « Les 34 tests passent sur cette version. » |
| non vérifié | pas joué, accès ou appareil absent | « Non vérifié sur iPhone : aucun appareil ici. » |
| faux | la preuve dit le contraire | corrige puis rejoue, ou annonce le défaut |

Il n'y a pas de quatrième statut. « En partie » se coupe en deux affirmations.

## 5. Deux passages, dans cet ordre

1. **Le PDG, seul.** Il applique les étapes 1 à 4 à son brouillon. Une affirmation sans preuve : il joue la preuve, ou réécrit la phrase.
2. **Le vérificateur.** Il reçoit la version, les critères et les affirmations, pas tes conclusions. Il rejoue lui-même. Mission, rapport et boucle de correction : `references/relais.md`.

Une correction après ce passage annule son verdict, même pour un détail (`references/relais.md` §7). Regroupe les retouches, puis `verificateur` rejoue ce qu'elles touchent et le parcours principal.

Ce module contrôle ce que **tu affirmes**. Pour ce que **la demande promettait**, ouvre `modules/verifier-le-livrable.md`.

## 6. Exemple

| Phrase du brouillon | Preuve | Statut | Phrase livrée |
|---|---|---|---|
| « Tout est testé » | `.fondateur/preuves/tests.txt` : 34 passed, même empreinte | prouvé, pour le calcul seulement | « Les 34 tests du calcul passent. L'affichage n'a pas de test. » |
| « L'export s'ouvre dans Excel » | jamais ouvert | non vérifié | « L'export est un CSV relu ligne à ligne. Ouverture dans Excel non vérifiée. » |
| « Les 3 doublons sont retirés » | recompte : il en reste un | faux | corrigé, recompté, puis « Les 3 doublons sont retirés. » |
| « Les messages sont prêts » | 4 brouillons relus, aucun envoi fait | prouvé | « Les 4 brouillons sont prêts. Rien n'a été envoyé. » |

## Contrôle

- Chaque phrase du bilan qui décrit un état a sa ligne dans le tableau.
- Chaque « prouvé » cite un fichier ou une commande, et l'empreinte de la version livrée.
- Aucun « devrait », « normalement » ou « semble » ne reste dans le bilan, sauf pour annoncer un point non vérifié.
- `verificateur` relance les preuves des affirmations principales et obtient le même résultat.
- Les échecs, les étapes sautées et les points non vérifiés sont écrits dans le bilan, pas seulement dans les notes.

*Adapté de `verification-before-completion` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

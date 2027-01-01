# diagnosing-bugs : reproduire, puis départager les causes

**Ouvre ce module quand** on dit « ça plante une fois sur dix », « c'est devenu lent », « on a déjà essayé de corriger, ça revient », ou quand un défaut n'a pas de cause évidente. Pour un défaut simple, la section « Déboguer » de `references/logiciel.md` suffit.
**Entrées** : le symptôme dans les mots de celui qui le voit, un cas qui échoue, et le relevé de `modules/diagnostic-avant-hypothese.md` s'il existe. **Livrable** : une commande qui montrait le défaut et ne le montre plus, la cause prouvée, le test qui le tient fermé, les pistes écartées.
**Équipe** : `developpeur` enquête et corrige, `testeur` rejoue le scénario complet d'origine.

Masque chaque secret (`<MASQUÉ>`) avant de montrer une commande, une sortie ou une capture. Reproduis sur la copie locale, avec une clé d'essai ou un faux service. Une vraie clé n'est lue que par le programme de la personne, jamais par ta commande, et ne s'écrit nulle part.

## 1. Construire le signal

Le signal est **une commande qui échoue sur ce défaut-là**. C'est l'essentiel du travail : avec elle, la cause se trouve ; sans elle, relire le code ne sauvera personne. Prends la première ligne qui convient :

| Situation | Signal |
|---|---|
| Calcul, règle | un test, au niveau où le défaut apparaît |
| API | un appel HTTP au serveur local |
| Outil, script, classeur | une entrée fixe, la sortie comparée à une valeur connue juste |
| Écran | un navigateur piloté qui lit l'affichage, la console et le réseau |
| Cas réel difficile à refaire | le rejeu d'une capture : requête, fichier, journal, sans donnée personnelle |
| Système trop lourd | un petit montage : une pièce vraie, le reste remplacé par des faux |
| « Parfois faux » | 1 000 entrées au hasard, avec leur graine (le nombre qui permet de refaire le même hasard) |
| « Ça marchait avant » | une bissection, §4 |
| Deux versions, deux réglages | la même entrée dans les deux, les sorties comparées |
| Geste humain obligatoire | une personne guidée : un geste, une question, une réponse notée |

Le signal est bon s'il vise le symptôme **exact** (« total 4 550,00 au lieu de 4 310,00 », pas « ça ne plante pas »), s'il rend le même verdict à chaque fois (heure, hasard, réseau et dossier fixés), s'il prend quelques secondes, et s'il a déjà été lancé une fois, sortie gardée.

**Pas de signal, pas d'hypothèse.** Impossible d'en construire un ? Dis-le, liste ce que tu as essayé, et demande une de ces trois choses : l'accès à l'endroit où ça arrive, une capture masquée (journal, trace réseau, vidéo avec l'heure), ou l'accord pour une trace temporaire en service.

**Défaut intermittent.** Cinq rejeux à la main au plus, comme dans la fiche `developpeur`. Ensuite on ne rejoue plus à la main : une seule commande bornée donne le taux :

```bash
n=0; e=0; fin=$((SECONDS + 90))
while [ "$n" -lt 100 ] && [ "$SECONDS" -lt "$fin" ]; do
  n=$((n + 1)); timeout 20 <commande> >/dev/null 2>&1 || e=$((e + 1))
done; echo "$e échecs sur $n essais"
```

Un Mac n'a pas `timeout`, et chaque essai compterait comme un échec : remplace `timeout 20` par `perl -e 'alarm shift; exec @ARGV; exit 127' 20`.

Un défaut qui sort une fois sur deux se débogue, une fois sur cent non : fais monter le taux (essais en parallèle, charge, attente ajoutée à l'endroit suspect). Après correction, il faut environ **3 ÷ taux** essais sans échec pour y croire : 30 pour un défaut à 10 %.

## 2. Réduire

Vérifie d'abord que c'est **le** défaut signalé : même message, même valeur. Un défaut voisin donne une correction voisine. Puis retire un élément à la fois (donnée, option, appelant, étape) et relance. Fini quand retirer n'importe lequel des éléments restants fait disparaître le défaut. Ce cas réduit deviendra le test.

## 3. Lister trois à cinq hypothèses, en tester une

Une seule idée fait voir ce qu'on veut voir. Écris la liste classée **avant** le premier essai, puis teste une hypothèse à la fois. Chacune porte une prévision : « si la cause est X, alors changer Y donnera Z ». Sans prévision, précise-la ou jette-la.

Exemple fictif : total attendu 4 310,00, obtenu 4 550,00, soit 240,00 de trop. Trois causes donnent **exactement** cet écart :

| Rang | Si la cause est… | Prévision : relancé sans l'avoir de 120,00 | Résultat |
|---|---|---|---|
| 1 | une facture de 240,00 lue deux fois | 4 670,00 | écartée |
| 2 | l'avoir de 120,00 ajouté au lieu d'être retiré | 4 430,00 | **obtenu : 4 430,00** |
| 3 | une facture de 1 200,00 comptée avec sa TVA de 20 % | 4 670,00 | écartée |

Le bon essai est celui où les prévisions **diffèrent**. Refaire l'addition n'aurait rien départagé.

Montre la liste à celui qui a signalé le défaut : il sait souvent ce qui vient de changer. N'attends pas sa réponse pour avancer.

## 4. Sonder

- Une sonde répond à une prévision. Une seule variable change à la fois.
- D'abord le débogueur (arrêt pas à pas) ou une console : un point d'arrêt vaut dix traces. Ensuite, des traces à la frontière qui sépare deux hypothèses. Jamais « tout écrire puis chercher ».
- Chaque trace porte l'étiquette de l'enquête, `[DEBUG-a4f2]`, sans secret ni donnée personnelle.
- **Lenteur** : mesure avant de toucher (chronomètre, profileur, plan de requête), puis coupe en deux. Voir `modules/performance-budget-monitor.md`.
- **« Ça marchait avant »** : la bissection essaie la version du milieu, puis recommence. Mille versions, une dizaine d'essais. En une seule commande, sur une copie :

```bash
# essai.sh vit hors du dépôt : code 0 = sain, 1 = défaut présent, 125 = version impossible à construire
COPIE="$(mktemp -d)/bissection" && git worktree add --detach "$COPIE" <version qui casse> &&
cd "$COPIE" && git bisect start <version qui casse> <dernière version saine> &&
{ git bisect run sh <dossier>/essai.sh; git bisect reset; }
```

Lance d'abord `essai.sh` sur les deux bouts : s'il ne rend pas 1 puis 0, la bissection mentira. Si la version désignée ne contient qu'un changement de réglage ou de dépendance, c'est quand même une cause.

## 5. Corriger

1. Fais du cas réduit un test, **au niveau où le défaut se produit**. S'il faut deux appelants ou une suite de gestes, tester une fonction seule rassure à tort. Aucun endroit ne permet ce test : c'est un constat à part entière, écris-le.
2. Vois-le échouer pour la bonne raison.
3. Corrige la cause, par le plus petit changement.
4. Vois-le passer, puis rejoue le signal du §1 sur le scénario **complet**, pas seulement le cas réduit.
5. Cherche la même faute ailleurs (`modules/comme-codex.md`).

Trois corrections manquées : arrête, remets le code comme avant et reviens au §1. C'est ta compréhension qui est en cause, ou la conception.

## 6. Nettoyer et transmettre

`git grep --untracked -n "DEBUG-a4f2"` ne rend rien ; les montages jetables et la copie (`git worktree remove`) sont retirés. Ta note dit : symptôme, commande, cause et ce qui la prouve, hypothèses écartées et par quel essai, correction, test, ce qui reste. La cause va aussi dans le message de l'enregistrement git, pour le prochain qui cherchera.

## Contrôle

- La commande du §1 est donnée avec ses deux sorties, avant et après, secrets masqués.
- L'échec d'avant montre le symptôme signalé, avec le même message ou la même valeur.
- Chaque hypothèse a sa prévision et son résultat ; aucune n'est écartée « par bon sens ».
- La correction retirée, le défaut revient ; remise, il disparaît.
- Le `testeur` a rejoué le scénario complet ; pour un défaut intermittent, les deux taux sont donnés avec le nombre d'essais.
- Aucune trace d'enquête ne reste dans le code.
- Cause non trouvée : le rapport dit « non résolu », ce qui a été écarté et ce qui manque.

*Adapté de `diagnosing-bugs` (Matt Pocock, MIT), voir `THIRD_PARTY_NOTICES.md`.*

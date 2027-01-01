# differential-review : ce qu'une modification enlève ou fragilise

**Ouvre ce module quand** on demande « je peux accepter cette modification ? », « est-ce que ça casse une protection ? », « qu'est-ce qui a changé, et c'est risqué ? », ou quand un changement touche aux accès, à l'argent, aux données personnelles ou à un contrôle de saisie.
**Entrées** : les deux versions (branche, étapes enregistrées ou deux dossiers) d'un projet que l'utilisateur possède, et la raison annoncée du changement. **Livrable** : un rapport avec un verdict (accepter, accepter sous conditions, refuser), les garanties perdues ou affaiblies, leur portée et les essais qui manquent.
**Équipe** : `securite` lit et juge, `developpeur` corrige et ajoute les essais, `contre-verificateur` rejuge chaque constat. Les deux juges n'ont pas de commandes : `gardien` ou le PDG lance celles des parties 1, 6 et 7 et range les sorties dans `.fondateur/preuves/`.

Inutile pour un projet neuf (rien à comparer), une documentation seule ou de la mise en forme. Quatre raccourcis à refuser :

- « C'est petit » : deux lignes peuvent ouvrir un accès. Classe par risque, pas par taille.
- « C'est juste une réorganisation » : risque haut jusqu'à preuve du contraire.
- « On voit bien ce que ça touche » : compte les appels.
- « Il n'y avait déjà pas de test » : le risque monte, il ne disparaît pas.

## 1. Rassembler les deux versions

```
git diff --stat base...branche              fichiers touchés, volume
git log --oneline base..branche             étapes et messages
git diff base...branche                     le changement complet, à enregistrer
git show base:chemin/fichier                l'ancienne version d'un fichier
git log -S "texte retiré" --oneline --all   étapes où ce texte est entré ou sorti
git blame base -- chemin/fichier            étape d'origine de chaque ligne
mkdir ../ancienne && git archive base | tar -x -C ../ancienne    l'ancienne version entière, dans un dossier à part
```

Changement pas encore enregistré : `git diff HEAD`, plus `git status --short -uall` car un fichier nouveau n'apparaît pas dans `git diff`. Pas de dépôt : `diff -ru ancien nouveau`, et l'histoire des lignes est « non évaluable ». Ne reviens pas à l'ancienne version avec `git checkout` : il remplace les fichiers en cours.

## 2. Classer avant de lire

| Risque | Le changement touche |
|---|---|
| Haut | connexion et droits, chiffrement, argent, appel à un service extérieur, contrôle retiré |
| Moyen | règle métier, changement d'état, nouvelle entrée publique |
| Bas | commentaire, test, affichage, journal |

Projet de moins de 20 fichiers : lis tout, dépendances comprises. De 20 à 200 : les fichiers à risque haut et leurs appelants directs, survol du moyen. Plus de 200 : les chemins critiques seulement, et dis-le.

## 3. Écrire ce qui doit rester vrai

Dans l'**ancienne** version, relève ce qui doit toujours être vrai, ce qui ne doit jamais arriver, qui a le droit de quoi, et où chaque contrôle est fait. C'est ta référence. Sans elle, tu ne verras que du code différent.

## 4. Lire d'abord les lignes retirées

Une ligne par bloc changé :

`avant · après · effet · garantie : gardée / déplacée vers fichier:ligne / affaiblie / perdue`

Un contrôle « déplacé » ne compte que si **tous** les chemins passent par le nouvel endroit. Cherche ensuite pourquoi la ligne existait :

| Histoire de la ligne | Gravité |
|---|---|
| retirée, alors qu'une étape « correction », « sécurité » ou un avis de faille l'avait ajoutée | critique tant que rien ne la remplace |
| ajoutée il y a moins d'un mois, puis retirée | haute |
| retirée un jour pour une raison de sécurité, et de retour | régression, gravité du défaut d'origine |

## 5. Passer les motifs

| Motif | Question |
|---|---|
| Contrôle de saisie retiré | est-il fait ailleurs, pour tous les chemins ? |
| Droit élargi | qui peut maintenant faire ceci, et ne le pouvait pas avant ? |
| Opération en double | le montant ou le stock bouge-t-il à la demande **et** à la validation ? |
| Résultat ignoré | voit-on qu'un appel extérieur a échoué ? |
| État écrit après l'appel extérieur | deux demandes rapprochées passent-elles toutes les deux ? |
| Action en deux étapes | que vaut la première si la donnée change avant la seconde ? |
| Boucle sans limite | quelle est la taille maximum de la liste ? |
| Réglage par défaut changé | sans réglage, est-ce plus ouvert qu'avant ? (`modules/insecure-defaults.md`) |

**Alerte immédiate** au PDG, même en simple survol : droit retiré, contrôle enlevé sans remplaçant, appel extérieur ajouté sans vérification du résultat, plus de 50 appels vers une fonction à risque haut.

## 6. Mesurer la portée et les trous d'essai

`grep -rn "nomFonction(" src | wc -l`, moins la définition : 1 à 5 appels, portée faible ; 6 à 20, moyenne ; 21 à 50, forte ; au-delà, critique. Ajoute les appels par nom (adresses, tâches planifiées, réglages) que cette recherche ne voit pas.

| Risque | Portée | Priorité |
|---|---|---|
| haut | critique | 1 : lecture complète, dépendances comprises |
| haut | moyenne ou forte | 2 : lecture complète |
| moyen | forte ou critique | 2 : lecture, puis chaque appelant |
| haut | faible | 3 : lecture normale |

Le risque passe à **haut** si une fonction nouvelle n'a aucun essai, si un contrôle change sans que ses essais changent, ou si plus de 20 lignes de logique ne sont pas couvertes.

## 7. Confirmer par le même essai sur les deux versions

Pour chaque garantie douteuse, `developpeur` écrit un essai ordinaire, avec des comptes fictifs. `gardien` le joue sur une copie locale de l'ancienne version, puis de la nouvelle.

`compte B ouvre la facture de A · avant : 403 · après : 200 → garantie perdue, confirmé`

Même résultat des deux côtés : écarté. Vérifie aussi que A ouvre toujours la sienne. Essai impossible : « possible », avec ce qui manque pour trancher. Un essai qui suffit à montrer la perte suffit : ne cherche pas jusqu'où elle mène.

## 8. Rendre le rapport

Écris-le toujours, même en dix lignes.

1. **Verdict** et nombre de constats par gravité. Refuser tant qu'une perte critique ou haute est confirmée.
2. **Fichiers** : lignes ajoutées et retirées, risque, nombre d'appels, lu ou non lu.
3. **Constats** : `fichier:ligne`, étape, garantie perdue, condition, conséquence, histoire de la ligne, essai (oui, partiel, non), correction.
4. **Changements sans essai**, du plus risqué au moins risqué.
5. **Limites** : ce qui n'a pas été lu, appels indirects, dépendances, degré de confiance.

## Contrôle

- Chaque fichier de `git diff --stat` figure dans le rapport, « lu » ou « non lu » avec la raison.
- Chaque contrôle retiré a son histoire (étape et message) et son devenir (`fichier:ligne`, ou perdu).
- Chaque constat confirmé montre le même essai sur les deux versions.
- Chaque nombre d'appels est suivi de la commande qui le donne.
- Chaque constat porte le jugement de `contre-verificateur` (confirmé, à nuancer, écarté, non tranché) et la ligne qui le fonde.
- La lecture n'a rien changé : `.fondateur/` mis à part, `git status --short` rend la même chose avant et après.

*Adapté de `differential-review` (Trail of Bits), traduit et condensé. Ce fichier reste sous licence CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.fr), voir `THIRD_PARTY_NOTICES.md`.*

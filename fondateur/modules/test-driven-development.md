# test-driven-development : voir l'échec avant de corriger

**Ouvre ce module quand** on dit « ce bug revient », « corrige-le une bonne fois », « ajoute cette règle », ou avant de coder un comportement dont une erreur se paierait.
**Entrées** : le comportement voulu ou le défaut signalé, un exemple concret, la commande de test du projet. **Livrable** : un test vu en échec pour la bonne raison, le plus petit code qui le fait passer, et la trace des deux passages.
**Équipe** : `developpeur` choisit le cas, écrit le test puis le code. `testeur` rejoue l'échec et le succès sur une copie.

Un test est un petit programme qui vérifie un comportement. S'il n'a jamais échoué, on ignore s'il sait voir le défaut. L'ordre compte donc : test, échec (rouge), code, succès (vert).

## 1. Nommer l'erreur à attraper

Complète cette phrase avant d'écrire : « ce test échoue si… ». Rien à mettre à la fin : le test est inutile.

| Trop vague | Utilisable |
|---|---|
| « la validation marche » | « un e-mail fait d'espaces est accepté » |
| « la constante vaut 5 » | « un envoi raté est tenté une sixième fois » |
| « le panier et la remise sont justes » | deux tests : un comportement chacun |

## 2. Rouge : écrire le test, le regarder échouer

```python
def test_refuse_un_email_vide():
    assert valider({"email": "  "}) == "Indiquez votre e-mail."
```

Lance ce seul test et lis **la raison** de l'échec.

| Tu vois | Sens | Geste |
|---|---|---|
| La mauvaise valeur : `assert None == 'Indiquez votre e-mail.'` | bon rouge | passe au vert |
| Import impossible, faute de frappe, fonction absente | le test n'a pas atteint le comportement | crée la fonction vide, relance |
| Il passe tout de suite | le comportement existe déjà, ou le test ne le touche pas | cherche lequel des deux avant de continuer |
| Il échoue une fois sur deux | heure, ordre, réseau ou donnée partagée | rends-le stable d'abord |

Garde la trace, avec la commande de test du projet, ici celle de Python. Le code de retour vaut 0 si tout passe, autre chose sinon :

```bash
mkdir -p .fondateur/preuves
{ date -u; python3 -m pytest tests/test_compte.py -q; echo "code de retour : $?"; } > .fondateur/preuves/rouge-email-vide.txt 2>&1
```

## 3. Vert : le moins de code possible

Écris juste ce qui fait passer ce test. Ni option, ni amélioration voisine. Relance-le, puis relance **tous** les tests du projet et nomme chaque échec :

- un test récent échoue : corrige le code, pas le test ;
- un ancien test échoue : ton code a cassé quelque chose, corrige maintenant ;
- un échec existait avant : dis lequel. « Des échecs sans rapport » n'est pas une réponse.

## 4. Ranger, puis recommencer

Seulement au vert : noms, doublons, découpage, sans comportement nouveau. Relance après chaque retouche. Puis prends le cas suivant.

## 5. Le code existe déjà

- **Défaut signalé** : le rouge est à portée de main. Écris le test avant de toucher au code.
- **Code écrit avant son test** : garde-le de côté, ne le supprime pas. Sur une copie, remets l'ancienne version du fichier ou retire le comportement, et regarde le test échouer. S'il passe sur les deux versions, il ne voit rien.

L'ancienne version se retrouve avec `git show <départ>:src/compte.py > <copie>/src/compte.py`, où `<départ>` est le numéro du dernier état enregistré avant ton travail. Sans git, prends la copie rangée au début.

## 6. Écrire un test honnête

| Fais | Évite |
|---|---|
| Une valeur attendue calculée à la main : `899` | refaire le calcul du code dans le test : `round(999 * 0.9)` |
| Vérifier ce que l'appelant reçoit | l'ordre des appels internes, une ligne exacte du code source |
| Le vrai code ; une doublure (faux composant) pour ce qui est lent, extérieur ou aléatoire | vérifier la doublure elle-même |
| Une doublure avec tous les champs de la vraie réponse | seulement le champ auquel tu penses |
| Un cas normal, un cas limite, un refus | dix cas qui suivent le même chemin |

Pour finir, imagine cinq erreurs : mauvaise constante, mauvaise branche, effet oublié, retour vide, contrôle absent pour zéro ou vide. Un test doit tomber à chacune. Pour l'essayer vraiment, ouvre `modules/ecrire-des-tests-qui-tranchent.md`. Règle à très nombreuses entrées : `modules/property-based-testing.md`.

Un test difficile à écrire signale souvent un code difficile à utiliser : simplifie l'entrée et la sortie.

## 7. Sans code, le même geste

Fais échouer le contrôle une fois avant de lui faire confiance.

- **Tableau** : ajoute « somme des lignes = relevé » pendant que l'écart connu de 120,00 est encore là. La ligne doit signaler 120,00, puis 0,00 après la correction.
- **Prospection** : donne au filtre une société fictive déjà exclue. Il doit la refuser avant de recevoir la vraie liste.
- **Dossier** : laisse exprès un chiffre sans source sur une page d'essai. La relecture « chaque chiffre a sa source » doit le trouver.

## 8. S'en passer, et le dire

Un prototype jetable, une mise en page, un réglage ou un fichier produit par un outil peuvent se vérifier autrement (`references/logiciel.md`). Écris dans la note ce qui n'a pas de test et comment tu l'as vérifié.

## Contrôle

`testeur` travaille sur une copie du projet, dans un dossier créé par `mktemp -d` :

- Avec l'ancien fichier, ou la fonction vide si elle est nouvelle, le test échoue avec le message de la trace rouge.
- Avec la version livrée, il passe et l'ensemble des tests rend le code 0, ou chaque échec restant est nommé comme ancien.
- La trace rouge porte une heure, un code de retour différent de 0 et la mauvaise valeur, pas une erreur d'import.
- Chaque nouveau comportement a son test, et chaque test sa phrase « échoue si… ».
- L'écart sur les fichiers de test ne montre aucun test supprimé, désactivé ou assoupli.

*Adapté de `test-driven-development` (Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*

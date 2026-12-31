# code-review-and-quality : examiner un changement et prouver ses constats

**Ouvre ce module quand** on dit « relis ce code », « qu'est-ce qui a changé entre ces deux versions ? », « c'est propre ? », ou avant d'accepter le travail d'un agent ou d'une autre personne.
**Entrées** : le changement ou les deux versions, la demande à laquelle il répond, les tests et leur dernier résultat. **Livrable** : des constats prouvés et classés, chacun avec son endroit et sa correction proposée, puis un verdict.
**Équipe** : `relecteur` examine et conclut sans rien modifier, `developpeur` corrige, `verificateur` rejoue les constats et les corrections. `relecteur` ne lance pas de commande : le PDG (la session principale) lui prépare l'écart dans un fichier.

## 1. Obtenir l'écart exact

L'écart est tout ce qui a changé, et rien d'autre. `<départ>` est le numéro du dernier état enregistré avant le travail.

| Tu as | Fais |
|---|---|
| Un dépôt git | `git diff <départ>`, et `git status --short -uall` : un fichier `??` est nouveau et absent du diff, il se lit en entier. Sans `-uall`, un dossier nouveau n'a qu'une ligne et cache ses fichiers |
| Deux dossiers, sans git | `diff -rq -x node_modules -x .git avant apres` pour la liste, puis `diff -ruN` avec les mêmes options pour le détail |
| Deux tableaux | exporte chaque feuille en CSV, puis `diff <(sort v1.csv) <(sort v2.csv)` : les lignes ajoutées, retirées ou changées, quel que soit l'ordre |
| Deux documents Word | la fonction « Comparer » du traitement de texte, ou `diff <(pandoc v1.docx -t plain --wrap=none) <(pandoc v2.docx -t plain --wrap=none)` |
| Une seule version | dis qu'aucune comparaison n'est possible, et relis le tout face à la demande |

Range la sortie dans `.fondateur/preuves/ecart.txt`, avec la version lue : commit ou empreinte. `diff` rend 0 si tout est identique, 1 s'il y a des différences, 2 s'il n'a pas pu comparer. Le 1 n'est donc pas une panne.

## 2. Lire dans cet ordre

1. **L'intention** : quel problème, quel critère, quel changement visible attendu ?
2. **Les tests** : vérifient-ils un comportement ? Choisis une condition ajoutée : si on l'inversait, quel test échouerait ? `verificateur` l'essaie sur une copie. Si tout passe encore, il manque un test : nomme le cas.
3. **Le changement**, fichier par fichier, puis ceux qui appellent ce qui a changé.
4. **Les preuves de l'auteur** : portent-elles sur cette version, et montrent-elles ce qu'il annonce ?

## 3. Cinq axes

| Axe | Questions |
|---|---|
| Exactitude | Fait-il ce qui est demandé ? Et pour vide, zéro, la limite, une erreur, deux personnes en même temps ? |
| Lisibilité | Un autre le comprend-il sans l'auteur ? Noms précis, chemins simples, aucun reste d'essai ? Moins de lignes suffiraient-elles ? |
| Structure | Suit-il la façon de faire du projet ? Refait-il ce qui existe ? Un cas particulier est-il collé dans un chemin commun ? |
| Sécurité | Donnée extérieure contrôlée ? Droits vérifiés sur le serveur ? Secret absent du code et des journaux ? Pour aller plus loin : `modules/security-audit.md` |
| Vitesse | Requête répétée dans une boucle ? Liste sans limite ? Chiffre l'effet : « 200 lignes, donc 200 requêtes » |

Hors du code, les mêmes axes deviennent : chaque chiffre égale sa source ; le destinataire comprend seul ; chaque partie a un rôle ; aucune donnée personnelle ni promesse imprudente ; rien de plus long que nécessaire.

## 4. Prouver, ou retirer

Avant d'écrire un constat, essaie de le faire tomber : un contrôle placé plus haut, un appelant qui empêche ce cas, un test qui le couvre. S'il tombe, retire-le. Sinon, donne-lui un statut :

- **confirmé par essai** : le geste a été joué et son résultat noté ;
- **confirmé par lecture** : les lignes le montrent ; écris le geste, `verificateur` le jouera ;
- **possible** : il dépend d'une chose que tu n'as pas sous les yeux ; dis laquelle ;
- **ancien** : le défaut existait avant ce changement ; liste-le à part.

Zéro constat est un résultat valable. N'en invente pas pour remplir.

```
[bloquant] src/remise.py:12 : un code saisi en minuscules est refusé. Confirmé par lecture.
Geste : appliquer_remise(1000, "dix"). D'après le code : CodeInconnu. Attendu : 900 (C2 : « un code valable baisse le total »).
Effet : un client qui a un bon code paie le prix fort.
Correction proposée : passer le code en majuscules avant de le chercher.
```

Même forme pour un dossier : « [bloquant] page 3, 2e paragraphe : charges de 14 000 €, le tableau de la page 7 dit 41 000 €. Confirmé par lecture. Effet : le bénéfice annoncé est faux. Correction proposée : reprendre 41 000 € et recalculer. »

## 5. Classer par effet sur une personne

| Classe | Sens | Suite | Champ `gravite` du suivi |
|---|---|---|---|
| bloquant | faux, dangereux ou contraire à la demande : donnée perdue, faille, parcours principal bloqué, critère non tenu | rien ne part avant la correction | `grave` |
| à corriger | erreur mal expliquée, règle sans test, structure qui coûtera cher | dans la même passe, ou avec une décision écrite | `mineur` |
| goût personnel | « je l'aurais écrit autrement » | garde-le pour toi, sauf demande | aucun |

Le plus grave en premier. Un vrai problème suivi de dix détails : le problème **est** la relecture. Champs et envoi : `references/relais.md`, « Défaut trouvé ».

## 6. Proposer le geste, pas seulement le reproche

- **Trop gros** : environ 100 lignes changées se lisent d'un coup ; 300, si le sujet est unique ; 1 000, demande un découpage. Un fichier qui dépasse 1 000 lignes : que peut-on en sortir ?
- **Réorganisation et nouveauté mêlées** : deux changements séparés.
- **Structure lourde** : remplace une suite de conditions par une table, réutilise la fonction existante, supprime l'intermédiaire qui n'apporte rien. Déplacer la complexité ne la réduit pas.
- **Nouvelle dépendance** : l'existant suffit-il ? Son poids ? Est-elle entretenue ? A-t-elle des failles connues ? Sa licence convient-elle ? Une seule mise à jour par changement, avec lecture du fichier de verrouillage, qui fixe les versions exactes.
- **Code devenu inutile** : liste-le et demande l'accord avant de le retirer.

## 7. Conclure

**Prêt**, **prêt après corrections** ou **pas prêt**. Accepte ce qui améliore nettement l'ensemble, même imparfait. Un fait mesuré passe avant une préférence. N'écris pas « on nettoiera plus tard » : c'est corrigé, ou c'est noté comme défaut.

## Contrôle

- Chaque fichier de l'écart a été lu, ou il est nommé comme non lu.
- Chaque constat donne l'endroit, le geste, l'obtenu, l'attendu et l'effet.
- `verificateur` joue le geste de chaque constat bloquant et obtient ce que `relecteur` annonce ; après correction, il obtient l'attendu.
- Les défauts anciens sont séparés de ceux du changement.
- L'empreinte du projet est la même avant et après la relecture.
- Aucun « prêt » avec un constat bloquant ouvert.

*Adapté de `code-review-and-quality` (Addy Osmani, MIT), voir `THIRD_PARTY_NOTICES.md`.*

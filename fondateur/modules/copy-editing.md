# copy-editing : relire par passes et proposer, sans tout réécrire

**Ouvre ce module quand** l'utilisateur dit « relis mon texte », « corrige les fautes », « est-ce que c'est clair ? », « c'est trop long » ou « cette page date de l'an dernier ».
**Entrées** : le texte dans sa version exacte, son public et son but, les faits qui l'appuient, ce qui ne doit pas bouger. **Livrable** : un tableau de remarques, le texte corrigé par son auteur, la liste des différences.
**Équipe** : `relecteur` relève et propose, `redacteur` (l'auteur) tranche et corrige, `verificateur` compare les deux versions.

Garde une copie de l'original, sans y toucher : elle sert à prouver ce qui a changé.

## 1. Mesurer ce qui est demandé

| Demande | Ce que tu fais |
|---|---|
| « corrige les fautes » | la passe 1, rien d'autre |
| « retouche cette phrase » | ce passage et le minimum autour, une raison, une variante si le choix est serré. Défaut grave ailleurs : une ligne à la fin, sans le corriger |
| « relis », « améliore » | toutes les passes. L'angle, le vocabulaire et ce que l'auteur a laissé de côté sont ses choix |
| « mets à jour cette page » | la section 5, puis les passes |
| texte creux, sans aucun fait | ne le maquille pas : c'est un travail pour `modules/copywriting.md` |

Intouchables : citations, noms, références, montants, clauses juridiques, mentions obligatoires, termes imposés. Une anomalie y apparaît : signale-la, ne la corrige pas.

## 2. Relire, une passe par défaut cherché

Lis d'abord en entier sans rien noter. À chaque passe, marque tout, puis seulement propose. En changeant de passe, vérifie que tes propositions n'abîment pas la précédente.

| Passe | Question | À repérer |
|---|---|---|
| 1. Langue | est-ce juste ? | orthographe, accords, accents, ponctuation, « vous » et « tu » mélangés |
| 2. Clarté | compris à la première lecture ? | deux idées dans une phrase, « il » ou « cela » sans référent clair, sigle ou mot de métier non expliqué, l'essentiel en fin de paragraphe |
| 3. Cohérence | tout concorde-t-il ? | une chose nommée de deux façons, un chiffre qui change d'une section à l'autre, HT et TTC, un jour qui ne tombe pas à cette date |
| 4. Voix | une seule personne parle-t-elle ? | « nous » puis « l'entreprise », ton qui bascule, passage plat ou dramatisé |
| 5. Et alors ? | le lecteur voit-il ce que ça change ? | un fait sans conséquence pour lui |
| 6. Preuve | est-ce démontrable ? | superlatif, « des milliers de clients », résultat sans source, condition oubliée |
| 7. Précision | est-ce concret ? | « rapide », « souvent », « de qualité » |
| 8. Hésitation | qu'est-ce qui retient d'agir ? | prix caché, étape suivante inconnue, délai absent, bouton vague |

**Repères, pas des lois** : une idée par phrase, 25 mots au plus en général, trois conjonctions au plus, des paragraphes de deux à quatre phrases à l'écran. Une phrase longue et claire reste. Pour les tics de style, applique « Écrire un français naturel » dans `references/recherche-redaction.md`.

**Remplacer le vague** demande un fait, pas un synonyme :

| Vague | Fait à demander |
|---|---|
| « réponse rapide » | le délai mesuré, ou celui qu'on s'engage à tenir |
| « de nombreux clients » | le nombre et sa date |
| « service de qualité » | ce qui est fait, contrôlé ou garanti |
| « solution innovante » | ce qu'elle fait et que les autres ne font pas |

Le fait manque : `[à compléter : …]`. N'invente jamais un chiffre pour rendre une phrase plus vive.

## 3. Rendre des remarques

Un tableau, trié par gravité. Exemple fictif :

| N° | Passage exact | Constat | Proposition | Raison | Gravité | Décision |
|---|---|---|---|---|---|---|
| 1 | « rendue sous 24 h » | la section Tarifs dit 48 h | quel délai est le bon ? | promesse contraire | bloquant | |
| 2 | « notre expertise au service de votre mobilité » | vrai pour n'importe quel atelier | « Nous révisons les vélos, freins hydrauliques compris », si c'est exact | le lecteur ignore ce qui est fait | à corriger | |

- **Bloquant** : faux, contraire à la loi, contresens, contact erroné. **À corriger** : gêne la compréhension ou l'action. **Goût personnel** : garde-le pour toi, sauf si on te le demande.
- Une remarque, un problème, une proposition. Les fautes certaines se regroupent en une seule ligne.
- Ce qui change le sens est une **question**, pas une correction.
- **Laisser tranquille** : le lecteur comprendra-t-il mieux, agira-t-il plus facilement ? Si tu ne sais pas le dire, retire la remarque. « C'est plus joli » n'est pas une raison.
- Plus de vingt remarques : donne les dix qui comptent, dis combien il en reste. Si presque tout est à corriger, le texte est à reprendre, pas à polir.

## 4. Corriger, puis comparer

1. L'auteur répond à chaque ligne : `acceptée`, `modifiée` ou `refusée` avec sa raison. Sans réponse, rien ne change.
2. `redacteur` applique ces décisions sur la copie, et rien de plus.
3. `relecteur` relit les passages changés et leurs voisins (accords, répétitions). Dès le deuxième tour, s'il ne reste rien de bloquant, arrête et donne le reste à l'utilisateur. Trois tours au plus.
4. `verificateur` compare, mot à mot puis nombre par nombre :

```bash
git diff --no-index --word-diff=plain avant.md apres.md
n() { grep -oE '[0-9]+([.,][0-9]+)?' "$1" | sort; }; diff <(n avant.md) <(n apres.md)
```

La seconde commande ne rend rien quand aucun nombre n'a bougé. Sans git, `diff avant.md apres.md` compare par ligne. Pour un fichier Word ou PDF, extrais d'abord le texte des deux versions.

## 5. Mettre à jour une page publiée

| Signe | Décision |
|---|---|
| le message tient, les détails ont vieilli | mise à jour : prix, dates, liens, captures, exemples |
| le public ou l'offre a changé, la page ne répond plus à la question posée | réécriture avec `modules/copywriting.md` |

- Rythme de départ : prix et offres chaque trimestre, comparatifs tous les trois à six mois, guides une fois par an. Tout chiffre de plus de douze mois se revérifie.
- Garde l'adresse de la page et ce qui marche déjà. L'adresse doit changer : prévois une redirection permanente (`modules/seo-audit.md`).
- « Mis à jour le… » s'écrit seulement si le contenu a vraiment changé.
- Chaque lien est ouvert, par `verificateur` ou le PDG (la session principale) : `relecteur` et `redacteur` n'ont pas de web. Un lien mort est remplacé par la source d'origine, ou la phrase qu'il appuyait est retirée.

## Contrôle

- Chaque différence montrée par la comparaison correspond à une remarque `acceptée` ou `modifiée`.
- La comparaison des nombres est vide, ou chaque écart porte le numéro d'une remarque.
- Citations, noms et passages intouchables sont identiques au caractère près.
- Aucune remarque bloquante sans décision ; chaque proposition a une raison.
- Une recherche dans le texte final ne trouve qu'un nom par produit ou service, et « vous » ou « tu », pas les deux.
- Pour une retouche, seul le passage demandé diffère.

*Adapté de `copy-editing` (Corey Haines, MIT), dont les modes viennent d'`improved-copywriting` (Profound) et de `copy-editing` (Wispr Flow), même licence, voir `THIRD_PARTY_NOTICES.md`.*

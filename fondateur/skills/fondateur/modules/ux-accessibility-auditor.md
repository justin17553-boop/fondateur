# ux-accessibility-auditor : chacun peut-il s'en servir ?

**Ouvre ce module quand** on parle d'accessibilité, de lecteur d'écran, de navigation au clavier, de malvoyants, ou avant de livrer un site ou une application au public.
**Entrées** : l'adresse locale, le parcours principal. **Livrable** : une liste de défauts classés par gêne réelle, chacun avec sa correction, et ce qui reste à essayer avec de vraies aides techniques.
**Équipe** : `auditeur-telephone` audite, `developpeur` corrige, `verificateur` rejoue.

Vise WCAG 2.2, niveau AA. Un outil automatique ne voit qu'une partie des défauts : il ouvre l'audit, il ne le conclut pas.

## 1. L'outil d'abord

`node <dossier Fondateur>/scripts/controle_web.mjs <page ou URL locale> --sortie <dossier de preuves>` (structure, noms, contrastes, focus, zoom), avec axe-core s'il est présent. Garde la sortie. Tout ce qu'il dit « non contrôlé » se fait à la main.

## 2. Au clavier, sans souris

Joue le parcours principal avec Tab, Maj+Tab, Entrée, Espace, Échap et les flèches.

| Question | Attendu |
|---|---|
| Le focus est-il toujours visible ? | contour d'au moins 2 px, 3:1 avec ce qui l'entoure |
| L'ordre suit-il la lecture ? | oui, sans saut ni retour |
| Tout ce qui se clique s'atteint-il ? | oui, y compris menus, onglets, cartes, fermeture |
| Peut-on toujours sortir ? | aucun piège ; Échap ferme, le focus revient au bouton d'origine |
| Une fenêtre de confirmation tient-elle ? | **ouvre-la** : elle porte un nom (`aria-labelledby`), retient le focus, et défile jusqu'à ses boutons à 320 × 256 px, l'équivalent d'un zoom à 400 % |
| Un changement d'écran sans rechargement se remarque-t-il ? | oui : le focus va au titre du nouvel écran, ou une zone `aria-live` l'annonce |
| Ce qui emmène ailleurs est-il un vrai lien ? | oui, `<a href>` : il s'ouvre dans un autre onglet et se copie ; un bouton agit, il n'emmène pas |
| Y a-t-il un lien d'évitement ? | oui si l'en-tête a plus de quelques liens |
| Un élément fixe cache-t-il ce qui a le focus ? | non : ni en-tête, ni bandeau, ni bulle (critère 2.4.11) |

## 3. Ce qu'entend un lecteur d'écran

Lis l'arbre d'accessibilité du navigateur (`page.locator('body').ariaSnapshot()` avec Playwright). Vérifie : une langue, un titre de page, un seul `h1`, des niveaux sans saut, des zones nommées, un nom utile pour chaque commande (« Supprimer la facture 12 », pas « bouton »), des images décrites ou déclarées décoratives, des changements annoncés (`aria-live`) pour un ajout, une erreur, un résultat. Le texte visible d'une commande figure dans son nom (2.5.3), sinon la commande vocale ne la trouve pas.

Préfère l'élément natif (`button`, `a`, `dialog`, `label`) à un `div` décoré d'attributs : ils sont faux plus souvent qu'utiles.

## 4. Voir et comprendre

- Contraste 4,5:1 pour le texte, 3:1 pour les grands textes, les icônes utiles et les contours de champ.
- L'information ne passe jamais par la couleur seule : ajoute un mot, une forme, une icône.
- À 200 % de zoom et à 320 px, rien ne disparaît.
- Cibles de 24 × 24 px au moins, 44 pour les commandes principales. Tout glissement a une autre façon de faire, en appuyant (2.5.7).
- Rien ne clignote plus de trois fois par seconde ; le mouvement se réduit.

## 5. Formulaires

Étiquette visible (un texte grisé dans le champ n'en est pas une) et cliquable (`label`), champ obligatoire signalé en mots, erreur en texte reliée au champ (`aria-describedby`), et dite même si le focus y est déjà (`role="alert"` sur une zone présente dès le chargement). Un choix oublié (boutons radio, date, quantité) est une erreur comme une autre : annoncée, reliée au groupe (`fieldset` et `legend`), et le focus va au premier élément à corriger. Ensuite : saisie conservée, remplissage automatique permis, délai prolongeable. Se connecter ne demande ni mémoire ni énigme : le collage d'un mot de passe marche (3.3.8).

## 6. « RGAA » ou service public

Le RGAA 4.1.2 compte 106 critères en 13 thèmes. Donne à chacun un verdict : **conforme**, **non conforme** (l'élément, et qui est bloqué par quoi), **non applicable** (pourquoi) ou **non testé**. Le point de départ est « non testé », jamais « conforme » : ne pas voir de défaut ne suffit pas.

| Le critère se juge… | Tu peux conclure |
|---|---|
| dans le code : langue, titre, étiquette reliée | les quatre verdicts |
| en marche : clavier, zoom, contenu ajouté | après l'avoir joué, sinon « non testé » |
| par une personne : une description est-elle juste ? | toujours « non testé », avec la question à lui poser |

Donne le compte des quatre verdicts. Un taux calculé ici est « indicatif », et la déclaration d'accessibilité revient à l'organisme. Le texte exact des critères se lit sur le site officiel du RGAA. La personne demande ou accepte le skill `rgaa` : sers-t'en, il le porte aussi.

## 7. Classer par gêne

| Gravité | Sens |
|---|---|
| Bloquant | une personne ne peut pas finir le parcours |
| Gênant | elle peut, avec effort ou aide |
| Mineur | confort, ou écart sans effet sur le parcours |

Dans le suivi (`references/relais.md` §6), Bloquant s'écrit `grave` ; les deux autres `mineur`, sauf si un critère du projet n'est pas tenu. Chaque défaut : où, qui est gêné, règle concernée, correction exacte. **Ne conclus jamais « conforme »** : un audit de conformité (en France, le RGAA) demande une méthode complète et des essais avec des aides techniques. Écris ce qui a été contrôlé. Pour l'obligation légale : `references/juridique.md`.

## Contrôle

- Le parcours principal a été joué en entier au clavier, avec la liste des arrêts du focus.
- L'arbre d'accessibilité a été lu pour chaque écran du parcours.
- Chaque défaut a une correction et une façon de la revérifier.
- Ce qui demande VoiceOver, TalkBack ou NVDA est listé « non essayé ».

*Méthode écrite pour Fondateur : un projet public porte ce nom, sans licence, il n'a donc pas été repris. Grille adaptée de `accessibility-auditor` (Addy Osmani, MIT), verdicts et modes du RGAA d'après `rgaa` (DINUM, MIT). Voir `THIRD_PARTY_NOTICES.md`.*

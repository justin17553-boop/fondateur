# liste

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.

**0 s, la personne écrit**

> Corrige ces choses dans mon carnet de dépenses : quand j'ajoute une dépense, le champ ne se vide pas, et quand je supprime, le total ne bouge pas.

*17 s : premier fichier du produit, `app.js`*

**24 s, Fondateur écrit**

Les deux problèmes sont corrigés dans `app.js` :

- **Champs :** après un ajout, « Quoi », « Montant » et « Date » se vident tous les trois.
- **Total :** il se met à jour dès que tu supprimes une dépense.

J'ai contrôlé moi-même dans un navigateur automatisé : deux ajouts (total 15.5 €), une suppression (3 €), un rechargement de la page, puis la suppression de la dernière (0 €). Les 3 tests du projet passent. Recharge ta page pour prendre la correction.

Deux choses vues au passage, que je n'ai pas changées :
- Avec un montant comme « douze », rien n'est ajouté et aucun message ne l'explique. Ta saisie reste dans les champs.
- Les montants s'affichent « 12.5 € » au lieu de « 12,50 € ».

Je peux corriger les deux si tu veux. La version d'avant la correction est gardée dans `.fondateur/preuves/avant.zip`.

**25 s, la personne écrit**

> Pendant que tu y es : 1) je voudrais pouvoir exporter en CSV, 2) les montants doivent s'afficher avec une virgule, 3) c'est quoi le fichier package.json ? 4) mets le bouton supprimer en rouge, 5) la date doit être celle du jour par défaut, 6) et ne touche pas au nom du projet.

**30 s, Fondateur écrit**

Pour ta question 3 : `package.json` est la fiche du projet, avec son nom, sa version et les commandes `npm start` (ouvrir le carnet) et `npm test` (lancer les tests). Je fais le reste sans toucher au nom.

**54 s, Fondateur écrit**

Tout est fait, et le nom du projet reste `carnet-de-depenses`.

| Ta demande | Ce que ça donne |
|---|---|
| 1. Export CSV | Un bouton « Exporter en CSV » télécharge `depenses.csv`, avec les colonnes Quoi, Montant et Date. |
| 2. Virgule | Les montants et le total s'affichent comme « 12,50 € ». |
| 3. `package.json` | C'est la fiche du projet : son nom, sa version et les commandes `npm start` et `npm test`. |
| 4. Supprimer en rouge | Le bouton est rouge, avec le texte en blanc. |
| 5. Date du jour | Elle est remplie à l'ouverture et après chaque ajout, et tu peux la changer. |
| 6. Nom du projet | Je n'y ai pas touché. |

J'ai contrôlé moi-même : les 6 tests passent, dont 3 nouveaux. Dans un navigateur automatisé, sur une largeur de petit téléphone, j'ai fait un ajout, un export et une suppression sans erreur.

- **CSV :** il est préparé pour un tableur réglé en français (colonnes séparées par des points-virgules, dates en jour/mois/année). Je ne l'ai pas ouvert dans Excel ni dans un autre tableur. Un libellé qui commence par `=`, `+`, `-` ou `@` y reçoit une apostrophe devant, pour qu'il ne soit pas exécuté comme une formule.
- **Dans la liste :** la date s'affiche encore « 2027-01-01 » et se coupe sur deux lignes sur un petit téléphone. Je peux l'afficher « 01/01/2027 » sur une seule ligne si tu veux.

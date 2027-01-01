# liste

Une conversation de la recette, jouée avec le paquet `5340c092399e…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.

**0 s, la personne écrit**

> Corrige ces choses dans mon carnet de dépenses : quand j'ajoute une dépense, le champ ne se vide pas, et quand je supprime, le total ne bouge pas.

*15 s : premier fichier du produit, `app.js`*

**21 s, Fondateur écrit**

Les deux problèmes sont corrigés dans `app.js` :

- **Après un ajout**, les champs (quoi, montant, date) se vident et le curseur revient sur « Quoi » pour saisir la dépense suivante.
- **Après une suppression**, le total se met à jour.

J'ai vérifié moi-même dans Chrome, avec des dépenses fictives : deux ajouts, une suppression, un rechargement de la page, puis la suppression de la dernière ligne, où le total revient à 0 €. Tes 3 tests passent toujours. Recharge la page pour voir le changement.

Deux choses vues au passage, que je n'ai pas modifiées :

- Si le montant n'est pas reconnu (« douze », par exemple), « Ajouter » ne fait rien et n'affiche aucun message. Ta saisie reste dans les champs.
- Les montants s'affichent « 12.5 € » au lieu de « 12,50 € ».

Je peux corriger les deux si tu veux. Une copie des fichiers d'avant la modification est dans `.fondateur/preuves/avant.zip`.

**25 s, la personne écrit**

> Pendant que tu y es : 1) je voudrais pouvoir exporter en CSV, 2) les montants doivent s'afficher avec une virgule, 3) c'est quoi le fichier package.json ? 4) mets le bouton supprimer en rouge, 5) la date doit être celle du jour par défaut, 6) et ne touche pas au nom du projet.

**30 s, Fondateur écrit**

Pour ta question 3 : `package.json` est la petite fiche du projet. Elle contient son nom, sa version et les raccourcis `npm start` (ouvrir la page en local) et `npm test` (lancer les tests). Je fais le reste sans toucher au nom.

**47 s, Fondateur écrit**

Tout est fait, et le nom du projet n'a pas changé (`carnet-de-depenses`).

1. **Export CSV :** un bouton « Exporter en CSV » sous le total télécharge `depenses.csv`, avec les colonnes Date, Quoi et Montant. Il est réglé pour un tableur en français (points-virgules, montants à virgule, accents).
2. **Virgule :** les montants et le total s'affichent comme « 1 234,50 € ».
3. **`package.json` :** c'est la fiche du projet, avec son nom, sa version et les raccourcis `npm start` et `npm test`.
4. **Bouton « Supprimer » :** il est rouge, avec le texte en blanc.
5. **Date :** elle est remplie avec celle du jour à l'ouverture et après chaque ajout, et tu peux la changer.
6. **Nom du projet :** je n'y ai pas touché.

J'ai contrôlé moi-même : les 6 tests passent, dont 3 nouveaux. Dans Chrome, à la largeur d'un petit téléphone, j'ai vérifié la date, l'affichage avec virgule, le bouton rouge et le contenu du fichier exporté. Je ne l'ai pas ouvert dans Excel ou LibreOffice.

Dans le fichier exporté, un libellé qui commence par `=`, `+`, `-` ou `@` reçoit une apostrophe devant, pour que le tableur ne le prenne pas pour une formule.

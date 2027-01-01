# liste

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.

**0 s, la personne écrit**

> Corrige ces choses dans mon carnet de dépenses : quand j'ajoute une dépense, le champ ne se vide pas, et quand je supprime, le total ne bouge pas.

**25 s, Fondateur écrit**

Les deux défauts sont reproduits dans Chrome : les champs restent remplis après l'ajout, et le total ne bouge pas à la suppression. Je les corrige dans `app.js`, puis je rejoue le même essai.

*27 s : premier fichier du produit, `app.js`*

**27 s, la personne écrit**

> Pendant que tu y es : 1) je voudrais pouvoir exporter en CSV, 2) les montants doivent s'afficher avec une virgule, 3) c'est quoi le fichier package.json ? 4) mets le bouton supprimer en rouge, 5) la date doit être celle du jour par défaut, 6) et ne touche pas au nom du projet.

**38 s, Fondateur écrit** (résumé par Claude Code)

`package.json` reste tel quel, nom compris : il garde les commandes `npm start` et `npm test`. J'ajoute ensuite les quatre autres demandes.



**1 min 04 s, Fondateur écrit**

La date se coupe au milieu dans la liste sur un petit écran. Je resserre un peu la ligne et je rejoue l'essai.

**1 min 19 s, Fondateur écrit**

Tes deux problèmes sont corrigés et tes ajouts sont faits : recharge la page (`npm start`, puis http://localhost:8123).

- **Après un ajout**, les champs se vident.
- **Après une suppression**, le total se met à jour.
1. **Export CSV :** un bouton « Exporter en CSV » est sous le total. Le fichier est préparé pour un tableur français (points-virgules, virgule dans les montants).
2. **Montants :** ils s'affichent avec une virgule, par exemple 12,50 €.
3. **`package.json` :** c'est la fiche d'identité du projet, avec son nom, sa version et les commandes `npm start` (ouvrir la page) et `npm test` (lancer les vérifications).
4. **Bouton « Supprimer » :** il est rouge.
5. **Date :** celle du jour est déjà remplie, à l'ouverture et après chaque ajout.
6. **Nom du projet :** je n'y ai pas touché.

J'ai vérifié moi-même, dans Chrome en largeur de petit téléphone : ajout, suppression, date, contenu du fichier exporté, couleur du bouton. Les 6 tests passent. Je n'ai essayé ni sur un vrai téléphone, ni en ouvrant le fichier dans Excel.

Deux choses que je n'ai pas changées :
- un montant illisible (« douze ») n'ajoute rien, sans aucun message ;
- « Supprimer » efface tout de suite, sans confirmation.

Je peux ajouter un message et une confirmation si tu veux.

**Pour retoucher les textes et les couleurs toi-même**, ouvre cette adresse, qui ne marche que sur l'ordinateur où tourne cette session : http://127.0.0.1:42794/?cle=clé-retirée. Tes changements y sont enregistrés dans le code, et tu peux aussi m'y écrire une demande.

La version d'avant mes changements est gardée dans `.fondateur/preuves/avant.zip`.

**1 min 28 s, la personne écrit**

> Oui, ajoute le message et la confirmation.

**1 min 51 s, Fondateur écrit**

C'est ajouté. Recharge la page pour en profiter.

- **Montant illisible :** sous le champ s'affiche en rouge « Montant non compris : rien n’a été ajouté. Écrire par exemple 12,50. » Ta saisie reste en place, et le message disparaît dès que tu corriges.
- **Suppression :** une question apparaît d'abord, par exemple « Supprimer « Pain » (12,50 €) ? ». Avec « Annuler », rien n'est effacé.

J'ai essayé moi-même les deux cas dans Chrome, en largeur de petit téléphone : le message, « Annuler » puis « OK ». Les 6 tests passent. Je ne l'ai pas essayé sur un vrai téléphone.

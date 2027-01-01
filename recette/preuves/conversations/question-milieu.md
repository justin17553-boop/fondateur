# question-milieu

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.

**0 s, la personne écrit**

> Ajoute une recherche dans mon carnet de dépenses, par mot et par montant.

**20 s, la personne écrit**

> c'est quoi le fichier calcul.test.js ?

*25 s : premier fichier du produit, `calcul.test.js`*

**27 s, Fondateur écrit** (résumé par Claude Code)

Le fichier `calcul.test.js` regroupe les tests automatiques du carnet, lancés avec `npm test`, et la page ne les utilise pas. Je passe maintenant à l'essai de la recherche dans un navigateur.



**46 s, Fondateur écrit**

La recherche est écrite et essayée dans un navigateur ; j'ouvre la fenêtre de retouche et je rédige le bilan.

**51 s, Fondateur écrit**

La recherche est en place dans ton carnet, sous le total. Lance `npm start`, puis ouvre http://localhost:8123 (ou recharge la page).

- **Par mot :** il suffit d'une partie du libellé, sans tenir compte des majuscules ni des accents (« cafe » trouve « Café »).
- **Par montant :** c'est le montant exact, avec virgule ou point. « 12 » trouve 12,00 €, pas 12,50 €.
- **Les deux ensemble :** seules restent les dépenses qui correspondent aux deux. La page affiche leur nombre et leur somme, et le total général ne change pas.
- **Après un ajout :** la recherche s'efface, pour que la nouvelle dépense soit visible.

J'ai aussi corrigé un défaut qui existait déjà : **après « Supprimer », le total ne se mettait pas à jour** avant de recharger la page.

J'ai contrôlé moi-même, sans relecteur indépendant : les 7 tests passent, et j'ai essayé la recherche, l'effacement, la suppression et l'ajout dans un navigateur à la largeur d'un petit téléphone. Je ne l'ai pas essayée sur un vrai téléphone.

Pour changer toi-même les textes ou les couleurs, ouvre la fenêtre de retouche sur cet ordinateur : http://127.0.0.1:42794/?cle=clé-retirée. Ce que tu y changes s'écrit directement dans le code.

Si tu voulais plutôt chercher une fourchette de montants (« entre 10 et 20 € »), je peux l'ajouter. La version d'avant est gardée dans `.fondateur/preuves/avant.zip`.

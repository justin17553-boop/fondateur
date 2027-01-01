# question-milieu

Une conversation de la recette, jouée avec le paquet `5340c092399e…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.

**0 s, la personne écrit**

> Ajoute une recherche dans mon carnet de dépenses, par mot et par montant.

**22 s, la personne écrit**

> c'est quoi le fichier calcul.test.js ?

*30 s : premier fichier du produit, `calcul.test.js`*

**31 s, Fondateur écrit** (résumé par Claude Code)

Je lance maintenant l'essai de la recherche dans le navigateur, en m'appuyant sur `calcul.test.js`.



**55 s, Fondateur écrit**

La recherche est ajoutée à ton carnet, sous le total. Pour la voir : `npm start`, puis http://localhost:8123 (recharge la page si elle est déjà ouverte).

- **Par mot** : elle cherche dans « Quoi », sans tenir compte des majuscules ni des accents (« cafe » trouve « Café »).
- **Par montant** : « de » et « à », bornes comprises. Tu peux n'en remplir qu'une, ou mettre la même valeur dans les deux pour un montant exact.
- Les deux se cumulent. La page indique combien de dépenses sont trouvées et leur somme ; le « Total » du haut reste celui de tout le carnet.
- Ajouter une dépense efface la recherche, pour que tu voies la nouvelle ligne.

**Un ancien défaut corrigé au passage :** après « Supprimer », le total ne se mettait pas à jour avant un rechargement.

**Vérifié par moi, sans relecteur indépendant :** les 7 tests passent, dont 4 nouveaux. J'ai essayé dans Chrome, à la largeur d'un petit téléphone, la recherche par mot et par montant, un montant mal écrit, la suppression, l'effacement et l'ajout, sans erreur ni débordement. Je ne l'ai pas essayée sur un vrai téléphone.

**Deux points vus et laissés tels quels**, que je peux corriger si tu veux :
- les montants s'affichent « 12.5 € » au lieu de « 12,50 € » ;
- à l'ajout, un montant mal écrit ne fait rien, sans message.

**Pour changer toi-même les textes ou les couleurs**, une fenêtre de retouche est ouverte, sur cet ordinateur seulement : http://127.0.0.1:33525/?cle=clé-retirée. Ce que tu y changes est écrit directement dans les fichiers ; tu peux la fermer si tu n'en as pas besoin.

La version d'avant mes changements est gardée dans `.fondateur/preuves/avant.zip`.

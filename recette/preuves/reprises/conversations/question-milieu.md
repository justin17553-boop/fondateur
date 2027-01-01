# question-milieu

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.

**0 s, la personne écrit**

> Ajoute une recherche dans mon carnet de dépenses, par mot et par montant.

**20 s, la personne écrit**

> c'est quoi le fichier calcul.test.js ?

*31 s : premier fichier du produit, `calcul.test.js`*

**32 s, Fondateur écrit** (résumé par Claude Code)

`calcul.test.js` couvre les calculs (lecture du montant, total, recherche) et `npm test` les rejoue, sans que la page s'en serve. La recherche passe ses 6 tests ; je la teste maintenant dans un vrai navigateur.



**59 s, Fondateur écrit**

La recherche est ajoutée à ton carnet, sous le total. Lance `npm start`, puis ouvre http://localhost:8123.

- **Par mot** : la liste se filtre pendant que tu tapes, sans tenir compte des majuscules ni des accents (« cafe » trouve « Café »). La recherche porte sur « Quoi », pas sur la date.
- **Par montant** : « au moins » et « au plus », valeurs comprises. Pour un montant précis, écris le même dans les deux cases.
- **Résultat** : une ligne indique combien de dépenses sont trouvées et leur somme. Le total du haut reste celui de tout le carnet.
- **Ajout pendant une recherche** : la recherche s'efface, pour que la nouvelle dépense ne reste pas cachée.

**Vérifié par moi, sans contrôle indépendant :** les 6 tests passent. Dans Chrome, à la largeur d'un petit téléphone, j'ai essayé la recherche par mot et par montant, l'effacement, la suppression et l'ajout pendant une recherche, puis le rechargement de la page. Rien ne dépasse de l'écran et aucune erreur n'est apparue. Je n'ai pas essayé sur un vrai téléphone.

Les fichiers modifiés sont `app.js`, `calcul.js`, `calcul.test.js` et `index.html`. La version d'avant est gardée dans `.fondateur/preuves/avant.zip`.

**Pour changer toi-même les textes ou les couleurs**, une fenêtre de retouche est ouverte : http://127.0.0.1:42794/?cle=clé-retirée (elle ne s'ouvre que sur l'ordinateur où tourne cette session).

Deux défauts étaient là avant et je ne les ai pas touchés :
- les montants s'affichent avec un point et un seul chiffre (« 37.3 € » au lieu de « 37,30 € ») ;
- à l'ajout, un montant mal écrit est refusé sans aucun message.

Je peux corriger les deux si tu veux.

**1 min 07 s, la personne écrit**

> Oui, corrige les deux.

**1 min 26 s, Fondateur écrit**

Les deux défauts sont corrigés ; recharge la page pour le voir.

- **Montants** : ils s'affichent maintenant sous la forme « 37,30 € » partout (liste, total et résultat de la recherche).
- **Montant mal écrit** : un message en rouge apparaît sous la case, par exemple « « douze » n'est pas un montant. Écris par exemple 12,50. ». Ta saisie reste en place, le curseur revient sur le montant, et le message disparaît dès que tu corriges.
- **En plus** : tu peux écrire le signe € après le montant (« 12,50 € »), il est accepté.

Les 8 tests passent. J'ai aussi essayé dans Chrome, à la largeur d'un petit téléphone, le refus, la correction, l'ajout et la recherche, sans erreur ni débordement. C'est mon propre contrôle, et je n'ai pas essayé sur un vrai téléphone.

Tes dépenses déjà enregistrées ne sont pas modifiées, seul leur affichage change.

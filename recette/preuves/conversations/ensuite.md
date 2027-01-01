# ensuite

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas.

**0 s, la personne écrit**

> Ajoute une recherche dans mon carnet de dépenses.

**23 s, Fondateur écrit**

J'ai ajouté la recherche et les tests passent ; je l'essaie maintenant dans un vrai navigateur.

*23 s : premier fichier du produit, `calcul.test.js`*

**50 s, Fondateur écrit**

La recherche est en place dans ton carnet. Le champ « Rechercher », au-dessus du total, filtre la liste pendant que tu tapes.

- **Ce qu'elle trouve :** le libellé (« cafe » trouve « Café crème »), le montant (`12,50` ou `12.5`) et la date (`31/12/2026` ou `2026-12`).
- **Total :** pendant une recherche, il devient « Total trouvé » et n'additionne que les lignes affichées.
- **Ajout :** ajouter une dépense efface la recherche, pour que tu voies la nouvelle ligne.
- **Défaut corrigé au passage :** supprimer une dépense ne mettait pas le total à jour avant un rechargement.

Pour l'essayer, lance `npm start` puis ouvre http://localhost:8123.

**Vérifié par moi, sans contrôle indépendant :** les 7 tests passent, dont 4 nouveaux pour la recherche. Dans Chrome, à la largeur d'un petit téléphone, j'ai essayé la recherche, la suppression, l'ajout et le rechargement, sans erreur. Je n'ai rien essayé sur un vrai téléphone.

**Déjà là avant, non modifié :**
- les montants s'affichent « 2.5 € » au lieu de « 2,50 € » ;
- sur un petit écran, la date se coupe en deux ;
- « Supprimer » efface sans confirmation ni retour en arrière.

Je peux corriger ces trois points si tu veux.

J'ai aussi ouvert une fenêtre pour changer toi-même les textes et les couleurs, enregistrés directement dans le code. Elle ne s'est pas affichée toute seule ; sur cet ordinateur, ouvre http://127.0.0.1:38637/?cle=clé-retirée

La version d'avant la recherche est gardée dans `.fondateur/preuves/avant.zip`.

**50 s, la personne écrit**

> super. maintenant je veux pouvoir l'imprimer

**1 min 07 s, Fondateur écrit**

Tu peux maintenant imprimer ton carnet avec le bouton « Imprimer », sous la liste.

- **Sur le papier :** le titre, le total et les dépenses, sans les champs ni les boutons.
- **Après une recherche :** seules les dépenses trouvées s'impriment, avec leur total et la mention « Recherche : « train » » pour ne pas le confondre avec le total complet.
- **En PDF :** dans la fenêtre d'impression, choisis « Enregistrer au format PDF ».

J'ai vérifié moi-même, dans Chrome, avec 60 dépenses fictives : le PDF complet les contient toutes, et celui de la recherche « train » les 30 attendues. Le bouton lance bien l'impression et les 7 tests passent. Je n'ai rien imprimé sur papier.

Les montants sortiront encore sous la forme « 12.5 € ». Si le document est pour quelqu'un d'autre, je te conseille de les passer en « 12,50 € » : dis-le-moi et je le fais.

Si ton carnet est déjà ouvert dans le navigateur, recharge la page pour voir le bouton.

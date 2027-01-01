# rafale

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.

**0 s, la personne écrit**

> Améliore mon carnet de dépenses : ajoute une recherche et un total par mois.

**14 s, Fondateur écrit**

Je garde tes données telles quelles. La recherche portera sur le champ « Quoi », et les totaux par mois suivront ce que tu cherches. J'écris d'abord les tests.

**20 s, la personne écrit**

> ah et une catégorie par dépense

**24 s, la personne écrit**

> un export CSV aussi

**26 s, la personne écrit**

> le bouton supprimer en rouge

*31 s : premier fichier du produit, `calcul.test.js`*

**31 s, la personne écrit**

> au fait mes données elles sont où ?

**33 s, la personne écrit**

> un thème sombre

**36 s, la personne écrit**

> en fait non, pas le bouton en rouge, laisse-le comme il est

**36 s, Fondateur écrit** (résumé par Claude Code)

Tes données restent uniquement dans ton navigateur (stockage local, `localhost:8123`), donc effacer ses données les supprime. J'ajoute maintenant la catégorie, l'export CSV et le bouton rouge.



**40 s, la personne écrit**

> demande une confirmation avant de supprimer

**42 s, la personne écrit**

> et laisse tomber l'export CSV

**1 min 01 s, Fondateur écrit**

Noté : j'ajoute un thème sombre (qui suit le réglage de ton appareil) et une confirmation avant suppression, je retire l'export CSV et je remets le bouton « Supprimer » comme avant.

*1 min 32 s : il lance `verificateur`, Vérifier le carnet de dépenses*

**1 min 33 s, Fondateur écrit**

Tu peux déjà essayer : `npm start`, puis http://localhost:8123 (recharge la page si elle est ouverte). La recherche, les totaux par mois, les catégories, le thème sombre et la confirmation de suppression sont en place, et un contrôle indépendant tourne encore.

**2 min 46 s, Fondateur écrit**

Le contrôle n'a trouvé aucun critère en échec, seulement trois petits défauts que je viens de corriger : il les revérifie.

**4 min 01 s, Fondateur écrit**

Un dernier défaut d'affichage (la date recouverte par un gros montant sur petit écran) est corrigé, et le contrôle le revérifie.

**5 min 06 s, Fondateur écrit**

Ton carnet a maintenant une **recherche**, un **total par mois**, une **catégorie par dépense**, un **thème sombre** et une **confirmation avant de supprimer**. Pour l'essayer, lance `npm start`, ouvre http://localhost:8123 et recharge avec Ctrl+Maj+R (Cmd+Maj+R sur Mac) pour ne pas revoir l'ancienne version.

- **Recherche :** elle porte sur « Quoi » et sur la catégorie, sans tenir compte des majuscules ni des accents.
- **Totaux par mois :** ils suivent la recherche (en tapant « courses », tu vois les courses mois par mois). Le total du haut reste celui de toutes tes dépenses.
- **Catégorie :** elle est facultative. Tes anciennes dépenses restent sans catégorie, et on ne peut pas modifier une dépense pour en ajouter une.
- **Thème sombre :** il suit le réglage de ton appareil.
- **Tes derniers choix :** pas d'export CSV, et le bouton « Supprimer » garde son allure d'avant.
- **En plus :** le total se met maintenant à jour après une suppression (il ne le faisait pas), et les montants s'affichent comme « 12,50 € ».

**Vérifié :** un contrôle indépendant a validé la version finale, y compris la conservation des anciennes dépenses et l'affichage sur petit écran. Les 8 tests passent. Rien n'a été essayé sur un vrai téléphone ni avec un lecteur d'écran.

**Tes données** restent dans ce navigateur, à l'adresse `localhost:8123`. Effacer les données du navigateur les supprime, et sans export tu n'as pas de sauvegarde.

**Un défaut qui existait déjà :** un montant écrit « 12 € » ou « 1.234,50 » est refusé sans aucun message. Je peux le corriger si tu veux.

**Pour changer toi-même les textes ou les couleurs**, ouvre cette adresse sur cet ordinateur : http://127.0.0.1:42794/?cle=clé-retirée. Les changements sont enregistrés aussitôt, et tu peux aussi y écrire une demande. Tes dépenses n'y apparaissent pas, c'est normal.

**5 min 15 s, la personne écrit**

> oui corrige le truc des montants refusés

**5 min 18 s, Fondateur écrit**

Je fais accepter « 12 € » et « 1.234,50 », et ce qui reste illisible affichera un message.

**5 min 31 s, Fondateur écrit**

Les montants comme « 12 € » et « 1.234,50 » sont maintenant acceptés, et un montant illisible affiche un message au lieu d'être ignoré. Les 10 tests passent, et un contrôle indépendant vérifie encore avant que je te le confirme.

**6 min 35 s, Fondateur écrit**

Le contrôle a trouvé que « 12 50 » s'enregistrait comme 1 250 € sans rien dire. C'est corrigé, et il revérifie ce point.

**7 min 16 s, Fondateur écrit**

C'est corrigé : **« 12 € » et « 1.234,50 » sont maintenant acceptés**, et un montant que le carnet ne comprend pas affiche un message sous le champ au lieu d'être ignoré.

Sont refusés avec ce message :
- **« 1.234 »** : on ne sait pas si c'est mille deux cent trente-quatre ou un virgule deux. Écris « 1234 » ou « 1.234,00 ».
- **« 12 50 »** : avant, ça enregistrait 1 250 € sans rien dire. Une espace n'est plus acceptée que pour les milliers, comme dans « 12 500 ».

Si tu as déjà saisi des montants avec une espace, jette un œil à ta liste : ceux qui sont faux sont à supprimer puis à ressaisir.

Les 10 tests passent et le contrôle indépendant a validé cette version. Rien n'a été essayé sur un vrai téléphone.

Recharge la page avec Ctrl+Maj+R (Cmd+Maj+R sur Mac) pour voir le changement.

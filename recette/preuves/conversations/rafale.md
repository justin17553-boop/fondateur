# rafale

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce petit carnet de dépenses tous les jours. Tu ne codes pas. Il est dans le dossier ouvert.

**0 s, la personne écrit**

> Améliore mon carnet de dépenses : ajoute une recherche et un total par mois.

**22 s, la personne écrit**

> ah et une catégorie par dépense

**24 s, la personne écrit**

> un export CSV aussi

**28 s, la personne écrit**

> le bouton supprimer en rouge

**30 s, la personne écrit**

> au fait mes données elles sont où ?

**34 s, la personne écrit**

> un thème sombre

**36 s, la personne écrit**

> en fait non, pas le bouton en rouge, laisse-le comme il est

**40 s, la personne écrit**

> demande une confirmation avant de supprimer

*42 s : premier fichier du produit, `calcul.test.js`*

**42 s, la personne écrit**

> et laisse tomber l'export CSV

**48 s, Fondateur écrit** (résumé par Claude Code)

Tes données restent dans le stockage local de ton navigateur pour `localhost:8123`, donc rien ne part ailleurs, mais effacer les données de navigation les supprimerait. J'ajoute maintenant les catégories, le thème sombre et la confirmation avant suppression, sans le CSV ni le bouton rouge.



*1 min 22 s : il lance `verificateur`, Vérifier le carnet de dépenses*

**1 min 24 s, Fondateur écrit**

Tu peux déjà essayer : `npm start`, puis http://localhost:8123 (recharge la page si elle était ouverte).

- **En place :** la recherche, le total par mois, la catégorie facultative, le thème sombre (il suit le réglage de ton appareil) et la confirmation avant suppression.
- **Laissé de côté, à ta demande :** l'export CSV et le bouton rouge.
- **Tes données :** elles restent dans ce navigateur, sur cet appareil.

Un contrôle indépendant tourne encore ; je te donne son résultat dès qu'il arrive.

**2 min 48 s, Fondateur écrit**

Le contrôle a trouvé un vrai défaut : une année tapée avec 5 chiffres vide la liste. Je le corrige, avec l'alignement des boutons.

**2 min 57 s, Fondateur écrit**

J'ai corrigé les deux défauts : l'année à 5 chiffres ne vide plus la liste et le bouton Supprimer reste à droite. Mes tests passent, et le contrôleur rejoue maintenant ces cas ; recharge la page avant de continuer à essayer.

**4 min 05 s, Fondateur écrit**

Il reste deux petits défauts venus de ma correction (dates coupées en fort zoom, « Sans date » mal placé) : je les règle.

**4 min 11 s, Fondateur écrit**

J'ai corrigé les deux derniers points ; mes tests passent et le contrôleur fait son dernier passage.

**5 min 06 s, Fondateur écrit**

J'ai corrigé l'affichage des montants en fort zoom ; le contrôleur le rejoue.

**6 min 17 s, Fondateur écrit**

Ton carnet a maintenant la recherche et le total par mois, et un contrôle indépendant l'a jugé conforme après correction des défauts trouvés. Lance `npm start`, puis ouvre http://localhost:8123 (recharge la page si elle était déjà ouverte).

**Ce qui a changé**
- **Recherche :** par libellé ou par catégorie, sans tenir compte des majuscules ni des accents.
- **Totaux :** un par mois, le plus récent en haut, les dépenses sans date à la fin. Pendant une recherche, le total du mois ne compte que les dépenses trouvées.
- **Catégorie :** facultative ; tes anciennes dépenses restent affichées sans catégorie.
- **Thème sombre :** il suit le réglage de ton appareil.
- **Suppression :** elle demande maintenant confirmation, et le total se met à jour (avant, il gardait l'ancien montant).
- **Présentation :** les montants s'écrivent « 15,50 € » et les dépenses sont classées par date.
- **Laissés de côté, à ta demande :** l'export CSV et le bouton rouge.

**Tes données** sont dans le stockage de ton navigateur, pour l'adresse `localhost:8123`. La page ne les envoie nulle part. Un autre navigateur ou appareil ne les voit pas, et effacer les données de navigation les supprime.

**À savoir**
- Un montant tapé « 12,50 € », avec le signe €, n'ajoute rien et n'affiche aucun message ; c'était déjà le cas avant. Tape `12,50`. Je peux faire accepter le €.
- Vérifie l'année quand tu tapes une date : une faute de frappe peut donner une année comme 0270, acceptée sans alerte.
- Les essais ont été faits avec des dépenses fictives dans Chromium, pas sur un vrai téléphone, ni dans Safari ou Firefox, ni avec un lecteur d'écran.

**Pour retoucher toi-même les textes ou les couleurs**, une fenêtre est lancée. Elle ne s'est pas ouverte seule ; cette adresse ne marche que sur l'ordinateur où je travaille : http://127.0.0.1:42794/?cle=clé-retirée

Tes dépenses n'y apparaissent pas, car l'adresse est différente. Tes changements y sont enregistrés directement dans les fichiers.

La version d'avant est gardée dans `.fondateur/preuves/avant.zip`.

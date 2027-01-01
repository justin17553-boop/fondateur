# correction

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu utilises ce carnet tous les jours. Tu ne codes pas.

**0 s, la personne écrit**

> Quand j'ajoute une dépense, le champ ne se vide pas. Corrige.

*14 s : premier fichier du produit, `app.js`*

**22 s, Fondateur écrit**

Le champ se vide maintenant après un ajout, essayé dans Chrome ; je vérifie encore le bouton « Supprimer » avant de te faire le bilan.

**30 s, Fondateur écrit**

C'est corrigé : après « Ajouter » ou la touche Entrée, « Quoi », « Montant » et « Date » se vident, et le curseur revient dans « Quoi » pour saisir la dépense suivante. La correction tient en deux lignes dans `app.js`.

J'ai vérifié moi-même dans Chrome, avec des dépenses fictives :
- les champs se vident et la dépense s'ajoute à la liste ;
- les deux dépenses ajoutées sont toujours là après rechargement de la page ;
- un montant non reconnu, comme « douze », n'ajoute rien et ta saisie reste en place pour que tu la corriges ;
- les 3 tests du projet passent.

La date se vide aussi. Si tu préfères la garder pour saisir plusieurs dépenses du même jour, je peux le faire.

**Un autre défaut, que je n'ai pas corrigé :** quand tu supprimes une dépense, elle disparaît mais **le total ne change pas** tant que tu n'as pas rechargé la page. Je l'ai reproduit dans Chrome. La correction tient en une ligne ; veux-tu que je la fasse ?

J'ai aussi vu en lisant le code qu'un montant non reconnu ne donne aucun message, et que 2,50 € s'affiche « 2.5 € ».

Ton dossier n'a pas git, j'ai donc gardé une copie des fichiers d'avant la correction dans `.fondateur/preuves/avant.zip`.

**38 s, la personne écrit**

> Oui, corrige le total à la suppression.

**46 s, Fondateur écrit**

Le total se met maintenant à jour dès que tu supprimes une dépense, sans recharger la page.

Je l'ai vérifié moi-même dans Chrome avec des dépenses fictives : de 5,50 €, le total passe à 3 € après une suppression et reste à 3 € après rechargement. Il tombe à 0 € quand la dernière dépense est supprimée. L'ajout vide toujours les champs, et les 3 tests du projet passent.

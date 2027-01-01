# handoff : laisser un travail que quelqu'un d'autre peut reprendre

**Ouvre ce module quand** on dit « on reprend demain », « fais un point pour mon collègue », « note où on en est », ou quand une longue conversation doit continuer ailleurs.
**Entrées** : le projet, la demande, les décisions prises, les preuves récentes, et la personne ou la session qui reprendra. **Livrable** : `REPRISE.md`, à la racine si une personne le lira (`.fondateur/` est caché sur Mac et Linux), sinon dans `.fondateur/` : une page qui permet de faire le prochain geste sans rien demander.
**Équipe** : le PDG (la session principale) constate et rédige. `verificateur` joue le lecteur neuf et doit pouvoir reprendre avec cette page seule.

La page remplace la conversation, que le lecteur n'aura pas. Elle dit ce qui est vrai maintenant, ce qui est décidé, et le geste suivant.

## 1. Constater avant d'écrire

Ta mémoire de la session contient des intentions et des essais abandonnés. Regarde l'état réel.

| À savoir | Comment |
|---|---|
| Ce qui existe | la liste des fichiers ; `git status --short` et `git log --oneline -5` s'il y a un dépôt |
| Ce qui marche | relance maintenant la commande de lancement et celle de test, note le résultat |
| Ce qui reste ouvert | `python3 <dossier Fondateur>/scripts/relais.py etat .` : lots, défauts, questions |
| Ce qui est sorti du projet | envois, publications, achats, avec l'accord reçu ; sinon écris « rien » |
| Ce qui tourne encore | serveur, port, tâche planifiée : arrête ce que tu as lancé, ou signale-le |

## 2. Écrire la page

Remplis chaque rubrique ; « aucun » est une réponse. Exemple fictif :

```markdown
# Reprise du 12 mars 2026, 18 h 40, heure de Paris
Vrai à cette heure-là. Revérifie avant de t'y fier.

**But** : le panier accepte un code de remise. Critères C1 à C4 dans `.fondateur/00-cadrage.md`.
**État constaté** : lots 1 et 2 finis. Lot 3 commencé : le champ s'affiche, le bouton ne fait rien.
**Lancer** : `python3 src/page.py`, puis ouvrir l'adresse affichée. **Tester** : `python3 -m pytest -q`, 8 passed à 18 h 35.
**Décisions** : arrondi en faveur du client, parce que la demande le dit. Écarté : au plus proche. Décidé par l'utilisateur. Les autres : `## Décisions` du cadrage.
**Déjà essayé, sans succès** : lire les codes au démarrage ; le fichier change dans la journée.
**Prochain geste sûr** : écrire le test du bouton, puis `python3 -m pytest tests/test_page.py -q`. Attendu : 1 failed.
**À ne pas faire sans accord** : mettre en ligne ; modifier `donnees/codes.csv`, fourni par le client.
**Questions ouvertes** : un code périmé affiche-t-il sa date ? À l'utilisateur. En attendant : non.
**Où trouver le reste** : plan dans `.fondateur/plan.md`, défaut D2 dans `.fondateur/corrections.md`.
**Méthodes à ouvrir** : `modules/test-driven-development.md`.
```

Une décision sans raison sera refaite ou défaite. Donne toujours les deux, et dis qui l'a prise.

## 3. Choisir le prochain geste

Il est sûr s'il remplit quatre conditions : une seule action, facile à défaire, un résultat visible tout de suite, aucun accord en attente.

| Mauvais | Bon |
|---|---|
| « finir la page » | « écrire le test du bouton, attendu : 1 failed » |
| « mettre le site en ligne » | « construire le site ici et ouvrir la page des tarifs, attendu : 5 prix » |
| « relancer les prospects » | « relire les 3 brouillons du dossier `brouillons/`. L'envoi attend l'accord » |
| « boucler le budget » | « additionner la colonne `montant_ht`, attendu : 48210.00 » |

Si la suite est risquée, le geste sûr est celui qui la prépare.

## 4. Couper

- Ce qui est déjà dans un fichier : donne son chemin, pas une copie. Une copie se périme.
- Mot de passe, clé, donnée personnelle : jamais. Dis où se demande l'accès, pas sa valeur.
- Le récit de la session : garde seulement les décisions et les échecs utiles.
- Une réussite que tu n'as pas revérifiée : écris « non vérifié ».

## 5. Adapter au lecteur

| Lecteur | Insiste sur | Retire |
|---|---|---|
| Une nouvelle session avec un assistant | chemins, commandes, modules à ouvrir | rien |
| Un collègue du métier | décisions, raisons, personne à joindre par sa fonction | détails internes |
| Un client ou un non-technicien | ce qui marche, ce qu'il doit décider, avant quand | commandes, noms de fichiers |

Si l'utilisateur a dit à quoi servira la suite, organise la page autour de cela. Pour un client, écris une seconde page plutôt que d'abîmer la première. Si elle sort du projet, prépare-la et attends l'accord avant l'envoi.

## 6. Faire l'essai du lecteur neuf

`verificateur` reçoit seulement la page et le dossier du projet. Il répond sans rien demander :

1. Quel est le but ?
2. Qu'est-ce qui marche, et d'après quelle preuve ?
3. Qu'est-ce qui est décidé, et pourquoi ?
4. Quel est le prochain geste, et que doit-on voir ?
5. Qu'est-ce qui est interdit sans accord ?

Puis il joue sur une copie les commandes de la page et le prochain geste. Chaque hésitation est une ligne qui manque : complète la page, pas la conversation.

Pour reprendre un travail laissé par quelqu'un d'autre, suis « Reprise » dans `references/transverse.md`.

## Contrôle

- La page porte la date, l'heure et le fuseau, et tient sur une page : 60 lignes au plus.
- Les commandes de lancement et de test, copiées depuis la page, rendent le résultat annoncé.
- Le prochain geste a une action et un résultat attendu, et ne demande aucun accord.
- Le lecteur neuf répond aux cinq questions sans ouvrir la conversation.
- Chaque chemin cité existe dans le projet.
- La page ne contient ni secret, ni donnée personnelle, ni passage recopié d'un autre fichier.

*Adapté de `handoff` (Matt Pocock, MIT), voir `THIRD_PARTY_NOTICES.md`.*

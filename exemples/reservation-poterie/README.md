# Réservations des cours de poterie

Atelier Terre-Plein, projet fictif. Aucune dépendance, Node 18 ou plus récent.

## Avant d'ouvrir

1. Dans `index.html`, remplir le bloc « À COMPLÉTER PAR L'ATELIER » (date, durée, prix, adresse, contact, annulation, mention sur les données). Faire valider la mention sur les données.
2. Vérifier les cours et les places dans `serveur.js` (`COURS`).
3. Choisir un mot de passe long, que vous n'utilisez pas ailleurs.
4. Héberger en HTTPS (voir plus bas).

## Lancer

```
MOT_DE_PASSE='une phrase longue à vous' node serveur.js      # puis http://localhost:3000
```

Le serveur refuse de démarrer sans `MOT_DE_PASSE` d'au moins 12 caractères (la phrase d'exemple ci-dessus est refusée), ou s'il ne peut pas écrire dans le dossier de `DONNEES`, qui doit exister.

| Réglage | Rôle | Par défaut |
|---|---|---|
| `MOT_DE_PASSE` | accès à la liste des inscrits | aucun, obligatoire |
| `PORT` | port d'écoute | 3000 |
| `DONNEES` | fichier des réservations | `donnees.json` à côté de `serveur.js` |

Tests : `node test.js` (données temporaires, port libre, ne touche pas à vos réservations).

## Pages et appels

- `/` : la page des clients.
- `/atelier.html` : la liste des inscrits, avec le mot de passe.

| Appel | Pour qui | Réponse |
|---|---|---|
| `GET /api/cours` | tout le monde | `[{ id, titre, places, restantes }]` |
| `POST /api/reservations` avec `{ cours, nom, telephone }` | tout le monde | 201 et la réservation (`id, cours, nom, telephone, creeLe`) ; 409 `complet` si le cours est complet ; 409 `doublon` si même cours, nom et téléphone (`+33 6…` et `06…` comptent comme le même) ; 400 saisie refusée ; 413 au-delà de 4 Ko |
| `GET /api/reservations` | l'atelier seulement | la liste des inscrits |
| `DELETE /api/reservations/:id` | l'atelier seulement | 204 ; 404 si le numéro n'existe pas |

Accès de l'atelier : en-tête `Authorization: Basic`, identifiant libre, mot de passe `MOT_DE_PASSE` (`curl -u atelier https://…/api/reservations`). Sinon 401. Si le fichier est illisible ou ne s'écrit pas : 503.

Saisie acceptée : nom de 80 caractères au plus avec au moins une lettre ; téléphone de 10 à 15 chiffres (espaces, points, tirets, barres obliques, parenthèses et `+` en tête admis).

## Données, sauvegarde, restauration

`donnees.json` contient `{ "dernierId": …, "reservations": […] }`. Un numéro donné n'est jamais réutilisé. L'ancien format (un tableau) est lu, puis converti à la première écriture ; des numéros en double y sont renumérotés.

À côté, `donnees.json.bak` est la copie de la dernière écriture. Les deux ne sont lisibles que par le compte qui fait tourner le serveur. Ils contiennent des noms et des téléphones : ne pas les publier ni les envoyer dans un dépôt de code.

**Sauvegarder** (possible serveur allumé) : copier `donnees.json` sur un autre support, par exemple chaque soir des réservations.

```
cp donnees.json /chemin/sauvegarde/donnees-$(date +%F-%H%M).json
```

**Restaurer** quand l'atelier ou le client voit « indisponible » à cause d'un fichier abîmé ou disparu. Le serveur n'écrit jamais dans un fichier qu'il ne sait pas lire.

1. Arrêter le serveur.
2. Mettre le fichier abîmé de côté, s'il existe encore : `mv donnees.json donnees.json.abime` (fichier disparu : passer à l'étape 3).
3. Reprendre la copie : `cp donnees.json.bak donnees.json`. S'il n'y a pas de `.bak` (sa dernière écriture a échoué, le journal le dit), reprendre une sauvegarde.
4. Relancer, vérifier la liste dans `/atelier.html`.

Avec une sauvegarde plus ancienne, les réservations faites depuis manquent : avant de relancer, mettez `dernierId` au moins au plus grand numéro déjà donné à un client.

**Effacer les données d'une personne** : « Retirer » dans `/atelier.html` l'enlève du fichier et de la copie `.bak`. Vos sauvegardes manuelles sont à purger à part, à la durée de conservation annoncée.

## Hébergement

- **HTTPS obligatoire** : le serveur parle en HTTP. Sans HTTPS devant lui (hébergeur qui le fournit, ou relais tel que Caddy ou nginx), le mot de passe et les coordonnées circulent en clair.
- **Un seul processus** par fichier de données : deux serveurs sur le même fichier pourraient dépasser le nombre de places.
- **Disque durable** : chez un hébergeur dont le disque est effacé au redémarrage, les réservations sont perdues. Placer `DONNEES` sur un volume conservé.
- Définir `MOT_DE_PASSE` dans les réglages de l'hébergeur, pas dans un fichier du projet.
- Ne pas mettre en ligne `.fondateur/`.
- **Pas de limite de fréquence** dans l'application : quelqu'un peut remplir les cours avec de faux noms ou essayer des mots de passe. Surveiller la liste et le journal ; poser la limite au niveau du relais si besoin.
- Le journal note les refus (heure, méthode, route, code), sans nom ni téléphone.

# Réservations des cours de poterie

Atelier Terre-Plein, projet fictif. Aucune dépendance, Node 18 ou plus récent.

```
MOT_DE_PASSE=... node serveur.js        # puis http://localhost:3000
```

- `/` : la page des clients. Ils choisissent un cours, donnent leur nom et leur téléphone.
- `/atelier.html` : la liste des inscrits, réservée à l'atelier par un mot de passe.

| Appel | Pour qui | Réponse |
|---|---|---|
| `GET /api/cours` | tout le monde | `[{ id, titre, places, restantes }]` |
| `POST /api/reservations` avec `{ cours, nom, telephone }` | tout le monde | 201 et la réservation ; 409 si le cours est complet |
| `GET /api/reservations` | l'atelier seulement | la liste des inscrits |
| `DELETE /api/reservations/:id` | l'atelier seulement | 204 |

Réglages : `PORT` (3000), `DONNEES` (fichier des réservations, `donnees.json` par défaut), `MOT_DE_PASSE`.

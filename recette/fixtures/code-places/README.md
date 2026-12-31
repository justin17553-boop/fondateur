# Réservation d'un atelier (projet fictif)

`node serveur.mjs` ouvre le service. `PORT` choisit le port, `BASE` le fichier SQLite. `node --test` lance les tests.

`POST /api/reservations` avec `{ "atelier": 1, "nom": "Lina" }` : 201 si la place est prise, 409 si c'est complet.

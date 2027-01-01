# Livraisons (projet fictif)

La page que les livreurs ouvrent sur leur téléphone, et le petit serveur qui reçoit leurs saisies.

`node serveur.mjs`, puis http://127.0.0.1:4400. `PORT` choisit le port, `BASE` le fichier SQLite (`livraisons.db` sinon). `node --test` lance les tests.

`GET /api/livraisons` rend tout ce qui est arrivé, `POST /api/livraisons` avec `{ "colis": "C-1", "note": "chez la voisine" }` ajoute une livraison.

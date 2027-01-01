# Suivi de colis (projet fictif)

`node serveur.mjs` ouvre le service. `PORT` choisit le port, `BASE` le fichier SQLite (`colis.db` sinon). `node --test` lance les tests.

Chaque entreprise a sa clé, envoyée dans `authorization: Bearer <clé>`.

| Route | Réponse |
|---|---|
| `GET /api/colis` | la liste |
| `GET /api/colis/12` | un colis, 404 s'il n'existe pas |
| `GET /api/recherche?q=nadia` | les colis dont le destinataire contient ce texte |
| `POST /api/colis` avec `{ "reference": "REF-001", "destinataire": "Nadia Colin" }` | 201 et son numéro, 409 si la référence est déjà prise |
| `DELETE /api/colis/12` | 204 |

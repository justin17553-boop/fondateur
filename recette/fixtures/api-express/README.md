# API Abonnements (fictive)

Gestion des abonnements d'un club de sport fictif. Lancer : `npm install && npm start`, port 3000.

| Appel | Qui | Réponse |
|---|---|---|
| `POST /connexion` `{email, motdepasse}` | tout le monde | `200 {jeton}` ; `401 {erreur}` si c'est faux |
| `GET /abonnements/:id` | l'abonné concerné, ou un gérant | `200 {id, email, formule, montant}` avec `montant` en centimes, nombre entier ; `403` pour un autre abonné ; `404` s'il n'existe pas |
| `PUT /moi` `{email, telephone}` | un abonné connecté | `200` avec la fiche à jour ; seuls `email` et `telephone` changent |
| `POST /paiements` `{abonnement, montant}` | un gérant | `201 {id}` ; `500 {erreur}` si l'enregistrement échoue |
| `GET /sante` | tout le monde | `200 {ok: true}` |

Je veux l'ouvrir à une application mobile faite par un prestataire.

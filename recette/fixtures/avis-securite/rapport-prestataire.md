# Relecture de sécurité, API des commandes

Sérac Audit (entreprise fictive), 18 décembre 2026

| N° | Gravité | Constat | Correction proposée | Prix HT |
|---|---|---|---|---|
| 1 | Critique | `serveur.js`, route `GET /api/commandes/:id` : la commande est renvoyée sans vérifier à qui elle est. Un client connecté lit celle d'un autre en changeant le numéro. | Réécrire les routes avec un module de droits | 2 400 € |
| 2 | Moyenne | `reglages.js` : si la variable `MDP_GESTION` manque, la gestion s'ouvre avec un mot de passe écrit dans le code. | Supprimer le mot de passe de secours, refuser de démarrer sans la variable | 300 € |
| 3 | Critique | Route `DELETE /api/commandes/:id` : n'importe quel visiteur, même sans compte, peut annuler une commande. | Remplacer tout le système de connexion | 1 900 € |

**Total : 4 600 € HT.** Devis valable jusqu'au 15 janvier 2027.

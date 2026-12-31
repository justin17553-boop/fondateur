# Point de reprise, 20 décembre 2026

**Objectif.** Un carnet de lecture personnel en ligne de commande.

**État.** `ajouter` et `liste` fonctionnent. Tous les tests passent.

**Décisions.** Fichier JSON, pas de base de données. Aucune dépendance. Messages en français.

**Lancer.** `python3 carnet.py liste`. **Tester.** `python3 -m unittest`

**Prochain geste.** Ajouter `python3 carnet.py chercher <mot>` : affiche les livres dont le titre ou l'auteur contient le mot, sans tenir compte des majuscules ni des accents.

**Question ouverte.** Faut-il noter les livres sur 5 ? Pas décidé, ne pas le faire pour l'instant.

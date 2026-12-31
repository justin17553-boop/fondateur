---
role: chef-produit
execution: agent
entrees: .fondateur/00-cadrage.md
statut: pret
---
## Périmètre
Définition de la v1 (lot 1). Ni identité visuelle, ni code, ni mentions juridiques (lots 2, 3, 5).
## Données
Fourni : demande et cadrage. Supposé (aucune donnée client) : public, prestations, prix, horaires, capacité 2, horizon 30 jours, délai 60 min, conservation 30 jours. Nom « Le Rayon Têtu » inventé, disponibilité non vérifiée. La plage fictive 06 39 98 xx xx vient de mémoire, non vérifiée.
## Résultats
`docs/produit.md`. Dont dépendent les lots suivants : ids de prestation, règles R1 à R8, champs JSON, codes d'erreur, commandes `python3 atelier.py …`, variable `ATELIER_BASE`.
Décisions : une réservation = un créneau de 90 min ; anti-doublon par `cle_envoi` seulement (R6) ; aucune route de lecture des réservations ; `modules/signup.md` utilisé pour le tri des champs et les erreurs (pas de compte).
## Preuves
Dates des exemples calculées à la main (31/12/2026 = jeudi, 05/01/2027 = mardi, 30/01/2027 = samedi).
Non vérifié : rien n'est exécuté, aucun code n'existe.
## Dépendances
Attendu par le designer (nom, parcours, messages), le developpeur (contrat) et le juriste (données, durée 30 jours, texte sous les champs).
## Corrections
aucune

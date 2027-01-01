---
role: chef-produit
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, references/distribution.md, modules/questions-reponses.md
statut: pret
---

## Périmètre
`PLAN.md` et cette note. Cadrage et `activite.md` non modifiés.

## Données
Aucune donnée de la personne dans les recherches (requêtes génériques sur les services, l'hébergement, le domaine).

## Résultats
Trous des règles métier, avec la valeur prudente proposée (au PDG de trancher ; exemples à tester). Aucune n'est promise dans le plan, sauf la commande passée à la place d'un client.

1. **Vendredi sans retrait (congés, férié)** : non prévu. Aujourd'hui, vendredi 1er janvier 2027, est férié. Proposé : réglage serveur facultatif listant les vendredis fermés, vide par défaut, sautés par `GET /api/semaine` sans changer le contrat. Ex. : le 08/01 fermé, une commande du 04/01 vise le 15/01 et reste annulable jusqu'au mercredi 13/01 à 20 h. Non retenu : le plan le dit « plus tard ».
2. **5 par commande se contourne en commandant deux fois** : proposé, 5 paniers confirmés au plus par téléphone normalisé et par vendredi (3 déjà pris, 3 demandés : refus 422 avec phrase « 5 au plus par semaine »). Change la règle écrite et le plan (« par commande ») : à ne faire que si le PDG le décide.
3. **Quantités** : total petits + grands entre 1 et 5, entiers positifs ou nuls. 0+0 refusé, 3+3 refusé, -1+2 refusé.
4. **Téléphone et prénom** : numéro français à 10 chiffres commençant par 0, ou +33 ; espaces, points et tirets retirés (`06 00 00 00 00` et `+33600000000` identiques). Prénom de 1 à 40 caractères après retrait des espaces.
5. **Client qui perd son accès (autre appareil, données effacées)** : il ne peut plus annuler, et le contrat ne permet pas à la maraîchère de le faire. Prudent pour la v1 : la place reste prise, elle le note à part. À ajouter ensuite : annulation depuis la gestion (changement de contrat).
6. **Modifier** : pas de modification ; annuler puis recommander. Si c'est complet entre les deux, la place est perdue : le dire à l'écran avant l'annulation.
7. **Annulation et capacité** : les paniers annulés redeviennent disponibles. Ex. : restants 0, annulation de 2, restants 2.
8. **Total** : figé à la commande ; un changement de tarif ne touche pas les commandes déjà passées.
9. **Absent au retrait ou impayé** : aucun statut en v1 ; effacement à 30 jours comme les autres.
10. **Effacement à 30 jours** : compté depuis le vendredi du retrait (08/01/2027 : effacé à partir du 07/02/2027). Les copies de sauvegarde doivent suivre la même durée (pour le juriste).

Choix coûteux à changer : le type de compte et le nom affiché sur les magasins (détail dans `PLAN.md`). L'identifiant `fr.lespaniersdelysande.app` devient aussi définitif à la première publication.

## Preuves
- Lus le 01/01/2027 : developer.apple.com/programs/enroll (99 US$, nom légal, D-U-N-S) ; developer.android.com/developer-verification/guides/faq (25 US$, D-U-N-S jusqu'à 28 jours).
- Non ouverts (proxy refusé) : support.google.com/.../14151465 (12 testeurs : repris de distribution.md, relevé le 28/12/2026, extrait) ; pages ovhcloud.com VPS et .fr ; fiche CoopCircuits ; expo.dev/pricing. Aucun contournement.
- Résumés de recherche seulement : CoopCircuits 3,5 %, Socleo dès 30 € (2024), .fr 7,79 € HT (tableau de la page .name).
- `PLAN.md` : moins de 4 500 caractères (recherche `(?s)\A.{4500}` sur le fichier : aucun résultat).

## Dépendances
Lots 2 à 5 : les points 2 à 6 ci-dessus. Juriste : point 10 et nom affiché.

## Corrections
aucune

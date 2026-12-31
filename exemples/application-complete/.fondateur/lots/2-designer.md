---
role: designer
execution: agent
entrees: activite.md, produit.md, .fondateur/00-cadrage.md, .fondateur/lots/1-chef-produit.md
statut: pret
---
## Périmètre
Direction visuelle, jetons, signe, structure du site, écrans et états de l'application et de la gestion, textes. Pas de code d'application, pas de textes légaux (lot juriste), pas de visuels de magasin.

## Données
Fourni : activité, produit, cadrage. Choix du designer (aucun logo ni couleur fournis) : palette, plaque de 40, signe, thème clair seul, nom sous l'icône « Paniers Lysande », adresses `/confidentialite.html` et `/mentions.html`.

## Résultats
Livré : `.fondateur/01-brief.md`, `design/signe.svg`. À respecter :
- Lot 3 : le serveur doit donner publiquement la date visée, sa limite et le nombre de paniers libres (site et application), et les refus doivent être distinguables (stock, limite de 4, date dépassée, trop d'essais).
- Lot 4 : les textes légaux sont publiés en `site/confidentialite.html` et `site/mentions.html`.
- Lot 5 : icônes PNG à produire depuis le SVG (opaque pour iOS).
- Lots 5 et 6 : dates toujours venues du serveur.

## Preuves
Contrastes calculés à la main avec la formule WCAG, à confirmer par le script.
Non vérifié : rendu du signe et des écrans (rôle sans commandes, rien n'est construit) ; contrastes par outil ; clavier logiciel et encoche sur appareil réel.

## Dépendances
Attend : rien. Attendent ce lot : 5, 6. Restent `[à compléter]` : numéro de la maraîchère, adresses des lieux de retrait.

## Corrections
aucune

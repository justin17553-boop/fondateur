---
role: designer
execution: agent
entrees: .fondateur/00-cadrage.md, docs/produit.md, .fondateur/lots/1-chef-produit.md
statut: pret
---
## Périmètre
Identité, brief de la page, signe et visuel en SVG. Aucun code d'application.

## Données
Fourni : cadrage, définition produit, lot 1. Proposé par le designer : couleurs, typographie, textes hors contrat, fiche d'atelier, état « Trop tard ».

## Résultats
`.fondateur/01-brief.md` (critères C9 à C15), `public/logo.svg`, `public/roue.svg`. Le développeur reprend les variables CSS, les textes et l'ordre DOM du brief. Les deux SVG n'ont ni style, ni script, ni ressource externe (attributs de présentation seuls).

## Preuves
Contrastes calculés à la main avec la formule WCAG, listés au brief. Non vérifié : contrastes par script, rendu des SVG et de la page (pas de commandes ni de navigateur utilisé).

## Dépendances
Attendu par le developpeur (lot 3) puis auditeur-telephone. Le serveur doit servir les `.svg` en `image/svg+xml`. Aucun blocage.

## Corrections
aucune

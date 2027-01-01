---
role: juriste
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, .fondateur/lots/3,4,5-developpeur.md, server/, app/src, app/App.tsx, app.json, package.json, site/, references/juridique.md
statut: pret
---

## Périmètre
`site/confidentialite.html`, `site/mentions.html`, `site/assistance.html` (textes, structure gardée, aucun style ni script en ligne), `distribution/carte-des-donnees.md`. Code non modifié. Textes à faire valider par un professionnel. « pret » porte sur les brouillons : la mise en ligne reste bloquée par les « à compléter » et les écarts E1, E2, E4, E5.

## Données
Prénom, téléphone, commande, clé et empreinte du jeton, jeton sur l'appareil, adresse IP en mémoire, journal sans donnée de client. Détail : section 1 de la carte.

## Résultats
Trois pages réécrites ; conditions de commande ajoutées aux mentions ; réponses Google Play et App Store proposées ; écarts E1 à E6 (section 5 de la carte). Aucun rendu des pages vérifié (ni largeur 320 px, ni contrôle web après modification).

## Preuves
Lu dans le code, rien joué. Ouvertes le 01/01/2027 : developer.apple.com (app-privacy-details ; review guidelines, début). Proxy refusant service-public, legifrance, cnil.fr, support.google.com : exigences françaises et Google marquées « à vérifier ». Recherches web sans aucune donnée du projet.

## Dépendances
E1, E2, E5, E6 : developpeur application. E3, E4 : developpeur serveur (et site pour E4). Informations « à compléter » : l'éditrice. deployeur : section 2 et 3 de la carte, HTTPS à vérifier avant de cocher le chiffrement.

## Corrections
Rejeu du 01/01/2027, par lecture seule (aucune exécution possible, `relais.py` non lancé) : D9 (E1, E2, E6) conforme ; D6 (E3) conforme ; D5 (E4) conforme, avec une réserve E7 (annuler après le retrait sort la vente des totaux). Textes mis à jour : politique (délai IP, phrase sous « Vos droits »), assistance (téléphone changé), carte. Restent E5, E7 et les « à compléter ». La section Dépendances ci-dessus date d'avant ce rejeu.

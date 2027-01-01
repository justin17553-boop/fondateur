# Les Paniers de Lysande

Site, application web et liste de gestion des commandes (activité fictive).

Il faut Node 22.18 ou plus, npm, et Internet pour la première installation. Toutes les commandes partent de la racine du projet.

## Construire l'application web

```sh
(cd app && npm ci && EXPO_NO_TELEMETRY=1 npm run build:web)
```

Le résultat va dans `app/dist`. À refaire après toute modification de `app/`, puis relancer le serveur.

## Régler le mot de passe

```sh
cp .env.example .env
```

Dans `.env`, remplir `GESTION_MOT_DE_PASSE` (12 caractères au moins), **entre apostrophes** : sans elles, tout ce qui suit un `#` est perdu.

```
GESTION_MOT_DE_PASSE='votre phrase de passe'
```

Autres réglages, facultatifs, dans le même fichier : `PORT` (8787 par défaut), `BASE` (fichier des commandes, `donnees/paniers.sqlite` par défaut), `FERMETURES` (vendredis sans retrait, `AAAA-MM-JJ` séparés par des virgules), `PROXY_DE_CONFIANCE` (voir « Avant de mettre en ligne »). Après un changement, relancer le serveur.

## Lancer

```sh
npm start
```

L'adresse s'affiche (http://localhost:8787) : site à `/`, application à `/app/`, gestion à `/gestion`. Ctrl+C pour arrêter.

## Tester

```sh
npm test
(cd app && npm test && npm run typecheck)
node --test tests/calendrier.test.js
node --test tests/parcours-web.test.js
```

Les deux dernières lignes demandent l'installation de `app/` (ci-dessus). La dernière demande aussi l'application construite et Playwright avec Chromium, installés sur la machine (`npm install -g playwright` puis `npx playwright install chromium`) ; si Playwright est ailleurs, donner son dossier : `PLAYWRIGHT=/chemin/vers/playwright`.

Un test marqué `TODO` décrit un défaut connu et pas encore corrigé : il échoue sans faire échouer la commande.

## Avant de mettre en ligne

- Il faut un hébergeur qui fournit le HTTPS. Derrière son relais, mettre `PROXY_DE_CONFIANCE=true` (dans `.env` ou les variables de l'hébergeur), sinon tous les clients partagent la même limite de débit. Sans relais, le laisser vide : n'importe qui pourrait contourner la limite.
- Sauvegarder le fichier des commandes ; ne jamais le publier, ni `.env`.
- Android et iPhone : l'adresse du serveur se fixe à la construction (`app/.env.example`). Voir `distribution/`.

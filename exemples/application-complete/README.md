# Les Paniers de Lysande

Commande de paniers à retirer le vendredi. Un seul serveur Node sert l'API (`/api/`), le site (`/`), l'application web (`/app/`) et la gestion (`/gestion/`).

## Lancer

Il faut Node.js 22.13 ou plus récent. Le serveur n'a aucune dépendance à installer.

```sh
read -rs MOT_DE_PASSE_GESTION && export MOT_DE_PASSE_GESTION   # tapez-le : 12 caractères au moins
npm start
```

Puis ouvrir l'adresse affichée (`http://127.0.0.1:8787/` par défaut). Tests : `npm test`.

Pour saisir plus de 12 paniers d'un même vendredi reçus au téléphone, se connecter d'abord sur `/gestion/`, puis commander dans `/app/` avec le même navigateur.

L'application web doit avoir été construite dans `app/dist/` ; sinon `/app/` répond « introuvable » (voir ci-dessous).

## Application (web, Android, iOS)

Un seul code Expo (React Native) dans `app/`. Depuis la racine :

```sh
npm run construire:web   # installe les dépendances de app/ (accès au registre npm), puis écrit app/dist/
npm test                 # serveur et logique de l'application, sans rien installer
```

Android et iOS appellent le serveur à une **adresse https fixée à la construction**, sans barre finale. Elle est à donner à chaque construction, y compris à Gradle et à Xcode :

```sh
export EXPO_PUBLIC_API_URL=https://votre-domaine   # [à compléter]
```

Sans elle, l'application native affiche qu'elle n'est reliée à aucun serveur. Si elle seule change, reconstruire depuis zéro, puis la relire dans le fichier construit. Le web n'en a pas besoin (chemins relatifs).

- **Identifiant provisoire** : `com.example.paniersdelysande` (`app/app.config.js`), à remplacer avant tout envoi aux magasins.
- Icônes et écran de démarrage : `node app/outils/rendre-icones.mjs` (Chrome installé) les refait depuis `design/signe.svg`.
- Liens « Confidentialité », « Mentions légales », « Conditions de commande » : ils ouvrent les pages du site.

## Configurer (variables d'environnement)

| Variable | Défaut | Rôle |
|---|---|---|
| `MOT_DE_PASSE_GESTION` | aucun : gestion fermée | 12 caractères au moins. À ne jamais écrire dans le projet |
| `DB_PATH` | `~/.local/share/paniers-lysande/paniers.db` | fichier de la base, obligatoirement hors du projet |
| `PORT` | `8787` | `0` : un port libre |
| `HOST` | `127.0.0.1` | `0.0.0.0` pour répondre à d'autres machines (essai sur téléphone, hébergeur) |
| `LIMITE_COMMANDES_PAR_HEURE` | `20` | tentatives de commande par adresse réseau |
| `LIMITE_PANIERS_PAR_ADRESSE` | `12` | paniers acceptés par adresse réseau pour un même vendredi (4 au moins) ; les annulations ne rendent pas de quota |
| `LIMITE_ECHECS_MDP` | `5` | mots de passe faux par quart d'heure et par adresse |
| `PROXY_DE_CONFIANCE` | `0` | nombre de relais devant le serveur (hébergeur : souvent `1`) |
| `COOKIE_SECURE` | vide | `1` si le site est servi en https sans relais déclaré |
| `CORS_ORIGINES` | vide | origines autorisées en développement, séparées par des virgules |

## Journal

Sur la sortie d'erreur : une ligne par mot de passe faux et une par blocage (`429`), avec l'heure (UTC), le statut et le code. Ni adresse réseau, ni saisie. Des lignes `(gestion)` que la maraîchère ne reconnaît pas signalent des essais de mot de passe.

## En ligne (rien n'est publié)

- Placer le serveur derrière du **https** : sans lui, le mot de passe et les numéros circulent en clair.
- Derrière un relais, régler `PROXY_DE_CONFIANCE` : sinon tout le monde partage la même adresse, donc les mêmes limites. Le relais doit écrire `X-Forwarded-For` et `X-Forwarded-Proto`.
- Pour un service permanent, lancer directement `node --disable-warning=ExperimentalWarning server/index.mjs` (l'arrêt est alors bien transmis), en un seul exemplaire.
- La base doit être sur un disque conservé entre les redémarrages. Une sauvegarde de ce fichier contient des prénoms et téléphones : elle ne doit pas être gardée au-delà du samedi qui suit le retrait.

Contrat de l'API : `docs/api.md`.

# Contrat d'API : Les Paniers de Lysande

Le code qui fait foi : `server/api.mjs`, `server/commandes.mjs`, `server/regles.mjs`. Les tests : `server/test/`.

## Conventions

- Base : la même origine que les pages. Application web : appeler des chemins relatifs (`/api/...`). Application Android et iOS : adresse absolue fixée à la construction (par exemple `EXPO_PUBLIC_API_URL`), sans barre finale.
- Corps en JSON UTF-8, avec `content-type: application/json` (sinon 415), 4 096 octets au plus (sinon 413). Les champs inconnus sont ignorés et jamais enregistrés.
- Dates de retrait : `"AAAA-MM-JJ"` (un vendredi à Paris). Ne pas la passer à `new Date("2027-01-08")` pour l'afficher dans un fuseau local : la formater en UTC.
- Instants : ISO 8601 en UTC (`"2027-01-06T19:00:00.000Z"` = mercredi 20 h à Paris en hiver). Afficher avec `timeZone: 'Europe/Paris'`.
- Argent : centimes d'euro, entiers.
- L'heure du serveur décide. Ne pas recalculer la date ni la limite sur l'appareil.
- Réponses d'API : `cache-control: no-store`.

### Erreurs

Une seule forme ; `code` est stable, `message` est en français et peut être affiché tel quel.

```json
{ "erreur": { "code": "PAS_ASSEZ", "message": "Il reste 2 paniers. Réduisez la quantité : rien n'a été enregistré.", "vendredi": "2027-01-08", "restants": 2 } }
```

| Statut | `code` | Quand | Champs en plus |
|---|---|---|---|
| 400 | `JSON_ILLISIBLE` | corps illisible ou qui n'est pas un objet | |
| 401 | `NON_CONNECTE` | gestion sans session valide | |
| 401 | `MOT_DE_PASSE_FAUX` | connexion refusée | |
| 403 | `ORIGINE_REFUSEE` | action de gestion venue d'une autre origine | |
| 404 | `INTROUVABLE` | route ou commande inconnue, secret absent ou faux | |
| 405 | `METHODE_NON_PERMISE` | en-tête `Allow` fourni | |
| 409 | `DATE_DEPASSEE` | la date envoyée n'est plus celle qui est ouverte | `vendredi` (la bonne) |
| 409 | `COMPLET` | 0 panier restant | `vendredi`, `restants: 0` |
| 409 | `PAS_ASSEZ` | moins de places que demandé | `vendredi`, `restants` |
| 409 | `LIMITE_PAR_NUMERO` | plus de 4 paniers pour ce numéro ce vendredi | |
| 409 | `TROP_TARD` | annulation après la limite | |
| 413 | `CORPS_TROP_GRAND` | | |
| 415 | `TYPE_NON_PRIS_EN_CHARGE` | | |
| 422 | `SAISIE_INVALIDE` | un champ refusé | `champ` : `cle`, `vendredi`, `petit`, `grand`, `lieu`, `prenom`, `telephone` |
| 429 | `TROP_DE_TENTATIVES` | en-tête `Retry-After` en secondes | `reessayerDans` (secondes) |
| 429 | `TROP_DE_PANIERS` | plafond de paniers acceptés par adresse réseau pour un même vendredi (12) ; `reessayerDans` mène au mercredi 20 h, ouverture du vendredi suivant ; afficher `message` et proposer d'appeler | `reessayerDans` |
| 500 | `ERREUR_INTERNE` | | |
| 503 | `GESTION_DESACTIVEE` | aucun mot de passe de gestion configuré | |

Coupure réseau ou délai dépassé : aucune réponse ; renvoyer **la même demande avec la même clé**.

## Objet `Commande`

```json
{
  "reference": "3Gmw3fjNuwHJXSE2",
  "vendredi": "2027-01-08",
  "petit": 0,
  "grand": 1,
  "totalCentimes": 2200,
  "lieu": "ferme",
  "etat": "active",
  "annuleePar": null,
  "limiteAnnulation": "2027-01-06T19:00:00.000Z",
  "annulable": true
}
```

- `reference` : 16 caractères. `lieu` : `"ferme"` ou `"cafe"`. `etat` : `"active"` ou `"annulee"`. `annuleePar` : `null`, `"client"` ou `"maraichere"`.
- `annulable` : vrai si active et avant la limite, à l'instant de la réponse.
- Jamais de prénom ni de téléphone.

## Routes publiques

### `GET /api/sante`
`200 { "ok": true }`

### `GET /api/semaine` : ce qu'on peut commander maintenant

```json
{
  "vendredi": "2027-01-08",
  "limite": "2027-01-06T19:00:00.000Z",
  "vendrediSuivant": "2027-01-15",
  "capacite": 40,
  "restants": 40,
  "complet": false,
  "maxParCommande": 4,
  "devise": "EUR",
  "prixCentimes": { "petit": 1400, "grand": 2200 },
  "lieux": [
    { "id": "ferme", "nom": "À la ferme", "debut": "16:00", "fin": "19:00" },
    { "id": "cafe", "nom": "Café Le Zinc Vert", "debut": "17:00", "fin": "20:00" }
  ],
  "maintenant": "2027-01-04T09:00:00.950Z"
}
```

Si `complet` : les commandes du `vendrediSuivant` ouvrent à l'instant `limite`.

### `POST /api/commandes` : commander

```json
{ "cle": "3f2b9c1e-6a4d-4e8b-9f10-2c7d5a1b8e44", "vendredi": "2027-01-08",
  "petit": 0, "grand": 1, "lieu": "ferme", "prenom": "Camille", "telephone": "06 00 00 00 00" }
```

| Champ | Règle |
|---|---|
| `cle` | clé d'envoi, 32 à 64 caractères `A-Z a-z 0-9 _ -`, **aléatoire** (UUID v4, ou 16 octets aléatoires en hexadécimal) |
| `vendredi` | la date **affichée** à la personne |
| `petit`, `grand` | entiers (pas des chaînes) ≥ 0 ; somme de 1 à 4 |
| `lieu` | `"ferme"` ou `"cafe"` |
| `prenom` | 1 à 40 caractères après retrait des espaces aux bords, sans caractère de contrôle |
| `telephone` | 10 chiffres commençant par 0 (hors « 00 »), ou `+` et l'indicatif ; espaces, points, tirets et parenthèses acceptés ; 30 caractères au plus |

Réponse `201` :

```json
{ "commande": { "...": "objet Commande" }, "secret": "I_e27zHjxEI9toX4YVpnH8X2SLQyPCbytat-x6_FpQg" }
```

Refus : 422, 409 (`DATE_DEPASSEE`, `COMPLET`, `PAS_ASSEZ`, `LIMITE_PAR_NUMERO`), 429 (`TROP_DE_TENTATIVES`, `TROP_DE_PANIERS`), 400, 413, 415. **Un refus n'enregistre rien.**

Règles pour le client :

1. **Une clé par commande.** La créer à l'ouverture du formulaire, la garder sur l'appareil, et n'en changer qu'après avoir reçu un `201`. Après une coupure ou un refus, réutiliser la même.
2. Une clé déjà enregistrée rend `201` avec la commande existante et le même secret, avant tout autre contrôle (même après la limite, même au-delà de la limite de tentatives), **quel que soit le reste du corps**. La confirmation s'affiche donc depuis la réponse, jamais depuis le formulaire.
3. Ne garder sur l'appareil que `reference` et `secret` (et la dernière `Commande` reçue pour l'affichage hors ligne), ni prénom ni téléphone.
4. `DATE_DEPASSEE` : afficher `message`, relire `GET /api/semaine`, attendre un nouveau clic, renvoyer avec le nouveau `vendredi`.
5. `crypto.randomUUID` n'existe pas dans un navigateur en `http://` hors `localhost` : prévoir `crypto.getRandomValues` (web) ou `expo-crypto`.

### `GET /api/commandes/:reference` : « Ma commande »
En-tête `Authorization: Bearer <secret>`. `200 { "commande": Commande }` ; sinon `404`. Reste lisible après le retrait.

### `POST /api/commandes/:reference/annulation`
Même en-tête, sans corps. `200 { "commande": Commande }` (`etat: "annulee"`). Déjà annulée : `200`, rien ne change. `409 TROP_TARD` à partir du mercredi 20 h 00 00. `404`.

## Gestion (page `/gestion/`, même origine seulement)

La session est un cookie `HttpOnly`, `SameSite=Strict`, limité à `/api`, valable 12 heures. Tant qu'il est valide, les commandes passées depuis ce navigateur dans `/app/` (appels reçus par téléphone) échappent au plafond de paniers par adresse. La page n'a rien à stocker : `fetch` l'envoie seul. Un redémarrage du serveur ferme les sessions. Jamais de CORS ici.

### `POST /api/gestion/session`
`{ "motDePasse": "…" }` → `200 { "expireLe": "2027-01-04T21:00:00.978Z" }` et le cookie. `401 MOT_DE_PASSE_FAUX`, `429` (5 faux par quart d'heure et par adresse ; le bon mot de passe est alors refusé aussi), `503`.

### `DELETE /api/gestion/session`
`200 { "ok": true }`, même sans session.

### `GET /api/gestion/semaine`
`401`, `503`, ou `200` :

```json
{
  "vendredi": "2027-01-08",
  "ouverte": true,
  "limite": "2027-01-06T19:00:00.000Z",
  "capacite": 40,
  "petit": 0, "grand": 1, "total": 1,
  "lieux": [
    { "id": "ferme", "nom": "À la ferme", "debut": "16:00", "fin": "19:00",
      "petit": 0, "grand": 1, "totalCentimes": 2200,
      "commandes": [
        { "reference": "3Gmw3fjNuwHJXSE2", "prenom": "Camille", "telephone": "+33600000000",
          "telephoneAffiche": "06 00 00 00 00", "petit": 0, "grand": 1, "totalCentimes": 2200 }
      ] },
    { "id": "cafe", "nom": "Café Le Zinc Vert", "debut": "17:00", "fin": "20:00",
      "petit": 0, "grand": 0, "totalCentimes": 0, "commandes": [] }
  ],
  "suivant": { "vendredi": "2027-01-15", "total": 0 }
}
```

- `vendredi` : le premier vendredi égal ou postérieur à aujourd'hui (change le samedi à 0 h). `ouverte` : « commandes ouvertes » si vrai, « liste arrêtée » sinon.
- Les deux lieux sont toujours présents ; commandes actives seulement, déjà triées par prénom. Lien d'appel : `tel:` + `telephone`.
- `suivant.total` : afficher « Déjà N paniers pour le … » s'il est supérieur à 0.
- Les prénoms sont une saisie libre : les insérer avec `textContent`, jamais `innerHTML`.

### `POST /api/gestion/commandes/:reference/annulation`
Sans corps, à tout moment. `200 { "commande": Commande }` (`annuleePar: "maraichere"`, ou l'auteur d'origine si elle était déjà annulée). `401`, `403`, `404`. La confirmation est à demander par la page.

## Effacement

Prénom et téléphone sont effacés à l'annulation, et le samedi à 0 h qui suit le retrait (au démarrage, chaque minute et avant chaque réponse d'API). Restent : vendredi, quantités, lieu, état, qui a annulé, référence et empreintes techniques.

## Pages et fichiers statiques

| Adresse | Dossier | Notes |
|---|---|---|
| `/` | `site/` | `/nom` sert `nom.html` (ex. `/confidentialite`) |
| `/app/` | `app/dist/` | adresse inconnue sans extension : `index.html` |
| `/gestion/` | `gestion/` | liens relatifs possibles |

Dossier absent : 404. Fichiers et dossiers commençant par un point : jamais servis (sauf `.well-known`).

**Politique de sécurité du contenu (CSP)**, à respecter par les pages :

- Partout : aucun script en ligne (`<script>…</script>`, `onclick=`), aucune ressource d'un autre domaine (police, image, script, appel).
- `site/` et `gestion/` : pas de `<style>` ni d'attribut `style=` non plus ; une feuille `.css`. Modifier `element.style.…` en JavaScript reste permis.
- `/app/` : les styles en ligne sont permis (react-native-web). Export web Expo en **`web.output: "single"`** (le mode `static` d'expo-router ajoute un script en ligne, qui serait bloqué) et `experiments.baseUrl: "/app"`.

## CORS

Aucun en-tête CORS par défaut, et **l'application Android et iOS n'en a besoin d'aucun** : CORS est une règle des navigateurs, les appels natifs n'y sont pas soumis. L'application web vient de la même origine. Pour développer le web depuis un autre port (Expo sur `http://localhost:8081`), démarrer le serveur avec `CORS_ORIGINES=http://localhost:8081` : routes publiques seulement.

En version distribuée, l'application native doit appeler une adresse **https** (Android et iOS bloquent le http simple par défaut).

## Essayer à une date choisie (développement seulement)

`node server/outils/serveur-horloge.mjs 2027-01-06T19:59:00+01:00` lance un serveur à part, avec une base temporaire neuve et un port libre (affiché), dont l'horloge part de cette date. Mêmes variables d'environnement, sauf `DB_PATH`. `npm start` n'a aucun moyen de changer l'heure.

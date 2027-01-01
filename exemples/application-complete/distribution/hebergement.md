# Héberger le serveur (site, application web, gestion, API)

Un seul programme Node sert tout. Rien n'est en ligne ; le choix de l'hébergeur et la dépense sont à la personne.

## Ce que l'hébergeur doit fournir

| Besoin | Pourquoi |
|---|---|
| Node 22 (22.13 au moins), processus allumé en permanence | pas d'hébergement « pages statiques » ni de fonctions à la demande |
| **Disque persistant** | les commandes sont dans un fichier SQLite ; un disque effacé à chaque déploiement les perd |
| **Une seule instance** | limites de débit et sessions de gestion sont en mémoire |
| HTTPS avec un nom de domaine | mot de passe et téléphones des clients ; Android et iPhone refusent le HTTP |
| Serveur situé de préférence dans l'Union européenne, contrat de sous-traitance (RGPD art. 28) | données personnelles |

**Conseil** (pas un choix) : sans personne pour administrer une machine, un hébergement d'applications Node avec disque persistant, HTTPS automatique et sauvegarde, dans l'Union européenne. Un petit serveur virtuel coûte souvent moins mais demande mises à jour, pare-feu, certificat et relance automatique. Comparer les prix et vérifier les points ci-dessus avant de payer.

## Quoi envoyer

`distribution/constructions/paniers-web.tar.gz` : `package.json`, `server/` (sans les tests), `site/`, `app/dist`. Aucun paquet à installer. Ne jamais envoyer `.env`, `donnees/`, `.fondateur/`, `PLAN.md`.
Si le code change : `(cd app && npm ci && EXPO_NO_TELEMETRY=1 npm run build:web)` avec `EXPO_PUBLIC_API_URL` **vide**, puis depuis la racine `tar czf paniers-web.tar.gz --exclude=server/tests package.json server site app/dist`.

Avant l'envoi, remplir les « [à compléter] » de `site/` (l'archive en contient encore) puis refaire l'archive.

## Réglages (chez l'hébergeur, jamais dans un fichier envoyé)

| Variable | Valeur |
|---|---|
| `GESTION_MOT_DE_PASSE` | 12 caractères au moins, choisi par la maraîchère, saisi par elle |
| `BASE` | chemin **absolu sur le disque persistant**, par exemple `/donnees/paniers.sqlite` |
| `PORT` | celui que donne l'hébergeur (8787 sinon) |
| `PROXY_DE_CONFIANCE` | `true` derrière **un** relais qui ajoute `X-Forwarded-For` (cas courant) ; vide si le serveur est exposé directement. Avec deux relais empilés (CDN devant l'hébergeur), les clients partageraient la limite |
| `FERMETURES` | facultatif, vendredis sans retrait |

Démarrage : `npm start`. Le relancer automatiquement après un arrêt.

## Après le premier démarrage (à l'adresse publique)

1. `/`, `/app/`, `/gestion`, `/confidentialite.html` répondent en HTTPS ; `http://` redirige vers `https://` (réglage de l'hébergeur).
2. Passer une commande d'essai, la voir dans la gestion, l'annuler.
3. Redéployer, puis vérifier que la liste est toujours là : preuve que le disque persiste.
4. Faire une sauvegarde et la relire.

## Sauvegarde

Copie cohérente, serveur allumé (ne pas copier le seul fichier `.sqlite`, une partie peut être dans le journal `-wal`) :

```sh
node -e 'const{DatabaseSync}=require("node:sqlite");new DatabaseSync(process.env.BASE).prepare("vacuum into ?").run(process.argv[1])' /sauvegardes/paniers-$(date +%F).sqlite
```

Chaque jour, hors de la machine, fichier chiffré ou à accès restreint. Garder **peu de temps** (proposition : 7 jours) : une copie conserve prénoms et téléphones effacés depuis. Inscrire cette durée dans la politique de confidentialité (« à compléter »).
Restaurer : arrêter le serveur, mettre la copie à la place du fichier `BASE`, supprimer les fichiers `-wal` et `-shm` voisins, relancer. Les commandes prises après la copie sont perdues.

Essayé le 01/01/2027 en local, sur le contenu de l'archive : pages 200, `.env` et `server/` en 404, commande 201, sauvegarde `vacuum into` puis redémarrage sur la copie, commande retrouvée. Non essayé chez un hébergeur.

## Retour arrière

- Garder l'archive de chaque version. Revenir : redéployer la précédente et relancer (quelques minutes). Le disque des commandes n'est pas touché ; le schéma n'a qu'une version à ce jour, sans migration.
- Première mise en ligne : revenir = arrêter le service.
- Ne se rattrape pas : une donnée effacée sans sauvegarde, une application de magasin déjà installée.
- Seuils, à fixer avant : retour arrière si la commande d'essai échoue, si des erreurs 500 se répètent, si une commande disparaît.

## Surveillance

Vérification automatique de `https://[adresse]/api/semaine` toutes les 5 minutes avec alerte par e-mail ; regarder le journal le mercredi avant 20 h. Qui regarde : [à compléter].

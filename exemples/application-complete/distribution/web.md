# Mise en ligne du web (non faite)

Un seul processus Node sert le site (`/`), l'application (`/app/`), la gestion (`/gestion/`) et l'API (`/api/`).

## À envoyer chez l'hébergeur

`package.json`, `server/`, `site/`, `gestion/`, `app/dist/` (construit par `npm run construire:web`). Ni `.fondateur/`, ni `distribution/`, ni `textes/a-valider.md`, ni base d'essai.

Essayé le 31/12/2026 : un dossier ne contenant que ces éléments démarre et répond 200 sur `/`, `/app/`, `/gestion/`, `/confidentialite.html`, `/api/semaine`, `/signe.svg`. Sur la copie complète : toutes les pages légales en 200, `/.fondateur/` et `/distribution/` en 404.

## Choisir l'hébergeur (décision de la maraîchère)

Il faut : Node 22.13 ou plus, un **disque conservé** entre les redémarrages, https, **une seule instance** (compteurs et sessions en mémoire), l'heure système juste. Un hébergement de fichiers statiques ne suffit pas.

## Avant d'ouvrir

- [ ] Champs `[à compléter]` remplis (28 mentions distinctes dans `site/`) ; textes validés par un professionnel.
- [ ] L'activité est déclarée fictive dans le dossier : n'ouvrir les commandes que pour une entreprise réelle et identifiée.
- [ ] Médiateur de la consommation, confirmation sur papier à la remise (`textes/a-valider.md` §3).
- [ ] `MOT_DE_PASSE_GESTION` saisi dans les réglages de l'hébergeur (12 caractères au moins), jamais dans un fichier.
- [ ] `DB_PATH` sur le disque conservé, hors du dossier du programme ; `PORT`, `HOST` selon l'hébergeur.
- [ ] `PROXY_DE_CONFIANCE` réglé derrière un relais (souvent `1`), sinon tous les clients partagent les mêmes limites.
- [ ] Sauvegardes : aucune ne garde prénoms et téléphones au-delà du samedi qui suit le retrait ; reporter la réponse dans la politique.
- [ ] Surveillance : un service qui appelle `/api/sante` et alerte ; désigner qui lit le journal.

## Mettre en ligne

1. Poser la version dans un dossier daté (`versions/AAAA-MM-JJ/`), base ailleurs.
2. Lancer `node --disable-warning=ExperimentalWarning server/index.mjs`.
3. Essayer sur une **adresse de préproduction protégée**, avec une base séparée.
4. Pointer le domaine, vérifier de l'extérieur : accueil, `/app/`, une commande d'essai puis son annulation, connexion à `/gestion/`, pages légales, cadenas https, en-tête `Strict-Transport-Security`.
5. D'abord quelques clients prévenus pour un vendredi, puis tout le monde.

## Retour arrière (non essayé)

- **Première mise en ligne** : il n'y a pas de version précédente. Arrêter le service ou afficher une page « commandes par téléphone », en quelques minutes.
- **Ensuite** : arrêter, relancer depuis le dossier de la version précédente avec la même base, vérifier `/api/sante` et la liste. Vérifier avant toute mise à jour que la base reste lisible par l'ancienne version.
- **Seuils** : retour immédiat si une commande se perd, si le total dépasse 40, si la liste est visible sans mot de passe, si une commande est impossible plus de 15 minutes avant une limite.
- **Ne se rattrape pas** : données effacées, application mobile déjà installée. Avant tout retour, noter la liste des commandes de la semaine.

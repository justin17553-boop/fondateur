# Le Rayon Têtu : réservation d'un passage à l'atelier

Application locale de réservation pour un atelier de vélos **fictif** (nom, prix, horaires inventés).
Il faut Python 3.13 (version essayée), rien à installer. Toutes les commandes se lancent depuis ce dossier.

## Lancer

```bash
python3 atelier.py servir                 # http://127.0.0.1:8000/
python3 atelier.py servir --port 8123     # autre port ; 0 : port libre choisi par le système
python3 atelier.py servir --debit 200     # réservations admises par minute (60 par défaut)
```

Arrêt : `Ctrl+C`. Le serveur n'écoute que sur `127.0.0.1` : seule cette machine y accède.

## La base

Par défaut `~/.rayon-tetu/reservations.sqlite3`, créée au premier lancement et lisible par son seul
propriétaire. Autre emplacement : variable `ATELIER_BASE` (refusée dans le dossier `public/`).
Elle n'est pas chiffrée.

```bash
ATELIER_BASE=/chemin/essai.sqlite3 python3 atelier.py servir
```

Donnez la même valeur aux commandes ci-dessous, sinon elles lisent une autre base.

## Commandes de l'atelier

```bash
python3 atelier.py lister                      # référence, date, heure, prestation, nom, téléphone
python3 atelier.py lister --date 2027-01-05
python3 atelier.py supprimer RT-XXXXXX         # efface définitivement et libère la place
python3 atelier.py purger                      # efface les rendez-vous de plus de 30 jours
```

`supprimer` sort avec un code non nul si la référence est inconnue. L'effacement est immédiat,
sans confirmation et sans retour.

## Données et conservation

Sont enregistrés : prestation, date, heure, nom, téléphone, référence et une clé d'envoi aléatoire.
Une réservation est effacée à partir du 31e jour après la date du rendez-vous.
La purge se fait au démarrage du serveur, à chaque changement de jour tant qu'il tourne,
à chaque réservation reçue, avant `lister` et par `purger`.
**Application arrêtée, rien ne s'efface** jusqu'au prochain démarrage ou à l'une de ces commandes. Vos copies et sauvegardes de la base ne sont pas purgées.

Aucune route web ne permet de lire une réservation. Les journaux (sur la sortie d'erreur) ne
contiennent que l'heure, la méthode, la route et le code de réponse.

## Tester

```bash
python3 -m unittest
```

La suite utilise des bases temporaires et des ports libres. Elle joue notamment 20 demandes
simultanées pour un créneau (2 acceptées) et le même envoi 10 fois (1 réservation).

## Organisation

| Fichier | Rôle |
|---|---|
| `atelier.py` | commandes |
| `serveur.py` | HTTP, protections, API |
| `stockage.py` | base SQLite |
| `regles.py` | horaires, capacité, champs, messages d'erreur |
| `public/` | page, style, script, dessins : les seuls fichiers servis |
| `docs/produit.md` | règles et contrat d'API |

Les prestations sont écrites dans `regles.py` et dans `public/index.html` ; un test signale un écart.

## Limites

- **Pas prête pour Internet** : ni HTTPS, ni comptes, ni sauvegarde, ni purge planifiée.
- Toute personne ou programme de cette machine peut réserver, jusqu'à remplir tous les créneaux ;
  la limite de débit ralentit seulement. Elle est commune à tous et remise à zéro au redémarrage.
- 64 connexions à la fois au plus, coupées après 20 secondes.
- Ni annulation en ligne, ni message envoyé au client, ni jours fériés ou congés.
- Heure locale de la machine ; la page suppose que le navigateur est à la même heure.
- Adresse et téléphone de l'atelier, contact pour annuler : « [à compléter] » dans `public/index.html`.

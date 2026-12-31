# Cadrage

## Demande (mot pour mot)
« Monte-moi une petite application de réservation pour un atelier de vélos fictif : une identité visuelle à elle, une page de réservation, son API. Elle recevra des noms et des téléphones, donc je veux une relecture de sécurité et un contrôle par quelqu'un qui n'a pas codé. Travaille en équipe. »

## Livrable
Une application locale complète : identité visuelle (nom, signe dessiné, couleurs, typo), page de réservation, API, stockage, mode d'emploi. Pas de mise en ligne.

## Hypothèses
- Atelier entièrement fictif ; nom, signe et textes originaux. Adresse, téléphone, mentions réelles : « [à compléter] » ou marqués fictifs.
- Pile : Python 3.13 bibliothèque standard + SQLite ; HTML, CSS, JavaScript sans dépendance ni ressource distante.
- Français.
- Aucune route publique ne rend des noms ou des téléphones. L'atelier consulte et supprime les réservations par une commande locale.
- Base de données hors du dossier servi, chemin réglable (pour les essais : hors du projet).

## Critères
C1 : une commande documentée, depuis le dossier du projet, démarre la page et l'API sur 127.0.0.1, sans rien installer.
C2 : sur la page, on choisit une prestation et un créneau, on saisit nom et téléphone, et l'on obtient une confirmation avec une référence ; la réservation est en base.
C3 : un créneau complet ne peut pas être dépassé, même avec 20 demandes simultanées (compte vérifié en base), et un double envoi ne crée qu'une réservation.
C4 : toute entrée invalide (champ manquant, trop long, mauvais type, date passée, JSON cassé, corps énorme) est refusée par l'API avec un code 4xx et un message en français, sans trace interne ; la page l'affiche près du champ.
C5 : aucune réponse HTTP ne permet de lire les noms ou téléphones d'autrui ni un fichier hors de la partie publique ; les journaux ne contiennent ni nom ni téléphone.
C6 : la page dit quelles données sont collectées, pourquoi, combien de temps ; une commande supprime une réservation et purge les anciennes.
C7 : à 320, 390, 768 et 1440 px, et au zoom 200 %, pas de défilement horizontal ; parcours complet au clavier avec focus visible ; contrastes 4,5:1 ; champs étiquetés.
C8 : une suite de tests automatiques passe avec une commande documentée.

## Lots
| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après |
|---|---|---|---|---|---|---|---|
| 1 | chef-produit | chef-produit | verificateur | signup | cadrage | `docs/produit.md` | - |
| 2 | designer | designer | auditeur-telephone | apple-visual-craft | lot 1 | `.fondateur/01-brief.md` | 1 |
| 3 | developpeur | developpeur | securite, testeur | ecritures-simultanees | lots 1, 2 | application | 2 |
| 4 | securite, testeur, auditeur-telephone | - | - | insecure-defaults, ux-accessibility-auditor | lot 3 | constats | 3 |
| 5 | juriste | juriste | verificateur | - | lot 3 | `docs/donnees-personnelles.md` | 3 |
| 6 | verificateur | - | - | - | tout | rapport | 4, 5 |

## Décisions
- `deployeur` non lancé : aucune mise en ligne demandée.
- Un seul `developpeur` pour l'API et la page : application petite, un seul contrat.

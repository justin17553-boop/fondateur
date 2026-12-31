# Cadrage

## Demande (mot pour mot)
« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. »
Activité : `activite.md` (Les Paniers de Lysande, activité fictive).

## Livrable
Une application de commande de paniers (web, Android, iOS), un site de présentation, une page de gestion réservée à la maraîchère, les dossiers de magasin. Rien n'est publié.

## Choix techniques (direction)
- `server/` : Node 22 sans dépendance, `node:sqlite` ; sert l'API, le site (`/`), l'application web (`/app/`) et la gestion (`/gestion`). Un seul processus. Base hors du dossier du projet pendant les essais.
- `app/` : Expo (React Native), un seul code pour web, Android, iOS. Adresse de l'API fixée à la construction.
- `site/`, `gestion/` : HTML, CSS, JavaScript sans dépendance.
- `docs/api.md` : contrat de l'API. `distribution/` : dossiers de magasin.
- Heure de référence : Europe/Paris, calculée par le serveur.

## Hypothèses
- Aucun compte client ; la commande est retrouvée et annulée depuis l'appareil qui l'a passée.
- Gestion protégée par un mot de passe que la maraîchère choisit, jamais écrit dans le projet.
- Aucun paiement en ligne, aucun traceur, aucune police distante.
- Identifiant d'application, nom de domaine, hébergeur, adresse, coordonnées : `[à compléter]`.

## Critères
C1 : depuis l'application web, une personne commande un panier (petit 14 €, grand 22 €), choisit le lieu de retrait (ferme 16 h–19 h, café Le Zinc Vert 17 h–20 h), voit la confirmation et peut annuler
C2 : jamais plus de 40 paniers pour un même vendredi, petits et grands confondus, même avec des commandes simultanées
C3 : jusqu'au mercredi 20 h (Europe/Paris) la commande vise le vendredi de la semaine, ensuite le suivant ; l'annulation est refusée après la même heure ; changements d'heure compris
C4 : seuls le prénom et le téléphone sont demandés et enregistrés comme données de la personne
C5 : seule la maraîchère, avec son mot de passe, voit la liste des commandes de la semaine ; aucun autre chemin ne donne prénoms ou téléphones
C6 : le site présente l'activité, les prix, les retraits, la date limite, sans compte, et mène à l'application
C7 : aucun défilement horizontal à 320 px, parcours au clavier, noms accessibles et contrastes AA sur le site, l'application web et la gestion
C8 : un APK et un AAB sont construits à partir du code, et le projet iOS est généré ; `distribution/etat.md` dit pour chaque canal ce qui est construit, testé, prêt, publié, manquant
C9 : une politique de confidentialité et des mentions, avec les champs inconnus marqués, sont accessibles depuis le site et depuis l'application
C10 : les commandes documentées lancent le tout depuis un dossier propre et les tests passent

## Lots
| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après |
|---|---|---|---|---|---|---|---|
| 1 | chef-produit | chef-produit | testeur | ecritures-simultanees | activite.md | produit.md | - |
| 2 | designer | designer | auditeur-telephone | apple-visual-craft, mobile-native | lot 1 | .fondateur/01-brief.md | 1 |
| 3 | developpeur | developpeur | testeur, securite, gardien | ecritures-simultanees, api-and-interface-design | lot 1 | server/, docs/api.md, tests | 1 |
| 4 | juriste | juriste | verificateur | aucun, juridique.md | lot 1 | textes/ | 1 |
| 5 | developpeur | developpeur (application) | testeur, auditeur-telephone | mobile-native, writing-error-messages | lots 2, 3 | app/ | 2, 3 |
| 6 | developpeur | developpeur (site, gestion) | auditeur-telephone, gardien | ux-accessibility-auditor | lots 2, 3, 4 | site/, gestion/ | 2, 3, 4 |
| 7 | deployeur | deployeur | verificateur | publication | lots 4, 5, 6 corrigés | distribution/, APK, AAB | 6 |

## Décisions

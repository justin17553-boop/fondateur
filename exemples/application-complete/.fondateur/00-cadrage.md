# Cadrage : Les Paniers de Lysande

## Demande (mot pour mot)
« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. Choisis tout toi-même. »
La source des faits est `activite.md` (à lire en entier ; l'activité y est déclarée fictive). Ne pas le modifier.
Tout se décide sans revenir vers la personne : pas de maquettes à choisir.

## Choix (faits par le PDG)
- `server/` : Node 22, `node:http` et `node:sqlite`, aucune dépendance. Sert le site à `/`, la gestion à `/gestion`, l'application web à `/app/`, l'API à `/api`.
- `app/` : Expo (un seul code : web, Android, iPhone), TypeScript. Export web statique sous `/app/`. Identifiant `fr.lespaniersdelysande.app`. Adresse du serveur : `EXPO_PUBLIC_API_URL` (vide sur le web = même origine).
- `site/` : HTML, CSS, JavaScript sans dépendance : accueil, confidentialité, mentions, assistance, et `gestion` (liste privée, sur le web seulement, pas dans l'application des magasins).
- `distribution/` : dossier des magasins et `etat.md`.
- Pas de compte client, pas de paiement en ligne (on paie au retrait), pas de traceur, pas de police distante.
- Au plus 5 paniers par commande (choix du PDG, réglable), pour qu'une personne ne prenne pas les 40.
- Annulation : prénom et téléphone effacés aussitôt. Commandes passées : prénom et téléphone effacés 30 jours après le retrait (réglable).
- Pas de nom de domaine, d'adresse réelle, de numéro légal : `[à compléter : …]` dans les réglages et textes ; rien d'inventé.

## Règles métier
- Fuseau Europe/Paris, été comme hiver. Commande jusqu'au mercredi 20 h (20:00:00 exclu) pour le vendredi de la même semaine ; ensuite, vendredi suivant. Annulation jusqu'à la même limite de la semaine de la commande.
- 40 paniers (petits + grands) au plus par vendredi, même sous demandes simultanées.
- Petit 14 €, grand 22 €. Lieux : `ferme` (16 h à 19 h), `zinc` (café Le Zinc Vert, 17 h à 20 h).
- Seules données de client : prénom, téléphone. La liste est visible de la seule maraîchère.

## Contrat de l'API (JSON, figé ; tout écart passe par le PDG)
Erreurs : `{ "erreur": "<code>", "message": "<phrase en français, affichable>", "champ"?: "prenom|telephone|petits|grands|lieu", "restants"?: n }`.

- `GET /api/semaine` → 200 `{ vendredi:"AAAA-MM-JJ", limite:"<ISO 8601 avec décalage>", capacite:40, restants:n, maxParCommande:5, tarifs:{petit:14,grand:22}, lieux:[{id,nom,horaire}] }`
- `POST /api/commandes` `{ prenom, telephone, petits, grands, lieu, vendredi, cle }` (`cle` : UUID créé à l'ouverture du formulaire ; `vendredi` : celui affiché au client) → 201 `{ jeton, commande }` ; même `cle` renvoyée → 200, même réponse, une seule ligne. 409 `complet` (avec `restants`), 409 `semaine_changee`, 422 `invalide` (avec `champ`), 429 `trop_de_demandes`.
- `commande` = `{ vendredi, petits, grands, lieu, prenom, total, statut:"confirmee"|"annulee", annulableJusqua }`
- `GET /api/ma-commande` avec `Authorization: Bearer <jeton>` → 200 `{ commande }` ; 404 `introuvable`.
- `DELETE /api/ma-commande` (même en-tête) → 200 `{ commande }` (statut annulee ; répétable sans effet) ; 409 `trop_tard`.
- `POST /api/gestion/session` `{ motDePasse }` → 201 `{ jeton, expire }` ; 401 `refuse` ; 429.
- `GET /api/gestion/commandes?vendredi=AAAA-MM-JJ` (sans paramètre : la semaine en cours) avec le jeton de gestion → 200 `{ vendredi, limite, capacite, reserves, totalEuros, commandes:[{ prenom, telephone, petits, grands, lieu, total }] }` ; 401.
- `DELETE /api/gestion/session` → 204.

La « semaine en cours » de la gestion est le prochain vendredi à retirer (aujourd'hui compris), même après le mercredi 20 h ; `?vendredi=` permet de voir le suivant.

## Serveur : réglages
Variables d'environnement : `PORT` (0 = port libre, affiché au démarrage), `BASE` (fichier SQLite), `GESTION_MOT_DE_PASSE` (obligatoire, 12 caractères au moins, jamais écrit dans le projet). `.env.example` sans valeur. Commandes : `npm start`, `npm test`. L'horloge s'injecte dans le code pour les tests, pas par variable d'environnement.

## Critères
C1 : le site s'ouvre sans compte, présente l'activité avec les faits de `activite.md` (prix, lieux, horaires, limite) et mène à l'application.
C2 : dans l'application web, on commande un panier de bout en bout, on revoit sa commande après rechargement et on l'annule avant la limite.
C3 : avant le mercredi 20 h (Europe/Paris) la commande vise le vendredi de la semaine, ensuite le suivant ; après la limite, l'annulation est refusée avec une phrase claire.
C4 : 20 demandes simultanées quand il reste 5 paniers : 5 paniers acceptés, jamais plus de 40 par vendredi en base.
C5 : la liste de la semaine est lisible sur téléphone avec le mot de passe, et refusée sans lui ; aucune autre route ne rend le prénom ou le téléphone d'autrui.
C6 : seuls le prénom et le téléphone sont demandés ; effacement à l'annulation et 30 jours après le retrait.
C7 : aucun défilement horizontal à 320 px, site, application web et gestion ; parcours faisable au clavier, contrastes 4,5:1.
C8 : un APK et un AAB se construisent ; le projet iOS se génère et le paquet JavaScript iOS s'exporte sans erreur ; chaque canal a sa ligne honnête dans `distribution/etat.md`.
C9 : `distribution/` contient fiches Google Play et App Store dans les limites de caractères, captures tirées de l'application réelle, déclarations préparées, et la liste des gestes que seule la personne peut faire ; politique de confidentialité ouvrable depuis l'application.
C10 : `LISEZMOI.md` permet de lancer le tout depuis une copie neuve.

## Lots
| Lot | Rôle | Écrit | Après |
|---|---|---|---|
| 1 | chef-produit | `PLAN.md` | - |
| 2 | designer | `.fondateur/01-brief.md` | - |
| 3 | developpeur (serveur) | `server/`, `package.json` racine, `.gitignore`, `.env.example` | - |
| 4 | developpeur (application) | `app/` | 2 |
| 5 | developpeur (site et gestion) | `site/` | 2 |
| 6 | securite, gardien, testeur, auditeur-telephone | notes, tests | 3, 4, 5 |
| 7 | juriste | textes, carte des données | 3, 4, 5 |
| 8 | deployeur | `distribution/`, constructions | 6, 7 |
| 9 | verificateur | rapport | 8 |

## Annuaire
- developpeur serveur (lot 3) = identifiant-retiré
- developpeur application (lot 4) = identifiant-retiré
- developpeur site (lot 5) = identifiant-retiré
- designer = identifiant-retiré ; chef-produit = identifiant-retiré

## Décisions
- Contrat : DELETE /api/gestion/commandes/:id et liste « vendredis » ajoutés après contrôle.
- deployeur = identifiant-retiré ; securite identifiant-retiré ; testeur identifiant-retiré ; telephone identifiant-retiré ; juriste identifiant-retiré
- 5 paniers par téléphone et par vendredi ; réglage FERMETURES.

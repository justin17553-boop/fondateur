# Brief : Les Paniers de Lysande

**Public** : clients du village, sur téléphone ; la maraîchère, à la ferme. **Action** : commander un panier avant mercredi 20 h.
**Idée** : la **plaque de 40**, comme une plaque de semis (8 colonnes × 5 rangs), une case par panier de la semaine. On voit ce qui reste, et son choix s'y pose en couleur radis. C'est la seule audace ; le reste est calme. Écarté : crème + serif + terre cuite, photos (aucune fournie), panier illustré décoratif. Règles et textes non repris ici : `produit.md`, qui fait foi.

## 1. Jetons (thème clair seul : `color-scheme: light`, Expo `userInterfaceStyle: "light"`)

| Nom | Valeur | Rôle | Contrastes (calculés à la main, formule WCAG ; à confirmer par le script) |
|---|---|---|---|
| fond (blanc de poireau) | `#F5F7EF` | page | |
| surface | `#FFFFFF` | champs, plaque, cartes | |
| pale | `#E3EBD3` | bande, état choisi | |
| terre | `#22261C` | texte, focus | fond 14,3 ; blanc 15,4 ; pale 12,5 |
| doux | `#545B4A` | texte secondaire | fond 6,5 ; blanc 7,1 ; pale 5,8 |
| fane | `#24532F` | titres, liens, cases prises, pied | fond 8,3 ; blanc 8,9 ; pale 7,3 (et pale sur fane 7,3) |
| radis | `#B3204D` | bouton principal, choix | blanc sur radis 6,5 ; sur fond 6,0 ; sur pale 5,3 |
| erreur | `#9A3412` | messages d'erreur, avec « ! » | blanc 7,3 ; fond 6,8 |
| contour | `#7C846F` | champs, cases libres | blanc 3,9 ; fond 3,6 ; pale 3,2 (non texte) |

**Police système, aucune police distante** : web `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` ; natif : pas de `fontFamily`. `tabular-nums` sur prix, quantités, totaux.
Site et gestion : vedette `clamp(2.25rem, 7vw, 4rem)` 800, interligne 1,05, `-0.02em` ; h2 `clamp(1.5rem, 3vw, 2rem)` 700 ; h3 1,25rem 700 ; texte 1,0625rem/1,5 ; petit 0,9375rem. Application : 30/34 800 ; 22/28 700 ; texte 17/25 ; petit 15/21 ; le texte agrandi du système reste permis.
**Espacements** 4, 8, 12, 16, 24, 32, 48, 64, 96 ; marge latérale 16. **Rayons** case 6, champ 12, carte et plaque 18, bouton pilule. Ni ombre ni dégradé ; filets 1 px `#22261C` à 12 %.
**Boutons** (hauteur 52) : principal radis/blanc ; secondaire transparent, bordure 2 px fane, texte fane. Survol (pointeur fin seulement) : principal `#961A40`, secondaire fond pale. Appui : échelle 0,98. Focus : contour 3 px terre, décalé de 2 px (blanc sur le pied fane). Inactif : fond pale, texte doux, raison écrite à côté. Liens soulignés. Cibles ≥ 44 px.
**Champs** (hauteur 52, texte ≥ 16 px) : bordure 2 px contour ; focus comme ci-dessus ; erreur : bordure erreur + « ! message » dessous, relié au champ (`aria-describedby`, `aria-invalid`).

**Plaque** : fond surface, marge interne 12, écart 6, cases carrées, largeur max 480. Libre : vide, bordure 2 px contour. Prise : pleine fane. Choisie : pleine radis avec point blanc central. Les prises d'abord (gauche à droite, haut en bas), puis les choisies. Cases `aria-hidden` ; le texte dessous porte l'information : « **{n} paniers libres** sur 40 » (« 1 panier libre », « Complet »), légende « Réservés · Libres · Votre choix » (« Votre choix » dans l'application seulement). Sans donnée : 40 cases libres, sans légende, « 40 paniers par semaine au plus. »
**Mouvement** : case qui se remplit, 160 ms ease-out ; appui 120 ms ; rien à l'arrivée sur la page. `prefers-reduced-motion` ou « réduire les animations » : immédiat.

**Signe** `design/signe.svg` (radis-panier). En-tête 32 px + nom « Les Paniers de Lysande » en 700 (`translate="no"`), signe alors décoratif. Favicon : le SVG. Icône d'application : PNG 1024, **opaque**, fond `#F5F7EF`, signe centré à 68 % ; adaptative Android : signe à 56 %, même fond ; icône de notification : silhouette blanche des trois aplats sur transparent, sans la bande. Écran de démarrage : signe sur fond. Nom sous l'icône : « Paniers Lysande ».

## 2. Site (`/`)

Typographie dans le code : apostrophes ’ ; espace insécable dans « 20 h », « 14 € », « 8 janvier », avant « : » et « ? », dans les numéros. `{V}` = vendredi visé (« vendredi 8 janvier »), `{L}` = sa limite (« mercredi 6 janvier »), toujours reçus du serveur (voir `docs/api.md`), jamais calculés sur l'appareil. Lien « Aller au contenu ». Largeur max 1080.

1. **En-tête** : signe, nom ; lien « Commander » (`/app/`).
2. **Vedette** : h1 « Des légumes de saison, à retirer le vendredi. » ; « Je suis maraîchère à Saint-Aubry-les-Prés. Commandez avant {L} à 20 h. Retrait {V}. Paiement sur place. » ; lien-bouton « Commander un panier » (`/app/`) ; « Sans compte : un prénom et un téléphone suffisent. » ; plaque. Sans JavaScript ou sans réponse : « …Commandez avant le mercredi 20 h pour le vendredi. Paiement sur place. ». 1440 px : colonnes `7fr 5fr`, plaque à droite ; 390 px : une colonne, bouton avant la plaque.
3. **Bande pale, « Deux paniers »** : deux lignes à filet, « Petit panier » / « 14 € », « Grand panier » / « 22 € » (prix en 2,5rem). Dessous : « 40 paniers par semaine au plus, petits et grands confondus. 4 au plus par numéro de téléphone et par vendredi. »
4. **« Le vendredi, deux lieux de retrait »** : « À la ferme, de 16 h à 19 h » ; « Au café Le Zinc Vert, de 17 h à 20 h » ; « Adresses : [à compléter] ». Côte à côte à 1440, empilés à 390.
5. **« Comment ça se passe »**, liste numérotée : « Vous commandez avant le mercredi 20 h. Après, c’est pour le vendredi de la semaine suivante. » / « Vous pouvez annuler jusqu’à la même heure, depuis l’appareil qui a commandé. » / « Vous retirez votre panier le vendredi et payez sur place. »
6. **Pied fane** : « Les Paniers de Lysande, Saint-Aubry-les-Prés » ; « Commander », « Confidentialité » (`/confidentialite.html`), « Mentions légales » (`/mentions.html`). Ces deux pages : textes du lot juriste, colonne 720, même en-tête et pied.

Aucun badge de magasin, témoignage ni photo.

## 3. Application (Expo : web `/app/`, Android, iOS)

Colonne centrée max 560, fond `fond`. En-tête signe + nom. **Barre du bas** à deux onglets « Commander » et « Ma commande » (onglet actif : fond pale, texte fane 700, état annoncé ; marges de sécurité ; cachée clavier ouvert). Sur le web, ce sont des liens. Le titre reçoit le focus à chaque changement d'écran. Pied de chaque écran : « Confidentialité », « Mentions légales » (pages du site, adresse de l'API + chemin).

### Commander (un seul écran qui défile)
1. h1 « Retrait {V} » ; « Commandez avant {L} à 20 h. Paiement sur place. » ; plaque.
2. « Vos paniers » : lignes « Petit panier, 14 € » et « Grand panier, 22 € », chacune avec − quantité + (boutons 48 ; noms « Retirer un petit panier », « Ajouter un petit panier », idem grand ; quantité annoncée). Départ à 0. À 4 au total, les « + » sont inactifs avec « 4 paniers au plus par numéro et par vendredi. » Au-delà du nombre libre aussi, avec « Il reste {n} paniers. »
3. « Lieu de retrait » : deux boutons radio en cartes, « À la ferme · 16 h à 19 h », « Café Le Zinc Vert · 17 h à 20 h ». **Aucun précoché.** Choisi : bordure 2 px fane, fond pale, coche.
4. « Prénom » (`given-name`, 40 car. max), « Téléphone » (clavier téléphone, `tel`, aide « Exemple : 06 00 00 00 00 »). Puis le texte de confidentialité de `produit.md` + lien « Confidentialité ».
5. « Total : {t} € à payer sur place » ; bouton « Commander ».

**États** :
- Chargement : « Chargement de la semaine… ». Échec : « Impossible de charger la semaine. Vérifiez votre connexion. » + « Réessayer ».
- Envoi : bouton inactif « Envoi… », une seule clé d'envoi conservée pour le nouvel essai.
- Erreurs de saisie, au toucher de « Commander », défilement et focus sur la première : « Choisissez au moins un panier. » / « Choisissez un lieu de retrait. » / « Indiquez votre prénom. » / « Ce numéro semble incomplet. Exemple : 06 00 00 00 00. »
- Refus du serveur, au-dessus du bouton (`role="alert"`, saisie conservée) : « Il reste {n} paniers. Réduisez la quantité : rien n’a été enregistré. » ; « 4 paniers au plus par numéro et par vendredi. » ; « Trop d’essais depuis cette connexion. Réessayez dans une heure. »
- Sans réponse ou erreur du serveur : « Nous n’avons pas eu la réponse. Réessayez : la commande ne sera pas comptée deux fois. »
- Date dépassée : encadré « La limite de mercredi 20 h est passée. Votre commande serait pour le {V}. Rien n’est encore enregistré. » + bouton « Commander pour le {jour} ».
- Complet (le formulaire disparaît) : « Complet pour {V}. Les commandes pour le {jour suivant} ouvrent {mercredi n} à 20 h. »

### Confirmation (remplace le formulaire)
h1 « C’est noté. » ; « {1 grand panier}, {V}, {à la ferme de 16 h à 19 h | au café Le Zinc Vert de 17 h à 20 h}. » ; « **{22} € à payer sur place.** » ; « Annulation possible jusqu’au mercredi {j} à 20 h, depuis cet appareil. » Boutons : « Voir ma commande » ; natif seulement « Me le rappeler vendredi » (jamais sur le web ; absent si vendredi 14 h est passé). Si l'appareil ne peut rien garder : « Cet appareil n’a pas pu garder la commande. Pour annuler, appelez [à compléter : numéro]. »
Rappel accepté : « Rappel prévu {V} à 14 h. » Refusé : « Les notifications sont désactivées. Votre commande reste enregistrée. » Notification : « Votre panier vous attend » / « Aujourd’hui, {lieu et horaires}. {t} € à payer sur place. »

### Ma commande
h1 « Ma commande ». Une carte par commande à venir de l'appareil, la plus proche d'abord ; retirée après le samedi qui suit. Contenu : h2 {V}, paniers, lieu et horaires, total à payer, état en mots.
- « Enregistrée » : « Annulation possible jusqu’au mercredi {j} à 20 h. » + bouton secondaire « Annuler ». Fenêtre « Annuler votre commande du {8 janvier} ? », « Annuler la commande » / « La garder » (focus sur « La garder »).
- Annulée par le client : « Commande annulée. Les paniers sont remis à disposition. » (retire aussi le rappel).
- Trop tard : « La limite du mercredi 20 h est passée : l’annulation n’est plus possible ici. En cas d’empêchement, appelez [à compléter : numéro]. »
- Annulée par la maraîchère : « Cette commande a été annulée par la maraîchère. Question ? [à compléter : numéro] »
- Vide : « Aucune commande sur cet appareil. » + « Commander un panier ».
- Hors réseau : bandeau « Dernière version connue ({date} à {heure}). Connectez-vous pour annuler. », « Annuler » inactif.
- Échec d'annulation : « L’annulation n’a pas été confirmée. Réessayez. »

## 4. Gestion (`/gestion`, HTML simple, colonne 720, `noindex`)

**Connexion** : h1 « Gestion des commandes » ; « Mot de passe » (`current-password`) ; « Se connecter ». Erreurs : « Mot de passe incorrect. » ; « Trop d’essais. Réessayez dans un quart d’heure. » ; « Le serveur ne répond pas. Réessayez. » Session perdue : « Reconnectez-vous pour voir la liste. »
**Liste** : en haut « Actualiser », « Se déconnecter ». h1 « Vendredi {8 janvier} » ; étiquette « Commandes ouvertes » (fond pale) ou « Liste arrêtée » (fond fane, texte blanc) ; « **{n} paniers sur 40** : {p} petits, {g} grands » ; « Déjà {n} paniers pour le vendredi {15 janvier} » si n > 0.
Puis deux sections toujours présentes, h2 « À la ferme, 16 h – 19 h » et « Café Le Zinc Vert, 17 h – 20 h », sous-total « {n} paniers ({p} petits, {g} grands), {t} € à encaisser » ; vide : « Aucune commande à retirer ici. » Lignes séparées par filets, triées par prénom : prénom (700), numéro en lien `tel:`, « 1 petit, 2 grands », « 58 € », « Annuler cette commande » (nom accessible avec le prénom). À 390 px empilées ; dès 720 px sur une ligne. Semaine sans commande : « Aucune commande pour {V}. »
**Fenêtre** `<dialog>` nommée « Annuler la commande de {prénom} ? » : « Elle sort de la liste, le prénom et le numéro sont effacés. Si la personne compte venir, prévenez-la avant. » « Annuler la commande » / « La garder » (focus). Après : « Commande annulée. » (`role="status"`), focus sur le h1. Échec : « L’annulation n’a pas été enregistrée. Réessayez. » Chargement : « Chargement de la liste… ».

## Test d'originalité
Le premier plan (grand titre, image de panier, trois cartes) convenait à tout commerce. Changé : visuel principal remplacé par la plaque de 40, liée au plafond réel et vivante au choix ; accent radis et vert fane au lieu d'un vert « bio » uni ; cartes de prix remplacées par deux lignes ; signe radis-panier.

## Critères
C11 : sur le site et l'écran « Commander », la plaque montre 40 cases et le nombre libre est écrit en texte, égal à celui que rend le serveur ; dans l'application, les cases choisies changent avec la quantité

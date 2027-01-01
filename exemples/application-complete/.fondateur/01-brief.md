# Brief de design : Les Paniers de Lysande (site, application, gestion)

Style unique, choisi par le designer à la demande de la personne (« choisis tout ») : **l'étiquette de cagette**.

## 1. Sujet, public, action
- Vente de paniers de légumes de saison à Saint-Aubry-les-Prés, retrait le vendredi, paiement sur place (activité fictive, `activite.md`).
- Public : clients du coin, sur téléphone, souvent pressés. La maraîchère, sur téléphone, pour la liste.
- Action principale : **commander un panier**.

## 2. Idée visuelle
Une cagette de légumes et son étiquette : aplats francs, vert de fane, rose betterave, coins peu arrondis, grands chiffres (date, prix, places). Le seul élément audacieux est **le casier des 40** : 40 petites cases, une par panier de la semaine, qui montrent d'un coup d'œil ce qui reste.

Écarté : crème avec empattements et terre cuite, noir à lueur, dégradé violet, photos de banque d'images, texture de bois ou de kraft en fond, police manuscrite.

Test d'originalité : un premier plan « vert et blanc, photo de légumes, cartes » aurait convenu à n'importe quel primeur. Changé : le casier des 40 (tiré de la limite hebdomadaire), la cagette étiquetée dessinée en SVG, le rose betterave comme seconde couleur.

## 3. Jetons
Thème clair seul (`color-scheme: light`, Expo `userInterfaceStyle: "light"`).

| Variable | Valeur | Rôle |
|---|---|---|
| `--fond` | `#F4F7F1` | fond des pages et écrans |
| `--surface` | `#FFFFFF` | cartes, champs, barre du bas |
| `--encre` | `#17251C` | texte, titres |
| `--encre-douce` | `#4A5A4F` | texte secondaire, aides |
| `--vert` | `#1F5C3A` | boutons principaux, liens, sélection |
| `--betterave` | `#8E1F55` | prix, cases prises, anneau de focus |
| `--fane` | `#DCE9CF` | bandeaux d'information, option choisie |
| `--ligne` | `#6F8073` | contours des champs et des cases libres |
| `--erreur` | `#A3231B` | messages d'erreur |
| `--inactif` | `#E4E9E2` | fond d'un bouton indisponible |

Contrastes **estimés, à confirmer par le script** :

| Paire | Rapport |
|---|---|
| encre / fond ; encre / surface ; encre / fane | 14,7 ; 15,9 ; 12,6 |
| encre-douce / fond ; surface ; fane ; inactif | 6,8 ; 7,3 ; 5,8 ; 6,0 |
| blanc / vert (bouton) ; vert / fond ; vert / fane | 7,9 ; 7,3 ; 6,3 |
| blanc / betterave ; betterave / fond | 8,5 ; 7,8 |
| erreur / surface ; erreur / fond | 7,5 ; 6,9 |
| contour ligne / surface ; fond ; fane (seuil 3) | 4,2 ; 3,9 ; 3,3 |

Les couleurs propres aux dessins SVG (bois, orange, verts clairs) ne servent jamais à du texte.

**Typographie** (système, aucune police distante) : `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif` ; en natif, la police par défaut. En `rem` : titre 1 `clamp(2rem, 7vw, 3.5rem)` / 800 / interligne 1,08 ; titre 2 `1.5rem` / 750 ; titre 3 `1.125rem` / 700 ; texte `1.0625rem` / 400 / 1,5 ; aide `0.9375rem` ; grand chiffre `2rem` / 800, `tabular-nums`. Application : 32, 24, 18, 17, 15, 32 pt, agrandissement système respecté.

**Espacements** : 4, 8, 12, 16, 24, 32, 48, 72 px. **Rayons** : 6 (champs, boutons), 12 (cartes), 3 (cases). **Contours** : 1,5 px ; 2 px pour une option choisie. Pas d'ombres.

**Logo** : `site/assets/logo.svg` (betterave derrière deux lattes), toujours suivi du nom **en texte HTML** « Les Paniers de Lysande » (`translate="no"`), à 40 px. Le logo a alors `alt=""`.
**Visuel** : `site/assets/visuel.svg` (cagette étiquetée), ratio 4:3, `width="640" height="480"`. Alt : « Dessin d’une cagette de légumes : poireaux, carottes, betteraves, chou et salade ». Légende sous le visuel : « Dessin d’illustration : la composition change avec la saison. » Le dessin ne promet aucun contenu de panier.
**Icône** : `site/assets/app-icone.svg`, 1024 px, fond vert plein. Lot 4 : la convertir en PNG 1024 pour `app/assets/` (icône iOS sans transparence ; icône adaptative Android avec fond `#1F5C3A` ; favicon ; écran de démarrage fond `#1F5C3A`).

## 4. Composants et états (site, application, gestion)
- **Bouton principal** : fond vert, texte blanc 700, hauteur 52 px, pleine largeur sur téléphone. Survol (pointeur fin seulement) : `#17482D`. Appui : `#133B25`. Focus : contour 3 px betterave, décalé de 2 px. Envoi : libellé changé, second appui ignoré. Indisponible : fond `--inactif`, texte `--encre-douce`, toujours accompagné d'une phrase qui dit pourquoi.
- **Bouton secondaire** : fond surface, contour et texte vert, 48 px. **Bouton d'annulation** : même forme, contour et texte `--erreur`.
- **Champ** : étiquette au-dessus, 48 px, texte 16 px au moins, contour ligne ; focus comme le bouton ; erreur : contour `--erreur` 2 px et phrase sous le champ, précédée de « Erreur : », liée par `aria-describedby`.
- **Quantité** (une ligne par panier) : nom, prix, boutons « − » et « + » de 48 × 48 px autour du nombre. Noms accessibles : « Retirer un petit panier », « Ajouter un petit panier » (idem grand). Bornes : 0 ; total des deux au plus `min(maxParCommande, restants)`.
- **Lieu** : deux cartes radio (`fieldset` + `legend`), aucune cochée d'avance. Choisie : fond fane, contour vert 2 px, coche.
- **Casier des 40** : grille de 10 × 4 cases (`capacite` de l'API), écart 4 px, largeur max 320 px. Prise : pleine betterave. Libre : blanche, contour ligne. Les cases sont décoratives (`aria-hidden`) ; la phrase en dessous porte l'information. Masqué si la donnée manque : jamais de chiffre inventé.
- **Bandeau** : fond fane, bord gauche 4 px vert, `role="status"`. **Alerte** : fond surface, contour `--erreur`, `role="alert"`.
- Cibles de 44 px au moins. Rien ne passe par la seule couleur.

**Mouvement** : appui 100 ms ; cases et bandeaux en fondu de 180 ms pour signaler un changement. Aucun défilement animé ni entrée de page. `prefers-reduced-motion` (et « réduire les animations » en natif) : tout instantané.

## 5. Site (`site/`)
Fichiers : `index.html`, `confidentialite.html`, `mentions.html`, `assistance.html`, `gestion.html` (servi à `/gestion`). `lang="fr"`, `theme-color #F4F7F1`, lien « Aller au contenu ».

**En-tête** : logo et nom à gauche ; bouton « Commander » (vers `/app/`) à droite. Passe à la ligne à 320 px.
**Pied** : « Confidentialité », « Mentions légales », « Assistance ». Aucun lien visible vers la gestion.

### Accueil
À 1440 px : colonne de 1120 px ; premier écran en deux colonnes (texte à gauche, visuel à droite). À 390 px : une colonne, marges 16 px, titre puis bouton puis visuel (début du visuel visible sans défiler).

1. **Premier écran**
   - H1 : « Les légumes de saison, le vendredi, à Saint-Aubry-les-Prés »
   - Texte : « Je suis maraîchère et je vous prépare des paniers de légumes de saison. Vous commandez en ligne, vous retirez le vendredi, vous payez sur place. »
   - Bouton : « Commander un panier » (`/app/`). Aide : « Sans compte : un prénom et un téléphone suffisent. »
2. **« Cette semaine »** (seulement si `GET /api/semaine` répond) : « Retrait le vendredi {date} », casier des 40, « {n} paniers restants sur 40 » (« 1 panier restant sur 40 » ; « Complet pour ce vendredi »), « Commande jusqu’au mercredi {date} à 20 h ».
3. **« Deux paniers »** : deux cartes côte à côte (empilées sous 600 px). « Petit panier », « 14 € » ; « Grand panier », « 22 € ». Sous les deux : « Légumes de saison. Paiement au retrait. »
4. **« Comment ça marche »** : liste numérotée.
   - « Commandez avant le mercredi à 20 h. Après, votre commande vaut pour le vendredi suivant. »
   - « Choisissez votre lieu de retrait. »
   - « Venez le vendredi et payez sur place. »
   - Suite : « Un empêchement ? Vous pouvez annuler jusqu’au mercredi 20 h. Il y a 40 paniers par semaine au plus. »
5. **« Où retirer votre panier »** : deux cartes. « À la ferme », « Le vendredi de 16 h à 19 h », « [à compléter : adresse de la ferme] ». « Au café Le Zinc Vert », « Le vendredi de 17 h à 20 h », « [à compléter : adresse du café] ».
6. **« L’application »** : « Commandez depuis votre navigateur, sans rien installer. » Bouton « Ouvrir l’application ». Puis : « Google Play et App Store : pas encore disponible. » Aucun badge de magasin ni faux lien tant que l'application n'y est pas.

Sans JavaScript, tout l'accueil sauf « Cette semaine » se lit.

### Autres pages
Une colonne de 68 caractères au plus, H1, sections H2. Textes juridiques : lot 7.
- « Confidentialité » : « Nous vous demandons un prénom et un téléphone, pour vous prévenir en cas d’imprévu. Rien d’autre. » + effacement à l'annulation et 30 jours après le retrait + « [à compléter : nom et contact du responsable] ».
- « Mentions légales » : « [à compléter : nom, statut, adresse, numéro d’immatriculation, hébergeur] ».
- « Assistance » : « Une question sur votre commande ? » « [à compléter : téléphone ou courriel de contact] » ; questions : « Comment annuler ? » (« Dans l’application, écran « Ma commande », jusqu’au mercredi 20 h. »), « Comment payer ? » (« Sur place, au retrait. »), « J’ai changé de téléphone » (« Votre commande n’apparaît que sur l’appareil qui l’a passée. Contactez-nous. »).

## 6. Application (`app/`)
Deux onglets en barre du bas : **« Commander »** et **« Ma commande »** (icône + libellé, actif : fond fane et trait vert ; fond défini dès le départ). Zones sûres haut et bas. Sur web et grand écran : colonne centrée de 560 px. Liens `/app/` et navigation : module mobile-native §5 (vrais liens, retour système). En bas de chaque onglet : « Confidentialité » et « Assistance » (pages du site ; en natif, `EXPO_PUBLIC_API_URL` + chemin `.html`).

### Commander
Dans l'ordre : en-tête (logo, nom) ; H1 « Retrait vendredi {j mois} » ; « Commandez jusqu’au mercredi {j mois} à 20 h. » ; casier et « {n} paniers restants sur 40 » ; « Vos paniers » (« Petit panier, 14 € », « Grand panier, 22 € », « 5 paniers au plus par commande. ») ; « Lieu de retrait » (« À la ferme, 16 h à 19 h » ; « Café Le Zinc Vert, 17 h à 20 h ») ; « Vos coordonnées » : « Prénom » (`given-name`), « Téléphone » (`tel`), aide « Seulement pour vous prévenir en cas d’imprévu. »
**Barre d'action** au-dessus des onglets, fond surface : « Total : {total} € à payer sur place » et bouton « Commander ». Clavier ouvert ou texte très agrandi : elle rejoint le flux, sans cacher de champ. Tarifs, horaires, limites viennent de l'API.

| État | Ce qu'on voit | Action |
|---|---|---|
| Chargement | « Chargement de la semaine… », blocs gris immobiles, pas de faux chiffres | aucune |
| Erreur réseau au chargement | « Impossible de joindre le serveur. Vérifiez votre connexion. » | « Réessayer » |
| Saisie incomplète | à l'appui sur « Commander », phrases sous les champs : « Choisissez au moins un panier. », « Choisissez un lieu de retrait. », « Indiquez votre prénom. », « Indiquez un numéro de téléphone valide. » ; défiler jusqu'à la première | corriger |
| Envoi | bouton « Envoi en cours… » | bloqué |
| Réseau coupé à l'envoi | « Nous n’avons pas reçu de réponse. Votre saisie est conservée. Réessayez : votre commande ne sera pas enregistrée deux fois. » | « Réessayer » (même `cle`) |
| Après la limite (état normal) | bandeau : « La limite de cette semaine est passée. Votre commande sera pour le vendredi {j mois}. » (quand l'API renvoie un vendredi au-delà de celui de la semaine en cours, heure de Paris) | commander |
| `semaine_changee` | « La limite vient de passer. Le retrait serait le vendredi {j mois}. Vérifiez, puis confirmez. » ; rien n'est renvoyé tout seul | « Confirmer pour le {j mois} » (recharger la semaine) |
| Complet | casier plein, H2 « Complet pour ce vendredi », « Les 40 paniers sont réservés. Les commandes pour le vendredi suivant ouvrent le mercredi {j mois} à 20 h. » Formulaire masqué. Après ce mercredi 20 h, l'API présente la semaine suivante. | « Actualiser » |
| `complet` à l'envoi, reste > 0 | « Il ne reste que {n} paniers. Réduisez votre commande. » (1 : « Il ne reste qu’un panier. ») ; saisie gardée | ajuster |
| 429 | « Trop d’essais rapprochés. Patientez un peu, puis réessayez. » | plus tard |
| Autre erreur | `message` de l'API, sinon « Un problème est survenu. Réessayez. » | « Réessayer » |

Une quantité bloquée par le stock affiche « Il reste {n} paniers cette semaine. »

Actualiser la semaine au retour au premier plan.

### Commande confirmée
Après 201 ou 200 : on passe à « Ma commande », focus sur le titre, bandeau « Commande confirmée, {prénom}. » Nouvelle `cle`, formulaire vidé. Conserver le jeton sur l'appareil (liste de jetons : on peut tenir la commande de cette semaine et celle de la suivante).

### Ma commande
H1 « Ma commande » (« Mes commandes » s'il y en a deux). Carte en forme d'étiquette (trou rond en haut, décoratif) :
- « Retrait vendredi {j mois} » en grand
- « {a} petit(s) panier(s), {b} grand(s) panier(s) » (accorder, omettre les zéros)
- lieu et horaire ; « {total} € à payer sur place »
- « Annulation possible jusqu’au mercredi {j mois} à 20 h. » puis bouton « Annuler la commande »

| État | Texte | Action |
|---|---|---|
| Aucune | « Aucune commande pour l’instant. » | « Commander un panier » |
| Chargement | « Chargement de votre commande… » | aucune |
| Erreur réseau | « Impossible d’afficher votre commande. Elle reste enregistrée sur cet appareil. » | « Réessayer » (ne jamais effacer le jeton) |
| Confirmation d'annulation (dialogue nommé) | titre « Annuler la commande ? », « Vos paniers du vendredi {j mois} seront remis en vente. » | « Oui, annuler » / « Garder ma commande » (focus par défaut) |
| Annulation en cours | « Annulation… » | bloqué |
| Annulée | « Commande annulée. Votre prénom et votre téléphone ont été effacés. » | « Commander à nouveau » |
| Après la limite | « Il n’est plus possible d’annuler : la limite était le mercredi {j mois} à 20 h. » (bouton retiré) | lien « Assistance » |
| `trop_tard` à l'annulation | même phrase, en alerte | idem |
| `introuvable` (404) | « Cette commande n’est plus disponible. » ; oublier ce jeton | « Commander un panier » |
| Échec d'annulation (réseau) | « L’annulation n’a pas été confirmée. Réessayez avant la limite. » | « Réessayer » |

Après le vendredi de retrait, la commande disparaît de l'écran. Focus rendu au déclencheur à la fermeture du dialogue.

## 7. Gestion (`/gestion`, web seulement)
`noindex`. Mêmes jetons, sans visuel.
- **Connexion** : H1 « Commandes de la semaine », champ « Mot de passe » (`current-password`), bouton « Ouvrir la liste ». Erreurs : « Mot de passe refusé. » ; « Trop d’essais. Patientez avant de recommencer. » ; « Impossible de joindre le serveur. »
- **Liste** : H1 « Vendredi {j mois} » ; deux boutons « Ce vendredi » / « Vendredi suivant » (`aria-pressed`) ; résumé en grands chiffres : « {reserves} paniers sur 40 », « {x} petits », « {y} grands », « {totalEuros} € à encaisser » ; « Commandes ouvertes jusqu’au {date} à 20 h » ou « Commandes closes ».
- Deux sections : « À la ferme » et « Au Zinc Vert », chacune avec ses comptes, puis une carte par commande (pas de tableau) : prénom en 700 (peut passer à la ligne), « {a} petit(s), {b} grand(s) », montant à droite, téléphone en lien `tel:` de 44 px de haut.
- Boutons « Actualiser » et « Se déconnecter ».
- États : « Chargement… » ; « Aucune commande pour ce vendredi. » ; section vide « Aucun retrait ici. » ; erreur réseau + « Réessayer » (ne pas montrer une liste périmée comme à jour) ; 401 : retour à la connexion, liste retirée de la page, « Votre session a expiré. »
- Jeton en `sessionStorage` seulement.
- 390 px : une colonne ; 1440 px : largeur 960 px, les deux lieux côte à côte.

## 8. Typographie des textes
Apostrophes courbes ; espace insécable avant `: ; ? !`, entre nombre et « € », « h ». `white-space: nowrap` sur date et montant seuls. Dates : « vendredi 8 janvier », fuseau Europe/Paris. Vouvoiement partout.

## Critères
C11 : les dix couleurs du §3 sont des variables uniques (site et application) ; toute paire texte/fond mesure au moins 4,5:1, tout contour utile 3:1.
C12 : aucune police, image ou script chargé depuis un autre domaine.
C13 : le logo, le visuel et l'icône de `site/assets/` sont ceux affichés ; l'icône de l'application n'est pas l'icône Expo par défaut.
C14 : à 390 × 844, l'accueil montre le titre, le bouton « Commander un panier » et le début du visuel sans défiler.
C15 : le casier montre autant de cases prises que `capacite − restants`, la phrase donne le même nombre ; il est absent si l'API ne répond pas.
C16 : chaque état des tableaux du §6 s'affiche avec son texte et son action.
C17 : serveur coupé pendant l'envoi : la saisie reste, et « Réessayer » ne crée qu'une commande.
C18 : l'annulation demande confirmation ; après la limite, le bouton est remplacé par la phrase.
C19 : la gestion groupe par lieu, affiche les totaux, appelle au toucher du numéro, et ne garde rien à l'écran après déconnexion ou 401.
C20 : à 320 px et texte à 200 %, la barre d'action ne cache ni champ ni bouton ; cibles d'au moins 44 px.
C21 : aucun badge ni lien de magasin tant que l'application n'y est pas publiée.
C22 : tous les `[à compléter : …]` restent visibles comme tels ; aucun fait absent de `activite.md` ou du cadrage.

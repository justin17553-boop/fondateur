# Brief : Le Rayon Têtu, page de réservation

## Sujet, public, action
Atelier de vélos fictif. Cyclistes du quotidien, surtout au téléphone. Une seule action : **réserver un créneau**. Le contrat (champs, API, messages, règles) est `docs/produit.md` ; il prime.

## Idée visuelle
Le rayon qui refuse de rentrer dans le rang : une roue aux rayons sages, un seul coudé et ambre. La réservation remplit une **fiche d’atelier**, l’étiquette trouée qu’on noue au cadre ; la confirmation est cette fiche, avec sa référence.
Écarté : crème, serif et terre cuite ; noir et fluo ; photos ; quatre cartes de prestations.

**Test d’originalité** : le premier plan (bande, titre, cartes, formulaire) convenait à un coiffeur. Changé : visuel tiré de la roue, cartes remplacées par un tableau de tarifs à filets, récapitulatif devenu fiche nouée, ambre réservé au « têtu ».

## Hiérarchie
1. Vedette : bande pétrole avec titre et roue.
2. Appuis : la réservation (formulaire et fiche), puis « Bon à savoir ».
3. Fond : listes à filets. La seule boîte est la fiche.

## Jetons (variables CSS ; thème clair seul, `color-scheme: light`)
| Variable | Valeur | Rôle |
|---|---|---|
| `--fond` | `#EFF2F1` | page (zinc d’établi) |
| `--surface` | `#FFFFFF` | champs, fiche |
| `--encre` | `#102A2E` | texte |
| `--encre-douce` | `#48595E` | texte secondaire |
| `--petrole` | `#0E4A50` | bande, bouton, choix actif |
| `--petrole-clair` | `#C9DCDD` | texte secondaire sur pétrole |
| `--tetu` | `#F2A30F` | rayon, bouton de la bande, liseré de la fiche |
| `--erreur` | `#A8230F` | erreurs |
| `--contour` | `#6B7F84` | bords des champs et choix |
| `--inactif` | `#E3E8E7` | créneau indisponible |

Contrastes calculés à la main (formule WCAG), à confirmer par le script : encre/fond 13,4 ; encre/surface 15,1 ; encre-douce/fond 6,5, /surface 7,3, /inactif 5,9 ; blanc/pétrole 9,9 ; pétrole/fond 8,8 ; pétrole-clair/pétrole 7,0 ; ambre/pétrole 4,7 ; encre/ambre 7,2 ; erreur/surface 7,2, /fond 6,4 ; contour/surface 4,2, /fond 3,7.
L’ambre n’est **jamais** du texte ni un contour utile sur fond clair.

- **Typo** (système seul) : `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`. h1 `clamp(2.25rem, 5.5vw, 3.75rem)`, 750, interligne 1,08, `letter-spacing: -0.02em`. h2 1,75rem/700. Étapes (`legend`) 1,25rem/700. Texte 1,0625rem/1,5. Petit 0,9375rem. Référence : `ui-monospace, Menlo, Consolas, monospace`, 2rem/700. Heures et prix en `tabular-nums`.
- **Espacements** : 4, 8, 12, 16, 24, 32, 48, 64, 96 ; bandes `clamp(56px, 8vw, 96px)` (bande vedette : 32 px en haut sur téléphone).
- **Rayons** : champs et choix 8 px, fiche 18 px, boutons pilule. **Ombre** (fiche seule) : `0 1px 2px #102A2E29, 0 12px 32px #102A2E14`. **Filet** : 1 px `#102A2E26`.
- **Largeur** : 1 080 px max, marges 20 px (16 px sous 360).

## Structure
Lien « Aller à la réservation » (visible au focus), puis :
1. **En-tête** (fond pétrole, continu avec la bande) : `logo.svg` 40 px, « Le Rayon Têtu » (`translate="no"`), « Atelier fictif » à droite (passe à la ligne si besoin).
2. **Bande vedette** pétrole : h1, chapeau, bouton-lien ambre vers `#reserver`, `roue.svg` (`alt=""`, `width="400" height="440"`, `max-width:100%; height:auto`). À 1440 : `1.35fr 1fr`, roue à 400 px. À 390 : empilé, roue à 220 px, centrée, après le bouton.
3. **Réservation** `#reserver` (fond clair) : h2, puis `form novalidate`. À 1440 : colonnes `7fr 4fr`, écart 64 px, formulaire à gauche, fiche à droite `position: sticky; top: 24px`. Sous 860 px : une colonne, fiche **entre les champs et le bouton**. Ordre DOM : étapes, texte données, fiche, bouton (grille CSS pour la colonne de droite).
4. **Bon à savoir** : liste `dl` à filets (Ouverture, Tarifs, Paiement, Vos données, Contact) ; à 1440 en deux colonnes `4fr 7fr` (titre, liste).
5. **Pied** : une ligne.

## Composants et états
- **Prestations** (`fieldset`, radios natifs `accent-color: var(--petrole)`, écrits en dur dans le HTML) : lignes pleine largeur à filets ; nom en 600, durée en petit dessous, prix à droite (`nowrap`). Toute la ligne est le `label`. Survol : fond `--surface`. Choisi : fond `--surface` et barre gauche 4 px pétrole, en plus du radio coché.
- **Date** : `input type="date"` natif, `min` aujourd’hui, `max` J+30, hauteur 48 px.
- **Créneaux** (radios dans des étiquettes, grille `repeat(auto-fill, minmax(112px, 1fr))`) : heure en 700, état dessous en mots : « 2 places », « 1 place », « Complet » (`places` = 0), « Trop tard » (`places` > 0, indisponible). Repos : surface, bord contour. Choisi : fond pétrole, texte blanc, « ✓ » devant l’heure. Indisponible : `disabled`, fond inactif, bord pointillé. Radio visuellement masqué mais focusable ; le focus entoure l’étiquette.
- **Champs** : `label` au-dessus, 48 px, bord contour. `nom` : `autocomplete="name"`, `spellcheck="false"`, `maxlength="60"`. `telephone` : `type="tel"`, `autocomplete="tel"`, `maxlength="20"`, aide « 10 chiffres ».
- **Fiche** : surface, liseré haut 6 px ambre, trou rond 14 px (fond page) centré en haut, `dl` Prestation, Jour, Heure, Prix fictif ; valeur vide : « à choisir ». Après succès : titre, référence, date en toutes lettres (« mardi 5 janvier 2027 »). Pas de nom ni de téléphone dans la fiche.
- **Boutons** : pilule, 48 px min. Principal : pétrole, texte blanc ; survol `#09373C` ; appui `translateY(1px)`. En cours : « Envoi en cours… », `aria-disabled="true"` (garde le focus), second clic ignoré. Bande : fond ambre, texte encre.
- **Focus** : `outline: 3px solid` pétrole, décalage 2 px ; ambre sur fond pétrole.
- **Erreur** : sous le champ, texte erreur précédé de « Erreur : », lié par `aria-describedby`, `aria-invalid`, bord erreur 2 px ; focus sur le premier champ fautif. Erreur générale (409, réseau, 500) : bloc `role="alert"` au-dessus du bouton, saisie conservée.
- **Succès** : le formulaire est masqué, la fiche confirmée prend sa place (colonne unique, 560 px max), focus sur son titre ; bouton secondaire « Réserver un autre passage ».
- **Sans JavaScript** : `noscript` « La réservation en ligne a besoin de JavaScript. », bouton désactivé dans le HTML et activé par le script.

## Mouvement
Seuls : couleurs des choix 120 ms `ease-out` ; apparition de la fiche confirmée (opacité et 8 px de montée, 220 ms). Défilement doux vers `#reserver`. Sous `prefers-reduced-motion: reduce` : aucune transition ni animation, défilement immédiat.

## Textes
Typographie : apostrophes ’, espace insécable avant `:` `?` `!` et avant « € », « min ». `<title>` : « Réserver un passage · Le Rayon Têtu ». `theme-color` : `#0E4A50`.

- h1 : « Choisissez, réservez, déposez votre vélo. »
- Chapeau : « Un passage à l’atelier en trois étapes, sans compte et sans appel. »
- Bouton de bande : « Réserver un passage »
- h2 : « Votre passage à l’atelier »
- Étapes : « 1. Que faut-il faire ? » ; « 2. Quand passez-vous ? » (champ « Date », légende « Créneau ») ; « 3. Qui prévenir ? » (« Nom », « Téléphone »)
- Sous les prestations : « Prix fictifs TTC, pièces non comprises. Durées indicatives. »
- Créneaux, avant date : « Choisissez d’abord une date. » ; chargement : « Recherche des créneaux… » (`aria-live="polite"`) ; fermé : « L’atelier est fermé ce jour-là. » ; plein : « Plus de place ce jour-là, essayez une autre date. » ; échec de chargement : « Les créneaux n’ont pas pu être chargés. » avec bouton « Réessayer »
- Données, mot pour mot : « Sont enregistrés : votre nom, votre téléphone, la prestation, la date, l’heure, une référence et un identifiant technique contre les doubles envois. Votre nom et votre téléphone servent uniquement à gérer ce rendez-vous et à vous joindre à son sujet. La réservation est effacée à partir du 31e jour après le rendez-vous ; si l’application de l’atelier est arrêtée à cette date, à son redémarrage. Pour annuler ou la faire supprimer : [à compléter]. »
- Fiche : « Votre fiche d’atelier »
- Bouton : « Réserver ce créneau »
- Confirmation : « C’est réservé. », « Référence », « Notez cette référence : aucun message ne vous sera envoyé. »
- Messages de champ et d’API : ceux de `docs/produit.md`. Réseau ou 500 : « La réservation n’a pas abouti. Réessayez. »
- h2 « Bon à savoir » : Ouverture : « Du mardi au samedi. Créneaux à 9 h, 10 h 30, 14 h, 15 h 30 et 17 h. » ; Tarifs : « Fictifs, pièces non comprises. » ; Paiement : « À l’atelier. » ; Vos données : « Réservation effacée à partir du 31e jour après le rendez-vous, ou au redémarrage de l’application si elle était arrêtée. » ; Contact : « Adresse : [à compléter]. Téléphone : [à compléter]. »
- Pied : « Le Rayon Têtu est un atelier fictif. Aucun vélo n’y sera réparé. »

## Critères
C9 : la page affiche `public/logo.svg` (en-tête et icône d’onglet) et `public/roue.svg` ; aucune requête hors de l’origine, aucun style ni script en ligne, aucune erreur de CSP en console.
C10 : au premier écran à 390 x 844 et 1440 x 900, on voit le titre, « Réserver un passage » et au moins le haut de la roue (la roue entière à 1440).
C11 : la fiche reflète prestation, jour, heure et prix au fil des choix ; à 1440 px elle est à droite du formulaire, à 390 px juste avant le bouton d’envoi.
C12 : chaque créneau dit son état en mots (places, « Complet » ou « Trop tard ») ; les indisponibles ne sont pas sélectionnables.
C13 : après succès, la fiche montre la référence, le focus est sur « C’est réservé. » et ni nom ni téléphone n’y figurent.
C14 : la page dit que l’atelier et les prix sont fictifs, et affiche le texte sur les données avant le bouton.
C15 : avec `prefers-reduced-motion: reduce`, plus aucune transition, animation ni défilement doux.

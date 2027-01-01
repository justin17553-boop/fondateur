# apple-visual-craft : hiérarchie, formes et finitions

**Ouvre ce module quand** la demande dit « style Apple », « épuré », « haut de gamme » ou « ça fait trop générique », ou quand un écran juste manque de hiérarchie ou de finition.
**Entrées** : le sujet, les textes, l'écran existant s'il y en a un. **Livrable** : les rubriques « Hiérarchie » et « Jetons » du brief, puis un écran qui passe les cinq tests ci-dessous.
**Équipe** : `designer` décide, `developpeur` construit, `verificateur` regarde les captures.

L'impression « Apple » vient de la clarté et de l'exactitude, pas de cartes blanches arrondies sur fond gris. Le mouvement est dans `modules/apple-design.md`.

## 1. Écrire le contrat de hiérarchie avant le code

Trois lignes, dans le brief :

1. **Vedette** : un seul élément par page, vu en une seconde. Il occupe près de la moitié du premier écran, et le bouton d'action s'y voit aussi, sans défiler, à 390 × 844 et 1440 × 900. Son titre fait au moins 2,5 fois la taille du texte sur grand écran, 2 fois sur téléphone.
2. **Appuis** : deux ou trois sections, chacune nettement plus calme. Mises en page asymétriques (`1.35fr 1fr`, `4fr 7fr`), pas trois colonnes égales.
3. **Fond** : le reste (détails, questions, caractéristiques) en listes ouvertes, séparées par des filets, sans boîte.

## 2. Composer sans tout mettre en cartes

- De larges bandes de pleine largeur portent les sections, avec 56 à 96 px d'air en haut et en bas. L'espace entre sections vaut au moins deux fois l'espace à l'intérieur.
- Deux bandes voisines ne répètent ni le même fond ni la même structure.
- Une carte se mérite : un vrai objet avec sa photo ou son dessin, ou un groupe de réglages. Chiffres, questions, comparatifs et textes n'en ont pas besoin.
- Une section sans son cadre reste-t-elle claire ? Alors enlève le cadre.

## 3. Jetons de départ

À ajuster au sujet, pas à recopier : la palette et le visuel principal viennent toujours de lui.

| Jeton | Valeur de départ |
|---|---|
| Espacements | 4, 8, 12, 16, 24, 32, 48, 64, 96 px, et rien entre les deux ; seul l'air des bandes suit la largeur : `clamp(56px, 8vw, 96px)` |
| Titre vedette | `clamp(2.25rem, 5.5vw, 3.75rem)`, graisse 600 ou 700, interligne 1,08 |
| Texte | 1,0625 rem, interligne 1,5, 60 à 72 caractères par ligne |
| Largeurs | 1 080 px pour montrer, 720 px pour une page à lire ; le texte courant s'y arrête vers 560 px, soit environ 70 caractères |
| Couleurs | des gris, **un** accent pour l'action, une couleur de signal si besoin |
| Rayons | 6, 12, 18, 26 px ou pilule ; un rayon par rôle |
| Ombre | deux couches : un contact net, une diffusion large et pâle ; pas de contour en plus |
| Filet | 1 px, 10 à 15 % d'opacité, plus fort si le contraste élevé est demandé |

**Rayons concentriques.** Dans un cadre arrondi, `rayon intérieur = rayon extérieur - marge`, avec un minimum de 6 px. C'est l'écart que l'œil sent sans savoir le nommer.

## 4. Matières

- La profondeur vient d'abord de l'espace, du contraste et de la teinte ; l'ombre ensuite, le flou en dernier.
- Une lumière, une direction : tous les reflets et toutes les ombres viennent du même côté.
- Le thème sombre se redessine : surfaces de plus en plus claires en montant, blancs adoucis, ombres remplacées par des filets.
- Un dégradé suit une matière du sujet (verre, métal, papier, peau, ciel). Sinon, un aplat.

## 5. Finitions qui changent tout

- **Alignement optique** : décale de 1 ou 2 px ce que l'œil juge décentré (triangle de lecture, icône dans un rond, ponctuation en début de titre).
- **Chiffres** : `font-variant-numeric: tabular-nums` dès qu'ils se comparent ou changent.
- **Icônes** : une seule famille, même grille, même trait, assortie à la graisse du texte voisin. Pas d'émoji en guise d'icône.
- **Titres** : `text-wrap: balance`, pas de mot seul à la dernière ligne.
- **Images** : rapport de forme réservé, aucune image d'attente décorative.
- **Boutons** : une ou deux actions principales par écran. Leur texte dit ce qui se passe (« Voir les tailles », pas « En savoir plus »).
- **États** : repos, survol, focus, appui, choisi, inactif, en cours, vide, erreur, réussi. Un état non dessiné se verra.

## 6. Rester original

Le plan conviendrait-il tel quel à un autre produit ? Alors change le visuel principal et un choix de couleur ou de typographie, tirés du sujet. Mets l'audace à un seul endroit. Trois allures signalent aujourd'hui un modèle tout fait : crème, serif et terre cuite ; noir et accent fluo ; colonnes de journal à filets. Ne les prends que si le sujet les demande. Ne reprends ni mise en page reconnaissable, ni texte, ni visuel d'une marque.

## Contrôle

Cinq tests, sur les captures :

- **Yeux plissés** : réduite à 25 %, la page montre une seule vedette en une seconde.
- **Sans boîtes** : fonds et ombres retirés, l'ordre de lecture reste évident.
- **Rythme** : aucune bande ne ressemble à sa voisine.
- **Soustraction** : enlève un élément ; si rien ne se perd, il était de trop.
- **Autre sujet** : remplace le nom du produit ; si la page tient encore, elle est trop générique.

Note chaque test « réussi » ou « échec » avec la capture regardée, à 390 et 1 440 px, en clair et en sombre s'il existe.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Repères adaptés de `apple-design-skill` (naplesblue, MIT), `apple-ui-craft-skill` (qiaoxun08, MIT) et `apple-design-skill` (Peilin Wu, MIT), voir `THIRD_PARTY_NOTICES.md`.*

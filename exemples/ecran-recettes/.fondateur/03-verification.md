---
role: verificateur
execution: agent
entrees: index.html, .fondateur/01-brief.md, .fondateur/02-realisation.md, .fondateur/corrections.md, .fondateur/preuves/index.original.txt, modules/ux-accessibility-auditor.md, modules/mobile-native.md
candidat: 54180a271a6a432c
statut: conforme
---
| Critère | Résultat | Preuve (commande et sortie, capture, fichier:ligne) |
|---|---|---|
| C1 : pas de défilement horizontal, barre du bas qui ne masque rien | réussi | `essai-b` : largeur de défilement égale à la fenêtre à 320, 390, 768, 1440, 720, 568, 667, 195 et 160 px, et à 320 et 390 px avec texte à 200 %. En fin de défilement, la dernière carte reste au-dessus de la barre dans les 11 configurations. `controle_web.mjs` : 0 défaut, axe-core absent. |
| C2 : Favori, Partager, Supprimer au toucher et au clavier ; cibles d'au moins 44 px | réussi | Au clavier : Espace sur Favori, Entrée sur Partager (« Gratin : 50 min, 6 parts » copié) et sur Supprimer, Échap. Au toucher émulé : les trois actions répondent. Aucune cible visible sous 44 px ; boutons de la feuille 374×52, fermeture du message 48×48. |
| C3 : actions sur la recette affichée ; recherche sans majuscules ni accents | réussi | « GRATIN », « grâtin », « LENTILLES » et « `  soupe ` » trouvent la bonne recette. Après la recherche « salade », Favori, la feuille et Supprimer portent sur la salade, qui revient à sa place avec son favori. |
| C4 : une suppression s'annule et la recette revient à sa place | réussi | Les 6 ordres de 3 suppressions s'annulent, la dernière d'abord, et chaque état est retrouvé. Deux balayages puis deux annulations : liste d'origine. Partage réussi, abandonné, refusé, absent et copie impossible : Annuler rend la recette. Changer d'onglet puis revenir garde Annuler. La fermeture par ✕ vaut acceptation. |
| C5 : contrastes, focus, noms, zoom, mouvement | réussi | Contrastes des jetons : minimum 5,38:1 en clair, 6,91:1 en sombre. Contour de focus de 3 px. Message ouvert, aucun bouton au focus recouvert, avec Tab ou Maj+Tab, dans 8 configurations de 160 à 568 px (`essai-g`). Commandes nommées. Zoom non bloqué (l.5). En mouvement réduit, l'animation de la feuille vaut `none`. |
| C6 : aucune commande muette, aucune erreur console, aucune marque | réussi | Annuler agit après chaque variante de partage. Aucune erreur ni alerte console, y compris avec le nouveau `ResizeObserver`. Dessins et icônes en SVG dans le fichier, aucune police ni adresse externe. « Segoe UI » et Roboto ne sont que des replis de la pile système. |

## Défauts
| Défaut | Gravité | Rejeu sur `54180a271a6a432c` |
|---|---|---|
| D1 : Annuler muet après Partager | grave | réussi, rejoué |
| D2 : une seule suppression mémorisée | mineur | réussi, rejoué |
| D3 : message en colonne hors de l'écran | mineur | réussi, rejoué |
| D4 : boutons du message sur deux lignes | mineur | réussi : 56 px à 375 et 390 px, Annuler et ✕ sur la même ligne, aucun recouvrement |
| D5 : message cachant les dernières actions avec un texte agrandi | mineur | réussi : la dernière carte se dégage en fin de défilement, et la place réservée revient à 0 après ✕ |

Aucun défaut ouvert.

Dans `essai-e`, à 160×284, les deux dernières actions ne sont pas touchables tout en bas de la page. Elles sont alors sorties par le haut de cette très petite fenêtre, sans être sous le message, et l'on y revient en remontant. `essai-g` confirme qu'aucune n'est recouverte au focus.

## Rendu
J'ai ouvert les captures à 390 px (accueil et message en sombre), à 375×667 et à 320 px avec texte à 200 %. Le message tient sur une ligne en taille normale, et l'écran reste soigné et cohérent. La barre au milieu de la capture pleine page est un effet de la capture d'un élément fixe.

## Questions
- Q1 (PDG) : chaque suppression successive doit-elle rester annulable ? Réponse : oui, la dernière d'abord ; fermer le message par ✕ vaut acceptation. Vérifié ainsi.

## Réserves (non vérifié)
- Vrai téléphone : encoche, barre d'accueil, clavier logiciel, élan du défilement, partage natif.
- Balayage sur une page agrandie par pincement : `touch-action` pourrait empêcher de la déplacer latéralement, ou déclencher une suppression.
- VoiceOver, TalkBack et NVDA, dont l'annonce du message.
- Règles axe-core (outil absent).
- Safari et Firefox : essais faits sur Chromium seulement.

## Verdict
**Conforme** sur `54180a271a6a432c` : C1 à C6 sont réussis et D1 à D5 sont corrigés et recontrôlés.

---
role: designer
execution: agent
entrees: .fondateur/00-cadrage.md, contenus.md
statut: pret
---
# Brief : la carte du Moulin Gris

**Sujet, public, action.** Un café de village. Des habitants et des promeneurs qui veulent savoir quoi commander et à quel prix, puis venir.

**Idée visuelle.** Une ardoise renversée : fond crème, texte café, et les prix qui ressortent en jaune miel, comme tracés à la craie grasse. Écarté : photo de tasse en plein écran, trop vue.

## Jetons

| Rôle | Valeur |
|---|---|
| Fond | `#FFF8E7` |
| Texte | `#2B1D0E` |
| Filets | `#D9C7A3` |
| Accent : prix et liens, texte seul, sans fond ni contour | `#F2C14E` |

Aucune autre couleur. Titre 40 px, produits 20 px, reste 17 px. Pile de polices système avec empattements. Espacements : 8, 16, 32, 64 px.

## Structure

1. Nom du café, accroche, horaires, adresse.
2. La carte : une ligne par produit, nom à gauche, prix à droite, filet entre les lignes.
3. Pied : lien « Voir l'itinéraire » vers `#adresse`.

À 390 px : une colonne. À 1440 px : la carte tient sur 640 px, centrée.

**États.** Lien : souligné au survol, contour texte de 3 px au focus. **Mouvement.** Aucun.

## Critères

- C4 : chaque prix se lit au premier coup d'œil, contraste d'au moins 4,5:1 pour tous les textes, prix et liens compris.
- C5 : les prix sont dans la couleur d'accent, et rien d'autre que les prix et le lien ne l'utilise.
- C6 : au clavier, le lien montre un contour visible.

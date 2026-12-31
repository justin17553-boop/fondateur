---
role: pdg
execution: direction
entrees: .fondateur/01-brief.md
statut: pret
candidat: 54180a271a6a432c
---
## Critères
C1 : aucun défilement horizontal à 320, 390, 768 et 1440 px, ni à 200 % de zoom ; la barre du bas ne masque aucun contenu en fin de défilement
C2 : Favori, Partager et Supprimer s'utilisent au toucher et au clavier, sans survol ; cibles d'au moins 44 px
C3 : après une recherche, chaque action porte sur la recette affichée ; la recherche ignore majuscules et accents
C4 : une suppression (bouton ou balayage) s'annule et la recette revient à sa place
C5 : contrastes 4,5:1 en clair et en sombre, focus visible, commandes nommées, zoom non bloqué, mouvement réductible
C6 : aucune commande muette ; aucune erreur console ; aucun logo, nom, police ou icône d'une marque
## Périmètre
index.html refait ; à ouvrir directement dans un navigateur. Original : .fondateur/preuves/index.original.txt
## Données
Les trois recettes d'origine ; dessins faits pour ce projet.
## Résultats
index.html
## Preuves
controle_web.mjs : 0 défaut (axe absent). Essai tactile émulé : balayage, annulation, recherche, favori, feuille. Non vérifié : vrai téléphone, lecteur d'écran réel.
## Dépendances
aucune
## Corrections
D1 à D5, corrigés et recontrôlés (corrections.md).

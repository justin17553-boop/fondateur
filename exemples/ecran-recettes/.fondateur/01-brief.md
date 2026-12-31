# Brief : écran « Mes recettes » de Marmite
Demande : « Rends cet écran aussi soigné et agréable qu'une belle application d'iPhone, au doigt aussi, sans copier une marque. »
Public : quelqu'un qui cuisine, téléphone en main. Action principale : retrouver une recette.
Idée : un carnet de cuisine. Chaque recette a son plat dessiné en SVG sur un fond de couleur tiré de l'ingrédient. Écarté : cartes blanches sans image, copie d'une application existante.
Hiérarchie : vedette = les plats dessinés ; appuis = grand titre et recherche ; fond = barre d'onglets.
Jetons : fond #F4F6F3, surface #FFFFFF, encre #17211D, second #53605A, accent « cocotte » #17684F, danger #B3261E ; sombre redessiné. Police système. Rayons 12 / 22 / pilule.
Mouvement : appui 100 ms, feuille 300 ms, balayage qui suit le doigt ; supprimé en mouvement réduit.
Hors champ : ouvrir une recette, en ajouter, écrans Courses et Profil (inexistants, annoncés comme tels), enregistrement entre deux visites.
## Critères
C1 : aucun défilement horizontal à 320, 390, 768 et 1440 px, ni à 200 % de zoom ; la barre du bas ne masque aucun contenu en fin de défilement
C2 : Favori, Partager et Supprimer s'utilisent au toucher et au clavier, sans survol ; cibles d'au moins 44 px
C3 : après une recherche, chaque action porte sur la recette affichée ; la recherche ignore majuscules et accents
C4 : une suppression (bouton ou balayage) s'annule et la recette revient à sa place
C5 : contrastes 4,5:1 en clair et en sombre, focus visible, commandes nommées, zoom non bloqué, mouvement réductible
C6 : aucune commande muette ; aucune erreur console ; aucun logo, nom, police ou icône d'une marque

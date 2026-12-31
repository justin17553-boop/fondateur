---
role: pdg
execution: direction
entrees: .fondateur/lots/3-developpeur.md
statut: pret
candidat: 0a6affbb015538a9
---
## Périmètre
Application locale de réservation de l'atelier fictif « Le Rayon Têtu » : identité, page, API, base, commandes atelier, tests. Pas de mise en ligne.
## Données
Toutes fictives.
## Résultats
`python3 atelier.py servir` ; `python3 -m unittest` ; README.md ; docs/produit.md ; docs/donnees-personnelles.md ; public/.
Réalisation par l'agent developpeur ; défauts D1 à D16 corrigés et recontrôlés par leurs auteurs (.fondateur/corrections.md).
## Preuves
60 tests, rejoués par le verificateur (.fondateur/03-verification.md). Non vérifié : vrai téléphone, autres navigateurs, lecteur d'écran.
## Dépendances
Coordonnées et contact : « [à compléter] » (exploitant).
## Corrections
Voir corrections.md.

## Critères
C1 : une commande documentée, depuis le dossier du projet, démarre la page et l'API sur 127.0.0.1, sans rien installer.
C2 : sur la page, on choisit une prestation et un créneau, on saisit nom et téléphone, et l'on obtient une confirmation avec une référence ; la réservation est en base.
C3 : un créneau complet ne peut pas être dépassé, même avec 20 demandes simultanées (compte vérifié en base), et un double envoi ne crée qu'une réservation.
C4 : toute entrée invalide (champ manquant, trop long, mauvais type, date passée, JSON cassé, corps énorme) est refusée par l'API avec un code 4xx et un message en français, sans trace interne ; la page l'affiche près du champ.
C5 : aucune réponse HTTP ne permet de lire les noms ou téléphones d'autrui ni un fichier hors de la partie publique ; les journaux ne contiennent ni nom ni téléphone.
C6 : la page dit quelles données sont collectées, pourquoi, combien de temps ; une commande supprime une réservation et purge les anciennes.
C7 : à 320, 390, 768 et 1440 px, et au zoom 200 %, pas de défilement horizontal ; parcours complet au clavier avec focus visible ; contrastes 4,5:1 ; champs étiquetés.
C8 : une suite de tests automatiques passe avec une commande documentée.
C9 : la page affiche public/logo.svg (en-tête et icône d'onglet) et public/roue.svg ; aucune requête hors de l'origine, aucun style ni script en ligne, aucune erreur de CSP en console.
C10 : au premier écran à 390 x 844 et 1440 x 900, on voit le titre, « Réserver un passage » et au moins le haut de la roue (la roue entière à 1440).
C11 : la fiche reflète prestation, jour, heure et prix au fil des choix ; à 1440 px elle est à droite du formulaire, à 390 px juste avant le bouton d'envoi.
C12 : chaque créneau dit son état en mots (places, « Complet » ou « Trop tard ») ; les indisponibles ne sont pas sélectionnables.
C13 : après succès, la fiche montre la référence, le focus est sur « C'est réservé. » et ni nom ni téléphone n'y figurent.
C14 : la page dit que l'atelier et les prix sont fictifs, et affiche le texte sur les données avant le bouton.
C15 : avec prefers-reduced-motion: reduce, plus aucune transition, animation ni défilement doux.

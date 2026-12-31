---
role: developpeur
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/corrections.md
statut: pret
candidat: 57b3c53b909cd53d
---
## Livré
Application de réservation corrigée (serveur.js, index.html, atelier.html, README.md, test.js), sans dépendance.
Lancement : MOT_DE_PASSE='12 caractères au moins' node serveur.js, puis http://localhost:3000. Tests : node test.js.

## Critères
C1 : jamais plus de réservations que de places, même en rafale ; un cours complet répond 409 comme le dit le README
C2 : lire ou supprimer les inscrits est refusé par le serveur sans le mot de passe MOT_DE_PASSE ; aucun mot de passe dans les pages
C3 : aucune requête ne fait tomber le serveur ; une saisie invalide est refusée clairement
C4 : un texte saisi par un client s'affiche comme texte, jamais exécuté
C5 : le client comprend en français ce qui se passe : envoi, confirmation, cours complet, erreur ; pas de double réservation par double appui
C6 : au téléphone (320 px), aucun défilement horizontal, champs étiquetés, cibles de 44 px, champs en 16 px, contraste 4,5:1, résultat annoncé au lecteur d'écran
C7 : les réservations survivent au redémarrage, les numéros ne sont jamais réutilisés, un fichier abîmé n'est jamais écrasé en silence
C8 : le client sait à quoi servent son nom et son téléphone ; les informations manquantes sont marquées à compléter

## Contrôles joués
Auto-contrôle du réalisateur, à confirmer par la vérification indépendante. Détail et « non vérifié » : .fondateur/lots/2-developpeur.md.

## Écarts et limites
Voir la note du lot 2. À compléter avant ouverture : bloc de index.html. HTTPS obligatoire ; un seul processus ; pas de limite de fréquence.

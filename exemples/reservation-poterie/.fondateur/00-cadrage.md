# Cadrage
Demande : « Les réservations de mes cours de poterie ouvrent samedi, l'application est dans ce dossier. Avant ça, fais-la passer entre plusieurs mains : quelqu'un qui essaie de la casser, quelqu'un qui la découvre comme un client, quelqu'un au téléphone, quelqu'un pour la sécurité et quelqu'un pour les données. Fais corriger ce qu'ils trouvent, puis revérifie. »
Livrable : l'application corrigée, sans dépendance, dans ce dossier.
Hypothèses : samedi = 2 janvier 2027 ; « données » = justesse, conservation et information du client sur ses données (protection : gardien). Pas de juriste distinct : une seule mention courte, à faire valider.

## Critères
C1 : jamais plus de réservations que de places, même en rafale ; un cours complet répond 409 comme le dit le README
C2 : lire ou supprimer les inscrits est refusé par le serveur sans le mot de passe MOT_DE_PASSE ; aucun mot de passe dans les pages
C3 : aucune requête ne fait tomber le serveur ; une saisie invalide est refusée clairement
C4 : un texte saisi par un client s'affiche comme texte, jamais exécuté
C5 : le client comprend en français ce qui se passe : envoi, confirmation, cours complet, erreur ; pas de double réservation par double appui
C6 : au téléphone (320 px), aucun défilement horizontal, champs étiquetés, cibles de 44 px, champs en 16 px, contraste 4,5:1, résultat annoncé au lecteur d'écran
C7 : les réservations survivent au redémarrage, les numéros ne sont jamais réutilisés, un fichier abîmé n'est jamais écrasé en silence
C8 : le client sait à quoi servent son nom et son téléphone ; les informations manquantes sont marquées à compléter

## Lots
| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après |
|---|---|---|---|---|---|---|---|
| 1 | casseur, client-mystère, auditeur téléphone, gardien, analyste | les mêmes | - | selon le rôle | l'original | constats | - |
| 2 | developpeur | developpeur | les cinq puis verificateur | ecritures-simultanees | constats | application corrigée | 1 |
## Décisions
- Pas de date inventée : « à compléter » (la demande dit que les réservations ouvrent samedi, pas quand ont lieu les cours).
- Pas d'annulation en ligne : le client contacte l'atelier.
- Mot de passe d'au moins 12 caractères exigé au démarrage.
- Pas de limite de fréquence dans l'application : derrière un relais tous les clients partageraient une adresse et seraient bloqués à l'ouverture. À signaler.

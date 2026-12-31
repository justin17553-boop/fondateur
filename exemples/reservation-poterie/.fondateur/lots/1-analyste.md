---
role: analyste
execution: agent
entrees: serveur.js, index.html, atelier.html, README.md, .fondateur/00-cadrage.md
statut: conforme
---
## Périmètre
Données : places restantes, identifiants, doublons, conservation, champs, information du client (C1, C7, C8). Protection des accès : gardien.
## Données
Fictives, DONNEES dans des dossiers neufs, ports libres.
## Résultats
C1, C7, C8 non tenus sur l'original. Défauts détaillés dans la réponse de l'analyste. Aucun code modifié.
## Preuves
.fondateur/preuves/1-analyste-essais.py.txt (rejouer : python3 <fichier>). Surréservation : 6 réponses 201 sur 4 places, restantes -2 (API et recompte du fichier). Numéros : 2,3,3 après une suppression. Écriture limitée (RLIMIT_FSIZE) : JSON illisible, serveur tombé.
Non vérifié : coupure de courant réelle, plusieurs processus sur le même fichier, validité juridique de la mention.
Rejeu sur 343a20185f7f017c (.fondateur/preuves/1-analyste-rejeu.py.txt) : C1, C7, C8 réussis. 20 POST sur 4 places : 4 x 201, 16 x 409 ; écriture interrompue : 503, fichier intact ; restauration README : contenu identique. Restent 4 points mineurs (+33 non reconnu comme doublon, .bak périmé si son écriture échoue, .tmp laissé après échec, étape 2 du README si fichier disparu).
## Dépendances
Lot 2 (developpeur). Informations de l'atelier à fournir : responsable, contact, durée de conservation.
## Corrections
aucune

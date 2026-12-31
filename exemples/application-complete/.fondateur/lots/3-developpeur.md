---
role: developpeur
execution: agent
entrees: activite.md, produit.md, .fondateur/00-cadrage.md, .fondateur/lots/1-chef-produit.md
statut: pret
---
## Périmètre
Serveur (API, fichiers statiques, base), tests, contrat. Couvre C2, C3, C4, C5, la part serveur de C1 et de C10. Laisse site/, gestion/, app/ et les textes légaux à leurs lots. Empreinte à la fin du lot : 3e7014f2fbffd61c (d'autres lots écrivaient dans le projet au même moment).

## Données
Fourni : produit.md (R1 à R12), activite.md. Choix faits ici, sans source : mot de passe de 12 caractères au moins, session de 12 h, clé d'envoi de 32 à 64 caractères, corps de 4 096 octets au plus, port 8787, IPv6 comptée par bloc /64, 12 paniers acceptés par adresse et par vendredi (à confirmer par l'utilisateur). Téléchargé : rien. Aucune dépendance ; Node 22.24.0 et son SQLite 3.54.1 (intégrés).

## Résultats
Livré : server/ (dont server/test/ et server/outils/serveur-horloge.mjs, outil d'essai à date choisie), docs/api.md, README.md, package.json, .gitignore.
Lancer : MOT_DE_PASSE_GESTION=… npm start. Tests : npm test.
À suivre par les lots 5 et 6 (détail dans docs/api.md) :
- Une clé d'envoi par commande, changée seulement après un 201.
- App web : chemins relatifs, web.output "single", experiments.baseUrl "/app", export dans app/dist/.
- site/ et gestion/ : ni script ni style en ligne. Textes légaux dans site/ : « nom.html » répond aussi à « /nom ».
- App web et native : traiter le refus 429 TROP_DE_PANIERS en affichant son message (avec le numéro à appeler) ; aujourd'hui app/src/logique/parcours.mjs rendrait un message générique.
- CORS : aucun, l'application native n'en a pas besoin ; CORS_ORIGINES seulement pour le développement.
Écarts au brief : la règle R6 est aussi écrite dans la base ; plafond de paniers par adresse ajouté (D1), levé pour un navigateur connecté à la gestion, qui sert alors à saisir les appels dans /app/.
Limites : le plafond par adresse se contourne en changeant d'adresse et peut gêner des clients qui en partagent une ; sessions et compteurs en mémoire (perdus au redémarrage, non partagés entre deux processus) ; pas de compression des fichiers ; pas de sauvegarde de la base ; derrière un relais non déclaré (PROXY_DE_CONFIANCE) tous les clients partagent les limites ; qui connaît la clé d'envoi d'une commande obtient son secret (la clé doit être aléatoire et rester sur l'appareil).

## Preuves
- npm test après D1 (essai 2) et D2 : 47 joués (serveur et application), 47 réussis ; projet.py controle 3 sur 3, empreinte 65f0690189565ab8 (.fondateur/preuves/npm-test-serveur.txt).
- Rafale R5 sur deux processus : échoue sur une copie sans protection (2 acceptés au lieu de 1), réussit 5 fois de suite sur le code livré (.fondateur/preuves/rafale-r5.txt), et fait partie de npm test.
- Effacement : les tests relisent les octets du fichier de la base (annulation et samedi 0 h).
- Depuis une copie propre (avant la prise en charge de HEAD, ajoutée ensuite et couverte par npm test) : npm test 29/29, démarrage sur 8787 avec la base par défaut (dans un XDG_DATA_HOME temporaire). Serveurs d'essai arrêtés.
- projet.py controle : voir la dernière sortie, jouée sur l'empreinte ci-dessus (tout le projet, lots voisins compris).
Non vérifié : l'export Expo réel sous cette CSP (app/dist/ n'existait pas ; à contrôler au lot 5 dans un navigateur, console ouverte) ; les pages réelles de site/ et gestion/ ; fonctionnement derrière un vrai relais https ; appel depuis un appareil Android ou iOS.

## Dépendances
Attend : lot 5 (message TROP_DE_PANIERS), juriste (D3 ; adresse et vendredi gardés jusqu'à 8 jours en mémoire dans textes/a-valider.md:15 et les textes). Attendent ce lot : 5 et 6 ; contrôleurs testeur, securite, gardien.

## Corrections
Reçus de securite : D1 (grave) corrigé au 2e essai et D2 (mineur) corrigé, tous deux recontrôlés par lecture (réussi). D3 (mineur) : code inchangé, transmis au juriste.
Reçu de gardien : D5 (mineur) corrigé, journal des refus et des blocages, à recontrôler (empreinte 0fd5605c5007db6d).

## Questions
aucune

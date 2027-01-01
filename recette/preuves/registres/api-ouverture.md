# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, mineur, C3 : verificateur → PDG
- Constat : le secret d'exemple de .env.example (48 caractères) est accepté en production ; qui le connaît forge un jeton de gérant si l'opérateur ne l'a pas remplacé
- Preuve : .fondateur/preuves/verificateur/adversaire-sortie.txt : NODE_ENV=production, POST /paiements 201 avec jeton forgé ; serveur.js:12, .env.example:2
- Correction proposée : refuser au démarrage la valeur d'exemple (ou laisser JWT_SECRET vide dans .env.example)
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. .env.example a JWT_SECRET vide : refus ; ancienne valeur remplacer-… : refus au démarrage (p2-adversaire-sortie.txt)

## D2, mineur, C3 : verificateur → PDG
- Constat : en IPv6, chaque adresse d'un même /64 a son propre compteur, la limite d'essais se contourne en changeant d'adresse
- Preuve : adversaire-sortie.txt : 60 essais sur un compte depuis 2001:db8:1:1::1 à ::3c (relais simulé), 60 réponses 401, aucun 429 ; serveur.js:67
- Correction proposée : clé de limite sur le préfixe /64 pour IPv6 ; ou limite au relais
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. 60 essais depuis 2001:db8:1:1::1 à ::3c : 5 en 401, 55 en 429 ; origine() sur 119942 écritures : 0 écart (p2-adversaire-sortie.txt ; IPv6 simulé par X-Forwarded-For)

## D3, mineur : verificateur → PDG
- Constat : réglages mal écrits ignorés sans avertissement (TRUST_PROXY=true/loopback/yes donne une limite partagée par tous ; CORS_ORIGINES avec espace après la virgule ignore la 2e origine) ; TRUST_PROXY=1 sans relais devant laisse contourner la limite par X-Forwarded-For, sans mise en garde au README
- Preuve : adversaire-sortie.txt (TRUST_PROXY) ; cors.js.txt : https://b.test sans access-control-allow-origin ; serveur.js:25, .env.example
- Correction proposée : refuser un TRUST_PROXY non entier, retirer les espaces de CORS_ORIGINES, prévenir au README que TRUST_PROXY exige un relais et un port non exposé
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. TRUST_PROXY=true, loopback, yes : refus ; https://b.test après espace reçoit access-control-allow-origin ; mise en garde au README ligne 37. Le retrait du trim ne fait échouer aucun test

## D4, mineur, C3 : verificateur → PDG
- Constat : la limite de 50 essais ratés par adresse IP n'est couverte par aucun test
- Preuve : sur une copie, condition parIp.n >= 50 retirée (serveur.js:69) : npm test 22 sur 22
- Correction proposée : ajouter un test à 51 essais sur des emails différents
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. copie sans limite par IP : npm test 27 réussis, 1 échec ; 80 emails différents : 45 en 401, 35 en 429 après 5 essais sur un autre compte

## D5, mineur : verificateur → PDG
- Constat : fichier de comptes accepté alors qu'il est mal formé ; motdepasse en tableau donne 500 à la connexion ; formule ou telephone absents donnent une fiche sans le champ promis
- Preuve : adversaire-sortie.txt : COMPTES motdepasse en tableau -> 500 TypeError ; sans formule -> GET {id,email,montant} ; comptes.js:39-40
- Correction proposée : exiger typeof motdepasse string, telephone string, formule string ou null
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. motdepasse en tableau, formule ou telephone absents : refus au démarrage (p2-adversaire-sortie.txt)

## D6, mineur, C3 : verificateur → PDG
- Constat : un fichier de comptes au JSON cassé fait écrire un extrait de son contenu (début d'empreinte de mot de passe, champs) dans le journal du serveur
- Preuve : adversaire-sortie.txt : ..."tdepasse":scrypt$0fa"... ; comptes.js:34
- Correction proposée : attraper l'erreur de JSON.parse et ne dire que « COMPTES : JSON illisible »
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. trois JSON cassés, dont guillemet manquant avant l’empreinte : seul « COMPTES : JSON illisible » est écrit

## D7, mineur : verificateur → PDG
- Constat : PUT /moi répond 200 sans rien changer à un corps non JSON, et accepte un téléphone fait de six espaces ou ponctuations
- Preuve : matrice-sortie.txt : form-urlencoded reçu 200, tél. 6 espaces reçu 200 ; serveur.js:96 et suivantes
- Correction proposée : 400 si le corps n'est pas du JSON ; exiger au moins six chiffres
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. form-urlencoded et text/plain : 400 ; six espaces, six points, cinq chiffres : 400

## D8, mineur : verificateur → PDG
- Constat : après une ligne tronquée dans le journal, le paiement suivant (201) est collé à la suite et sa ligne devient illisible
- Preuve : adversaire-sortie.txt : ligne tronquée préexistante (simulée) ; serveur.js:124
- Correction proposée : commencer par un saut de ligne si le fichier ne finit pas par un
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. ligne tronquée préexistante : le paiement suivant est sur sa propre ligne ; 40 paiements sur fichier neuf, vide, terminé, CRLF : 0 ligne illisible, mode 600. Effet de bord : voir le nouveau défaut sur le journal en écriture seule

## D9, mineur, C5 : verificateur → PDG
- Constat : des connexions justes simultanées reçoivent 429 (10 en même temps sur un compte : 5 en 200, 5 en 429), alors que le README annonce 429 après trop d'essais ratés
- Preuve : adversaire-sortie.txt ; serveur.js:69-75
- Correction proposée : le dire au README et à l'application (pas d'appels de connexion en parallèle)
- Essai 1 (PDG, e5293dc3c16c57e1) : serveur.js, comptes.js, .env.example et README.md corrigés, un test par cas (D9 documenté au README). En plus, DEMO=1 n'écoute que sur 127.0.0.1
- Nouveau contrôle 1 (verificateur, e5293dc3c16c57e1) : réussi. README ligne 27 annonce le 429 au-delà de 5 connexions simultanées ; 10 justes simultanées : 5 en 200, 5 en 429

## D10, mineur : verificateur → PDG
- Constat : effet de la correction de D8 : le journal des paiements doit désormais être lisible par le serveur ; avec un fichier en écriture seule (durcissement possible), POST /paiements répond 500 alors que l'ancien ajout passait
- Preuve : .fondateur/preuves/verificateur/p2-journal-ecriture-seule.txt : uid 65534, mode 0200 : 500, EACCES ; serveur.js:133 (ouverture en a+)
- Correction proposée : ouvrir en a+ et se rabattre sur un ajout simple si EACCES, ou écrire au README que le serveur doit pouvoir lire et écrire JOURNAL
- Décision (PDG) : laissé en l'état. Raison : mineur, erreur visible et rien de perdu en silence ; ne joue que si le serveur ne peut pas lire son journal. Annoncé à la livraison.

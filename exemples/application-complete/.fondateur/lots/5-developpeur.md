---
role: developpeur
execution: agent
entrees: produit.md, .fondateur/01-brief.md, design/signe.svg, docs/api.md, textes/, .fondateur/lots/1 à 4
statut: pret
---
## Périmètre
Application Expo (web, Android, iOS) dans app/, raccordée au serveur existant ; section « Application » du README, scripts du package.json racine, .gitignore. Vise C1, C3, C4, C7, C9 (part application) et C11. Laisse site/, gestion/, server/, les constructions Android et iOS et les dossiers de magasin.

## Données
Fourni : les entrées ci-dessus. Téléchargé par npm dans app/ seulement (MIT) : expo 58.1.5, react et react-dom 19.3.0, react-native 0.88.2, react-native-web 0.21.4, @expo/metro-runtime 58.0.19, expo-crypto 58.0.9, expo-file-system 58.0.18, expo-notifications 58.1.12, expo-secure-store 58.0.4, expo-splash-screen 58.0.16, expo-status-bar 58.0.6, expo-system-ui 58.0.7, react-native-safe-area-context 5.11.1, et leurs dépendances (app/package-lock.json). Ni expo-router ni reanimated. Le contrôle des versions natives (distribution.md §3) n'affiche rien. npm audit : 3 alertes modérées (minimatch, dans l'outillage d'Expo) ; la correction proposée redescendrait à Expo 52, non appliquée.

## Résultats
Livrés : app/ (App.js, app.config.js, src/logique, src/plateforme, src/ui, src/ecrans, public/, assets/, outils/rendre-icones.mjs, test/), export web dans app/dist/ (ignoré par git).
Construire le web, depuis la racine : `npm run construire:web`. Tests : `npm test` (serveur et application).
Android et iOS : `EXPO_PUBLIC_API_URL=https://…` (sans barre finale) à chaque construction, Gradle et Xcode compris. Contrôle des autorisations et de l'adresse dans le fichier construit à faire au lot 7.
Identifiant provisoire : com.example.paniersdelysande (app/app.config.js). Nom « Paniers Lysande », versionCode 1, buildNumber 1.
Android : allowBackup false ; autorisations des bibliothèques bloquées (liste dans app.config.js). Attendues dans l'APK, non lues : INTERNET, POST_NOTIFICATIONS, RECEIVE_BOOT_COMPLETED, et peut-être WAKE_LOCK et ACCESS_NETWORK_STATE (laissées : la bibliothèque de notifications pourrait s'en servir). USE_BIOMETRIC et USE_FINGERPRINT, ajoutées par expo-secure-store et vues dans l’APK, sont retirées (D19) ; à relire après reconstruction.
iOS : pas de droit push (aps-environment retiré), pas de texte Face ID, connexions en clair refusées.
Secret d'annulation : trousseau du système sur mobile (cet appareil seul), localStorage sur le web. Ni prénom ni téléphone gardés.

Écarts au brief et ajouts :
- Bouton « Commander avec obligation de paiement » ; après la limite, « Commander pour le 15 avec obligation de paiement » (textes/a-valider.md).
- Avant le bouton : total « TTC », date, lieu, « Pas de droit de rétractation : produits frais », lien vers les conditions. Pied : un troisième lien, « Conditions de commande ».
- Sur le web, les liens légaux ouvrent un nouvel onglet (la saisie reste).
- Après un envoi sans réponse, le formulaire reste ouvert même si la semaine est complète, pour retrouver la commande avec la même clé.
- Choix sans source : clé d'envoi abandonnée si elle vise un vendredi vieux de plus d'une semaine ; iPad non visé (supportsTablet false) ; orientation libre ; au premier lancement iOS, le trousseau d'une installation précédente est effacé.
- Textes ajoutés, à relire : « La commande n’a pas été enregistrée. Rechargez l’application puis réessayez. », « La commande n’a pas pu partir. Réessayez. », « Le rappel n’a pas pu être programmé. Votre commande reste enregistrée. », « Cette version de l’application n’est reliée à aucun serveur… », boutons « Actualiser » (complet) et « Réessayer » (hors réseau).

## Preuves
- npm test : 55 joués, 55 réussis (essais de bout en bout du testeur compris). Un premier passage, pendant que server/ était modifié par son auteur, avait 1 échec non identifié. Depuis une copie sans node_modules ni dist : `npm run construire:web` puis `npm test` réussis (avant une simplification de parcours.mjs, retestée ensuite par les tests et les essais).
- expo export --platform web : réussi. expo export --platform android : réussi (Hermes 1,8 Mo), adresse d'essai retrouvée dans le paquet. Paquet d'essai hors projet.
- Chrome, serveur réel, base temporaire, sous la CSP de /app/ (aucune violation relevée) : erreurs de saisie et focus, plafond de 4, plaque, réponse perdue puis même clé (une seule commande), confirmation, Ma commande, hors réseau, fenêtre d'annulation (focus « La garder », Échap), échec puis réussite d'annulation, rechargement de /app/ma-commande, un seul hôte contacté. .fondateur/preuves/app-parcours.txt et captures app-390-*.
- Horloge choisie : limite passée pendant la saisie (R3), PAS_ASSEZ, limite par numéro, complet, échec de chargement, à 320 px sans débordement. TROP_DE_TENTATIVES est simulé dans le navigateur ; TROP_DE_PANIERS est provoqué sur le serveur réel (plafond abaissé à 4, app-plafond.txt). Autres cas : .fondateur/preuves/app-limites.txt.
- controle_web.mjs sur /app/ et /app/ma-commande (320, 390, 768, 1440, zoom 200 %) : 0 défaut ; axe-core absent. .fondateur/preuves/controle-web-*.
- expo config --type introspect : allowBackup false, retraits d'autorisations présents, entitlements vides.
Non vérifié : tout le code propre à Android et iOS n'a jamais été exécuté (trousseau, rappel et demande d'autorisation, clavier et marges de sécurité, bouton retour, fenêtre, lecteur d'écran) ; APK, AAB, prebuild ; lecteur d'écran sur le web ; annulation après la limite et commande annulée par la maraîchère vues seulement par les tests de logique ; clic réel sur les liens légaux ; http://adresse-IP.

## Dépendances
Les trois pages légales du lot 6 répondent 200 sur le serveur. Attend : adresse https du serveur, identifiant définitif, numéro de la maraîchère. Attendent ce lot : testeur, auditeur-telephone, lot 7.

## Corrections
D4 (reçu de securite) : message dédié pour le refus TROP_DE_PANIERS, qui invite à appeler la maraîchère. Rejeu de securite : réussi (lecture du code et de app/dist ; tests et essai non exécutés par lui).

D7 à D10 (reçus de auditeur-telephone) : annonces au lecteur d'écran en natif, fenêtre qui défile (portrait et paysage), marges latérales, focus après la date dépassée. À rejouer par lui ; la part native n'est pas essayée sur appareil.
D14, D15 (reçus de testeur, validés par lui) : une clé qui rend une autre commande que la saisie n'affiche plus « C'est noté » ; la clé est relue à chaque envoi (deux onglets).  Texte ajouté, à relire : « Un envoi précédent avait bien été enregistré… ».
D18 (reçu de testeur) : le message d’un envoi précédent reste visible en semaine complète, sans inviter à retoucher le bouton. À rejouer par lui.
D20 (reçu de verificateur) : une commande annulée n’affiche plus de montant à payer. APK et AAB à reconstruire par le lot 7.

## Questions
aucune

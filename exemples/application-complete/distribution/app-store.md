# Dossier App Store (non soumis)

**Aucune application iPhone n'existe encore.** Le projet Xcode est généré (`ios-projet-genere.tar.gz`), rien n'a été compilé : il faut un Mac avec Xcode 26 au moins, ou un service de construction qui compile sur des Mac.

## Lu dans le projet généré

- identifiant `com.example.paniersdelysande` (provisoire), version 1.0.0, build 1 ;
- iPhone seulement, iOS 16.4 au moins ; portrait et paysage ;
- droits (entitlements) vides : pas de notification envoyée par serveur ;
- connexions en clair refusées ; aucun texte d'autorisation (caméra, Face ID, position) ;
- icône 1 024 × 1 024 sans transparence ;
- **absents, à régler au premier passage sur Mac** : `PrivacyInfo.xcprivacy` au niveau de l'application (vérifier après `pod install` et dans le rapport de confidentialité de Xcode, avec les raisons d'API) ; réponse sur le chiffrement (`ITSAppUsesNonExemptEncryption`), sinon la question est posée à chaque envoi.

## Fiche (propositions à valider)

| Champ | Valeur | Longueur / limite |
|---|---|---|
| Nom | Les Paniers de Lysande (disponibilité non vérifiée) | 22 / 30 |
| Sous-titre | Légumes à retirer le vendredi | 29 / 30 |
| Texte promotionnel | 40 paniers par semaine, petits ou grands. Commandez avant mercredi 20 h, payez sur place vendredi. | 98 / 170 |
| Mots-clés | panier,légumes,saison,maraîcher,ferme,retrait,local,commande,Saint-Aubry | 74 octets / 100 |
| Description | celle de `google-play.md` | < 4 000 |
| Catégorie | Alimentation et boissons (proposée) | |
| URL d'assistance | https://[à compléter : domaine]/aide.html (coordonnées réelles à y écrire) | |
| Politique de confidentialité | https://[à compléter : domaine]/confidentialite.html | |
| Droits d'auteur | [à compléter : nom légal] | |

## Captures

`captures/iphone-1206x2622/` (taille moyenne, demandée) et `captures/iphone-1320x2868/` (grande), 4 chacune, sans transparence. Ce sont des vues de la **version web** à la taille d'un iPhone, sans barre d'état : des maquettes d'attente. Les remplacer par des captures de l'application sur iPhone ou simulateur avant l'envoi (règle 2.3.3).

## Confidentialité et déclarations proposées

| Question | Réponse |
|---|---|
| Suivi (tracking) | Non |
| Données liées à la personne | Nom, Numéro de téléphone, Historique des achats |
| Finalité | Fonctionnement de l'application |
| Adresse IP, journaux d'hébergeur | à trancher |
| Âge | aucun contenu sensible |
| Chiffrement | HTTPS du système seulement, exemption probable (à vérifier) |
| Dispositif médical | non |
| Connexion, compte de démonstration | sans objet |
| Professionnel (UE) | oui, à déclarer : adresse ou boîte postale, téléphone, e-mail publics |

**Notes d'examen (proposition, en anglais)**

> No account is needed. Payment for physical vegetable boxes is made in person at pickup (guideline 3.1.3(e)). The optional Friday reminder is a local notification. A test order takes one of the 40 weekly boxes: please cancel it under "Ma commande".

## Risques d'examen

- **4.2 (utilité minimale)** : application très simple ; le rappel et la lecture hors ligne aident sans garantir l'acceptation.
- **4.2.6** : si l'application est jugée issue d'un générateur, c'est l'entreprise qui doit la soumettre elle-même.
- Apple inscrit un entrepreneur individuel comme personne : son **nom légal** s'affiche.

## Gestes, dans l'ordre

1. Ouvrir le compte Apple Developer : 99 US$ par an (société : D-U-N-S et site public).
2. Mettre le web en ligne, fixer l'identifiant définitif.
3. Construire, au choix :
   - **Mac** : `npm ci --prefix app`, puis dans `app/` `export EXPO_PUBLIC_API_URL=https://[domaine]`, `npx --no -- expo prebuild --platform ios --clean`, `cd ios && pod install`, ouvrir le `.xcworkspace`, donner la même adresse à la construction, signer avec son équipe, archiver.
   - **Sans Mac** : un service de construction (par exemple EAS Build d'Expo). Il faut un compte chez lui et le compte Apple ; `eas.json` n'est pas écrit ; les certificats sont créés par vous ; les tarifs n'ont pas été relevés.
4. Essayer par TestFlight sur un vrai iPhone (commande, annulation, rappel, réinstallation).
5. Remplir la fiche, l'âge (deux questions supplémentaires annoncées au 12/01/2027, relevé du 28/12/2026), soumettre.

## Retour arrière

Pas de retour à la version précédente sur les téléphones déjà à jour. On peut retirer l'application de la vente, arrêter une diffusion progressive, ou envoyer un correctif. Garder le serveur compatible. Non essayé.

## Exigences relues le 31/12/2026

- [Tailles de captures](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications) : page ouverte ; 1206 × 2622 et 1320 × 2868 acceptées, 1 à 10 par taille. Captures iPhone Duo demandées à partir d'avril 2027 pour les applications construites avec le SDK iOS 27.1.
- [Exigences à venir](https://developer.apple.com/news/upcoming-requirements/) : page ouverte ; Xcode 26 et SDK iOS 26 au moins.
- Limites de texte, coût du compte, commission : relevé Fondateur du 28/12/2026, non rouvert.

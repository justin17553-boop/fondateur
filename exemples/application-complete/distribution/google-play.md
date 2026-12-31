# Dossier Google Play (non soumis)

Les textes de fiche sont des **propositions à valider** par la maraîchère. Les déclarations engagent l'éditeur.

## Fiche

| Champ | Valeur | Longueur / limite |
|---|---|---|
| Nom | Les Paniers de Lysande | 22 / 30 |
| Description courte | Commandez votre panier de légumes de saison, à retirer le vendredi. | 67 / 80 |
| Catégorie | Alimentation et boissons (proposée) | |
| E-mail, téléphone | [à compléter] (visibles sur la fiche) | |
| Site | https://[à compléter : domaine]/ | |
| Politique de confidentialité | https://[à compléter : domaine]/confidentialite.html | page publique |
| Nom sous l'icône | Paniers Lysande | |

Description complète (moins de 4 000) :

> Les Paniers de Lysande, à Saint-Aubry-les-Prés : des paniers de légumes de saison à retirer le vendredi.
>
> - Petit panier 14 €, grand panier 22 €, payés sur place au retrait.
> - Retrait à la ferme de 16 h à 19 h, ou au café Le Zinc Vert de 17 h à 20 h.
> - 40 paniers par semaine au plus, 4 par numéro de téléphone.
> - Commande et annulation jusqu'au mercredi 20 h.
> - Aucun compte à créer : un prénom et un téléphone, effacés le samedi qui suit le retrait.
> - Votre commande reste lisible sans réseau, et un rappel peut vous prévenir le vendredi à 14 h.

La dernière ligne décrit des fonctions natives jamais essayées : la garder seulement après l'essai sur téléphone.

## Visuels (`captures/`)

| Fichier | Taille | Rôle |
|---|---|---|
| `icone-google-play-512.png` | 512 × 512, PNG avec canal alpha, carré plein | icône |
| `visuel-google-play-1024x500.png` | 1 024 × 500, sans alpha | image de présentation |
| `google-play/1` à `4` | 1 080 × 2 160 | téléphone |

Les captures viennent de la **version web** (même code, données fictives, date simulée au 4 janvier 2027), pas de l'APK : à refaire sur un téléphone avant l'envoi. Le bouton du rappel n'y figure pas. À partir d'avril 2027, des captures pour écran pliable sont annoncées (relevé du 28/12/2026, non rouvert).

## Déclarations proposées (à partir de `textes/a-valider.md` §4)

| Question | Réponse | Justification |
|---|---|---|
| Collecte | Oui : Nom, Numéro de téléphone, Historique des achats | envoyés au serveur à la commande |
| Obligatoire, éphémère | obligatoire, non éphémère | enregistrés en base |
| Finalités | fonctionnement ; téléphone : aussi prévention des abus | limite de 4 par numéro |
| Partage | Non | hébergeur sous-traitant (à confirmer une fois choisi) |
| Chiffrement en transit | Oui, **seulement si** le serveur est en https | |
| Suppression | Oui : annulation dans l'application, ou appel | pas de compte |
| Compte | aucun | |
| Publicité, identifiant publicitaire | Non | aucune autorisation `AD_ID` dans les fichiers |
| Identifiants d'appareil | Non, **à confirmer** (voir ci-dessous) | |
| Adresse IP | **à trancher** par un professionnel | gardée jusqu'à 8 jours en mémoire |
| Public cible | 18 ans et plus (choix proposé) | |
| Santé, finance | Aucune | |
| Accès de test | pas de connexion | |
| Classification du contenu | questionnaire : aucun contenu sensible | à remplir dans la console |
| Professionnel (UE) | oui : nom, adresse, téléphone affichés | |

**Bibliothèques Google embarquées.** La bibliothèque de notifications apporte dans l'APK et l'AAB `firebase-messaging` 25.0.1, `firebase-installations` 18.0.0, `datatransport` et `installreferrer` 2.2, avec leurs composants dans le manifeste. Le projet n'a pas de fichier de configuration Firebase et l'application n'envoie pas de notification par serveur : on s'attend à ce que rien ne parte, mais **je ne l'ai pas observé**. Avant de répondre « Non », observer le trafic de l'application sur un téléphone, et relire les consignes de ces SDK.

## Autorisations (lues dans les fichiers)

| Autorisation | Pourquoi |
|---|---|
| `INTERNET` | joindre le serveur |
| `POST_NOTIFICATIONS` | rappel du vendredi, demandée au toucher du bouton |
| `RECEIVE_BOOT_COMPLETED` | garder le rappel après redémarrage |
| `WAKE_LOCK`, `ACCESS_NETWORK_STATE` | ajoutées par la bibliothèque de notifications |
| `…DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` | protection interne AndroidX |

## Gestes, dans l'ordre

1. Choisir personne ou société **avant de payer** (société : numéro D-U-N-S, jusqu'à 28 jours). Ouvrir le compte : 25 US$ une fois.
2. Mettre le web en ligne (`web.md`) : la fiche a besoin de l'adresse et de la politique.
3. Choisir l'identifiant définitif (il ne se change plus ; `com.example` est refusé) dans `app/app.config.js`.
4. Créer la clé d'importation, la garder et la sauvegarder, hors du projet. Ne la donner à personne.
5. Reconstruire depuis une copie neuve, avec JDK 17 et le SDK Android :
   ```sh
   npm ci --prefix app && cd app
   export EXPO_PUBLIC_API_URL=https://[domaine]
   npx --no -- expo prebuild --platform android --clean
   cd android && ./gradlew assembleRelease bundleRelease
   ```
   Puis signer l'AAB avec votre clé (il sort signé avec la clé d'essai) :
   ```sh
   F=app/build/outputs/bundle/release/app-release.aab
   zip -d "$F" 'META-INF/*.SF' 'META-INF/*.RSA' 'META-INF/MANIFEST.MF'
   jarsigner -keystore /chemin/hors/projet/importation.jks -sigalg SHA256withRSA -digestalg SHA-256 "$F" <alias>
   keytool -printcert -jarfile "$F"   # le nom affiché doit être le vôtre, pas « Android Debug »
   ```
6. Essayer sur un vrai téléphone : commander, annuler, rappel, mode avion, bouton retour, liens légaux.
7. Créer l'application dans la console, accepter la signature par Google, envoyer en test interne.
8. Compte personnel créé après le 13/11/2023 : test fermé avec **12 testeurs inscrits 14 jours d'affilée** avant de pouvoir demander la production ([aide Google](https://support.google.com/googleplay/android-developer/answer/14151465), extrait lu le 31/12/2026).
9. Remplir fiche et déclarations, demander la production.

## Retour arrière

Une version installée ne se rappelle pas. On peut suspendre la diffusion progressive ou dépublier (les installations restent), puis envoyer une version corrigée avec un `versionCode` plus grand. Le serveur doit donc rester compatible avec les versions déjà installées. Non essayé.

## Exigences relues

- API 36 au moins depuis le 31/08/2026 : [page ouverte](https://developer.android.com/google/play/requirements/target-sdk) le 31/12/2026. Fichiers : 36.
- Captures 2 à 8, côtés de 320 à 3 840 px, rapport 2,3 au plus ; image 1 024 × 500 sans alpha : [aide](https://support.google.com/googleplay/android-developer/answer/9866151), extrait du 31/12/2026 (page refusée par le proxy).
- Limites de texte (30, 80, 4 000), taille d'icône, AAB, coût du compte : reprises du relevé Fondateur du 28/12/2026, non rouvertes.

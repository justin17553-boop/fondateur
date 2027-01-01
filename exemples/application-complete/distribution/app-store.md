# App Store : fiche et déclarations (préparées le 01/01/2027, rien n'est déposé)

Réponses proposées, à valider par la personne dans App Store Connect. Sans Mac : projet iOS généré, **aucune application iPhone construite ni essayée**.

## Identité

- Identifiant : `fr.lespaniersdelysande.app` ; version 1.0.0, numéro 1 ; iPhone seul (pas d'iPad visé) ; iOS 16.4 au moins
- Catégorie : Cuisine et boissons. Prix : gratuit. Langue : français
- URL de confidentialité : [à compléter : adresse publique]/confidentialite.html
- URL d'assistance : [à compléter : adresse publique]/assistance.html (avec de vraies coordonnées, règle 1.5)
- Copyright : [à compléter : année et nom légal]

## Fiche

### nom
<!-- champ:as-nom:30 -->
Les Paniers de Lysande
<!-- fin -->

### sous-titre
<!-- champ:as-soustitre:30 -->
Légumes de saison, le vendredi
<!-- fin -->

### texte promotionnel
<!-- champ:as-promo:170 -->
Réservez jusqu'au mercredi 20 h, retirez le vendredi à la ferme ou au café Le Zinc Vert, payez sur place.
<!-- fin -->

### mots-clés (100 octets au plus)
<!-- champ:as-motscles:100o -->
légumes,maraîchage,ferme,local,circuit court,commande,retrait,producteur,primeur
<!-- fin -->

« bio » n’est pas retenu : rien dans `activite.md` ne dit que la production est certifiée.

### description
<!-- champ:as-description:4000 -->
Des légumes de saison, préparés par une maraîchère à Saint-Aubry-les-Prés.

Réservez en quelques gestes, retirez le vendredi, payez sur place.

Les paniers
• Petit panier : 14 €
• Grand panier : 22 €
40 paniers par semaine au plus, 5 au plus par numéro de téléphone et par vendredi.

Où retirer
• À la ferme, le vendredi de 16 h à 19 h
• Au café Le Zinc Vert, le vendredi de 17 h à 20 h

Quand commander
Jusqu'au mercredi 20 h pour le vendredi de la même semaine ; ensuite, pour le vendredi suivant. L'annulation est possible jusqu'à la même limite, depuis le téléphone qui a passé la commande.

Vos données
Aucun compte, aucune publicité, aucun traceur. Un prénom et un téléphone suffisent ; ils sont effacés dès l'annulation, sinon 30 jours après le retrait.

Une connexion à Internet est nécessaire. Aucun paiement ne se fait dans l'application.
<!-- fin -->

## Notes pour l'examen (en anglais, à coller)

```
No account or login is needed. The app lets customers of a single vegetable farm reserve a weekly produce box, picked up on Friday and paid in person (physical goods, no in-app purchase).
To test: choose a quantity and a pickup place, enter a first name and a French phone number (e.g. 06 00 00 00 00), confirm; then open "Ma commande" to review and cancel it.
Orders close Wednesday 20:00 (Europe/Paris). Server: [à compléter: URL], it is live during review.
Contact: [à compléter: name, email, phone].
```

## Captures (dans `captures/`)

`iphone-6.3-*.png` (1206 x 2622) et `iphone-6.9-*.png` (1320 x 2868), 5 chacune, PNG sans transparence. Tailles vérifiées le 01/01/2027 sur [la page d'Apple](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications).
Elles viennent de la **version web** de la même application : la règle 2.3.3 demande l'application en usage, donc les refaire sur un iPhone ou le simulateur dès qu'un Mac ou un service de construction est disponible. À partir d'avril 2027, captures iPhone Duo demandées pour une application construite avec le SDK iOS 27.1 ou plus.
L'icône (1024 px, sans transparence) part avec l'application (`app/assets/icone.png`).

## Confidentialité de l'app

Source : `carte-des-donnees.md` §3.

| Question | Réponse proposée |
|---|---|
| Collecte de données | Oui |
| Coordonnées > Nom | fonctionnement de l'app ; liée à l'identité : oui ; suivi : non |
| Coordonnées > Numéro de téléphone | idem |
| Achats > Historique des achats | idem |
| Identifiants, position, diagnostics, données d'utilisation | Non |
| Suivi (ATT) | Non |

## Autres déclarations

| Sujet | Réponse proposée |
|---|---|
| Classification d'âge | « aucun » ou « non » partout (violence, sexe, drogues, jeux, contenu d'utilisateurs, messagerie, web libre) ; position partagée : non ; rencontres : non (deux questions exigées à partir du 12/01/2027, relevé du 28/12/2026) |
| Chiffrement à l'export | pas de chiffrement non exempté (HTTPS et trousseau du système) ; `ITSAppUsesNonExemptEncryption` = false, lu dans `Info.plist` |
| Dispositif médical | Non |
| Statut de professionnel (DSA) | Oui, professionnel ; sans réponse, retrait des boutiques de l'Union européenne ([source](https://developer.apple.com/news/upcoming-requirements/)) |
| Compte de démonstration | sans objet |
| Autorisations iOS | aucune demande à l'utilisateur (aucune chaîne `NS…UsageDescription` dans `Info.plist`) |
| Fichier de confidentialité (`PrivacyInfo.xcprivacy`) | absent du projet généré ; les bibliothèques en fournissent, React Native les rassemble à `pod install`. **À vérifier sur Mac** ; s'il manque des raisons d'API, le développeur les ajoute dans `app.json` (`ios.privacyManifests`) |

## Risques à l'examen

- **4.2, fonction minimale** : application simple, au service d'un seul producteur. Dire dans les notes ce qu'elle apporte ; refus possible.
- **2.1** : serveur en marche et aucun « à compléter » visible (le site et les pages liées en contiennent encore).
- **4.2.6** : la personne qui exerce l'activité soumet elle-même.

## Construire (sur un Mac avec Xcode 26 au moins, ou un service de construction sur Mac)

```sh
npm ci
export EXPO_PUBLIC_API_URL=https://[à compléter : adresse du serveur]
npx --no -- expo prebuild --platform ios      # installe aussi les dépendances CocoaPods
open ios/*.xcworkspace                         # équipe de signature, puis Product > Archive, envoi vers TestFlight
```

À partir d'avril 2027 : SDK iOS 27 exigé (relevé du 28/12/2026, à rouvrir).

# État de la mise en ligne (01/01/2027)

**Rien n'est publié, rien n'est envoyé. Aucun canal n'est « prêt à soumettre ».**

| Canal | Construit | Testé | Prêt à soumettre | Publié | Ce qui manque | Qui, quel geste |
|---|---|---|---|---|---|---|
| Web (site, application, gestion, API) | oui | oui, en local (Chromium) | non | non | hébergeur, adresse HTTPS, « à compléter » des pages | vous : choisir et payer l'hébergement, donner les textes |
| Android, APK d'essai | oui | **non : jamais installé ni lancé** | sans objet | non | vraie adresse, essai sur un téléphone | vous : essayer après reconstruction |
| Google Play (AAB) | oui, clé **jetable** | non | non | non | compte, vraie clé, vraie adresse, déclarations validées, testeurs | vous, voir ci-dessous |
| App Store | non (projet iOS généré, paquet JavaScript exporté) | non | non | non | Mac ou service de construction, compte, signature, essai iPhone | vous |

**Les APK et AAB visent `https://paniers.example.invalid` : ils ne joignent aucun serveur** (ni commande, ni pages Confidentialité, Assistance, Mentions). Ils sont à reconstruire avec la vraie adresse : `google-play.md`, « Reconstruire ».

L'activité de `activite.md` est déclarée fictive : ne rien publier avec des faits, un lieu ou un nom inventés.

## Fichiers (`constructions/`, ignorés par git)

| Fichier | Octets | SHA-256 |
|---|---|---|
| `paniers-essai.apk` (clé d'essai Android Debug) | 67 517 665 | `b65cc172d64d4f8a3d70e987901259ec6394ea197b4d8c454c8292d9aa894f19` |
| `paniers-cle-jetable.aab` (clé JETABLE, refusable, **ne pas envoyer**) | 45 719 851 | `8425696d0afe5b0f6d0b959f01756a94e4ba984b09fa9fdfc3f51f0ef579346a` |
| `paniers-web.tar.gz` | 208 845 | `abf205ae87cd18f7067992c6f12afe4a9bcf003793e1f1ba0244f044bccbbc8e` |
| `projet-ios.tar.gz` (dossier `ios/` seul, pour lecture ; à régénérer sur Mac) | 53 486 | `bed50be4b13555200e02fc5c7cd17db0196094131a24cbbcdb0f093e43ffdd27` |

`construction-android.log` : journal de la construction réussie.

Sources (`app/`, `server/`, `site/`) : `e07484a6d57e2ae125c85cf78a3ba2be4d9fa432f21a360809954d8503c80ddf`. `app/` seul, à la construction et après : `3a8aeb55cbae559b651be86362a55b344d2f141dfdc78b95e8610545e69bbd33`.

```sh
find app server site -type f -not -path 'app/node_modules/*' -not -path 'app/dist/*' -not -path 'app/.expo/*' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
# « app » seul à la place de « app server site » pour la seconde empreinte
```

## Preuves

- Lu dans l'APK et dans l'AAB : `fr.lespaniersdelysande.app`, 1.0.0 (1), API minimale 24, ciblée 36 ; autorisations `INTERNET` et `…DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (interne AndroidX) ; adresse `.invalid` dans le paquet JavaScript. `allowBackup=false` (APK).
- APK : quatre architectures ; 34 bibliothèques 64 bits alignées sur 16 Ko, `zipalign -P 16` réussi.
- Web : archive identique aux sources ; décompressée et lancée : pages 200, `.env` et serveur 404, commande 201, sauvegarde puis restauration relue. Parcours commande, « Ma commande » et dialogue d'annulation joué pour les captures.
- Tests au moment du dossier : serveur 48/48, application 8/8, calendrier et parcours web 9/9. Défauts D1 à D11 recontrôlés.
- iOS : `expo prebuild` et `expo export --platform ios` sans erreur.
- Fiches : longueurs mesurées, aucune limite dépassée ; captures aux tailles de `google-play.md` et `app-store.md`.

## Accès et informations manquants

Nom légal, statut, adresse, courriel, téléphone, immatriculation, TVA ; adresses de la ferme et du café ; médiateur ; hébergeur ; adresse web (domaine) ; comptes Google Play et Apple ; clé d'importation ; Mac ou service de construction ; un téléphone Android et un iPhone ; contenu des paniers, moyens de paiement, panier non retiré (détail : `carte-des-donnees.md` §6).

## Vos gestes, dans l'ordre

1. Choisir le statut qui publie (personne ou société) : le nom affiché en dépend. En entreprise individuelle, Apple affiche votre nom légal. Société : numéro D-U-N-S, gratuit, jusqu'à 28 jours.
2. Réunir les informations ci-dessus, faire valider les textes par un professionnel, les reporter dans `site/`.
3. Réserver le domaine, choisir l'hébergement (`hebergement.md`).
4. **Accord de mise en ligne du web**, puis envoi de l'archive refaite avec les textes complétés ; vérifier à l'adresse publique.
5. Essayer sur un vrai téléphone le site et l'application web.
6. Ouvrir le compte Google Play (25 US$ une fois, [FAQ](https://developer.android.com/developer-verification/guides/faq), lu le 01/01/2027) et Apple (99 US$ par an, [inscription](https://developer.apple.com/programs/enroll/), lu le 01/01/2027). Accepter vous-même leurs conditions ; déclarer le statut de professionnel.
7. Créer la clé d'importation Android et la sauvegarder (commande dans `google-play.md`).
8. Reconstruire avec la vraie adresse, installer l'APK sur un téléphone : commander, fermer, rouvrir, annuler, couper le réseau, ouvrir Confidentialité, lecteur d'écran TalkBack.
9. Google : fiche et déclarations, test interne, puis test fermé. Compte personnel récent : 12 testeurs pendant 14 jours d'affilée ([règle](https://support.google.com/googleplay/android-developer/answer/14151465), relevée le 28/12/2026, **non rouverte** : accès refusé) ; ensuite demander la production.
10. Apple : construire sur Mac (Xcode 26 au moins), TestFlight sur iPhone, refaire les captures, remplir la fiche, soumettre.
11. Répondre à l'examen (on prépare la réponse avec le message exact).
12. Après publication : le site dit encore « Google Play et App Store : pas encore disponible » (`site/index.html`), à changer par le développeur.

## Retour arrière

Web : `hebergement.md`. Magasins : une version installée ne se rappelle pas ; on arrête le déploiement progressif ou on retire l'application, puis on envoie une version corrigée avec un code de version plus grand. L'identifiant `fr.lespaniersdelysande.app` est définitif après le premier envoi.

## Exigences relevées

Ouvertes le 01/01/2027 : [API ciblée 36](https://developer.android.com/google/play/requirements/target-sdk) ; [pages de 16 Ko, 01/02/2027](https://developer.android.com/guide/practices/page-sizes) ; [captures iPhone](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) ; [nom et sous-titre](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information) ; [limites de la fiche Apple](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information) ; [SDK iOS 26](https://developer.apple.com/news/upcoming-requirements/) ; [règles d'examen 1.5, 2.3, 4.2, 5.1.1](https://developer.apple.com/app-store/review/guidelines/).
Non vérifiées aujourd'hui (aide Play refusée) : limites et visuels de la fiche Google, libellés des déclarations, règle des testeurs.

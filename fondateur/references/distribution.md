# Distribution : web, Google Play, App Store

But : amener une application ou un site jusqu'au bord de la publication, avec un dossier complet, et dire exactement où il en est. La publication elle-même appartient à l'utilisateur.

`*` dans ce fichier : règle lue seulement dans un extrait de la page officielle. Rouvre la page avant de t'y fier.

## 1. Trois états, jamais confondus

| État | Ce qu'il faut pour l'écrire | Preuve |
|---|---|---|
| **Construit et testé** | le fichier existe et le parcours principal a été joué dessus | commande, fichier, taille, capture ou journal de l'essai |
| **Prêt à soumettre** | le bon format, signé avec la clé de publication, plus la fiche, les visuels et les déclarations complets | le même fichier, la liste cochée, rien « à compléter » |
| **Publié** | l'utilisateur a donné son accord et l'application répond à son adresse ou sur le magasin | adresse ouverte dans cette session |

Tiens `distribution/etat.md` à jour, une ligne par canal, et reprends ce tableau à la livraison :

`| Canal | Construit | Testé | Prêt à soumettre | Publié | Ce qui manque | Qui, quel geste |`

Un export de code n'est pas une application installable. Une application signée avec une clé d'essai n'est pas prête à soumettre. Un envoi en test (TestFlight, test interne) n'est pas une publication.

## 2. Choisir la voie

Reprends la pile du projet s'il en a une. Sinon :

| Besoin | Voie | À savoir |
|---|---|---|
| Un site, une application dans le navigateur | web seul, installable depuis le navigateur | aucune commission, aucun examen ; pas de présence dans les magasins |
| La même application sur le web, Android et iPhone | un seul code multiplateforme (Expo et React Native, ou Flutter) | choix par défaut d'une petite équipe |
| Une application web existante à mettre dans les magasins | emballage (Capacitor) avec de vraies fonctions propres au téléphone | un site simplement emballé est refusé par Apple (règle 4.2) ; Google refuse une application sans fonction propre * |
| Fonction matérielle poussée, un seul système | natif (Kotlin ou Swift) | iPhone : `modules/write-swift.md` |

Le site qui présente l'activité et l'application sont **deux livrables** : le site s'ouvre sans compte et renvoie vers l'application. Les données partagées passent par une API au contrat écrit (`api-automatisation.md`).

## 3. Construire

| Fichier | Commande type (Expo) | S'installe | Accepté par le magasin |
|---|---|---|---|
| Version web | `expo export --platform web` | non, se met en ligne | sans objet |
| APK d'essai | `expo prebuild --platform android`, puis `./gradlew assembleRelease` dans `android/`, avec un JDK 17 : signé par la clé d'essai du projet, il marche seul. `assembleDebug`, lui, attend le serveur de développement | oui, sur Android | non |
| AAB signé | `./gradlew bundleRelease` avec la clé d'importation | non | oui, Google Play |
| Archive iOS | Xcode sur un Mac, ou service de construction en ligne | par TestFlight ou profil d'essai | oui, App Store |

Lance `expo` par `npx --no -- expo …` : il prend le paquet du projet et n'installe rien. Garde les deux tirets : sans eux, une option placée juste après la commande est lue par `npx`, et `npx --no` suivi directement de `tsc -b` finit avec le code 0 sans rien contrôler.

Pièges relevés dans la documentation et en construisant :

- Export web : `web.output: "server"` demande un serveur. Pour un hébergement simple, choisis `static`.
- Le projet Android créé par Expo signe **aussi la version finale avec la clé d'essai**. Une clé propre est nécessaire avant de parler de « prêt à soumettre ».
- `prebuild --clean` efface les retouches faites à la main dans `android/` et `ios/`.
- **Versions natives.** La navigation d'Expo (`expo-router`) amène `react-native-reanimated`, `react-native-worklets` et `react-native-gesture-handler` sans que `package.json` les nomme, parfois trop récents : la version web marche, la construction Android échoue au bout de plusieurs minutes. Avant de construire, lance dans le dossier de l'application :
  ```bash
  node -e 'const s=require("semver"),a=require("expo/bundledNativeModules.json");for(const n in a)try{const v=require("./node_modules/"+n+"/package.json").version;s.satisfies(v,a[n])||console.log(n,v,"au lieu de",a[n])}catch{}'
  ```
  Installe la version prévue pour chaque ligne affichée (`npm install --save-exact`), puis rejoue les tests. Rien d'affiché : les versions vont ensemble.
- Une première construction Android dure dix minutes ou plus et prend plusieurs gigaoctets. Lance-la en arrière-plan avec un journal, attends sa fin par des appels courts (`timeout 110 sh -c 'until grep -q "^BUILD " journal; do sleep 2; done'`), une seule architecture pour essayer (`-PreactNativeArchitectures=arm64-v8a`, ou `x86_64` pour un téléphone virtuel), toutes pour livrer. **Construis à la fin, une seule fois** : écrans et tests contrôlés d'abord sur la version web, corrections recontrôlées, puis l'APK et l'AAB, essayés à leur tour. Une construction d'avant une retouche est à refaire. Une seule copie de travail à la fois : range l'APK, l'AAB et le journal, puis efface la copie que tu as créée avant d'en faire une autre.
- **« 429 Too Many Requests » pendant la construction** : le dépôt public des paquets, Maven Central, limite cette machine ; c'est fréquent dans le cloud. Pas de boucle d'attente : deux essais, puis son [miroir hébergé par Google](https://storage-download.googleapis.com/maven-central/index.html), dans un fichier à toi hors du projet, donné à la commande : `./gradlew --init-script <dossier>/miroir.gradle assembleRelease`.
  ```groovy
  def M = "https://maven-central.storage-download.googleapis.com/maven2/"
  def central = { r -> r.all { d -> if (d instanceof MavenArtifactRepository && d.url.toString() ==~ /https:\/\/repo1?\.maven(\.apache)?\.org\/maven2\/?/) { d.setUrl(M) } } }
  beforeSettings { s ->
    def r = s.pluginManagement.repositories
    central(r); r.maven { d -> d.setUrl(M) }; r.gradlePluginPortal()
  }
  settingsEvaluated { s -> central(s.dependencyResolutionManagement.repositories) }
  allprojects { p -> central(p.buildscript.repositories); central(p.repositories) }
  ```
  Toujours refusé : livre le reste, et range l'APK et l'AAB dans « à construire », avec la commande et la raison.
- L'adresse du serveur se fixe à la construction : une application construite avec l'adresse d'essai ne joindra jamais le vrai serveur. Si elle **seule** a changé, Gradle garde l'ancien paquet JavaScript sans rien dire : repars d'une copie neuve, ou relance sa tâche avec `--rerun`. Puis lis l'adresse dans le fichier : `unzip -p <app.apk> assets/index.android.bundle | grep -aoE "https?://<ton domaine>"`.
- **Les bibliothèques ajoutent leurs propres autorisations.** Un module de notifications en a fait passer une application d'essai de 4 à 24. Seul le fichier construit dit la vérité : lis-les dedans (§ Contrôle), explique chacune dans la fiche, ou retire celles qui ne servent pas (`android.blockedPermissions` avec Expo), puis reconstruis.
- **`expo-camera`** demande aussi le micro sur Android : `microphonePermission: false` et `recordAudioAndroid: false` si on ne filme pas. Sa lecture de codes ne marche dans la version finale réduite (R8) qu'à partir de la 58.0.13 : essaie la lecture sur le fichier final, pas sur la version de développement.
- fastlane envoie sur Google Play en **production** si rien n'est précisé : écris toujours `track: internal` et `release_status: draft`.
- Pour vérifier qu'un AAB se construit, crée une clé **jetable**, hors du projet, et dis-le. La vraie clé d'importation est créée et gardée par l'utilisateur, valable au-delà du 22/10/2033. Perdue ou publiée, elle se remplace par une demande dans la Play Console ; d'ici là, plus aucune mise à jour ne part.

**Un outil manque ?** Fais tout le reste, puis nomme-le.

| Absent | Ce qui se fait quand même | Ce qui reste, et où |
|---|---|---|
| SDK Android (`ANDROID_HOME` vide, pas de `sdkmanager`) | tests, version web jouée à 390 px, projet `android/` généré, configuration relue | APK et AAB : une machine avec le SDK, ou un service de construction |
| Mac avec Xcode | mêmes tests, projet `ios/` généré, textes d'autorisation et fichier de confidentialité écrits | archive et essai iPhone : un Mac, ou un service qui compile sur des Mac (compte du service et abonnement Apple) |
| Téléphone | navigateur en taille mobile, téléphone virtuel si les outils Android sont là | essai réel : liste de gestes prête, `modules/telephone-terrain.md` |
| Compte développeur, clé | dossier complet, fichier non signé ou signé avec la clé jetable | inscription, clé, envoi : l'utilisateur |

**Téléphone Android virtuel.** Il montre ce qu'un navigateur ne montre pas : coins, notifications, retour arrière, mode avion. Sans accélération matérielle (machine sans KVM, conteneur), il reste possible, lentement. Il demande les outils de Google : leur téléchargement et leurs licences attendent l'accord de l'utilisateur. Constaté avec une image `google_atd` (Android 11, x86_64) :

- `emulator -accel off -no-window -gpu swiftshader_indirect` démarre en une dizaine de minutes ;
- les captures sont noires tant que `adb shell setprop debug.hwui.drawing_enabled 1` n'est pas posé **avant** d'ouvrir l'application ;
- pas de clavier à l'écran dans cette image ; `com.android.phone` redémarre en boucle si on le coupe ;
- écris « joué sur un téléphone virtuel, Android 11 », jamais « testé sur téléphone ».

## 4. Le dossier de magasin

Range dans `distribution/` : `etat.md`, `google-play.md`, `app-store.md`, `captures/`, et les textes du juriste. Chaque champ est rempli ou porte `[à compléter : …]`.

**Fiches**

| Champ | Google Play | App Store |
|---|---|---|
| Nom | 30 caractères * | 2 à 30 caractères |
| Accroche | description courte, 80 * | sous-titre, 30 ; texte promotionnel, 170 |
| Description | 4 000 * | 4 000 |
| Mots-clés | aucun champ ; 5 étiquettes au plus, prises dans une liste * | 100 octets, un accent en compte deux |
| Icône | 512 × 512 px, PNG, 1 024 Ko au plus, carré plein | rangée dans le projet Xcode, envoyée avec l'application ; 1 024 × 1 024 px d'usage, à vérifier dans la documentation |
| Captures | 2 à 8 par téléphone, côtés de 320 à 3 840 px, rapport de 2,3:1 au plus | 1 à 10 par taille, sans transparence ; iPhone 1206 × 2622 ou 1179 × 2556, et 1320 × 2868 par prudence (la page d'Apple se contredit) ; iPad 2064 × 2752 ou 2048 × 2732 si l'iPad est visé |
| Image de présentation | 1 024 × 500 px * | aucune |
| Adresses | confidentialité : page publique, sans connexion, pas un PDF * | confidentialité, assistance avec de vraies coordonnées |

La politique de confidentialité s'ouvre aussi **depuis l'application**, dans les deux cas. Les captures viennent de **l'application réelle**, avec des données fictives. Compte les caractères par une commande, pas à l'œil.

**Déclarations.** Elles décrivent ce que fait le code, SDK tiers compris, à partir de la carte des données du juriste (`juridique.md` §2). Prépare chaque réponse avec sa justification ; l'utilisateur les valide, il en répond.

- Google Play : sécurité des données (exigée même sans collecte *), classification du contenu, public cible, publicité et identifiant publicitaire *, autorisations sensibles *, santé et finance (à remplir par tous *), accès de test si connexion, statut de professionnel *.
- Types de données de Google Play, à cocher d'après la carte : localisation (approximative, précise) ; personne (nom, e-mail, identifiant, adresse, téléphone, origine, opinions ou religion, orientation, autre) ; finances (paiement, achats, solvabilité, autre) ; santé, forme ; messages (e-mails, SMS, autres) ; photos, vidéos ; sons (voix, musique, autres) ; fichiers ; agenda ; contacts ; activité (gestes, recherches, applications installées, contenus créés, autre) ; navigation web ; performances (plantages, diagnostics, autre) ; identifiants de l'appareil. Ce qui ne quitte jamais le téléphone n'est pas « collecté ».
- App Store : étiquettes de confidentialité, fichier de confidentialité et raisons des API listées, classification d'âge, chiffrement (une déclaration française s'ajoute si l'application embarque son propre algorithme), dispositif médical si elle touche à la santé, statut de professionnel (sans lui, retrait des boutiques de l'Union européenne), compte de démonstration si connexion.
- Les deux : si l'on peut créer un compte, sa suppression se lance **dans l'application**, et aussi en ligne pour Google Play. Une désactivation ne suffit pas.
- Paiement : un bien ou un service physique se paie hors de l'achat intégré ; un contenu numérique suit les règles de chaque magasin, différentes en Europe. Compte la commission avant de fixer un prix (§5).

**Ce que l'examen d'Apple refuse souvent** (numéros des règles du 16/10/2026, à rouvrir)

| Application | À vérifier avant l'envoi |
|---|---|
| toutes | version finale sans texte provisoire, serveur en marche, compte de démonstration (2.1) ; nouveautés décrites précisément dans les notes d'examen (2.3.1) ; captures de l'application en usage (2.3.3) ; aucun autre système ou magasin cité (2.3.10) ; notifications, position ou suivi jamais exigés pour entrer (5.1.2) |
| connexion par Google, Facebook… | une autre option qui se limite au nom et à l'e-mail et permet de masquer l'e-mail (4.8) |
| abonnement, achat intégré | montant réellement facturé le plus visible, durée, renouvellement, conditions et confidentialité cliquables, restauration des achats (3.1.1, 3.1.2) |
| contenu d'utilisateurs, IA générative | filtre, signalement, blocage, contact publié (1.2) ; accord explicite avant d'envoyer des données personnelles à une IA tierce, nommée (5.1.2) |

## 5. Exigences datées

Relevées le 28/12/2026. **Rouvre la page avant d'annoncer une règle** : ces seuils changent chaque année.

| Exigence | Valeur | Source |
|---|---|---|
| Google Play, API ciblée | 36 au moins pour une nouvelle application ou une mise à jour ; 37 annoncée pour août 2027 | developer.android.com/google/play/requirements/target-sdk |
| Google Play, format | AAB, signature gérée par Google obligatoire | developer.android.com/guide/app-bundle |
| Google Play, pages mémoire de 16 Ko | exigées si code natif ; mises à jour bloquées à partir du 01/02/2027 | developer.android.com/guide/practices/page-sizes |
| Google Play, début 2027 | 27/01 : accès aux contacts, à la position précise et au journal d'appels restreint ; 15/02 : seuils de mémoire, et code réduit (outil R8) au-delà de 10 Mo de code | developer.android.com/distribute/play-policies |
| Google Play, avril 2027 | pour publier ou mettre à jour : écran bien rempli sur les téléphones pliables, et 3 captures pliables en plus | developer.android.com/blog/posts/google-play-adaptive-quality-standards |
| Google Play, statut de professionnel | à déclarer avant le 01/02/2027 si le compte existe déjà * ; nom, adresse et téléphone affichés sur la fiche à partir du 01/03/2027 * | support.google.com/googleplay/android-developer/answer/17594752 |
| Google Play, commission en Europe | 10 % sur le premier million US$ par an et sur les abonnements, plus 5 % si Google encaisse | developer.android.com/blog/posts/expanded-billing-choice-and-lower-fees-on-google-play |
| Google Play, compte | 25 US$ une fois ; organisation : numéro D-U-N-S (jusqu'à 28 jours) et site internet vérifié | developer.android.com/developer-verification/guides/faq |
| Google Play, compte personnel créé après le 13/11/2023 * | test fermé avec 12 testeurs, inscrits 14 jours d'affilée *, avant la production ; un vrai téléphone Android est demandé * | support.google.com/googleplay/android-developer/answer/14151465 |
| App Store, compte | 99 US$ par an ; organisation : D-U-N-S et site public | developer.apple.com/programs/enroll |
| App Store, outils | Xcode 26 et SDK 26 au moins ; en avril 2027, SDK 27 et iOS 15 au moins | developer.apple.com/news/upcoming-requirements, developer.apple.com/app-store/submitting |
| App Store, début 2027 | 12/01 : deux questions d'âge à remplir pour toute application (position partagée, rencontres) ; avril : captures pour l'iPhone Duo | developer.apple.com/news/?id=yxkh08us, developer.apple.com/news/?id=kkphp5qo |
| App Store, commission en Europe | achat intégré : 26 %, ou 15 % avec le programme Small Business (jusqu'à 1 million US$ par an) | developer.apple.com/support/communication-and-promotion-of-offers-on-the-app-store-in-the-eu |
| App Store, utilité | plus qu'un site reconditionné (règle 4.2) ; application issue d'un modèle ou d'un générateur : l'entreprise dont c'est le contenu la soumet elle-même (4.2.6) | developer.apple.com/app-store/review/guidelines |

## 6. Mettre le web en ligne

Prépare, essaie en local le dossier **construit** (pas le mode développement), puis arrête-toi : `modules/publication.md` donne la liste, le retour arrière et les paliers. L'hébergeur, le nom de domaine et le premier envoi se décident avec l'utilisateur. Un aperçu public reste une publication.

## 7. Ce que seul l'utilisateur peut faire

Donne-lui cette liste avec les coûts et les délais, dans l'ordre : choisir personne ou société, obtenir un D-U-N-S si société (numéro d'identification gratuit, délivré par Dun & Bradstreet), ouvrir les comptes, créer la clé et la sauvegarder, valider les textes et les déclarations, réunir les testeurs, essayer sur de vrais téléphones, soumettre, répondre à l'examen.

**Le type de compte se choisit avant de payer.** Chez Google, un compte personnel peut devenir un compte d'organisation, jamais l'inverse *.

- Entrepreneur individuel : Apple l'inscrit comme personne, et c'est son **nom légal** qui s'affiche, pas son nom commercial. Chez Google, le type à choisir est à vérifier à l'inscription.
- Un professionnel a son adresse, son téléphone et son e-mail **visibles sur la fiche**. Chez Apple, une personne peut donner une boîte postale.
- Finance, santé, jeux d'argent, données sensibles : Apple exige que la société qui rend le service soumette elle-même (règle 5.1.1). Google demande un compte d'organisation pour la finance, certaines applications de santé et les VPN *.

**Un refus se traite sur pièces.** Recopie le message exact (règle, écran, version), puis choisis une voie : corriger ; clarifier, avec le chemin pas à pas et une capture ; faire appel, en quelques lignes documentées ; demander ce que la règle vise. Si seule la fiche change, aucune nouvelle version n'est à construire. Tu prépares la réponse, l'utilisateur l'envoie.

## Équipe

`chef-produit` cadre → `designer` → accord de la personne sur le style et le plan → `developpeur` → `securite`, `testeur` et `auditeur-telephone`, plus `gardien` s'il y a des comptes ou des données personnelles → `juriste` (textes, carte des données) → `redacteur` (fiches) → `deployeur` (builds, dossier, `etat.md`) → `verificateur`. Le deployeur lit la note du juriste avant de remplir une déclaration ; un écart entre le code et un texte revient à celui des deux qui a tort.

## Contrôle

- Chaque canal a sa ligne dans `etat.md`, et chaque « oui » a sa preuve.
- Les fichiers annoncés existent : `ls -l`, et pour Android l'identifiant, la version et l'API ciblée se lisent dans le fichier : `aapt2 dump badging <fichier.apk>` pour un APK, `bundletool dump manifest --bundle=<fichier.aab>` pour un AAB. **Les autorisations aussi** (lignes `uses-permission`) : leur liste est celle de la fiche, une par une. Fichier non construit : « liste à vérifier une fois l'application construite ».
- `etat.md` donne le SHA-256 de chaque fichier construit et celui des sources, avec la commande qui le calcule. Le vérificateur compare les deux, puis lit le fichier ; il ne refait la construction que si l'un manque ou diffère.
- Aucun texte ne dépasse sa limite, aucune capture n'a une taille refusée : mesure-les par un script qui lit les fichiers du dossier.
- Toute donnée collectée par le code figure dans la politique et dans les deux déclarations, et rien de plus.
- Aucune clé, aucun mot de passe dans le projet ni dans `distribution/`.
- La réponse finale dit : rien n'est publié.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `publication.md` | toute mise en ligne ou mise à disposition |
| `git-et-github.md` | numéro de version, étiquette, journal des changements |
| `integration-continue.md` | déployer après les contrôles, sans reconstruire |
| `mobile-native.md` | application web installable |
| `write-swift.md` | application native iPhone |
| `directory-submissions.md` | fiches et annuaires |
| `verifier-le-livrable.md` | avant de déclarer un dossier prêt |

*Noms des types de données de Google Play adaptés et modifiés de android/skills (Google, Apache-2.0), voir `THIRD_PARTY_NOTICES.md`.*

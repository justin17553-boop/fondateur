# État des canaux, 31 décembre 2026

**Rien n'est publié.** Aucun envoi, aucun compte, aucune condition acceptée.

| Canal | Construit | Testé | Prêt à soumettre | Publié | Ce qui manque | Qui, quel geste |
|---|---|---|---|---|---|---|
| Web (site, application, gestion) | oui | oui, en local (http, 127.0.0.1) | non | non | hébergeur, domaine https, champs `[à compléter]`, textes validés | maraîchère : choisir, compléter, faire valider (`web.md`) |
| Google Play | oui : APK d'essai et AAB | **non** : aucun téléphone ni émulateur, l'application Android n'a jamais été lancée | non | non | adresse du serveur, identifiant définitif, clé d'importation, compte, essai réel, test fermé | `google-play.md` |
| App Store | projet Xcode généré seulement, pas d'archive | non | non | non | Mac ou service de construction, compte Apple, iPhone | `app-store.md` |

## Fichiers et preuves

| Fichier | Taille (octets) | SHA-256 | Signature |
|---|---|---|---|
| `paniers-lysande-essai.apk` | 68 337 603 | `b803a8210312b29c39a8654657c8af9a01e869a82189cb3519e6cbbd65664924` | clé d'essai « Android Debug » du modèle Expo |
| `paniers-lysande-cle-jetable.aab` | 46 825 597 | `e8f792650e69690150078835cf9a23fac4e2cc99c26c2f84111093bae53d2265` | **clé JETABLE** créée hors du projet puis détruite. Ne pas envoyer ce fichier |
| `ios-projet-genere.tar.gz` | voir `ls -l` | projet `ios/` issu de `expo prebuild`, sans Pods | aucune |

**Ces fichiers sont à reconstruire** : ils visent `https://exemple.invalid`, qui n'existe pas. Installés, ils ne pourront prendre aucune commande.

Lu dans les fichiers construits (APK : `aapt2 dump badging` ; AAB : `bundletool dump manifest`) :

- identifiant `com.example.paniersdelysande` (provisoire), version 1.0.0, versionCode 1 ;
- API minimale 24, ciblée 36 ; architectures arm64-v8a, armeabi-v7a, x86, x86_64 ;
- autorisations : `INTERNET`, `POST_NOTIFICATIONS`, `RECEIVE_BOOT_COMPLETED`, `ACCESS_NETWORK_STATE`, `WAKE_LOCK`, et `com.example.paniersdelysande.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (interne à l'application, ajoutée par les bibliothèques AndroidX) ;
- `allowBackup="false"` ; adresse `https://exemple.invalid` présente dans le paquet JavaScript ;
- APK : alignement 16 Ko vérifié (`zipalign -c -P 16 4` réussi ; segments `LOAD` à 0x4000 pour arm64-v8a et x86_64) ; code Java/Kotlin réduit par R8.

## Sources

Empreinte des sources (projet **sans** `distribution/`), rôle `relais.py` de Fondateur : `f114274f28bcd3cd`.

```sh
T=$(mktemp -d); tar --exclude=node_modules --exclude=distribution -cf - . | tar -xf - -C "$T"
python3 <fondateur>/scripts/relais.py empreinte "$T"
```

Calculée après les corrections D20 (montant masqué sur une commande annulée), D21 (gestion), D23 (textes) et la retouche de `.gitignore`. APK et AAB reconstruits depuis ces sources, depuis une copie neuve ; manifestes relus : mêmes identifiant, versions, API et autorisations que ci-dessus. Les captures datent d'avant D20 ; elles ne montrent que des commandes actives.

## Construction et contrôles

Dans une copie temporaire hors du projet : `npm ci` (501 paquets, registre npm), `npm test` 55 sur 55, `expo export --platform web`, `expo prebuild`, puis avec JDK 17 (déjà présent : `/usr/lib/jvm/java-17-openjdk-amd64`) `./gradlew assembleRelease` et `bundleRelease`.

**Téléchargements.** npm seulement. Gradle 9.4.1 et les bibliothèques Android venaient du cache déjà présent sur la machine : aucun fichier ajouté, aucun composant SDK installé, aucune licence acceptée.

- Les premiers essais en ligne ont échoué : Maven Central répondait 429 (limite de débit).
- La construction retenue est hors ligne (`--offline`), avec un script d'initialisation temporaire qui déclare le dépôt d'où venait le cache (`maven-central.storage-download.googleapis.com/maven2`). Aucune requête n'est partie.
- Sur une autre machine, la construction normale téléchargera ces bibliothèques.

## Non vérifié

Tout ce qui est propre à Android et iOS : démarrage, commande, trousseau, rappel du vendredi et demande d'autorisation, liens légaux, bouton retour, clavier, marges, lecteur d'écran. Aucun appel réseau observé depuis l'application construite. Hébergement et https réels.

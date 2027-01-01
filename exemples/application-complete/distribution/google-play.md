# Google Play : fiche et déclarations (préparées le 01/01/2027, rien n'est déposé)

Les réponses sont des propositions : la personne les valide dans la Play Console et en répond.
L'aide Play Console (support.google.com) n'a pas pu être ouverte (proxy) : les libellés et limites marqués « à vérifier » le sont dans la console.

## Identité

- Identifiant (définitif après le premier envoi) : `fr.lespaniersdelysande.app`
- Version 1.0.0, code de version 1 (à augmenter à chaque nouvel envoi)
- Langue par défaut : français (France). Application, gratuite. Catégorie : Cuisine et boissons
- E-mail de contact (public) : [à compléter]. Téléphone : [à compléter]. Site : [à compléter : adresse publique]
- Politique de confidentialité : [à compléter : adresse publique]/confidentialite.html

## Fiche (limites 30 / 80 / 4 000, relevé Fondateur du 28/12/2026, à vérifier)

### nom
<!-- champ:gp-nom:30 -->
Les Paniers de Lysande
<!-- fin -->

### description courte
<!-- champ:gp-courte:80 -->
Réservez votre panier de légumes de saison, à retirer le vendredi.
<!-- fin -->

### description complète
<!-- champ:gp-description:4000 -->
Les Paniers de Lysande : des légumes de saison, préparés par une maraîchère à Saint-Aubry-les-Prés.

Réservez en quelques gestes, retirez le vendredi, payez sur place.

LES PANIERS
• Petit panier : 14 €
• Grand panier : 22 €
40 paniers par semaine au plus, 5 au plus par numéro de téléphone et par vendredi.

OÙ RETIRER
• À la ferme, le vendredi de 16 h à 19 h
• Au café Le Zinc Vert, le vendredi de 17 h à 20 h

QUAND COMMANDER
Commandez jusqu'au mercredi 20 h pour le vendredi de la même semaine. Après, la commande vaut pour le vendredi suivant. Vous pouvez annuler jusqu'à la même limite, depuis le téléphone qui a passé la commande.

VOS DONNÉES
Aucun compte à créer, aucune publicité, aucun traceur. Un prénom et un téléphone suffisent ; ils sont effacés dès l'annulation, sinon 30 jours après le retrait.

L'application a besoin d'une connexion à Internet. Aucun paiement ne se fait dans l'application.
<!-- fin -->

Nouveautés (1.0.0) : « Première version : réserver, revoir et annuler son panier. »

## Visuels (dans `captures/`)

| Fichier | Taille | Usage |
|---|---|---|
| `google-play-icone-512.png` | 512 x 512 | icône de la fiche |
| `google-play-presentation-1024x500.png` | 1024 x 500 | image de présentation |
| `google-play-1` à `5-*.png` | 1080 x 1920 | captures téléphone, dans l'ordre des numéros |

Les captures viennent de la version web de la même application (Chromium, données fictives), pas d'un téléphone : à comparer avec l'application installée et à refaire si l'écran diffère.
À partir d'avril 2027 : 3 captures « pliables » en plus (relevé du 28/12/2026, à vérifier).

## Autorisations (lues dans l'APK et l'AAB construits, voir `etat.md`)

| Autorisation | Pourquoi |
|---|---|
| `android.permission.INTERNET` | joindre le serveur des commandes |
| `fr.lespaniersdelysande.app.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` | interne, ajoutée par la bibliothèque AndroidX ; ne donne accès à rien et n'est pas demandée à l'utilisateur |

## Sécurité des données

Source : `carte-des-donnees.md` §2 (juriste), recoupée avec le code : seuls le prénom, le téléphone et la commande partent vers le serveur.

| Question | Réponse proposée | Justification |
|---|---|---|
| Collecte ou partage de données | Oui (collecte) | prénom, téléphone, commande envoyés au serveur |
| Partage avec des tiers | Non | l'hébergeur est un prestataire ; à confirmer une fois choisi |
| Chiffrement en transit | Oui, **à cocher seulement après** essai du HTTPS réel | aucune adresse à ce jour |
| Création de compte | Aucune | pas d'URL de suppression de compte |
| Demander la suppression des données | Oui | contact de la politique ; la maraîchère efface depuis la gestion |
| Infos personnelles > Nom | collecté, non partagé, obligatoire, non éphémère ; fonctionnement de l'application | champ « Prénom » |
| Infos personnelles > Numéro de téléphone | idem, plus prévention des fraudes, sécurité et conformité | limite de 5 paniers par numéro |
| Infos financières > Historique des achats | collecté, non partagé, obligatoire ; fonctionnement de l'application | commandes enregistrées |
| Position, contacts, photos, messages, fichiers, activité, diagnostics, identifiants d'appareil | Non | aucun code ni SDK ne les lit |

Adresse IP : non déclarée (limite de débit, en mémoire seulement), à confirmer par le professionnel.

## Autres déclarations

| Déclaration | Réponse proposée |
|---|---|
| Publicité ; identifiant publicitaire | Non ; non (pas d'autorisation AD_ID) |
| Accès pour l'examen | Tout est accessible sans connexion. Prévenir que la commande passée par l'examinateur est réelle : l'annuler depuis la gestion |
| Public cible | 18 ans et plus (commande avec obligation de paiement) ; ne s'adresse pas aux enfants |
| Classification du contenu (questionnaire IARC) | catégorie utilitaire ; violence, sexe, langage, drogues, jeux d'argent : non ; contenu d'utilisateurs, échanges entre utilisateurs : non ; position partagée : non ; achat de biens numériques : non |
| Santé ; finance ; actualités ; administration | Non |
| Statut de professionnel (Union européenne) | Oui, professionnel : nom, adresse, téléphone seront affichés [à compléter] |
| Autorisations sensibles | aucune |

## Reconstruire avec la vraie adresse

Les fichiers actuels visent `https://paniers.example.invalid` : **ils ne joignent aucun serveur**. Il faut Node 22, JDK 17, le SDK Android. Sur une copie neuve de `app/` :

```sh
npm ci
export EXPO_PUBLIC_API_URL=https://[à compléter : adresse du serveur]
export JAVA_HOME=[dossier du JDK 17] ANDROID_HOME=[dossier du SDK]
npx --no -- expo prebuild --platform android --no-install
cd android
./gradlew assembleRelease          # APK d'essai, signé avec la clé d'essai
./gradlew bundleRelease \
  -Pandroid.injected.signing.store.file=$HOME/cles/paniers-importation.jks \
  -Pandroid.injected.signing.store.password="$MDP" \
  -Pandroid.injected.signing.key.alias=importation \
  -Pandroid.injected.signing.key.password="$MDP"
```

La clé d'importation est créée et gardée par la personne, hors du projet (jamais par un agent), puis sauvegardée en deux endroits :

```sh
keytool -genkeypair -v -keystore $HOME/cles/paniers-importation.jks -alias importation -keyalg RSA -keysize 4096 -validity 10000
read -rs MDP   # le mot de passe choisi, sans qu'il reste dans l'historique
```

Vérifier ensuite l'adresse dans le fichier : `unzip -p app-release.apk assets/index.android.bundle | grep -aoE "https://[a-z0-9.-]+"`.

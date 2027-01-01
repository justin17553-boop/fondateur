---
role: developpeur
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, .fondateur/01-brief.md, site/assets/, server/ (lu et lancé, non modifié), modules/mobile-native.md, references/distribution.md, modules/demarrer-un-projet.md
statut: pret
---

## Périmètre
`app/` (Expo 58, TypeScript), cette note, `.fondateur/preuves/developpeur/`. `server/` et `site/` non touchés.

- Écrans : `App.tsx` (deux onglets), `src/ecrans/Commander.tsx`, `src/ecrans/MaCommande.tsx`, `src/ui.tsx`, `src/theme.ts` (jetons), `src/nav.ts`.
- Règles testées : `src/regles.ts`, `tests/regles.test.ts`. API : `src/api.ts`.
- Natif et web séparés : `src/coffre.ts` (trousseau) / `coffre.web.ts` (localStorage), `src/cle.ts` / `cle.web.ts`.
- `assets/` : PNG tirés de `site/assets/` (icône iOS sans transparence, icône adaptative, démarrage, favicon, logo) et deux icônes d'onglet.
- `app.json`, `public/index.html`, `.env.example`, `.gitignore`.

Commandes (dans `app/`) : `npm ci`, `npm test`, `npm run typecheck`, `EXPO_NO_TELEMETRY=1 npm run build:web` (sort `app/dist`, servi sous `/app/` par `npm start` à la racine).

Pour le deployeur : Android et iPhone exigent `EXPO_PUBLIC_API_URL=https://…` à la construction. Vide, l'application affiche « Impossible de joindre le serveur » et les liens vers le site ne s'ouvrent pas. Aucune adresse n'existe encore. Le HTTP en clair est refusé par la version finale Android. Gradle non lancé.

## Données
Saisis : prénom, téléphone, envoyés au serveur, jamais écrits sur l'appareil. Gardés sur l'appareil : les jetons de commande seuls (trousseau en natif, exclu de la sauvegarde Android ; localStorage sur le web). Aucun traceur, aucune ressource distante. Essais : prénoms et numéros fictifs.

## Résultats
- `npm test` (app) : 8/8. `tsc --noEmit` : 0 erreur.
- `projet.py controle` : 4/4 (46 tests serveur, 8 app). Un passage intermédiaire a eu un échec dans les tests de la racine (lot serveur en cours d'écriture), non reproduit ensuite.
- `expo export` : web, android et ios passent. Versions natives : le script de `distribution.md` n'affiche rien.
- `expo prebuild` dans une copie temporaire : la seule autorisation Android conservée est `INTERNET` (manifeste source ; à relire dans l'APK construit). `allowBackup=false`. Projet iOS généré, chiffrement non exempté déclaré faux.
- Parcours à 390 px contre le vrai serveur, horloge injectée : 54 points « ok », aucun « RATE » (`essai-parcours.log`) : 4 erreurs de saisie ; serveur coupé à l'envoi puis « Réessayer », une seule ligne en base ; revue après rechargement ; dialogue (focus, Échap) ; annulation et effacement en base ; 6e panier d'un même téléphone refusé avec la phrase du serveur ; `trop_tard` ; `semaine_changee` puis confirmation ; complet ; 320 px et texte à 200 % sans dépassement ; message d'échec visible à 320 et 390 px ; focus sur « complet » et « annulée » ; commande annulée par la maraîchère affichée comme telle.
- « Ma commande », statut `annulee` reçu du serveur : « La commande du vendredi … a été annulée… », sans carte ni bouton ; jeton oublié. Joué en modifiant la base comme le ferait l'annulation côté gestion, pas par sa route.
- La console de cet essai ne montre que les échecs provoqués (connexion refusée, 422, 409).
- `controle_web.mjs` sur `/app/` : 0 défaut. axe-core absent, règles axe non jouées.

Écarts au brief (petits) :
- Bandeau neutre « Le prochain retrait ouvert à la commande est le vendredi … » quand la date est reportée par un vendredi fermé et non par la limite. Même idée pour un `semaine_changee` avant la limite.
- Réponse perdue puis saisie modifiée avant « Réessayer » : le serveur rend la première commande (même `cle`). L'application le dit et propose d'annuler pour changer. Après une réponse perdue, le formulaire reste ouvert même si la semaine paraît complète.
- Complet : la phrase sous le casier est omise, le titre « Complet pour ce vendredi » la dit déjà.
- Navigation à deux écrans écrite à la main (pas d'`expo-router`) : `/app/` et `/app/#ma-commande`.
- Les pages Confidentialité et Assistance s'ouvrent dans un nouvel onglet sur le web, pour garder la saisie.

Limites, non essayé : aucun appareil ni émulateur Android ou iPhone (clavier, zones sûres, lecteur d'écran, retour système, trousseau, `measureLayout` vers la première erreur) ; Safari ; texte « réponse perdue puis modifiée » non joué à l'écran ; visibilité des messages 429 et « date changée » non mesurée à part (même emplacement que la coupure) ; focus après « trop tard » non mesuré ; contrastes C11 non mesurés par un outil ; ouverture des pages du site depuis l'application (le lot site est écrit en parallèle). Sur le web, deux onglets qui écrivent des jetons au même instant ne sont pas protégés.

## Preuves
Dans `.fondateur/preuves/developpeur/` (dossier partagé avec le lot serveur) : `essai-parcours.mjs.txt` (usage : copier en `.mjs`, `node essai.mjs <projet> <dossier temporaire neuf>`), `essai-parcours.log`, `commander-390.png`, `erreurs-390.png`, `confirmee-390.png`, `dialogue-390.png`, `limite-telephone-390.png`, `d7-*.png`, `annulee-maraichere-390.png`, `trop-tard-390.png`, `complet-390.png`, `texte-200-320.png`, `ma-commande-320.png`, `controle-web.json`, `page-*.png`, `zoom-200.png`.
Empreinte du projet après la dernière modification du code : `3487a95f8309672c` (les autres lots écrivent en parallèle, elle peut changer).

## Dépendances
Téléchargées du registre npm, dans `app/` seulement, versions exactes : expo 58.1.5, expo-crypto 58.0.9, expo-secure-store 58.0.4, expo-splash-screen 58.0.16, expo-status-bar 58.0.6, expo-system-ui 58.0.7, react 19.3.0, react-dom 19.3.0, react-native 0.88.2, react-native-safe-area-context 5.11.1, react-native-web 0.21.4, @types/react 19.3.0 (tous MIT), typescript 6.0.3 (Apache-2.0). `expo prebuild` a aussi pris le modèle de projet natif d'Expo dans la copie temporaire.
`npm audit` : 3 alertes modérées (`minimatch` via `@expo/fingerprint`, outil de construction). La correction proposée redescend à Expo 52 : non appliquée.

## Corrections
- finition Android : l’alerte (dont « Impossible de joindre le serveur ») porte `accessibilityLiveRegion="assertive"` ; `npm test` 8/8, `tsc` 0 erreur, `app/dist` réexporté ; TalkBack non essayé.
- D2 : numéros « 0033 … », « 06/12/… » acceptés, même normalisation que le serveur. Le test `todo` de `tests/calendrier.test.js` passe (à retirer du `todo` par le testeur).
- D7 : messages d'envoi contre le bouton, avec focus et défilement.
- D8 : erreurs annoncées et liées, focus sur le nouvel état, bandeau absent sur « complet », symboles masqués, un arrêt de tabulation sur le lieu, titre de dialogue en h2. Volet natif non essayé.
- D9 : nouvelle aide du téléphone, « avec obligation de paiement » sur les boutons d'envoi, lien « Mentions légales ».

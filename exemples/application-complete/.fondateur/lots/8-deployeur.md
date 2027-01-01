---
role: deployeur
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, PLAN.md, LISEZMOI.md, notes 3 à 7, distribution/carte-des-donnees.md, app/, server/, site/ ; deux messages du coordinateur (attendre « finition Android » avant gradle, puis construire)
statut: pret
---

## Périmètre
`distribution/` : `etat.md`, `google-play.md`, `app-store.md`, `hebergement.md`, `captures/`, `constructions/` (avec son `.gitignore` « * »). `app/`, `server/`, `site/` non modifiés. Rien envoyé, aucun compte, aucune clé réelle. « pret » porte sur le dossier : aucun canal n'est prêt à soumettre.

## Données
Captures et essais avec des prénoms et numéros fictifs, bases temporaires. Déclarations préparées d'après la carte du juriste, non déposées. Aucune donnée du projet dans les recherches.

## Résultats
- C8 : APK et AAB construits (copie temporaire, Gradle réussi une fois ; un premier essai arrêté par un 429 de Maven Central, passé par le miroir Google ; un autre arrêté avant Gradle par une faute dans le nom de la clé jetable) ; projet iOS généré, paquet iOS exporté. Aucun lancement sur appareil ni émulateur.
- C9 : fiches dans les limites, 15 captures, icône et image de présentation, déclarations, gestes de la personne. Confidentialité ouvrable depuis l'application (code `app/src/ui.tsx`), non essayée en natif.

## Preuves
Voir `distribution/etat.md` (tailles, SHA-256, lecture des fichiers, essai de l'archive web). Tests : serveur 48/48, application 8/8, `tests/` 9/9. `app/` inchangé pendant la construction.

## Dépendances
Miroir `maven-central.storage-download.googleapis.com` (script hors projet) ; modèles natifs Expo et dépendances Gradle téléchargés. Manquent : comptes, clé d'importation, domaine, hébergeur, Mac, téléphones, informations « à compléter ».
Pour le développeur, le moment venu : « pas encore disponible » dans `site/index.html` ; `ios.privacyManifests` si la vérification sur Mac le demande.
À nettoyer à la main : le dossier `<dossier temporaire>` (environ 2,7 Go, copie de construction et clé JETABLE dans `cle/`) ; sa suppression a été refusée par les permissions et n'a pas été retentée.

## Corrections
aucune

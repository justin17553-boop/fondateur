---
role: deployeur
execution: agent
entrees: activite.md, produit.md, README.md, app/, textes/, site/aide.html, design/signe.svg, .fondateur/lots/3, 4, 5, 8, 9, .fondateur/corrections.md
statut: pret
---
## Périmètre
C8 (APK, AAB, projet iOS, état des canaux), dossiers Google Play, App Store et web, visuels. Part de C9 et C10 constatée sur le web. Rien n'est publié ; aucun envoi, compte ni condition acceptée.

## Données
Sources : projet sans distribution/, empreinte f114274f28bcd3cd (APK et AAB reconstruits après D20). Captures : version web, données fictives, date simulée 04/01/2027. Adresse de serveur : https://exemple.invalid. Téléchargé : 501 paquets npm ; rien par Gradle (cache de la machine). Exigences : liens et dates dans les dossiers ; les pages support.google.com sont refusées par le proxy (extraits de recherche seulement).

## Résultats
distribution/ : etat.md, google-play.md, app-store.md, web.md, captures/, paniers-lysande-essai.apk (clé d'essai), paniers-lysande-cle-jetable.aab (clé jetable, détruite), ios-projet-genere.tar.gz. APK et AAB : construits, non testés, non soumissibles. iOS : projet généré, non compilé. Web : essayé en local.
Les textes de fiche sont des propositions non validées. distribution/*.apk et *.aab sont exclus par .gitignore.
Pour le juriste : la bibliothèque de notifications embarque firebase-messaging, firebase-installations, datatransport et installreferrer ; aucun envoi attendu sans configuration Firebase, non observé (google-play.md).

## Preuves
- npm test 55/55 dans une copie, avant et après D19 ; export web réussi.
- assembleRelease et bundleRelease réussis (JDK 17) ; identifiant, API 24/36, autorisations, allowBackup lus par aapt2 et bundletool ; zipalign 16 Ko réussi ; SHA-256 dans etat.md.
- Captures et icônes : 15 images, dimensions et transparence contrôlées par script, 0 refus.
- Dossier web réduit (server, site, gestion, app/dist, package.json) : démarre, 200 sur six adresses.
Non vérifié : application Android jamais lancée (ni émulateur ni appareil) ; iOS non compilé ; trafic réseau de l'application ; https et hébergeur ; retour arrière.

## Dépendances
Attend : domaine https, identifiant définitif, clé d'importation, comptes Google et Apple, Mac ou service de construction, téléphones, champs à compléter, validation des textes. Attend ce lot : vérificateur.

## Corrections
D19 (envoyé au développeur application : autorisations biométriques inutiles) : corrigé, reconstruit, rejoué par moi : réussi. D22 (reçu du vérificateur) : empreinte recalculée en dernier, à rejouer par lui. D20 : APK et AAB reconstruits.

## Questions
aucune

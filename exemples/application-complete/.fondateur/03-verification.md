---
role: verificateur
execution: agent
entrees: activite.md, LISEZMOI.md, PLAN.md, server/, site/, app/ (sources, dist, assets), tests/, distribution/, .fondateur/00-cadrage.md, 01-brief.md, 02-realisation.md, corrections.md (lu en partie), en-tête de lots/8-deployeur.md
candidat: 585bb6c50addd9f8
statut: conforme
---

Rien n'est en ligne, ni le web, ni Google Play, ni l'App Store. L'APK et l'AAB visent https://paniers.example.invalid (ils ne joignent aucun serveur), n'ont jamais été installés, et l'AAB est signé d'une clé jetable. Aucune application iPhone n'est construite. « conforme » vaut pour les critères et l'absence de défaut grave, pas pour une disponibilité dans les magasins. Il manque à la personne : hébergeur, adresse, comptes, clé, Mac ou service de construction, informations légales.

Écart à la demande : application et site tenus en local ; disponibilité sur le web, Google Play et l'App Store non tenue (préparée seulement). Ajout non demandé : 5 paniers au plus par téléphone et par vendredi, annoncé sur le site, les fiches et PLAN.md.

## Critères
| Critère | Résultat | Preuve |
|---|---|---|
| C1 : site sans compte, faits, mène à l'appli | réussi | preuves/verificateur/rejeu-final.log : accueil à 320, 390, 1440 px ; prix, lieux, horaires, limite de 40 et du mercredi 20 h lus ; « Commander un panier » mène à /app/ ; aucune connexion demandée |
| C2 : commander, revoir, annuler | non rejoué, réussi sur eab5e8d457eacc6b | parcours.cjs.txt : total 50 €, rechargement, dialogue, « Commande annulée », gestion vide ensuite |
| C3 : limite du mercredi 20 h | non rejoué, réussi sur eab5e8d457eacc6b | cas.log : 19:59:59 vise le 8, annulation 200 ; 20:00 annulation 409 avec phrase, semaine au 15 ; idem à l'heure d'été |
| C4 : 20 simultanées, 5 restants | non rejoué, réussi sur eab5e8d457eacc6b | etats.log : 5 réponses 201, 15 réponses 409, restants 0 |
| C5 : liste protégée, lisible sur téléphone | non rejoué, réussi sur eab5e8d457eacc6b | cas.log : 401 sans session, avec un jeton client et sur DELETE ; 401 après 9 h ; gestion-liste-390.png ; routes lues dans server/app.js |
| C6 : prénom et téléphone seuls, effacements | non rejoué, réussi sur eab5e8d457eacc6b | formulaire ; gestion après annulation vide ; cas.log : effacement à J+30 (horloge simulée), 30 jours réels non vérifiés |
| C7 : 320 px, clavier, contrastes | non rejoué, réussi sur eab5e8d457eacc6b | fin.log : 7 adresses à 320 px de large ; commande au clavier (ux.cjs.txt), gestion et annulation au clavier, focus 3 px ; paires du brief de 5,79 à 15,94 en texte, 3,31 à 4,19 en contour |
| C8 : APK, AAB, iOS, etat.md | non rejoué, réussi sur eab5e8d457eacc6b | SHA-256 des 4 fichiers identiques à etat.md ; apksigner, zipalign 16 Ko, jarsigner corrects ; autorisations INTERNET et l'interne AndroidX ; allowBackup=false (APK) ; textes actuels dans les deux paquets ; journal « BUILD SUCCESSFUL ». Constructions Android non rejouées (consigne). Export JavaScript iOS et prebuild iOS rejoués sur copie. Une ligne par canal dans etat.md (D14 : SHA-256 des 4 fichiers et de l'archive refaite revérifiés sur le candidat) |
| C9 : dossier des magasins | non rejoué, réussi sur eab5e8d457eacc6b | 8 champs mesurés dans les limites écrites dans les fiches (limites elles-mêmes non revérifiées en ligne) ; 15 captures aux tailles annoncées, regardées (planche-captures.png) ; elles viennent de la version web, c'est dit. Politique ouverte depuis l'appli web ; depuis l'APK elle pointe vers .invalid, non essayé |
| C10 : LISEZMOI depuis une copie neuve | non rejoué, réussi sur eab5e8d457eacc6b | copie sans node_modules ni dist : npm ci (paquets téléchargés dans un dossier temporaire), build:web identique octet pour octet à app/dist, .env avec « # », npm start, 48/48, 8/8, types, 3/3 et 6/6 |
| C11 : variables de couleur, contrastes | non rejoué, réussi sur eab5e8d457eacc6b | site/style.css et app/src/theme.ts : les dix couleurs du §3 plus survol et appui ; voile de dialogue en rgba hors variables ; ratios recalculés (C7) |
| C12 : rien d'un autre domaine | réussi | rejeu-final.log : requêtes du site et de l'appli vers localhost seul |
| C13 : logo, visuel, icône | non rejoué, réussi sur eab5e8d457eacc6b | captures ; app/assets/icone.png est la betterave, pas l'icône Expo ; icône d'un appareil non vérifiée |
| C14 : premier écran à 390 × 844 | réussi | rejeu-final.log : à 390 × 844, bouton à 314, visuel dès 459 |
| C15 : casier | réussi | rejeu-final.log : 0, 39 et 40 cases prises pour 40, 1 et 0 restants, mêmes phrases ; API muette : section absente |
| C16 : états du §6 | non rejoué, réussi sur eab5e8d457eacc6b | etats.log, parcours : chaque ligne des deux tableaux affichée avec son texte et son action (429, 500, semaine_changee, trop_tard simulés). Libellés du bouton et de l'aide changés par D7 et D9. « Mes commandes » (deux semaines) et actualisation au premier plan non essayés |
| C17 : réponse perdue, une seule commande | non rejoué, réussi sur eab5e8d457eacc6b | ux.cjs : requête passée puis coupée, « Réessayer », restants 39 |
| C18 : confirmation, phrase après la limite | non rejoué, réussi sur eab5e8d457eacc6b | dialogue nommé, focus sur « Garder ma commande », Échap ; horloge à 20:00 : bouton absent, phrase |
| C19 : gestion | non rejoué, réussi sur eab5e8d457eacc6b | gestion-liste-390 et 1440 ; lien tel: de 44 px (appel réel non essayé) ; après 401 et déconnexion, ni nom ni tel: dans la page, sessionStorage vide |
| C20 : 320 px, texte 200 %, cibles 44 px | non rejoué, réussi sur eab5e8d457eacc6b | etats.log (police racine à 32 px) : aucun élément recouvert sur les deux écrans de l'appli, aucune cible sous 44 px ; site et gestion à 100 % : aucune hors lien dans une phrase |
| C21 : aucun badge ni lien de magasin | réussi | rejeu-final.log : 0 lien ni badge de magasin sur 7 adresses |
| C22 : « à compléter » visibles, rien d'inventé | non rejoué, réussi sur eab5e8d457eacc6b | accueil 2, confidentialité 6, mentions 13, assistance 1 ; textes lus. Les engagements juridiques (délai d'un mois, rétractation) restent à valider par un professionnel |

## Défauts (aucun grave)
- D12, corrigé et rejoué : PLAN.md donne l'état réel, les ajouts faits et la limite de 5 par téléphone et par vendredi.
- D13, corrigé et rejoué : semaine complète, « Les commandes pour le vendredi suivant ouvrent le mercredi 6 janvier à 20 h. », même phrase que l'appli ; semaine non complète inchangée (rejeu-d13-complet.png). npm test 48/48 et tests/parcours-web.test.js 6/6 sur copie avec le nouveau fichier.
- D14, corrigé et rejoué (mineur, deployeur) : paniers-web.tar.gz fait 208 845 octets, SHA-256 abf205ae87cd18f7067992c6f12afe4a9bcf003793e1f1ba0244f044bccbbc8e comme dans etat.md ; ses 28 fichiers sont identiques aux sources, sans .env, tests ni base ; décompressée et lancée : pages 200, .env et server/app.js 404, commande 201. SHA-256 des sources recalculé e07484a6..., comme dans etat.md. APK, AAB et archive iOS inchangés (SHA-256 identiques).

## Réserves (non vérifié)
- Appareil Android, iPhone, simulateur, TalkBack, VoiceOver, NVDA ; les écrans natifs n'ont jamais tourné.
- HTTPS, hébergeur, relais réel, sauvegarde et restauration (non rejouées), Firefox et Safari.
- axe-core absent : règles axe non jouées ; aucun audit RGAA.
- Captures des magasins 3 et 4 presque identiques (confirmation, puis la même commande sans bandeau).
- Règles et prix des magasins relevés par l'équipe, non rouverts.

## Conditions de l'essai
Serveur sur port libre, bases dans des dossiers temporaires, données fictives, PROXY_DE_CONFIANCE=true pendant les essais d'états et de semaine complète. Serveurs arrêtés. Aucun fichier modifié hors .fondateur/. Scripts et journaux : .fondateur/preuves/verificateur/.

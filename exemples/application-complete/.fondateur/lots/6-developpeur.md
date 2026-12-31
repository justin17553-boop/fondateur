---
role: developpeur
execution: agent
entrees: activite.md, produit.md, .fondateur/01-brief.md, design/signe.svg, docs/api.md, textes/, .fondateur/lots/1 à 4
statut: pret
---
## Périmètre
Site de présentation (site/) et page de gestion (gestion/), HTML, CSS et JavaScript sans dépendance, raccordés au serveur. Couvre C6, la part site et gestion de C5 et C7, la part site de C9. app/ et server/ non modifiés. Empreinte après les corrections (dernière : D21) : 6dfcd2a9686d06c9 (tout le projet ; d'autres lots écrivaient au même moment, la recalculer avant le contrôle).

## Données
Fourni : produit.md, brief, textes du juriste. Essais : prénoms et numéros fictifs, base temporaire hors projet, horloge d'essai au 4 et au 6 janvier 2027.
Téléchargé, dans un dossier temporaire hors projet seulement : playwright 1.66.1 (Apache-2.0), axe-core 4.14.1 (MPL-2.0). Navigateur : /usr/bin/google-chrome.

## Résultats
- site/ : index.html, site.js, style.css, signe.svg (copie de design/signe.svg), confidentialite.html, mentions.html, conditions.html, aide.html.
- gestion/ : index.html, gestion.js, gestion.css.
- Lancer : MOT_DE_PASSE_GESTION=… npm start, puis / et /gestion/.
- Adresse d'assistance (dossiers de magasin, lot 7) : /aide.html. Confidentialité : /confidentialite.html. Les champs téléphone et e-mail y sont encore « à compléter » : à remplir avant de donner ces adresses à un magasin.
- Les trois pages légales ont été produites depuis textes/ (texte identique après retrait de la mise en forme). Elles ne se mettent pas à jour seules : toute modification de textes/ est à reporter.
- aide.html est une rédaction de ce lot, tirée de textes/confidentialite.md et produit.md.

Écarts au brief :
- Pied : ajout de « Conditions de commande » et « Aide et effacement » (demandés par la mission et le lot juriste).
- Ligne « Applications Android et iPhone : bientôt. », sans lien ni badge (mission).
- Accueil, semaine complète (non prévu au brief) : « Complet pour {V}. Les commandes pour le … ouvrent … à 20 h. » ; le bouton « Commander un panier » reste.
- Gestion : la fenêtre d'annulation et le nom accessible des boutons disent le numéro, les quantités et le lieu.
- Gestion : messages ajoutés « Saisissez le mot de passe. », « Liste actualisée. », « La déconnexion n’a pas été confirmée. Le serveur ne répond pas. Réessayez. », et celui du serveur quand la gestion est désactivée.

Limites : sans JavaScript, la gestion ne fonctionne pas. La liste ne se rafraîchit que par « Actualiser ».

## Preuves
- controle_web.mjs sur les six pages (.fondateur/preuves/lot6-controle-web.txt, captures dans lot6-<page>/) : accueil, confidentialité, mentions, conditions, aide : 0 défaut, axe-core 0 en défaut. Gestion : axe-core 0 en défaut, 1 « défaut » console : le 401 que le navigateur journalise quand la page demande la liste sans session. C'est attendu (l'API n'a pas d'autre moyen de savoir si la session existe) ; laissé tel quel.
- Parcours joué (.fondateur/preuves/lot6-parcours.txt, script lot6-parcours.cjs.txt, captures lot6-parcours/) : 37 « ok », 0 échec. Connexion (vide, fausse, juste, 429, serveur arrêté), semaine vide, liste remplie à 320, 390, 768 et 1440 px, prénom contenant une balise affiché comme texte, fenêtre au clavier (focus, Échap, 320 × 256), annulation en échec puis réussie, session perdue et déconnexion sans prénom ni numéro restant dans la page, liste arrêtée et semaine suivante, accueil (6 pris, 1 libre, complet, sans réponse, sans JavaScript). Le script a été joué avant l'arrêt du serveur ; /app/ y répondait encore 404.
- Ensuite, app/dist/ présent : /app/, /confidentialite, /aide.html et /gestion/ répondent 200.
- projet.py controle : avant, 29 tests réussis ; à la fin de la première livraison, 29 (serveur) et 15 (app, autre lot) réussis. Après les corrections, le contrôle est rouge sur un test d'un autre lot, app/test/bout-en-bout.test.mjs:97 (« nouvelle commande une semaine après une réponse perdue »), qui n'a pas été corrigé ici. Ces tests ne portent pas sur site/ ni gestion/.
- Mes serveurs d'essai sont arrêtés.
Non vérifié : lecteurs d'écran (VoiceOver, TalkBack, NVDA), appareil réel, appel par le lien tel:, autre navigateur que Chrome, fonctionnement derrière un relais https ; le parcours de commande dans /app/ (autre lot).

## Dépendances
Attend : coordonnées, adresses, hébergeur, médiateur (champs « à compléter »). Attendent ce lot : contrôleurs auditeur-telephone et gardien, lot 7.

## Corrections
D11, D12, D13 (auditeur-telephone) : reçus, vérifiés par lecture du code puis corrigés et rejoués (.fondateur/preuves/lot6-corrections.txt, 13 « ok » ; lot6-parcours.txt, 37 « ok »). controle_web.mjs rejoué après correction sur confidentialité, aide et gestion (lot6-controle-web-apres.txt) : même résultat ; accueil, mentions et conditions non repassés.
D16 (auditeur-telephone, titre de l’accueil à 320 px, texte à 200 %) : corrigé et rejoué (lot6-d16.txt, 5 « ok »), à recontrôler. D11 à D13 : rejoués réussis par l’auditeur-telephone.
D21 (verificateur, connexion de la gestion à 320 px, texte à 200 %) : corrigé et rejoué (lot6-d21.txt, 6 « ok »), à recontrôler.

## Questions
- Q1 (juriste) : site/aide.html (assistance et effacement) est-il conforme à vos textes ? En attendant : publié tel quel dans le site local, rien n'est en ligne. Réponse : relu par le juriste, qui a complété aide.html (délai, durée de conservation, adresse IP, iPhone) ; recontrôlé par securite.

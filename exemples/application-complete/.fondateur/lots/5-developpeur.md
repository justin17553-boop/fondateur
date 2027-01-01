---
role: developpeur
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md, .fondateur/01-brief.md, site/assets/, references/web.md, modules/writing-error-messages.md, server/ (lu, non modifié)
statut: pret
---

## Périmètre
Livré dans site/ : index.html, confidentialite.html, mentions.html, assistance.html, gestion.html, style.css, commun.js, accueil.js, gestion.js (SVG inchangés). Aucune dépendance, aucun style ni script en ligne. server/ et app/ non touchés.
Lancement, depuis la racine : `GESTION_MOT_DE_PASSE=<12 caractères au moins> npm start` puis / et /gestion. Les chemins des fichiers sont absolus (/style.css) : les pages passent par le serveur, pas par file://.
Empreinte après les corrections : a5e3a0f4c7120b3f (application encore en cours d'écriture).

Écarts au brief :
- Accueil : ajout de « 5 au plus par téléphone et par vendredi » (règle du PDG).
- Confidentialité : ajout de « ni compte, ni paiement en ligne, ni traceur », du code gardé sur l'appareil et de la liste réservée à la maraîchère. À valider par le juriste.
- Gestion : « Commandes ouvertes jusqu'au mercredi {date} à 20 h » ; boutons de semaine empilés sur téléphone ; liste « Autre vendredi » (passés, ou au-delà du suivant) et bouton « Annuler » par commande.
- En-tête : nom et bouton « Commander » sur une ligne à 390 px, sur deux à 320 et 360 px.

## Données
Confidentialité : texte du juriste gardé ; une phrase ajoutée sous « Vos droits » (demande d'annulation, effacement du prénom et du téléphone), à revoir par lui.
Gestion : jeton en sessionStorage seulement ; liste retirée de la page à la déconnexion, au 401, pendant un chargement et après un échec ; textes du serveur insérés par textContent. Essais avec des noms et numéros fictifs, base dans un dossier temporaire neuf. Aucun téléchargement, aucun service réel contacté.

## Résultats
- Essai du parcours (Chromium, 390 px, contre server/) : OK. Casier 5 cases prises et « 35 paniers restants sur 40 » ; gestion : mot de passe vide puis faux, liste, totaux 5 paniers / 2 petits / 3 grands / 94 €, lien tel:, autre semaine vide, réseau coupé puis Réessayer, rechargement, déconnexion (204, ancien jeton 401), session expirée ; pas de débordement à 320 px sur la liste ; 0 erreur console inattendue.
- controle_web.mjs sur les cinq pages : 0 défaut (axe-core absent). La liste de gestion et le panneau de panne, masqués au chargement, ne sont pas couverts par ce script (seulement par l'essai et les captures).
- Défauts trouvés sur captures et corrigés : en-tête replié à 390 px, bouton de semaine illisible au survol, en-tête de gestion décalé à 1440 px.
- projet.py controle : non joué (server/ en cours d'écriture par un autre lot).

Non vérifiés : « 1 panier restant » sur l'accueil ; accueil sans réponse de l'API et sans JavaScript ; 429 et erreur 500 en gestion ; parcours clavier de la liste ; texte à 200 % sur la liste ; appel réel depuis un téléphone ; autres navigateurs que Chromium.

À savoir : le vendredi même (01/01), la gestion ouvre sur le retrait du jour, et les nouvelles commandes sont sous « Vendredi suivant » (conforme au cadrage).

## Preuves
Après corrections : corrections.txt (D10, D5, D1 en gestion, serveur réel avec horloge injectée) OK ; essai.txt rejoué OK ; controle_web.mjs sur gestion et confidentialité : 0 défaut. Captures d10-*, d5-*, d1-passe-320.png.
tests/parcours-web.test.js (non modifié) échoue tel quel : il cherche le bouton « Commander », renommé « Commander avec obligation de paiement » par D9. Sur une copie au libellé adapté : 5 sur 5 passent, dont les deux « todo » de D1 (au testeur de retirer « todo » et d'adapter le libellé).
.fondateur/preuves/developpeur-site/ : essai.txt (node essai.mjs <URL> <mot de passe> <dossier>, base vide), entete.txt, captures accueil-390*.png et gestion-{320,390,1440}.png, un dossier controle_web par page.

## Dépendances
- Lot 4 : /app/ doit exister (bouton principal).
- Juriste : [à compléter : …] de confidentialité, mentions, assistance ; adresses de la ferme et du café sur l'accueil.
- Les prix, lieux, horaires et limites sont écrits en dur dans index.html et assistance.html : à changer aussi là si server/reglages.js change.

## Corrections
- D10 : corrigé, réponse enregistrée par relais.py.
- D5, partie gestion : bouton « Annuler » avec confirmation nommant la personne, 204 / 404 / 401 / sans réponse traités (404 non provoqué).
- D13 : accueil complet, phrase de limite remplacée par la date d'ouverture de la semaine suivante ; vérifié à 390 px, réponse enregistrée.
- D1, partie gestion : navigation d'après `vendredis`.

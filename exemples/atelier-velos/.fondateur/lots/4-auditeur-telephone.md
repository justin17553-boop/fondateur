---
role: auditeur-telephone
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/01-brief.md, .fondateur/lots/3-developpeur.md, README.md, public/
statut: pret
candidat: d41a4570f0d94f77
---
## Périmètre
Page de réservation sur téléphone émulé (Chromium), au clavier et par l'arbre d'accessibilité : C2, C4 (affichage), C7, C9 à C15 (affichage). Hors lot : sécurité, API, concurrence, texte juridique.

## Données
Serveur d'essai sur port libre, base dans un mktemp -d, noms et numéros inventés. Playwright global déjà présent ; rien d'installé. axe-core absent. Date du jour : 2026-12-31.

## Résultats
Aucun défaut grave. Cinq défauts mineurs A1 à A5, rendus dans la réponse au PDG (pas encore au registre). C7 tenu sur ce qui a été mesuré : 320, 390, 768, 1440 px et zoom 200 % émulé sans défilement horizontal, parcours au clavier joué jusqu'à la confirmation, contrastes des textes mesurés de 5,9 à 15,1.
A1 focus d'un radio de prestation en erreur à peine visible. A2 texte seul à 200 % : débordement de 87 px à 320, 21 px à 390, référence hors de la fiche. A3 aria-invalid perdu sur les créneaux redessinés. A4 erreurs et créneaux chargés non annoncés quand le focus ne bouge pas. A5 sans JavaScript, l'alerte colle à la première étape.
Rejeu sur d41a4570f0d94f77 : A1 à A5, enregistrés D7 à D11, réussis.

## Preuves
Rejeu : lot4-rejeu.txt, lot4-rejeu-controle-web.txt (0 défaut), captures lot4-rejeu-*.png. Sur les annonces, seul le DOM a été lu.
.fondateur/preuves/lot4-controle-web.txt et lot4-controle-web/ (0 défaut automatique) ; lot4-clavier.txt, lot4-parcours.txt, lot4-etats.txt, lot4-fin.txt, scripts lot4-*.js.txt, captures lot4-*.png.
lot4-clavier.txt et lot4-etats.txt finissent par un échec du script d'essai (prestation non cochée, créneau rempli par l'essai lui-même) ; les étapes manquantes sont dans lot4-parcours.txt et lot4-fin.txt.
Non vérifié : vrai téléphone, Safari, Firefox, clavier virtuel, VoiceOver, TalkBack, NVDA, règles axe, format de date français du champ natif.

## Dépendances
Aucune attente. Au premier passage, l'empreinte est passée à c67d797864bb980c pendant l'audit (docs/donnees-personnelles.md ajouté) ; aucun fichier de l'application n'est plus récent que la note du lot 3.

## Corrections
D7 à D11 envoyés au developpeur via le PDG, corrigés, rejoués : réussi.

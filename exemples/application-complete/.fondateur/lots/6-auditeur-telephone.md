---
role: auditeur-telephone
execution: agent
entrees: 00-cadrage.md, 01-brief.md, serveur local (port donné par le système, témoin « Temoinauditeur » relu), app/dist, app/src ; empreinte 1c109cab8ece546f
statut: conforme
---
## Périmètre
Site (4 pages), application web (/app/), gestion (/gestion) en Chromium, écran et toucher émulés, 320 à 390 px (768 par controle_web). Code natif lu, non exécuté. axe-core absent.

## Données
Clients fictifs (prénoms longs, numéro international), base temporaire. Simulés par interception : 429, semaine_changee, trop_tard, 422. Réels : reste 2, complet, refus de mot de passe, session inconnue.

## Résultats
| Point | Mesure | Verdict | Capture (preuves/telephone/) |
|---|---|---|---|
| Défilement horizontal 320/390 | largeur = fenêtre | tenu | site-accueil-320.png, app/page-320.png, gestion-liste-320.png |
| Texte 200 % à 320 | site et app 320 ; gestion 330 | D6 | gestion-200-320.png, app-200-haut-320.png |
| Cibles 44 px | toutes (hors un lien dans une phrase, assistance) | tenu | app-rempli-390.png |
| Champs | 17 px, type, autocomplete et enterkeyhint justes (app) | tenu | app-erreurs-390.png |
| Contrastes texte | minimum 5,9 app, 6,3 gestion, 6,8 site | tenu | controle-*.log |
| Contours et focus | ligne 3,3 à 4,2 ; anneau 7,8 (calculés) | tenu | gestion-liste-320.png |
| Clavier (Tab, flèches, Entrée, Échap) | ordre juste, anneau 3 px, dialogue retient et rend le focus | D3, D7 | app-dialogue-390.png |
| Messages d'envoi | alerte hors de la zone visible à 320 et 390 | D1 | app-coupure-320.png, app-429-320.png, app-changee-390.png, app-resteDeux-320.png |
| Lecteur d'écran (arbre) | noms et étiquettes présents ; erreurs quantité et lieu muettes | D2 | app-erreurs-390.png |
| Complet | casier plein, formulaire masqué ; bandeau contradictoire | D4 | app-complet-320.png, site-complet-320.png |
| Réseau coupé au chargement, gestion 401 et hors ligne | message et action présents | tenu | app-sans-reseau-320.png, gestion-horsligne-320.png |
| Encoche (marges simulées), clavier (hauteur 300) | onglets dégagés, champ visible ; émulé | tenu | app-encoche-paysage.png, app-clavier-360.png |
| Mouvement réduit | « Ma commande » : 0 animation en cours après annulation | contrôle partiel | app-troptard-320.png |

## Preuves
.fondateur/preuves/telephone/ (captures, journaux, scripts en .txt).

## Dépendances
Non essayé : iPhone, Android, VoiceOver, TalkBack, NVDA, zoom de champ Safari, vrai clavier, réseau lent, processeur bridé, double appui.
Sur appareil : 1) Commander en mode avion, voir le message sans défiler. 2) Toucher Téléphone, vérifier champ et bouton au-dessus du clavier. 3) VoiceOver/TalkBack : Commander à vide, écouter chaque erreur. 4) Encoche, portrait et paysage. 5) Police système au maximum. 6) Android : retour depuis « Ma commande » et depuis le dialogue.

## Corrections
Rejeu (app réexportée, serveur relancé, émulé) : D7, D8, D10 de corrections.md réussis (mes anciens D1 à D7), enregistrés par relais.py. Les verdicts du tableau ci-dessus sont ceux du premier passage.
Gestion à 320 px : « Annuler » 108 x 44 nommé avec le prénom ; dialogue utilisable à 320 x 256 et à 200 %, focus rendu ; « Autre vendredi » 288 x 48, 17 px, étiqueté ; aucun débordement. Captures rejeu-gestion-*.png, scripts script-rejeu1 à 3.
Réserves : natif lu seulement ; sur Android, l'alerte de chargement (`Alerte`, ui.tsx) n'a pas de région vive (non essayé) ; à 200 %, un numéro +49 dépasse sa carte de quelques pixels, sans défilement.

---
role: auditeur-telephone
execution: agent
entrees: .fondateur/01-brief.md, README.md, .fondateur/lots/5-developpeur.md, 6-developpeur.md
statut: pret
---
## Périmètre
Lot 5 : application web /app/ (320, 390, toucher, clavier, mouvement réduit) et lecture du code Android/iOS.
## Données
Serveurs d'essai locaux, bases temporaires hors projet, horloge d'essai (janvier 2027), prénoms et numéros fictifs. Chrome, mobile émulé. Empreinte reçue 8a63eb59298b3010 ; app/ et server/ ont changé pendant le passage, derniers rejeux de /app/ sur ee53dda237012658.
## Résultats
C7 (part application web) tenu sur ce qui a été joué. 4 défauts mineurs relevés au premier passage (voir Corrections).
## Preuves
.fondateur/preuves/audit-tel/ (journaux, captures, scripts .txt). Non vérifié : appareil réel, VoiceOver, TalkBack, NVDA, code natif (lu seulement).
## Dépendances
D7, D8, D9 attendent un appareil réel ou une décision du PDG.
## Corrections
D7, D8, D9, D10 envoyés.

Rejeu (empreinte 978c83c3262b5bdd, preuves/audit-tel/rejeu-app.txt, rejeu-app-controle.txt) : D10 réussi ; D7, D8, D9 bloqués faute d'appareil (code relu, conforme à la correction proposée).

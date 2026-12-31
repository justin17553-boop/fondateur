---
role: auditeur-telephone
execution: agent
entrees: .fondateur/01-brief.md, README.md, .fondateur/lots/5-developpeur.md, 6-developpeur.md
statut: pret
---
## Périmètre
Lot 6 : site, pages légales et /gestion.
## Données
Serveurs d'essai locaux, bases temporaires hors projet, horloge d'essai (janvier 2027), prénoms et numéros fictifs. Chrome, mobile émulé. Empreinte reçue 8a63eb59298b3010 ; app/ et server/ ont changé pendant le passage, derniers rejeux de /app/ sur ee53dda237012658.
## Résultats
C7 (part site et gestion) tenu à 100 % de taille de texte ; liens légaux présents depuis le site et l'application (part accès de C9). 3 défauts mineurs relevés au premier passage, corrigés (voir Corrections).
## Preuves
.fondateur/preuves/audit-tel/ (journaux, captures, scripts .txt). Non vérifié : appareil réel, VoiceOver, TalkBack, NVDA, code natif (lu seulement).
## Dépendances
aucune
## Corrections
D11, D12, D13 envoyés.

Rejeu : D11, D12, D13 réussis (empreinte 59310def6a094c24, preuves/audit-tel/rejeu-lot6.txt). Nouveau défaut mineur sur l'accueil à 200 % (voir corrections.md), envoyé au rôle site.
D16 rejoué : réussi (empreinte 61b2af832796258a). Lot 6 : aucun défaut de cet audit ouvert.

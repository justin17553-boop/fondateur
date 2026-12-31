---
role: gardien
execution: agent
entrees: .fondateur/lots/3-developpeur.md
statut: conforme
---
## Périmètre
Essai des protections sur copie locale (C3, C4, C5, effacement C6). Pas de navigateur.
## Données
Fictives, bases temporaires, ports libres.
## Résultats
Protections constatées, sauf HTTP/0.9 → 500 (mineur, C4). Observations non comptées : base existante en 644 non resserrée ; 64 connexions inactives bloquent la 65e 10 s ; quota de débit commun.
## Preuves
.fondateur/preuves/lot4-gardien-*. Non vérifié : navigateur réel, autre compte système, coupure de courant, récupération disque.
## Dépendances
aucune
## Corrections
D3 corrigé et rejoué : réussi (d41a4570f0d94f77).

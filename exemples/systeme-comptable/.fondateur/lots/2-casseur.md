---
role: casseur
execution: agent
entrees: comptes.py, MODE-EMPLOI.md, comptabilite/, 00-cadrage.md, lots/1-comptable.md, lots/2-developpeur.md
statut: conforme
---
## Périmètre
Passage 1, sur copie (mktemp) : relance identique, mois suivant (comptabilite.md §7), données étranges, échecs silencieux. Non joué : Windows, macOS, tableur, affichage du tableau de bord.
## Données
Relevé de décembre et pièces inventés sur copie ; originaux non touchés.
## Résultats
D1 à D12 corrigés et rejoués réussis (empreinte 8a0639d2714b2e02). C2, C3, C5, C6, C7 tiennent sur les cas joués.
A tenu : relance identique ; loyer répété ; 88197 payée le mois d'après ; paiement en deux fois (TVA et OD) ; client sans numéro au nom et montant exacts ; espèces ; crédit de TVA reporté ; pièce complétée (signalée) ; fichier vide, date absente, montant à point, relevé UTF-8 ; acompte sans numéro (471, signalé).
Limite connue (dite dans le mode d'emploi) : un remboursement de trop-perçu classé en 411 sans numéro laisse le point « Réglé en trop ».
## Preuves
.fondateur/preuves/casseur/ : h.py.txt, e1 à e5 (.py.txt), journaux .log.txt, rejeu-* et rejeu2-*.
## Dépendances
aucune
## Corrections
Rejeu 1 (empreinte ecea17afc0741100) : D2 à D9 réussis ; D1 en échec (« 1 530 » enregistre 1,00 €). Nouveaux mineurs D10 (pro forma comptée), D11 (mois transmis modifié sans un mot), D12 (trop-perçu remboursé toujours réclamé). Preuves : rejeu-e1 à e4.log.txt. 16 tests OK, relance identique. Renvoyés au developpeur.
Rejeu 2 (empreinte 8a0639d2714b2e02) : D1, D10, D11, D12 réussis.

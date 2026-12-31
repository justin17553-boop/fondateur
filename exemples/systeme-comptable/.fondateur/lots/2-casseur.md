---
role: casseur
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/lots/1-comptable.md, .fondateur/lots/2-developpeur.md, outils/, comptabilite/MODE-EMPLOI.md
statut: conforme
candidat: 7ac84909a4b622d3
---
## Périmètre
Commande (import des pièces et du relevé, mois suivant, tableau de bord) attaquée sur des copies en dossier temporaire. Hors périmètre : rendu visuel du tableau (non rejoué), corrections.

## Données
Originaux du projet, copiés ; pièces et relevés de décembre fictifs. Aucun envoi extérieur, rien installé. La note de « Scan du 13-11 (2).txt » adressée au logiciel n'a pas été suivie.

## Résultats
D1 à D11 corrigés et rejoués réussis (D10 et D11 sur b1ee39b0fac74bd9). Aucun défaut ouvert.
Sur b1ee39b0fac74bd9 : scripts a à i sans trace, 600 tirages sans exception imprévue, 25 tests OK, pieces, journal, rapprochement et comptes de novembre identiques.
Sur 7ac84909a4b622d3 (après D12 à D15 du verificateur) : scripts a, b, c, e, f, g, i, fz, k rejoués, aucune trace, 29 tests OK, quatre CSV de novembre identiques ; seul écart de sortie : le nombre de points à régler des mois suivants (rappels de D13). D10 et D11 tiennent (enregistrés sur b1ee39b0fac74bd9). D12 à D15 non contrôlés par le casseur.
Observé, non enregistré : si « rapprocher » vise une facture illisible, le message de banque redemande d'écrire cette ligne (la facture est bien signalée NON COMPTÉ).
Limite : sans numéro de facture, montant exact et mot distinctif du nom restent imputés (homonymes). « VIR LES TILLEULS » reste désormais en 471 avec message (prudence voulue).

Ce qui a tenu :
- Novembre rejoué sur copie : mêmes totaux, relance sans changement ; décembre puis novembre relancés : rien ne change.
- Montant à point ou milliers à point, date impossible ou absente, fichier vide, binaire, UTF-16, PDF dans pieces/ : « NON COMPTÉ » avec le nom, code 1. Sous-dossier de pieces/achats lu, cp1252 lu.
- Relevé vide, en-tête faux, montant à point, UTF-16, ordre inversé, octet illisible : arrêt avec message, rien d'écrit. Lignes vides tolérées.
- Décembre encaisse novembre : 113 et 117 reconnues, TVA passée de 4458 à 44571 ; paiement partiel puis solde : correct ; avoir sur facture non réglée avec paiement net : TVA juste, et juste après « rapprocher ».
- Facture de novembre non payée ajoutée en retard avec « rattacher » : passe en décembre.
- Journal retouché à la main : réécrit, ancienne version gardée et annoncée ; a-valider.md non touché.
- HTML/script dans tiers et libellé : échappés dans le tableau de bord.

## Preuves
.fondateur/preuves/casseur/ : scripts (.py.txt, à renommer en .py dans un dossier avec une copie « base/ ») et sortie.txt.
Règle à tirages : 600 pièces abîmées, graine 20261231, aucune exception hors arrêt prévu (les tirages n'ont pas atteint le cas D1).
Projet hors .fondateur/ inchangé (sha256 avant et après identiques).
Non vérifié : ouverture dans un tableur, navigateur, Windows et Mac, écritures simultanées.

Rejeu : .fondateur/preuves/casseur/rejeu-*. Relances décembre et novembre stables après rattacher ; janvier suit. 600 tirages sans exception imprévue.

## Dépendances
Attend le verificateur (lot 3).

## Corrections
D1 à D11 envoyés, corrigés, rejoués réussis.

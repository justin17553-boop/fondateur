---
role: developpeur
execution: agent
entrees: 00-cadrage.md, lots/1-comptable.md, comptabilite/, A-LIRE.md, pieces/, releve-novembre.csv
statut: pret
---

## Périmètre
Livré : `comptes.py` (bibliothèque standard), `tests/test_comptes.py`, `MODE-EMPLOI.md`, `comptabilite/decisions.csv` (jugements humains, repris du lot 1), `comptabilite/tableau-de-bord.html`, `comptabilite/exports/export-comptable-2026-11.txt`. Réécrits par la commande : pieces.csv, journal.csv, rapprochement.csv, comptes.csv, export-comptable.txt, a-valider.md, empreintes.txt. Originaux non modifiés.
Empreinte : e9711023d9355cf1
Lancement : `python3 comptes.py` (option `--transmis AAAA-MM`, qui écrit `comptabilite/transmis.json`). Essais : `python3 -m unittest discover -s tests`.

## Données
Reconstruction complète depuis tous les originaux (`pieces/**`, `releve*.csv`, `releves/*.csv`) et decisions.csv. Colonnes du lot 1 inchangées ; CSV en UTF-8 avec BOM. Fichiers préparés en mémoire avant écriture. Relevé incomplet, trou ou mois manquant : ARRÊT, rien n'est écrit. Mouvement présent dans deux téléchargements : compté une fois. Paiement partiel : « à vérifier », reste dû conservé, TVA au prorata (OD les mois suivants).

## Résultats
Novembre reproduit le lot 1 : 14 retenues, 1 doublon, 1 hors période ; ventes 1 406,03 ; achats 1 471,56 ; frais sans pièce 76,20 ; résultat -141,73 ; 44571 142,01, 44566 294,30, 4458 139,20, crédit 152,29 ; banque 3 180,53 ; 10 rapprochés, 1 à vérifier, 3 sans pièce ; à encaisser 835,20 ; à payer 171,60 ; 29 écritures, 72 lignes, 10 368,95.
Écarts, sans effet sur les montants : libellé de la ligne AN 471, remarques et textes de a-valider.md désormais produits par le programme ; 16 points, avec une colonne « Référence » pour les classer.

## Preuves
- `python3 -B -m unittest discover -s tests` : 22 joués, OK (novembre, relance identique, un décembre inventé, relevé en double ou troué, pièce illisible puis saisie, arrivée après envoi, prorata, montants, D1 à D14).
- `compta.py controle ... --periode 2026-11 --soldes 4120,55 3180,53 --pieces pieces` : 0 défaut, 9 à revoir (les mêmes qu'au lot 1).
- `sha256sum --quiet -c comptabilite/empreintes.txt` : rien. `projet.py controle` : 3 sur 3.
- `controle_web.mjs` sur le tableau de bord : 0 défaut à 320, 390, 768, 1440 px et zoom 200 % ; axe-core absent ; captures 390 et 1440 regardées dans `.fondateur/preuves/developpeur`.
- Non joué : Windows, macOS, ouverture des CSV dans un tableur, `--transmis` sur le vrai dossier.

Limites :
- Seules les factures `.txt` à la présentation de novembre sont lues ; photo, PDF ou autre présentation : « à vérifier » puis `saisie`.
- Une pièce tardive n'est reportée que si le mois a été déclaré `--transmis` ; les écritures d'un mois transmis peuvent encore changer si l'on ajoute ensuite une décision ou une pièce qui le touche : un point urgent le signale.
- Acompte reçu avant la facture : non signalé comme tel (la ligne sort sans pièce, la TVA de l'acompte est à traiter avec le comptable).
- Facture d'avant novembre payée plus tard (88197) : le 401 est soldé sans écriture d'achat ; un point demande au comptable, décision `comptabiliser` disponible.
- Client qui paie sans numéro : rapproché seulement si nom et montant exact désignent une seule facture.

## Dépendances
Aucun paquet installé ni téléchargé. Python 3.9 ou plus (joué en 3.13).

## Corrections
D1 à D12 du casseur corrigés (D1 au deuxième essai) ; D13 et D14 du vérificateur corrigés ; à la demande du coordinateur, ligne note dans decisions.csv sur le dépôt Chorus Pro de FV-2026-113 (à vérifier, sans changement de code) et répondus dans `.fondateur/corrections.md`. Essais e1 à e4 rejoués sur copie (`preuves/developpeur/rejeu-*.log.txt`) ; sorties de novembre identiques avant et après. `controle_web.mjs` non rejoué : la page de novembre n'a pas changé.
Aussi corrigé à la relecture : une facture au numéro tout en chiffres citée par `rapprocher` était prise pour un compte ; une valeur non comprise de `piece` ou `comptabiliser` était ignorée sans point.

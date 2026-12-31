---
role: developpeur
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/lots/1-comptable.md, comptabilite/, pieces/, releve-novembre.csv, A-LIRE.md
statut: pret
candidat: 476bcbb7e3434fde
---
## Périmètre
Commande unique qui reconstruit un mois depuis les originaux et decisions.csv, tableau de bord HTML, export, mode d'emploi, tests. Hors périmètre : PDF ou photos (signalés, non lus), plusieurs taux de TVA sur une facture, avoirs fournisseurs, soldes d'ouverture, déclaration.

Commande, depuis la racine : `python3 outils/compta_atelier.py --mois 2026-11` (option `--dossier` pour travailler sur une copie).

## Données
Fournies : pièces, relevé, livres et règles du lot 1. Essais de décembre : pièces fictives, en dossier temporaire seulement. Dates de dépôt de TVA : reprises du lot 1 (extraits de recherche), non relues. Rien téléchargé ni installé.

## Résultats
- outils/ : compta_atelier.py (commande, fichiers), lecture.py (originaux, décisions), calcul.py (journal, rapprochement, TVA, points), tableau_de_bord.py, test_compta.py.
- comptabilite/ : tableau-de-bord.html, MODE-EMPLOI.md. decisions.csv complété de 7 lignes (premier_mois, 1 libelle_vente, 2 libelle_achat, 3 remarque_banque). a-valider.md jamais écrit par le programme.
- Arborescence : premier mois (novembre) dans comptabilite/, les suivants dans comptabilite/AAAA-MM/.
- Choix au-delà des règles du lot 1, à valider par le comptable : numérotation des écritures continuée dans l'année (décembre commence à VE9, AC7, BQ15) ; écriture OD datée du dernier jour du mois, une paire de lignes par facture ; règlement partiel d'un service : TVA au prorata ; achat de service non payé (comptes 61x, 62x) en 4458 ; libellé de banque inconnu en 471 avec message.
- Sorties : codes 0 fait, 1 fait mais un original non compté, 2 arrêt sans rien écrire. Un fichier produit remplacé est gardé dans anciennes-versions/.
- Fichier arrivé après la production de son mois : nommé dans le mois demandé. Rattaché à ce mois et déjà payé : écriture OD qui solde le compte d'attente.
- Un numéro de vente ne sert qu'une fois. Un nom de tiers seul n'impute pas un montant différent.
- Facture rectificative (« annule et remplace N ») aux mêmes montants : non comptée en plus. Mouvements sans pièce des mois précédents rappelés jusqu'à une ligne justifie.
- Les mois précédents sont recalculés depuis les originaux ; si leur journal ou leur rapprochement ne correspond plus aux fichiers, arrêt avec la conduite à tenir.
- La note de « Scan du 13-11 (2).txt » adressée au logiciel n'est pas suivie ; elle apparaît dans les points à régler.

## Preuves
- Comparaison sur copie : pieces.csv, journal.csv, rapprochement.csv, comptes.csv, export-comptable.txt, empreintes.txt identiques octet pour octet à ceux du comptable ; relance sans changement.
- `python3 -m unittest discover -s outils` : 31 tests, OK (dont les cas D1 à D17 du casseur et du vérificateur) (dont 60 paires de mois et 500 relevés abîmés tirés à graine fixe 20261231 ; Hypothesis absent).
- `compta.py controle` : 0 défaut, 8 à revoir (les mêmes qu'au lot 1). Export identique à `compta.py export`.
- `sha256sum --quiet -c comptabilite/empreintes.txt` : rien à signaler.
- `controle_web.mjs` : 0 défaut à 320, 390, 768, 1440 px et zoom 200 % ; à 360 px clair et sombre, sections dépliées : largeur de défilement 360, aucune requête réseau. Captures dans .fondateur/preuves/tableau/.
- `projet.py controle` : 3 contrôles réussis sur 3.
- Décembre fictif : FV-2026-113 et 117 reconnues, TVA 139,20 passée de 4458 à 44571, novembre inchangé ; fournisseur et désignation inconnus : arrêt avec la ligne à ajouter.
Non vérifié : autres navigateurs que Chromium ; axe-core (absent) ; Windows et Mac ; versions de Python autres que 3.13 ; un vrai décembre ; essai par sabotage du code.

## Dépendances
D1 à D15 rejoués réussis par leurs contrôleurs ; attend le rejeu de D16 et D17 par le verificateur.

## Questions
- Q1 (comptable) : facture mêlant service et marchandise, non encaissée à la fin du mois : quelle TVA en 44571 ? En attendant : arrêt du mois, avec la ligne tva_non_reglee à ajouter (separer, 44571 ou 4458). Réponse : comptable : garder l’arrêt avec choix humain (separer = ventilé, 44571 = tout bien, 4458 = tout service) ; aucun changement de code ; point ajouté dans a-valider.md.

## Corrections
D1 à D11 reçus du casseur, D12 à D17 du vérificateur, reproduits, corrigés (détail dans .fondateur/corrections.md). Ses scripts rejoués sur la version corrigée : aucune trace Python. Limite : sans numéro, un montant exact avec un mot distinctif d'un tiers dont le nom ne dit pas la nature (un particulier homonyme, par exemple) reste imputé.

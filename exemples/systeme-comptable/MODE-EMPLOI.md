# Mode d'emploi des comptes de l'atelier

> Brouillon préparé avec une IA, à faire valider par un expert-comptable ou une personne compétente en comptabilité avant toute déclaration.

## Chaque mois, en trois gestes

1. **Déposer les factures** du mois, sans effacer les anciennes :
   - ce que vous vendez (factures et avoirs) dans `pieces/ventes` ;
   - ce que vous achetez dans `pieces/achats`.
2. **Déposer le relevé de la banque** à côté de `comptes.py`, au format CSV, sous un nom qui commence par `releve` (accents et majuscules sans importance), par exemple `releve-decembre.csv`. Un autre fichier CSV posé là n'est pas lu, et le tableau de bord le signale. Gardez les anciens. Ne l'ouvrez pas pour l'enregistrer à nouveau.
3. **Lancer la commande.** Ouvrez le terminal dans le dossier de l'atelier et tapez `python3 comptes.py` (sous Windows : `py comptes.py`). Il faut Python, rien d'autre.

Ouvrez ensuite `comptabilite/tableau-de-bord.html` par un double-clic.

Vous pouvez relancer autant de fois que vous voulez : rien n'est compté deux fois. Si un message commence par `ARRÊT`, aucun fichier n'a été changé : lisez-le (relevé manquant, fichier ouvert dans un autre logiciel...).

**Limite importante :** le programme lit les factures au format texte (`.txt`), présentées comme celles de novembre. Une photo, un PDF ou une autre présentation sort « à vérifier » : vous tapez alors les montants (voir « saisie » plus bas).

## Envoyer au comptable

Dans `comptabilite/` :

- `exports/export-comptable-2026-11.txt` : le mois seul ;
- `export-comptable.txt` : tout depuis le début ;
- `a-valider.md` : les questions à régler.

Une fois le mois envoyé, tapez `python3 comptes.py --transmis 2026-11`. Une facture de novembre retrouvée plus tard sera alors comptée au mois suivant, et signalée. Si les écritures d'un mois envoyé changent quand même, un point urgent vous le dit : renvoyez l'export, puis retapez la même commande.

## Les « à vérifier »

Le programme ne devine pas. Regardez « Ce qui reste à régler » sur le tableau de bord : chaque point dit quoi faire. Une facture « à vérifier » **n'est pas comptée** tant que vous n'avez pas répondu.

## Noter votre décision

Ouvrez `comptabilite/decisions.csv` avec votre tableur (séparateur : point-virgule). Ajoutez une ligne, enregistrez au format CSV, relancez. Les colonnes sont : `quoi ; cle ; valeur ; qui_et_quand ; pourquoi`.

| Situation | quoi | cle | valeur |
|---|---|---|---|
| Nouveau fournisseur | `fournisseur` | son nom exact | numéro de compte (demandez au comptable) |
| Un libellé de banque qui revient sans facture | `banque` | un bout du libellé | numéro de compte |
| Dire ce que paie une ligne de banque | `rapprocher` | date et montant : `27/11/2026 60,00` | `FV-2026-120` ou `FV-1 + FV-2`, ou un numéro de compte |
| Facture réglée en espèces | `paiement` | numéro de la facture | date puis montant : `04/12/2026 547,20` (ajoutez `108` ou `455` si payé avec de l'argent personnel, et écrivez alors les centimes : `1200,00 455`) |
| Facture que le programme ne sait pas lire | `saisie` | nom du fichier | `numero=A1 \| date=12/12/2026 \| tiers=Nom \| sens=achat \| ht=10,00 \| tva=2,00` (pour un avoir, ajoutez `\| nature=avoir`) |
| Deux fichiers pour la même facture | `piece` | nom du fichier | `retenue`, `doublon` ou `ecartee` |
| Vente de marchandise (et non un service) | `compte` | numéro de la facture | `707` |
| Vieille facture à compter quand même | `comptabiliser` | numéro de la facture | le mois : `2026-12` |
| Point réglé | `traite` | la « référence » lue dans `a-valider.md` | ce qui a été fait |
| TVA déposée | `tva_declaree` | `2026-11` | la date du dépôt |
| Crédit de TVA d'avant novembre | `credit_tva_initial` | `2026-11` | le montant |

Comptes utiles pour l'argent sans facture, à confirmer avec le comptable : `108` argent à vous (entreprise individuelle), `455` argent d'un associé, `164` emprunt, `530` caisse, `580` virement entre vos comptes, `471` « je ne sais pas encore ».

Ventes au comptant déposées à la banque : notez chaque facture avec `paiement`, puis classez le dépôt avec `rapprocher` en `530`. Si une ligne `banque` classe déjà ce libellé, votre ligne `rapprocher` passe avant elle.

Remboursement d'une somme reçue ou payée en trop : notez-le avec `rapprocher` et le **numéro de la facture** (pas `411` ni `401`), si le programme ne l'a pas reconnu seul.

## À ne pas faire

- Modifier ou renommer une facture ou un relevé déjà déposé (le programme le signale).
- Corriger à la main les autres fichiers de `comptabilite/` : ils sont réécrits à chaque fois. Seul `decisions.csv` est à vous.
- Effacer `decisions.csv` ou `transmis.json`. Sauvegardez de temps en temps tout le dossier.

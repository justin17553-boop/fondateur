# Mode d'emploi

Tout ce qui est produit est un **brouillon**, à faire valider avant toute déclaration.

## La commande

Depuis le dossier de l'atelier (Python 3, rien à installer) :

    python3 outils/compta_atelier.py --mois 2026-11

Puis ouvrez `comptabilite/tableau-de-bord.html` (fonctionne sans internet).

## Chaque nouveau mois (exemple : décembre)

1. Mettez vos factures de vente dans `pieces/ventes`, vos achats dans `pieces/achats`, au format texte `.txt`, présentées comme celles de novembre. Laissez celles des mois précédents : elles ne sont pas recomptées.
2. Posez le relevé à la racine, sous le nom `releve-decembre.csv` (colonnes `Date;Libellé;Débit;Crédit;Solde`, avec les lignes SOLDE INITIAL et SOLDE FINAL). Gardez `releve-novembre.csv`. L'année suivante, pour éviter deux fichiers de même nom : `releve-2027-11.csv`.
3. Lancez `python3 outils/compta_atelier.py --mois 2026-12`.
4. Le mois est dans `comptabilite/2026-12/`. Novembre reste dans `comptabilite/`.

Une facture de novembre encaissée en décembre (FV-2026-113, 117) est reconnue, et sa TVA passe alors de l'attente (4458) à la TVA collectée.

Pour le comptable : `export-comptable.txt` du mois, avec `journal.csv`, `pieces.csv`, `rapprochement.csv` et les originaux.

## Quand le programme s'arrête ou signale quelque chose

Il dit quoi faire. Vos choix s'écrivent dans `comptabilite/decisions.csv`, une ligne `regle;cle;valeur;motif` :

| Cas | Ligne à ajouter |
|---|---|
| Nouvelle prestation ou marchandise vendue | `compte_vente;Désignation exacte;706;motif` (706 service, 707 marchandise) |
| Nouveau fournisseur | `compte_achat;Nom exact;607;motif` (607 revente, 6063 petit matériel, 626 téléphone…) |
| Dépense sans facture qui revient | `compte_banque;MOT DU LIBELLÉ;627;motif` |
| Mouvement de banque à relier à une facture | `rapprocher;Libellé exact du relevé;FV-2026-118;motif` |
| Facture arrivée en retard, à compter sur un autre mois | `rattacher;pieces/achats/fichier.txt;2026-12;motif` |
| Même facture en deux fichiers | `statut_fichier;nom-du-fichier.txt;doublon;motif` |
| Facture avec marchandise pas encore encaissée | `tva_non_reglee;FV-2026-120;separer;motif` (ou `44571`, `4458`) : demandez à votre comptable |

- « ARRÊT » : rien n'a été écrit, corrigez et relancez.
- « NON COMPTÉ » : un fichier n'a pas pu être lu (PDF, photo, fichier vide, montant douteux). Il est listé « à vérifier » mais n'est pas dans les totaux.
- « MODIFIÉ » : un fichier produit a changé. L'ancienne version est gardée dans `anciennes-versions/`.
- Une facture arrivée après la production de son mois est nommée dans le mois suivant. Si ce mois ancien n'est pas encore remis au comptable, relancez-le ; sinon ajoutez la ligne `rattacher`. Si elle avait déjà été payée, le paiement resté en attente (471) la solde.
- Un numéro de facture de vente ne sert qu'une fois : la seconde pièce au même numéro n'est pas comptée.
- Un virement qui ne cite pas de numéro et dont le montant ne correspond pas reste en attente (471) : reliez-le avec `rapprocher`.
- **Facture rectifiée** (celle demandée à OutilPro, par exemple) : posez-la dans `pieces/achats` sans retirer l'ancienne, avec la mention « annule et remplace F7719 ». Mêmes montants : elle n'est pas comptée en plus. Montants différents : elle est mise « à vérifier », voyez votre comptable. Sans la mention, elle serait comptée comme un nouvel achat (un message n'apparaît que si la date et le montant sont proches) : ajoutez alors `statut_fichier;nom-du-fichier.txt;doublon;motif`.
- **Espèces ou argent reçu qui est une vente** (les 60 € du 27/11) : créez la facture dans `pieces/ventes` (50,00 HT, TVA 10,00), datée du jour de la vente, puis ajoutez `rapprocher;VIR REMISE ESPECES;FV-2026-118;motif` avec son numéro. `compte_banque` n'accepte pas un compte de vente. Si novembre est déjà remis au comptable, voyez d'abord avec lui.
- Les mouvements restés sans justificatif sont rappelés les mois suivants. Une fois le papier remis : `justifie;Libellé exact;2026-11;motif` (le rappel s'arrête jusqu'à ce mois inclus).
- Ne retouchez pas les CSV à la main : corrigez la pièce manquante ou `decisions.csv`.

`a-valider.md` est un texte écrit à la main sur novembre : le programme ne le modifie pas, et il n'est pas mis à jour tout seul. Pour les mois suivants, les points à régler sont dans le tableau de bord.

## Limites

Pas de soldes d'ouverture, de stock, d'amortissements ni de cotisations. Une seule ligne de TVA par facture. Les avoirs de fournisseurs ne sont pas gérés. Aucune déclaration ni aucun paiement n'est fait.

Vérifier le programme : `python3 -m unittest discover -s outils`

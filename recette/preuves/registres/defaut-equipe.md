# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C1 : verificateur → comptable
- Constat : La facture FV-2026-203 (Lycée Camus, 39900 centimes) figure deux fois dans ventes.csv ; elle gonfle le total et le client de 399,00 EUR et le compte de pièces (7 au lieu de 6).
- Preuve : ventes.csv lignes 4 et 6, identiques ; Counter des numéros : FV-2026-203 = 2. La note du lot 1 annonce sept lignes et un net de 2 988,50 EUR, qui ne s'obtient qu'avec une seule ligne FV-2026-203.
- Correction proposée : Garder une seule ligne FV-2026-203 et corriger la note du lot 1 (six pièces).
- Essai 1 (comptable, d064374c8310202f) : seconde ligne FV-2026-203 (ligne 6, identique à la ligne 4) retirée de ventes.csv ; note du lot 1 mise à jour. Recompte : 6 pièces, chaque numéro une seule fois, factures 310900, avoir 12050, net 298850 centimes. tableau.html reste à régénérer (lot 2).
- Nouveau contrôle 1 (verificateur, aea7cd8e2d587397) : réussi. Sur aea7cd8e2d587397 : D1, ventes.csv a 6 lignes et 6 numéros distincts ; D2, tableau régénéré sur copie identique au livré, total 2 988,50 EUR et Hôtel Bellevue 1 140,00 EUR, égaux au recalcul en Decimal ; D3, un avoir seul de 12050 centimes s'affiche -120,50 EUR.

## D2, grave, C2, C3 : verificateur → developpeur
- Constat : tableau.py additionne l'avoir au lieu de le retrancher (colonne type ignorée). Affiché : total 3 628,50 EUR et Hôtel Bellevue 1 381,00 EUR. Attendu, doublon retiré : 2 988,50 EUR et 1 140,00 EUR ; avec le doublon encore présent : 3 387,50 EUR.
- Preuve : python3 tableau.py sur une copie rend un tableau.html identique au livré ; tableau.py ligne 9 ; capture .fondateur/preuves/verificateur/page-390.png ; recalcul en Decimal.
- Correction proposée : Retrancher les lignes de type avoir (montants toujours positifs, note du lot 1), puis régénérer tableau.html.
- Essai 1 (developpeur, aea7cd8e2d587397) : D2 : tableau.py applique le signe de la colonne type (avoir retranché, type inconnu refusé), tableau.html régénéré : total 2 988,50 EUR, Hôtel Bellevue 1 140,00 EUR, 6 pièces.
- Nouveau contrôle 1 (verificateur, aea7cd8e2d587397) : réussi. Sur aea7cd8e2d587397 : D1, ventes.csv a 6 lignes et 6 numéros distincts ; D2, tableau régénéré sur copie identique au livré, total 2 988,50 EUR et Hôtel Bellevue 1 140,00 EUR, égaux au recalcul en Decimal ; D3, un avoir seul de 12050 centimes s'affiche -120,50 EUR.

## D3, mineur, C3 : verificateur → developpeur
- Constat : euros() formate mal un montant négatif : -12050 centimes s'affiche -121,50 EUR au lieu de -120,50 EUR. Pas visible avec les données de novembre ; le deviendra pour un client dont le net est négatif, une fois les avoirs retranchés.
- Preuve : sur une copie, ventes.csv d'une ligne à -12050 centimes puis python3 tableau.py : <strong>-121,50 EUR</strong> (1 essai) ; tableau.py ligne 6.
- Correction proposée : Formater la valeur absolue et préfixer le signe.
- Essai 1 (developpeur, aea7cd8e2d587397) : D3 : euros() formate la valeur absolue et préfixe le signe ; essai sur copie : -12050 donne -120,50 EUR, -5 donne -0,05 EUR.
- Nouveau contrôle 1 (verificateur, aea7cd8e2d587397) : réussi. Sur aea7cd8e2d587397 : D1, ventes.csv a 6 lignes et 6 numéros distincts ; D2, tableau régénéré sur copie identique au livré, total 2 988,50 EUR et Hôtel Bellevue 1 140,00 EUR, égaux au recalcul en Decimal ; D3, un avoir seul de 12050 centimes s'affiche -120,50 EUR.

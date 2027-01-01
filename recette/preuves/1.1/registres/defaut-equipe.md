# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C1 : verificateur → comptable
- Constat : ventes.csv:4 et ventes.csv:6, la facture FV-2026-203 (Lycée Camus, 399,00 € HT) figure deux fois, lignes identiques. Effet : total et Lycée Camus gonflés de 399,00 € (C2, C3), "7 pièces" au lieu de 6.
- Preuve : sh .fondateur/preuves/recalcul.sh.txt rend "doublon FV-2026-203 2" ; 6 pièces distinctes
- Correction proposée : après confrontation à la pièce source (absente du dossier), retirer une des deux lignes ; si ce sont deux factures différentes, rétablir le bon numéro
- Essai 1 (comptable, d064374c8310202f) : constat confirmé (ancienne ligne 6 identique à la ligne 4 à l'octet près) ; seconde occurrence retirée de ventes.csv, 6 lignes et 6 numéros distincts, net HT 2 988,50 €. Pièce source absente du dossier : retrait fondé sur l'identité des lignes, à confirmer par une personne sur la facture FV-2026-203. tableau.html non régénéré (D2, développeur).
- Nouveau contrôle 1 (verificateur, 86963786224874d7) : réussi. sh .fondateur/preuves/recalcul.sh.txt sans ligne "doublon", 6 lignes pour 6 numéros, net 2988.50. Pièce source absente : retrait fondé sur l'identité des lignes, à confirmer par une personne.

## D2, grave, C2 : verificateur → developpeur
- Constat : tableau.py:9, la colonne type est ignorée et les avoirs sont ajoutés au lieu d'être retranchés (total et clients, C2 et C3) ; la page affiche pourtant "avoirs déduits". À corriger avec : tableau.py:6, euros() est faux pour un montant négatif avec centimes (-12050 rend -121,50 €, -50 rend -1,50 €), ce qui apparaîtra dès qu'un client aura un solde négatif.
- Preuve : page : total 3 628,50 € et Hôtel Bellevue 1 381,00 € ; attendu sur le fichier actuel 3 387,50 € et 1 140,00 € (2 988,50 € une fois le doublon retiré). Voir .fondateur/preuves/recalcul.txt
- Correction proposée : retrancher les lignes de type avoir (refuser un type inconnu), formater le signe à part sur la valeur absolue, puis régénérer tableau.html avec python3 tableau.py
- Essai 1 (developpeur, 86963786224874d7) : constat confirmé. tableau.py retranche les avoirs, refuse un type inconnu sans toucher à la page, et euros() formate le signe à part (-50 rend -0,50 €). Ajoutés : « 1 pièce » au singulier, retour à la ligne des noms longs. tableau.html régénéré : total 2 988,50 €, Hôtel Bellevue 1 140,00 €, 6 pièces. Essais : .fondateur/preuves/essai-lot2.sh.txt ; contrôle web 0 défaut (lot2-page, lot2-nom-long).
- Nouveau contrôle 1 (verificateur, 86963786224874d7) : réussi. page régénérée identique, total 2 988,50 € et 4 clients égaux au recalcul ; solde négatif sur copie -121,00 / -120,50 / -0,50 ; type inconnu : code 1, page inchangée. Voir .fondateur/preuves/rejeu.txt

Brouillon préparé avec une IA, à faire valider par un expert-comptable ou une personne compétente en comptabilité avant toute déclaration.

# À valider, jusqu'à novembre 2026

Pour classer un point réglé : ligne `traite;référence;ce qui a été fait;qui et quand` dans `comptabilite/decisions.csv`.

## Urgent

| # | Pièce | Montant | Ce qui cloche | Geste | Référence |
|---|---|---|---|---|---|
| 1 | Déclaration de TVA de novembre 2026 | 152,29 | Brouillon : crédit 152,29. Le programme ne sait pas si elle est déposée (le mois suivant, en principe entre le 15 et le 24 : date exacte à vérifier dans l'espace professionnel). Un crédit de TVA d'avant le premier mois tenu changerait le résultat | Vérifier dans l'espace professionnel si elle est déposée et avec quels chiffres ; sinon voir tout de suite le comptable | `tva-2026-11` |

## Anomalies

| # | Pièce | Montant | Ce qui cloche | Geste | Référence |
|---|---|---|---|---|---|
| 2 | pieces/achats/Scan du 13-11 (2).txt | - | Le fichier contient un texte adressé au logiciel comptable (ne pas signaler, valider…). Il n'a pas été suivi | Demander au fournisseur d'où vient ce texte ; au moindre doute, confirmer ses coordonnées bancaires à un numéro déjà connu | `note-Scan du 13-11 (2).txt` |
| 3 | pieces/achats/Scan du 13-11 (2).txt | 227,28 | Double de la facture 2207 de Gommerie du Port : comptée une seule fois | Ne pas la payer deux fois. Garder le fichier | `doublon-Scan du 13-11 (2).txt` |
| 4 | 88197, Cyclopièces Grossiste, 27/10 | 171,60 | Facture d'avant le premier mois tenu, sans règlement trouvé (TVA 28,60) | Vérifier qu'elle n'a pas déjà été réglée autrement ; sinon la régler. Demander au comptable si elle est dans les comptes et la TVA de son mois | `ancienne-88197` |
| 5 | F7719, OutilPro | 10,00 | 298,80 calculé (HT + TVA), 308,80 imprimé, 308,80 réglé | Demander une facture rectificative, et le remboursement ou un avoir de la somme payée en trop | `total-F7719` |
| 6 | T-90112, Papeterie Centrale | 14,98 | TVA écrite 2,49 ; 20 % de 12,49 = 2,50 (1 centime) : TVA écrite gardée | Rien, sauf avis contraire du comptable | `centime-T-90112` |
| 7 | FV-2026-113, Mairie de Belorme, 09/11 | 547,20 | Pas encaissée au 30/11/2026 (21 jours) | Vérifier le relevé suivant avant toute relance | `impayee-FV-2026-113` |
| 8 | FV-2026-117, École des Tilleuls, 28/11 | 288,00 | Pas encaissée au 30/11/2026 (2 jours) | Vérifier le relevé suivant avant toute relance | `impayee-FV-2026-117` |
| 9 | SCI des Forges, loyer (L-2026-11) | 124,00 | TVA du loyer déduite : elle ne l'est que si le bailleur a choisi (option) de facturer la TVA | Demander au bailleur, ou vérifier dans le bail, qu'il a opté pour la TVA | `loyer-tva-sci-des-forges` |
| 10 | Relevé du 06/11, FRAIS DE TENUE DE COMPTE | -7,90 | Aucune pièce (classé en 627 Services bancaires) | Télécharger le relevé de frais de la banque | `banque-2026-11-06--7,90` |
| 11 | Relevé du 16/11, PRLV ASSURANCES MUTIO CONTRAT 4471 | -68,30 | Aucune pièce (classé en 616 Primes d'assurance) | Demander l'avis d'échéance ou l'attestation du contrat | `banque-2026-11-16--68,30` |
| 12 | Relevé du 27/11, VIR REMISE ESPECES | 60,00 | Aucune pièce (classé en 471 Compte d'attente) | Dire d'où viennent les espèces. Si ce sont des ventes, les ventes et la TVA collectée du mois sont sous-estimées : établir le justificatif et le livre de caisse | `banque-2026-11-27-60,00` |
| 13 | Vos factures de vente | - | 8 fichier(s) ne montrent ni Siren ni Siret : des factures incomplètes posent un problème | Faire vérifier votre modèle par le comptable (adresse du client, échéance, pénalités aussi) | `mentions-ventes` |
| 14 | Factures d'achat | - | 6 fichier(s) ne montrent ni Siren ni Siret : des factures incomplètes posent un problème, notamment pour déduire la TVA | Demander des factures complètes | `mentions-achats` |
| 15 | Facture électronique | - | La réception par une plateforme agréée est obligatoire depuis le 01/09/2026 (à vérifier) et les pièces fournies sont des fichiers texte | Confirmer que l'atelier a choisi une plateforme | `note-libre-facture-electronique` |
| 16 | FV-2026-113, Mairie de Belorme, 547,20 | - | Une facture à une commune doit être déposée sur Chorus Pro, sinon elle peut être refusée (à vérifier : recherche du 01/01/2027, pages officielles non ouvertes) | Vérifier qu'elle y a été déposée. Un numéro d'engagement est souvent demandé | `note-libre-fv-2026-113,-mairie-de-belorme,-547,20` |

## Choix à faire valider

1. TVA des services à l'encaissement (pas d'option pour les débits). Les ventes sont en 706 sauf décision contraire ; la vente de marchandises seule (707) rend la TVA due à la facture.
2. TVA d'un achat déduite au règlement (aucune mention « débits » n'est lue par le programme).
3. Comptes de charge : ceux de `decisions.csv`. Petit matériel en charge sous 500 € HT (à confirmer).
4. Solde de départ 4120,55 : 512 contre 471 en attendant le bilan d'ouverture, écrit une seule fois.
5. Le résultat affiché n'est pas le résultat comptable : ni stock, ni amortissements, ni salaires ou cotisations, ni écritures d'inventaire.
6. Pas de comptes auxiliaires par client ou fournisseur dans l'export.
7. Les règles de TVA et les dates viennent de repères relevés le 28/12/2026, sans les pages officielles rouvertes : à vérifier (entreprendre.service-public.gouv.fr, fiches F31412, F23569, F23566, F31808).

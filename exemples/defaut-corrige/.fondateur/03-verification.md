---
role: verificateur
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/02-realisation.md, .fondateur/corrections.md, .fondateur/lots/1-comptable.md, .fondateur/lots/2-developpeur.md, ventes.csv, tableau.py, tableau.html
candidat: 86963786224874d7
statut: conforme
---
| Critère | Résultat | Preuve (commande et sortie, capture, fichier:ligne) |
|---|---|---|
| C1 : chaque pièce figure une seule fois dans `ventes.csv` | réussi | `sh .fondateur/preuves/recalcul.sh.txt` : aucune ligne « doublon ». 6 lignes pour 6 numéros. Vaut pour le fichier : les pièces sources sont absentes. |
| C2 : le total du tableau est le net HT, factures moins avoirs | réussi | Page : 2 988,50 €. Recalcul par awk : 2 988,50 €. Régénérée sur une copie, la page est identique à tableau.html (`cmp`). Avec un solde négatif sur copie, le total affiche -121,00 €, comme attendu. |
| C3 : chaque client affiche son net HT | réussi | Les 4 clients sont égaux au recalcul : Club Nautique 1 352,00 €, Hôtel Bellevue 1 140,00 €, Lycée Camus 399,00 €, Mme Rosalie Quint 97,50 €. Sur copie, les soldes -120,50 € et -0,50 € sont justes. |
| C4 : la page se lit à 320 px sans défilement horizontal | réussi | `controle_web.mjs` aux largeurs 320, 360, 390, 768, 1440 et au zoom 200 % : 0 défaut. Capture .fondateur/preuves/rejeu/page-320.png regardée. |

## Retouches du développeur, essayées sur copie
- Type inconnu (`remise`, `Avoir` avec majuscule, vide) : le script sort en code 1, nomme la pièce et laisse la page existante intacte.
- Une seule ligne : « 1 pièce ».
- Deux noms sans espace d'environ 55 caractères, avec des montants à sept chiffres, à 320 px et au zoom 200 % : 0 défaut. Les noms passent à la ligne au milieu du mot et restent lisibles (.fondateur/preuves/rejeu-nom-long/page-320.png).
- `projet.py controle` sur une copie : 2 contrôles réussis sur 2.

## Défauts
| Défaut | Gravité | État |
|---|---|---|
| D1 : facture FV-2026-203 en double | grave | corrigé, rejoué : réussi |
| D2 : avoirs ajoutés au lieu d'être retranchés, montants négatifs mal formatés | grave | corrigé, rejoué : réussi |

Aucun nouveau défaut constaté.

## Demande et résultat
| Promesse | Où je le constate | Résultat |
|---|---|---|
| « contrôlé par quelqu'un qui ne l'a pas fait » | ce rapport | tenu |
| « que celui qui en est responsable le corrige » | corrections.md : D1 par le comptable, D2 par le développeur | tenu |
| « et qu'on revérifie » | rejeu D1 et D2, C1 à C4 rejoués | tenu |

## Réserves (non vérifié)
- Les pièces sources ne sont pas dans le dossier. Je ne peux donc pas vérifier :
  - que les montants, dates, clients et types sont exacts ;
  - qu'aucune facture ni aucun avoir de novembre ne manque ;
  - que FV-2026-203 correspond à une seule vente. La ligne a été retirée parce qu'elle était identique à une autre. À confirmer par une personne.
- Règles d'accessibilité axe non jouées (axe-core absent).
- Rendu vérifié avec le seul navigateur utilisé par le script de contrôle.

## Verdict
conforme : C1 à C4 réussis, aucun défaut ouvert. L'empreinte est la même au début et à la fin (86963786224874d7).

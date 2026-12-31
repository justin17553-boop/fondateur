# Abonnement Quai + Phare : les calculs

## Verdict : NE TIENT PAS tel que décrit dans notes.md

À -10 % avec livraison offerte, un colis laisse **2,36 € HT**, contre 11,53 € pour les deux mêmes sachets en boutique (calculé).

- **Si le client paie aujourd'hui la livraison en ligne** (cas A), si les 22 clients réguliers basculent et qu'**aucun nouvel abonné** n'arrive, la perte est de **116,47 € par mois**. Il faudrait 50 nouveaux pour l'annuler, soit 72 abonnés : au-delà du plafond de 60.
- **Si la livraison est déjà offerte** (cas B), la même bascule sans nouvel abonné ne perd que 10,39 € par mois et 5 nouveaux abonnés l'annulent. Seulement dans ce cas, le verdict devient « tient si au moins 5 nouveaux », pour un gain faible : 79,34 € par mois à 60 abonnés (34,48 € si les commandes actuelles sont expédiées et comptent dans les 60), et presque rien si les coûts montent de 15 %.

**Un « nouvel abonné » est ici quelqu'un qui n'achetait nulle part**, ni en ligne ni en boutique. Un client de boutique qui s'abonne fait perdre de la marge : -9,17 € par mois port offert, -2,58 € port payé, -2,47 € en retrait (C, s'il achetait déjà les deux sachets chaque mois, E). Combien le feraient est inconnu : aucune donnée de boutique. Tous les gains ci-dessous sont donc trop favorables s'il y en a.

**À confirmer avant tout : que paie aujourd'hui un client en ligne pour la livraison ?** Les 211 montants de l'export valent exactement sachets x prix : il ne contient aucun frais de port, ce qui ne dit pas s'ils sont facturés à part ou offerts.

**Ce qui changerait le verdict** : garder les -10 % mais faire payer le port (25,52 € TTC, marge 8,96 €) ou proposer le retrait en boutique (18,45 € TTC, marge 9,06 €). La demande à ces conditions reste inconnue, et ces marges ne valent en plein que pour de vrais nouveaux.

Origine : **F** fourni (notes.md, commandes.csv), **C** calculé, **E** estimé. Montants HT sauf mention TTC. TVA 5,5 % (F).

## 1. Marge d'un colis

| Poste | € | Origine |
|---|---:|---|
| Prix abonné TTC : (9,50 + 11,00) - 10 % | 18,45 | C |
| Prix HT | 17,49 | C |
| Café 3,10 + 3,90 | -7,00 | F |
| Emballage et étiquette, 2 x 0,45 | -0,90 | F |
| Transport 5,20 + carton et préparation 1,50 | -6,70 | F |
| Paiement : 1,5 % du TTC + 0,25 | -0,53 | C |
| **Marge** (13,5 % du HT) | **2,36** | C |

Origine du tableau ci-dessus : prix et coûts F, résultats C.

| Les mêmes deux sachets, aujourd'hui | Marge | Écart de l'abonnement |
|---|---:|---:|
| En boutique, sans frais de paiement (E) | 11,53 | -9,17 |
| En ligne, cas A : port refacturé au coût (E) | 10,97 | -8,61 |
| En ligne, cas B : port offert (E) | 4,27 | -1,91 |


Origine : marges C ; absence de frais en boutique et traitement du port E.

- Si les commandes en ligne sont aujourd'hui retirées sur place, nous ne payons aucun port : la comparaison est celle du cas A.
- Le port d'un seul sachet n'est pas chiffré dans notes.md : les 6,70 € appliqués à toute commande sont une estimation, et les pertes ci-dessous en dépendent.
- Cas A : le client paie aujourd'hui 27,57 € TTC (E). Le rabais réel de l'abonnement est alors de **33,1 %**, pas de 10 %.
- Cas B : chaque commande en ligne d'un seul sachet est déjà à perte (Quai -1,64 €, Phare -1,04 €, Brume -0,34 €). À regarder, avec ou sans abonnement.
- Prix d'abonnement sous lequel la marge est nulle : 15,92 € TTC.

## 2. Qui basculerait (juin à novembre, C)

« Régulier » = a acheté Quai ou Phare au moins 3 mois sur 6 (E). Ils sont **22 sur 90 clients**, dont 18 achètent les deux cafés. Ils prennent en moyenne 1,40 sachet de Quai ou Phare par mois : l'abonnement en enverrait 2.

| Réguliers qui basculent | Nouveaux pour ne rien perdre, A / B | Gain par mois à 60 colis, A / B |
|---:|---:|---:|
| 0 | 0 / 0 | 141,68 / 141,68 |
| 5 | 12 / 2 | 103,41 / 127,52 |
| 11 | 25 / 3 | 57,47 / 110,51 |
| 22 | 50 / 5 | -26,74 / 79,34 |

Origine : achats F, définition de « régulier » et port E, gains C.

**Non modélisés** : les 68 autres clients en ligne (non réguliers). S'ils s'abonnent, ce ne sont pas des nouveaux, et leur effet n'est pas calculé.

Un régulier rapporte aujourd'hui 7,66 € par mois en cas A et 2,83 € en cas B. « Gain à 60 colis » suppose les places restantes toutes remplies par des nouveaux, ce que rien ne montre.

Autre définition de « régulier », cas A, si tous basculent : 2 mois sur 6, 42 clients et 62 nouveaux ; 4 mois, 19 et 46 ; 5 mois, 9 et 25. En cas B : 0, 6 et 3 nouveaux.

## 3. Face au plafond de 60 colis

- Le maximum, avec 60 abonnés tous nouveaux, est de **141,68 € par mois**, 1 700,21 € par an (C), avant charges fixes et avant votre temps.
- Potentiel visible dans les données : 22 réguliers (E). Ce n'est pas une prévision : aucun n'a dit vouloir s'abonner.
- Remplir 60 places demanderait au moins 38 personnes en plus des réguliers, et seules celles qui n'achetaient nulle part comptent comme nouvelles. Les clients en ligne jamais vus depuis juin passent de 21 en juillet à 7 en novembre (C). L'historique commence en juin, ce qui gonfle les premiers mois. Les ventes en boutique ne sont pas dans les données.

### Deux lectures des 60 colis

On ne sait pas si les commandes en ligne actuelles sont expédiées et préparées sur la même capacité.

- **Lecture 1, elles ne comptent pas** : 60 places pour les abonnés. C'est celle du tableau de la section 2.
- **Lecture 2, chaque commande = un colis** (E) : 34 à 38 commandes par mois d'août à novembre, il reste 22 à 26 colis. Un régulier qui bascule ne libère que 0,72 colis par mois en moyenne (il ne commande pas tous les mois) et en occupe 1. Calcul ci-dessous avec la moyenne juin-novembre, 34,67.

| Réguliers basculés (lecture 2) | Nouveaux possibles | Nécessaires, A / B | Gain à plafond rempli, A / B |
|---:|---:|---:|---:|
| 0 | 25 | 0 / 0 | 59,04 / 59,04 |
| 5 | 23 | 12 / 2 | 27,84 / 51,95 |
| 11 | 22 | 25 / 3 | -6,29 / 46,76 |
| 22 | 19 | 50 / 5 | -71,61 / 34,48 |

Origine : commandes F, « une commande = un colis » E, résultats C.

En lecture 2, le maximum (tous nouveaux) tombe de 141,68 à **59,04 € par mois**. En cas A, aucun gain n'est possible au-delà de 9 réguliers basculés. Le verdict ne change pas : il est plus net. Les « 60 colis » des sections 3 à 5 valent pour la lecture 1.

### À 20 abonnés (offre.md)

offre.md propose 20 places à l'ouverture. Elles tiennent dans les deux lectures. Gain par mois par rapport à aujourd'hui :

| Réguliers parmi les 20 | -10 %, port offert : A / B | -10 %, port payé : A / B |
|---:|---:|---:|
| 0 | 47,23 / 47,23 | 179,11 / 179,11 |
| 5 | 8,95 / 33,06 | 140,83 / 164,94 |
| 10 | -29,33 / 18,89 | 102,55 / 150,77 |
| 15 | -67,61 / 4,72 | 64,27 / 136,60 |
| 20 | -105,89 / -9,45 | 25,99 / 122,43 |

Origine : 20 places proposées par offre.md, répartition E, gains C. Les abonnés non réguliers sont supposés nouveaux ; si les 20 venaient de la boutique : -183,40 € port offert, -51,52 € port payé.

Avec l'offre telle quelle, les 20 places ne gagnent que si les réguliers sont au plus 6 (cas A) ou 16 (cas B). Or ce sont les premiers visés. Même tous nouveaux : 12,81 € à prix -10 %, 37,78 € avec 16 abonnés (ventes -20 %), 1,85 € à coûts +15 %. **Verdict à 20 places : ne tient pas en cas A ; fragile en cas B.** La variante port payé reste positive dans les cas du tableau, pas si les abonnés viennent de la boutique.

## 4. Résistance (un changement à la fois)

| Épreuve | Marge par colis | 60 nouveaux visés | 11 réguliers + 49 nouveaux, cas A |
|---|---:|---:|---:|
| Base | 2,36 | 141,68 | 57,47 |
| Prix -10 % | 0,64 | 38,42 | **-45,80** |
| Ventes -20 % | 2,36 | 113,35 (48 colis) | 49,74 |
| Coûts +15 % | 0,09 | 5,54 | **-78,67** |

Origine : chocs E (imposés par l'exercice), résultats C.

Prix -10 % et coûts +15 % ensemble : -1,62 € par colis.

## 5. Variantes

| Variante | Client paie TTC | Marge | 60 colis | Nouveaux si les 22 basculent, A / B | Marge si coûts +15 % |
|---|---:|---:|---:|---:|---:|
| notes.md : -10 %, port offert | 18,45 | 2,36 | 141,68 | 50 / 5 | 0,09 |
| -5 %, port offert | 19,48 | 3,32 | 199,06 | 29 / 0 | 1,05 |
| Sans remise, port offert | 20,50 | 4,27 | 256,43 | 18 / 0 | 2,00 |
| -10 %, client paie la moitié du port | 21,98 | 5,66 | 339,50 | 8 / 0 | 3,38 |
| -10 %, client paie le port | 25,52 | 8,96 | 537,32 | 0 / 0 | 6,67 |
| -10 %, retrait en boutique | 18,45 | 9,06 | 543,68 | 0 / 0 | 7,80 |

Colonne « 60 colis » : lecture 1, tous nouveaux. En lecture 2, port payé donne au plus 223,88 € au lieu de 537,32 €.

Origine : variantes E, montants C.

Un client de boutique qui bascule (C) : -9,17 € (notes.md), -8,21 € (-5 %), -7,26 € (sans remise), -5,87 € (demi-port), -2,58 € (port payé), -2,47 € (retrait). Il faut 3,88 nouveaux pour compenser un seul basculé avec notes.md, 0,29 avec port payé, 0,27 en retrait.

Les variantes ne disent rien du nombre de personnes qui accepteraient. En cas B, faire payer le port est un prix plus élevé qu'aujourd'hui pour qui commande deux ou trois sachets.

## 6. Essai avant de lancer (proposition, E)

Proposer aux réguliers et en boutique le colis à -10 %, port payé ou retrait, avec un premier mois réglé d'avance. À chaque paiement, noter l'origine : nulle part (nouveau), boutique, en ligne régulier, en ligne autre. Seuil fixé avant (E) : **au moins 15 paiements en trois semaines, dont au moins 12 nouveaux**. En port payé, 12 nouveaux et 3 clients de boutique donnent 99,74 € de marge de plus par mois ; 12 nouveaux et 3 réguliers, 111,36 € (cas A). Quinze paiements de clients actuels ne valident rien : 15 réguliers ne rapportent que 19,49 € (cas A). En dessous du seuil, ne pas lancer. En retrait, recalculer avec 9,06 € et -2,47 €.

## Ce qui manque

- **Non fournis** : charges fixes (outil d'abonnement et de paiement, site, communication), dépenses de départ, temps de travail et sa rémunération, cotisations et impôts. Aucun n'est compté. Au-delà de 141,68 € de charges par mois, l'offre de notes.md perd de l'argent même pleine. La première année mois par mois n'est pas calculée.
- **Hypothèses** (E) : envoi à 6,70 € quel que soit le nombre de sachets (chiffré pour deux seulement) ; frais de paiement comptés sans TVA à récupérer ; aucun paiement refusé, colis perdu ni résiliation ; un abonné remplace tous ses achats Quai/Phare par le colis et garde ses achats de Brume.
- Le numéro « client » est supposé désigner la même personne sur les six mois.

## Anomalies de commandes.csv (original non modifié)

Origine : commandes.csv (F), traitement E.

| Anomalie | Traitement |
|---|---|
| W4158 présente deux fois, lignes identiques | une retirée |
| W9001 : client 0, 99 sachets, 940,50 €, numéro et date hors séquence | retirée, supposée un essai |
| W9002 : client 0, même jour | retirée, même raison |

211 lignes brutes, 208 gardées : 90 clients, 408 sachets, 4 323,00 € TTC. Aucun écart montant/prix, aucun numéro manquant entre W4101 et W4308. W9001 et W9002 sont à confirmer.

## Rejouer

`python3 -I calculs.py` depuis ce dossier. Second chemin : marge recalculée tout en TTC, marges des clients recalculées par totaux ; le script s'arrête si les deux diffèrent.

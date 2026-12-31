# Offre : l'abonnement mensuel du Café de la Cale

> **Ne pas diffuser en l'état : à 18,45 € port offert, la rentabilité ne tient pas (calculs.md).** Variante à choisir par vous avant toute diffusion :
> - **port payé par le client** : 25,52 € TTC ;
> - **retrait en boutique** : 18,45 € TTC.
>
> Le texte ci-dessous décrit encore l'offre de notes.md.

Document interne, version du 31/12/2026. « notes » : écrit dans notes.md. « proposé » : choix à approuver.

**Pour qui** (proposé, supposé) : les personnes qui boivent Quai et Phare et veulent les recevoir sans repasser commande. Pas pour qui veut Brume ou choisir chaque mois.

## L'offre

| Point | Règle | Origine |
|---|---|---|
| Contenu | chaque mois, 1 sachet Quai et 1 sachet Phare de 250 g ; pas d'échange en v1 (proposé) | notes |
| Grain ou moulu | [à compléter : grain, mouture, ou choix du client] | inconnu |
| Prix | **18,45 € TTC par mois**, livraison offerte (boutique : 9,50 + 11,00 = 20,50 €, moins 10 %) | notes |
| Paiement | en ligne, chaque mois, 5 jours avant l'envoi (proposé) ; outil : [à compléter : outil de paiement] | proposé |
| Livraison | un colis par mois, le [à compléter : jour d'envoi] ; zone : [à compléter : zone de livraison] ; transporteur : [à compléter : transporteur] | notes (mensuel) |
| Engagement | aucun | proposé |
| Résiliation | en ligne, à tout moment, sans frais ni motif à donner | proposé |
| Pause | 3 mois au plus sur 12, dont 2 d'affilée au plus ; place gardée | proposé |
| Places | **20 à l'ouverture** (proposé) ; jamais plus de 60 colis par mois, tous envois confondus (notes) | mixte |
| Complet | plus de paiement possible ; liste d'attente gratuite | proposé |
| Lancement | [à compléter : date de lancement] | inconnu |

**Pourquoi 20 places.** De août à novembre, commandes.csv compte 34 à 38 commandes en ligne par mois (hors un doublon, W4158, et deux lignes « client 0 »). Si chacune part en colis, il reste 22 à 26 colis pour l'abonnement. [à compléter : combien de ces commandes sont expédiées ?] Si aucune ne l'est, le plafond peut monter à 60. Les données vont de juin à novembre : le pic de décembre est inconnu.

## Parcours (proposé)
1. La page montre le contenu, le prix, la date de chaque prélèvement et d'envoi, la zone, la pause et la résiliation.
2. Le client donne son e-mail et son adresse, lit le récapitulatif, puis paie. Aucune case cochée d'avance.
3. Il reçoit une confirmation : montant, prochain prélèvement, lien pour mettre en pause ou résilier.
4. Chaque mois : prélèvement, préparation, envoi.

## Règles (J = jour d'envoi ; toutes proposées sauf le prix et la limite de 60)
- **R1, prix.** Un colis payé = 18,45 €, sans frais de port ajoutés.
- **R2, échéance.** Envoi le 15 (date d'exemple) : prélèvement le 10. Pause ou résiliation faite le 9 à 23 h 59 : rien n'est prélevé. Faite le 10 ou après : le colis du 15 part, l'arrêt vaut le mois suivant.
- **R3, première commande.** Payée au plus tard à J-5 : colis du mois. Après : premier paiement et premier colis le mois suivant ; la date est affichée avant de payer.
- **R4, pause.** Mars et avril sautés : 0 € prélevé, la reprise en mai est automatique et annoncée par e-mail avant le prélèvement. Mai ne peut pas être sauté aussi. Un 3e mois reste possible plus tard ; pas de 4e sur les mêmes 12 mois.
- **R5, places.** Abonnés actifs + en pause ≤ plafond. À 20 sur 20, le 21e ne peut pas payer.
- **R6, capacité.** Abonnements + autres colis du mois ≤ 60. Exemple : 20 abonnés laissent 40 colis aux autres commandes. Les colis des abonnés passent d'abord. Au 41e autre colis (proposé) : la date d'envoi au mois suivant est affichée avant paiement, et le client peut renoncer ; aucune nouvelle place d'abonnement n'ouvre tant que la demande dépasse la capacité.
- **R7, liste d'attente.** Une place se libère : le premier inscrit reçoit un e-mail et a 72 h, puis on passe au suivant. Rien n'est débité à l'inscription.
- **R8, paiement refusé.** E-mail avec lien de mise à jour ; pas de colis sans paiement. Régularisé jusqu'à J+7 : colis envoyé sous 7 jours (proposé). Exemple : envoi prévu le 15, payé le 20, colis parti au plus tard le 27. Rien au 22 à minuit : l'abonnement s'arrête et la place se libère.
- **R9, prix modifié.** Annonce 30 jours avant, résiliation possible avant le nouveau montant.

## Première version (proposé)
**Dedans** : la formule unique, la page, le paiement récurrent, pause et résiliation, la liste d'attente.
**Dehors** : Brume, choix des cafés, autres fréquences, formule prépayée, cadeau, parrainage, essai, code promo.

**Annonce** : ni « le meilleur café de Bretagne » (aucune preuve) ni « déjà 500 abonnés » (rien de tel dans les notes, l'abonnement n'est pas lancé). Aucun compteur de places qui ne soit le vrai.

## À mesurer (proposé, bilan à 3 mois)
Abonnés actifs ; marge par colis ; colis totaux par mois ; pauses, résiliations et leur motif facultatif ; achats à l'unité des abonnés avant et après (part de ventes seulement déplacées) ; inscrits en attente.

## À valider avant d'ouvrir (juridique et fiscal, non vérifié)
Droit de rétractation pour du café en abonnement ; fonctions « résilier » et « renoncer » en ligne ; libellé du bouton de paiement et récapitulatif ; conditions de vente et médiateur de la consommation ; affichage du prix (dont au kilo) ; TVA sur la livraison offerte ; préavis de changement de prix ; accord de prélèvement récurrent ; données personnelles, liste d'attente comprise.

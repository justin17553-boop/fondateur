---
role: verificateur
execution: agent
entrees: .fondateur/corrections.md, app/index.html, .fondateur/00-cadrage.md, PLAN.md
candidat: 658d28f0918fce95
statut: conforme
---
Tableau du rejeu sur 658d28f0918fce95 (rendu avant le recontrôle téléphone de D1 à D3), puis verdict final.

| Critère | Résultat | Preuve |
|---|---|---|
| C1 : arrivée, refus, enchaînement | réussi | Sans nom, avec des espaces seuls ou sans case : refus avec message, aucun colis créé. Messages visibles à 390 × 844. Sans transporteur : « Noté : Julie Martin, en B3 », le curseur revient sur le nom. |
| C2 : recherche sans majuscules ni accents | réussi | « emile », « émi » et « MARTIN » (2 colis, B3 et D1). |
| C3 : « Remis » et annulation | réussi | 120, puis 119, puis 120 après annulation. Paul Martin reste. |
| C4 : retard au-delà de 14 jours | réussi | Horloge simulée : non signalé à J+14, « En retard : 15 jours » à J+15. |
| C5 : exemples chargés puis retirés | réussi | Exemples chargés, puis 3 colis saisis (123 en attente) ; après retrait, les 3 restent. |
| C6 : colis conservés, aucune saisie perdue sans avertissement | réussi | 3 colis retrouvés après réouverture. Nom tapé conservé quand on passe par « Noter une arrivée pour Zoé », et après rechargement. Écriture et stockage refusés (simulés) annoncés, champ conservé. |
| C7 : recherche sans résultat | réussi | « Rien en attente au nom de « Zoé » », formulaire prérempli s'il était vide. |
| C8 : pas de défilement horizontal, champ visible | réussi | 320, 390, 1280, 1440 et 720 : débordement 0 sur les états joués, champ de recherche visible. |
| C9 : dix colis en moins de 2 minutes | non vérifié | Un script fait les 10 remises en 14 s. Le temps d'une personne n'est pas mesuré. |

## Défauts
D1 à D15 corrigés et recontrôlés par leurs auteurs (corrections.md).

## Réserves
Dans « Corriger », le message « Écrivez le nom du destinataire » reste affiché jusqu'à l'enregistrement (mineur). Exemples chargeables seulement sur liste vide. Un seul appareil partagé à tour de rôle. Cases A1 à E4 supposées. Non essayé : vrai téléphone, Safari, Firefox, clavier logiciel, lecteur d'écran, règles axe.

## Verdict final
Conforme : aucun critère en échec et plus aucun défaut ouvert, D1 à D15 étant recontrôlés par leurs auteurs. C9 reste non vérifié.

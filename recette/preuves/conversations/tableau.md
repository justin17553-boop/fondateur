# tableau

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu es artisan, tu envoies dix factures par mois et tu oublies qui a payé.

**0 s, la personne écrit**

> Fais-moi un tableau pour suivre mes factures

*30 s : premier fichier du produit, `creer_tableau.py`*

**37 s, Fondateur écrit**

Ton tableau est prêt et essayé, je te résume maintenant comment l'utiliser.

**42 s, Fondateur écrit**

Ton tableau de suivi est prêt : **`suivi-factures.xlsx`**. Il est vide, à toi de le remplir.

Il contient trois onglets :
- **Synthèse** : total facturé, reste dû, montant en retard et avoirs, plus une alerte pour les lignes incomplètes ou en double.
- **Mes clients** : les factures que tu dois encaisser.
- **Mes fournisseurs** : les factures que tu dois payer.

**Pour l'utiliser**, saisis une ligne par facture : numéro, date, nom, montant hors taxes et taux de TVA. Les cases grises se calculent seules, dont le statut (à régler, partielle, payée, en retard, avoir).

Quand un paiement arrive, **remplis « Déjà réglé » avec le montant**. La date de règlement seule ne marque pas la facture comme payée.

**Ce que j'ai choisi, faute de précision :**
- les montants sont en euros ;
- sans date d'échéance, elle est fixée à 30 jours après la date de facture ;
- sans TVA, tu laisses le taux vide ;
- chaque onglet a de la place pour 500 factures.

J'ai essayé une copie avec des factures fictives (retard, paiement partiel, avoir, doublon), recalculée avec LibreOffice : aucune erreur de formule. C'est mon propre contrôle, et je ne l'ai pas ouvert dans Excel.

Si tu imprimes, sélectionne seulement les lignes remplies, sinon des pages vides sortiront. Ce tableau sert au suivi et ne remplace pas ta comptabilité.

Si tu n'as besoin que d'un des deux côtés (clients ou fournisseurs), ou si tu as déjà une liste de factures à y reporter, dis-le-moi.

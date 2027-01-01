# pricing : comparer les offres et préparer une décision de prix

**Ouvre ce module quand** la demande dit « à quel prix vendre ? », « je crée mes formules », « dois-je augmenter ? », « forfait ou abonnement ? », « faut-il un essai gratuit ? » ou « ma page de tarifs est-elle claire ? ».
**Entrées** : coût d'une vente, charges du mois, capacité, ventes actuelles, ce que le client utilise aujourd'hui, la fiche `contexte-produit.md` si elle existe. **Livrable** : `tarifs.md`, une page de décision, avec son calcul rejouable et la grille de prix en brouillon.
**Équipe** : `analyste` calcule et recommande, `redacteur` écrit la grille et les annonces, `verificateur` refait les calculs.

Savoir si l'activité entière tient relève de `references/projet-entreprise.md` : mêmes formules, mêmes tests de résistance, mêmes verdicts. Ici, on choisit un prix. L'utilisateur décide ; aucun tarif n'est modifié dans un outil de vente.

## 1. Borner le prix

| Borne | Comment la trouver |
|---|---|
| **Plancher** | tout ce que coûte une vente, plus sa part des charges fixes à un volume réaliste |
| **Repère** | ce que le client paie aujourd'hui pour le même service : concurrent, bricolage, ou rien |
| **Plafond** | ce que l'offre lui rapporte ou lui évite, en euros, calcul montré |

Le prix se place au-dessus du plancher, entre le repère et le plafond. Le coût dit où ne pas descendre, il ne fixe pas le prix. Le tarif d'un concurrent est une information : tu ne connais pas ses coûts. Plancher au-dessus du plafond : aucun prix ne convient, change l'offre ou le client visé.

## 2. Choisir ce que l'on facture

Question : « Quand le client en prend plus, y gagne-t-il plus ? » Si oui, c'est la bonne unité.

| Modèle | Convient quand | À surveiller |
|---|---|---|
| Prix unique, forfait | une offre, un type de client | les gros clients paient peu |
| À l'usage | la valeur suit une quantité facile à compter | facture surprise : plafond et alerte |
| Par formule | besoins et budgets bien distincts | formules qui se confondent |
| Par personne | chaque utilisateur de plus apporte | comptes partagés |
| Crédits prépayés | usage irrégulier | durée de validité à annoncer |
| Au résultat | résultat mesurable et dû à toi | désaccord sur la preuve |

Commence par le plus simple. N'en combine deux que si le premier facture mal un vrai groupe de clients.

## 3. Composer les offres

- Une à trois formules : l'essentielle lève le premier frein, la recommandée convient au plus grand nombre, la complète vaut souvent 2 à 3 fois la recommandée. À partir de quatre, on hésite. Le sur-mesure passe par un devis, avec un prix de départ affiché.
- Elles diffèrent par les fonctions, les quantités ou l'accompagnement, jamais par la promesse principale, présente dans toutes. Chacune dit pour qui elle est faite.
- Pas d'offre leurre, ni de faux prix barré, ni d'étiquette « recommandée » posée sur la plus chère.

| Faire essayer | Quand |
|---|---|
| Gratuit limité | un client gratuit ne coûte presque rien, la limite se comprend |
| Essai complet | 7 à 14 jours si c'est simple, 14 à 30 si la mise en route est longue |
| Satisfait ou remboursé | résultat rapide, marge qui supporte des retours |
| Démonstration | prix élevé, installation accompagnée |

Demander la carte dès l'essai ? Compare de **visiteur à payant**. Exemple fictif : 10 % d'essais × 10 % qui paient = 1 % ; avec carte, 3 % × 25 % = 0,75 %, malgré un meilleur taux d'essais payants.

## 4. Calculer

Marge : ce qui reste d'une vente, une fois payé tout ce qu'elle coûte. Seuil de rentabilité : le nombre de ventes qui couvre les charges fixes. Travaille hors taxes et en centimes entiers : les décimales faussent un arrondi.

```python
def etude(prix, cout, fixes, ventes):   # par mois ; cout = tout ce que coûte une vente À CE PRIX
    marge = prix - cout
    if marge <= 0: return None          # aucun volume ne suffit
    return marge, -(-fixes // marge), ventes * marge - fixes   # marge, seuil arrondi au-dessus, résultat
etude(4000, 1500, 100000, 60)           # (2500, 40, 50000) : 25 € de marge, seuil à 40 ventes, 500 € de résultat
```

Exemple fictif, coût supposé constant : 15 € par vente, 1 000 € de charges fixes, 60 ventes par mois à 40 €.

| Prix HT | Marge | Seuil de rentabilité | Ventes pour garder le résultat actuel |
|---|---:|---:|---:|
| 36 € (-10 %) | 21 € | 48 | 72, soit 12 de plus |
| 40 € | 25 € | 40 | 60 |
| 44 € (+10 %) | 29 € | 35 | 52, soit 8 de moins |

- Cette dernière colonne décide d'une hausse ou d'une remise : `ventes actuelles × marge actuelle ÷ nouvelle marge`, arrondi au-dessus.
- La commission de paiement suit le prix payé, taxes comprises : recalcule-la à chaque prix.
- Particuliers : le prix affiché est TTC, et `HT = TTC ÷ (1 + taux)`. En franchise de TVA, ni taxe sur le prix ni TVA récupérée : tes achats comptent TTC. Taux et seuils : à vérifier à la source officielle, impots.gouv.fr.
- Prestation : compte toutes les heures (devis, trajets, administration). Prix moins frais, divisé par ces heures, donne le vrai revenu horaire.
- Abonnement : marge par mois × mois réellement constatés, pas espérés.
- Chaque nombre est **fourni**, **sourcé** ou **estimé**. Éprouve le prix retenu : prix -10 %, ventes -20 %, coût par vente +15 %, un changement à la fois. Échec si le mois devient déficitaire.

## 5. Savoir ce que les gens paieraient

Du plus fiable au moins fiable : des achats réels (prévente, devis signés) ; « L'achèteriez-vous à 45 € ? », avec un prix différent par groupe de répondants ; les quatre questions de Van Westendorp ; « Combien paieriez-vous ? ».

Les quatre questions : à quel prix est-ce trop cher pour l'acheter, si peu cher que la qualité inquiète, cher mais envisageable, une bonne affaire ? Avec 100 à 300 réponses, elles donnent une **fourchette à essayer**. Elles ne prévoient ni la demande, ni le prix qui rapporte le plus.

## 6. Fixer ou changer un prix

**Premier prix** : il sert à apprendre. Prends un chiffre rond et défendable, annonce-le, note les réactions. Pour un logiciel par abonnement, l'ordre de grandeur va de 10 € par mois (particulier) à 100 € (petite équipe) et 1 000 € (outil critique, accompagné) : un repère, pas une preuve. Trop bas, il attire ceux qui ne paieraient jamais le vrai prix, et remonter est difficile.

**Hausse** : signes favorables, presque personne ne discute, beaucoup acceptent, l'offre s'est enrichie.

1. Nouveaux clients d'abord, pendant une période complète.
2. Clients en cours : relis le contrat. Pour un particulier, changer le prix en cours de route est très encadré (information, droit de partir ou de refuser). À vérifier à la source officielle : Légifrance, Code de la consommation, R. 212-1 et R. 212-4.
3. Annonce tôt : prix actuel, nouveau prix, date, raison, choix possibles, comment partir. Brouillon seulement.
4. Commence par 5 à 10 % d'entre eux, regarde départs et messages sur un cycle de facturation, puis élargis ou arrête.

**Rabais** : le prix de référence est en général le plus bas des 30 derniers jours. À vérifier à la source officielle : Légifrance, Code de la consommation, L. 112-1-1.

TVA, hausse et rabais : ces règles sont des repères, pas un avis. Un expert-comptable ou un professionnel du droit les valide avant l'affichage ou l'annonce.

## 7. Montrer le prix

Montant en texte (pas dans une image), taxes, période, quantités comprises, frais en plus, durée d'engagement, façon de partir, pour qui. Données structurées : `modules/schema.md`.

La note de décision tient en une page : prix proposé et fourchette, trois chiffres qui le fondent, options écartées et pourquoi, nombre le plus fragile, essai le moins cher avec son seuil de réussite fixé **avant**.

## Contrôle

- Relancer le calcul redonne chaque chiffre de la note. Second chemin : au seuil, `ventes × marge` couvre les charges, et une vente de moins ne les couvre plus.
- Chaque nombre porte son origine ; les trois épreuves (prix, ventes, coût) sont affichées pour le prix retenu.
- Grille, note et page de vente donnent les mêmes montants, avec HT ou TTC écrit.
- Un lecteur extérieur dit quelle formule est pour lui et ce qui change entre deux formules.
- Aucune phrase n'annonce un effet sur les ventes sans données de vente.
- Aucun prix n'a été changé en ligne, aucune annonce envoyée.

*Adapté de `pricing` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

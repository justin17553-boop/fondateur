# levee-de-fonds : savoir s'il faut lever, combien, et préparer le dossier

**Ouvre ce module quand** la demande dit « je veux lever des fonds », « combien demander aux investisseurs ? », « quelle part je cède ? », « prépare ma présentation investisseurs » ou « un investisseur m'a envoyé un document ».
**Entrées** : forme de la société et répartition des parts, chiffres réels, prévisions, usage prévu de l'argent, documents reçus. **Livrable** : `levee.md` avec le verdict, le montant et la dilution calculés, la présentation en brouillon et la liste des pièces.
**Équipe** : `analyste` calcule et construit, `redacteur` écrit la présentation, `comptable` contrôle les tableaux. Les points de droit passent par `juriste`.

Aucun investisseur n'est contacté. Ce module prépare et explique : il ne rédige ni pacte, ni statuts, ni acte définitif, et ne donne pas de conseil financier. `comptable` et `juriste` sont des agents d'IA, pas des professionnels. Écris en tête de `levee.md` et dis dans la réponse : « Dossier préparé avec une IA. À faire relire par un expert-comptable pour les chiffres et par un avocat pour le droit, avant de le montrer à un investisseur ou de signer. »

## 1. Faut-il lever ?

Lever des fonds, c'est **vendre une part de sa société** à des gens qui veulent la revendre beaucoup plus cher. Cela ne finance ni un salaire de confort, ni un bâtiment ou une machine que la banque peut prêter, ni une boutique qui vit bien.

| Situation | Réponse |
|---|---|
| Micro-entreprise ou entreprise individuelle | impossible en l'état : il n'y a pas de parts à vendre. Il faudrait d'abord créer une société |
| Activité locale, croissance régulière, matériel à payer | prêt, apport, prêt d'honneur, aides : `aides-publiques-entreprise.md` |
| Besoin de trésorerie passager | délais fournisseurs, acomptes clients, prêt court |
| Marché large, produit qui se vend sans recruter autant, avance à prendre vite | la levée se discute |
| Pas encore de client ni d'essai | d'abord une preuve à petit prix : `references/projet-entreprise.md` |

Un « non » argumenté est un bon livrable : donne alors le financement qui convient, chiffré.

## 2. Le montant

Pars des étapes à franchir, jamais d'un chiffre rond :

`montant = dépenses du plan jusqu'à la prochaine étape prouvée − recettes prudentes + réserve`

Calcule la trésorerie mois par mois et repère son **point le plus bas**, pas le solde de fin d'année. Compte la TVA, les délais de paiement, les cotisations et l'impôt. Une levée prend en général de 3 à 12 mois * : l'entreprise doit tenir pendant ce temps sans cet argent.

## 3. Ce que l'on cède

Valeur avant l'argent (pré-monnaie), valeur après (post-monnaie), part vendue :

```python
def tour(valeur_avant, actions, montant):
    prix = valeur_avant / actions                 # par action, tous bons et options compris
    nouvelles = montant / prix
    part = nouvelles / (actions + nouvelles)      # = montant / (valeur_avant + montant)
    return prix, nouvelles, part
tour(2_000_000, 100_000, 500_000)   # (20.0, 25000.0, 0.2) : l'investisseur a 20 %, un fondateur à 60 % passe à 48 %
```

- Table de répartition avant et après, au nombre d'actions près, tous bons compris. Le total fait 100 %.
- Montre deux valeurs, basse et haute : c'est une négociation, pas une vérité. Dis sur quoi chacune repose.
- **Obligation convertible** : c'est une dette, avec des intérêts. Elle se change en actions au tour suivant, souvent avec 20 % de rabais * ; sinon, elle se rembourse. Compte-la dans la trésorerie.
- **Bon type BSA AIR** : l'argent arrive maintenant, les actions au tour suivant, avec un rabais et une valeur plafond. En général ni intérêt ni remboursement, mais la loi ne le définit pas : seul le contrat compte.
- Dans les deux cas, calcule le prix par le rabais et le prix par le plafond : le plus bas s'applique d'ordinaire, donc la part cédée la plus forte. Exemple : 30 000 €, action à 20 € au tour suivant, rabais de 20 % = 16 € ; plafond de 1 500 000 € pour 100 000 actions = 15 € ; 30 000 ÷ 15 = 2 000 actions.

## 4. La présentation

Dix à douze pages, une idée par page : problème, solution montrée, client et marché, preuve d'usage, modèle de revenus, concurrence, équipe, prévisions, montant et usage, prochaine étape. Titre de page = conclusion de la page.

Chaque chiffre a son origine et le même montant partout : présentation, tableaux, répartition des parts. L'usage des fonds, additionné, fait exactement le montant demandé. Prévisions sur trois ans en quatre tableaux : compte de résultat, bilan, plan de financement, trésorerie.

Prépare les dix questions qui fâchent, avec réponse courte et preuve. Question gênante : reconnais le fait, montre ce que tu fais, donne le chiffre qui le dira. N'invente ni offre concurrente, ni client, ni marché.

## 5. Le dossier de pièces

Société (statuts à jour, extrait, décisions, pacte), répartition des parts, comptes et trésorerie, contrats clés, droits sur le logiciel et la marque, salariés, données personnelles, litiges. Une ligne par pièce : `présente`, `à demander`, `sans objet`, avec sa date.

Ni mot de passe, ni pièce d'identité, ni fichier de clients dans ce dossier. Le détail sensible attend une lettre d'intention signée.

## 6. Le droit, sans se tromper de porte

- **Ne pas faire d'annonce ouverte.** Une SAS ne propose pas ses actions au public, par exemple sur un réseau social, sauf cas prévus par la loi * : moins de 150 personnes **contactées** (pas seulement celles qui investissent), investisseurs qualifiés, plateforme agréée. Tiens la liste des personnes contactées.
- Associés en place : dans une SAS ou une SA, la loi leur donne le droit de souscrire en priorité ; dans une SARL, seulement si les statuts le prévoient. Il se respecte ou s'écarte dans les formes, avec un avocat ; l'écarter pour un investisseur désigné peut demander le rapport d'un commissaire aux comptes *.
- Capital d'origine entièrement versé avant un nouvel apport en argent. Puis des délais courts : un quart au moins des nouvelles actions payé tout de suite, le reste sous 5 ans ; fonds déposés sous 8 jours ; annonce légale sous un mois.
- Ordre habituel : dossier, échanges, lettre d'intention, vérifications, pacte et actes, décision des associés, dépôt des fonds, formalités.
- Document reçu : relève montant, valeur, type d'actions, qui passe en premier à la revente, vote, départ d'un fondateur, exclusivité, frais, date limite. Pose les questions, ne conclus pas « tu peux signer ».

À lire avant de citer une règle : `entreprendre.service-public.gouv.fr/vosdroits/` F36607 (augmentation de capital), F35965 (plan d'affaires), F37091 (avantage fiscal de l'investisseur), `amf-france.org` pour l'offre au public. `*` : lu seulement dans un extrait de la page officielle. **À faire valider par un avocat avant toute signature** : la lettre d'intention, le pacte, les statuts, les bons et obligations, la mise à l'écart du droit de priorité. Même chose avant toute communication ouverte.

## Contrôle

- Le verdict répond d'abord à « faut-il lever ? » et tient compte de la forme de l'entreprise.
- Parts avant et après : 100 % des deux côtés ; `montant ÷ valeur après` redonne la part vendue.
- L'usage des fonds, le besoin de trésorerie et le montant demandé sont le même nombre dans tous les fichiers.
- Hypothèses de vente réduites de 20 % : la trésorerie tient jusqu'à l'étape promise, ou l'écart est écrit.
- Aucun chiffre de marché sans source, aucune promesse de rendement, aucun contact pris.

*Méthode écrite pour Fondateur d'après les sources officielles citées ; trame de présentation, questions difficiles et dossier de pièces adaptés de skills de Travis Boudreaux et Jake Schincariol (MIT), voir `THIRD_PARTY_NOTICES.md`.*

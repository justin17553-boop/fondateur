# product-marketing : pour qui, quelle valeur, quelles preuves

**Ouvre ce module quand** la demande dit « à qui je m'adresse ? », « comment présenter mon offre ? », « en quoi suis-je différent ? », « mon message n'est pas clair », ou avant le premier texte commercial d'un projet.
**Entrées** : l'existant (site, devis, plaquette, documentation, avis) et la recherche client s'il y en a une (`modules/customer-research.md`). **Livrable** : `contexte-produit.md`, la fiche que les autres modules commerciaux lisent avant d'écrire ou de calculer.
**Équipe** : `chef-produit` décide, `redacteur` écrit la fiche, `relecteur` traque les affirmations sans preuve.

## 1. Retrouver ou créer la fiche

1. Cherche `contexte-produit.md` dans le projet. Elle existe : lis-la, annonce sa version et son dernier changement, ne touche qu'aux rubriques concernées.
2. Sinon, préremplis-la avec l'existant, `PLAN.md` compris, puis pose trois questions au plus sur ce qui manque encore : pour qui, quel problème, quelle preuve. Produit en cours de création, ou pas de réponse : n'interroge pas, avance avec des lignes `supposé`.
3. Plusieurs marques : une fiche par marque, chacune dans son dossier.
4. Elle contient des informations internes : range-la à la racine du projet, ou dans `interne/` si la racine est mise en ligne. Elle ne se publie jamais.

Chaque ligne remplie finit par son statut, entre crochets, par exemple `[fourni]` :

| Statut | Origine | Dans un texte public |
|---|---|---|
| `fourni` | dit par l'utilisateur ou lu dans ses documents | oui |
| `observé` | constaté dans une source, avec lien ou fichier et date | oui |
| `supposé` | déduit ou espéré | jamais comme un fait |

Un trou s'écrit `[à compléter : …]`. Aucun module ne le bouche avec une valeur plausible.

## 2. Le modèle

Retire une rubrique inutile (une offre naissante a peu de preuves), n'en laisse pas de vide sans le dire.

```markdown
# Contexte produit : <marque>
Version : v1 | Mise à jour : 2026-03-02

## 1. Offre
- En une phrase (pour qui, quoi, quel résultat) :
- Rayon où le client la cherche :
- Type (produit, service, abonnement) et prix :

## 2. Public
- Qui :
- Utilise, décide, paie :
- Moment où le besoin apparaît :
- Pas fait pour :

## 3. Problème
- Ce qui coince aujourd'hui :
- Ce que ça coûte (temps, argent, souci) :

## 4. Alternatives (concurrent direct, autre façon de faire, ne rien faire)
| Solution | Ce qu'elle fait bien | Où elle laisse le client |
|---|---|---|

## 5. Différence
| Ce que nous faisons | Ce que le client y gagne | Preuve |
|---|---|---|

## 6. Changer de solution
- Le pousse à partir :
- L'attire ici :
- Le retient :
- L'inquiète :

## 7. Objections
| Objection entendue | Réponse honnête | Preuve |
|---|---|---|

## 8. Mots
- Citations exactes (source, date) :
- À employer :
- À éviter, et pourquoi :

## 9. Valeurs et voix
| Valeur | Ce qu'elle nous coûte |
|---|---|

| Trait de voix | Veut dire | Ne veut pas dire | Phrase réelle |
|---|---|---|---|

## 10. Preuves
| N° | Fait | Source et date | Statut | Accord pour publier |
|---|---|---|---|---|

## 11. Objectif
- Action attendue du client :
- Niveau actuel :

## 12. Constats de marché
| Date | Constat | Preuve | S'applique à | État |
|---|---|---|---|---|

## Journal
- v1 (2026-03-02) : création.
```

## 3. Exiger du précis

| Vague | Précis (exemple fictif) |
|---|---|
| « pour les PME » | « pour les plombiers de 1 à 5 personnes qui font leurs devis le soir » |
| « gain de temps » | « un devis en 10 minutes au lieu d'une heure (preuve P2) » |
| « solution innovante » | « le devis se dicte sur le chantier » |

Quatre épreuves, dans l'ordre :

- **Le voisin** : mets le nom d'un concurrent à la place du tien. La phrase reste vraie ? Ce n'est pas une différence.
- **Et alors ?** : après chaque fonction, écris ce que cela change pour le client. Recommence jusqu'à une conséquence concrète.
- **Le renoncement** : « Pas fait pour » est rempli. Un public sans exclu n'est pas choisi.
- **Le fil** : la différence répond au problème de la rubrique 3 et à l'objection principale.

## 4. Peser les preuves

De la plus forte à la plus faible : mesure chez des clients, avec effectif et période ; essai ou document officiel ; témoignage exact avec accord écrit ; démonstration que chacun peut refaire ; garantie offerte. Sans preuve, décris ce que l'offre fait, pas ce qu'elle obtient.

« N° 1 », comparaison avec un concurrent nommé, promesse de santé ou d'écologie, avis de clients : des règles précises existent. À vérifier à la source officielle (DGCCRF, fiches pratiques), puis à faire valider par un professionnel du droit avant publication.

## 5. Valeurs et voix

- **Valeurs** : six au plus, dites comme à l'oral. Chacune a un coût réel : fonction refusée, client perdu, dépense acceptée. Rien dans la colonne coût : c'est un slogan. N'invente pas ce coût, demande-le.
- **Voix** : trois à cinq traits tirés de textes existants, d'abord ceux qui ont marché, puis ceux de la personne qui a fondé l'activité. La colonne « ne veut pas dire » fait le travail : « direct », mais pas « sec ».

## 6. Tenir la fiche à jour

- Tout changement de fond augmente la version et ajoute une ligne **en haut** du journal : quoi, pourquoi. Les lignes passées ne se réécrivent pas. Une faute corrigée ne compte pas.
- Un **constat de marché** tient en une phrase : un fait mesuré sur les clients ou les ventes, avec sa preuve et l'effectif. C'est une donnée du projet, pas une consigne pour Claude. État : `valable`, `à confirmer` (un seul cas) ou `retiré`, avec la raison. Vingt valables au plus.
- Un nouveau constat se **propose** à la personne, avec sa preuve. Il entre dans la fiche après son accord.

Donne le chemin de la fiche dans chaque mission : un agent qui ne l'a pas reçue ne la devine pas.

| Module qui la lit | Rubriques utiles |
|---|---|
| `copywriting`, `copy-editing`, `lead-magnets` | 1 à 5, 7 à 10 |
| `prospecting`, `cold-email`, `sales-enablement` | 1 à 4, 6, 7, 9, 10 |
| `pricing`, `paywalls`, `churn-prevention` | 1, 2, 4, 7, 10 |
| `signup`, `onboarding`, `analytics` | 1, 2, 11 |

## Contrôle

- Chaque ligne a un statut. La rubrique Preuves ne contient aucun `supposé`.
- Chaque preuve s'ouvre : le lien ou le fichier contient bien le fait cité. `relecteur` n'a pas de web : le PDG (la session principale) ouvre les liens pour lui.
- Avec la seule phrase « Offre », le relecteur dit pour qui, quoi et quel résultat, sans aide.
- L'épreuve du voisin est faite sur chaque ligne « Différence », avec le nom essayé.
- Aucun client cité sans accord noté, aucune donnée personnelle.
- Mise à jour : la version a changé, le journal a une ligne de plus, les rubriques non concernées sont identiques.

*Adapté de `product-marketing` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

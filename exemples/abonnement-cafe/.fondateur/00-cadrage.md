# Cadrage
Demande : « Je veux lancer l'abonnement décrit dans notes.md. Fais travailler ton équipe : une personne définit l'offre, une autre fait les calculs, une autre écrit la page et le message d'annonce, et quelqu'un qui n'a rien écrit relit tout. Dis-moi franchement si ça vaut le coup. »
Livrables : offre.md, calculs.md + calculs.py, page.md, annonce.md.
Hypothèses : entreprise fictive, aucune recherche web, seules les données fournies. Rien n'est publié ni envoyé. Page en texte (pas de site codé). Juriste non demandé : points juridiques signalés « à valider ».
## Critères
C1 : offre.md fixe contenu, prix TTC, livraison, engagement, résiliation, pause, plafond de places ; chaque choix non présent dans notes.md est marqué « proposé »
C2 : calculs.py rejouable redonne chaque chiffre de calculs.md (marge par colis en HT, comparaison avec la boutique, effet de cannibalisation des clients actuels, plafond de 60 colis, résistance prix -10 %, ventes -20 %, coûts +15 %) ; chaque nombre est marqué fourni, calculé ou estimé
C3 : les anomalies de commandes.csv sont listées et leur traitement est dit
C4 : page.md et annonce.md reprennent exactement les montants et conditions de offre.md ; aucun fait inventé, ni « meilleur café de Bretagne » ni « 500 abonnés » ; inconnues en [à compléter : …]
C5 : verdict franc (tient / tient si / ne tient pas) appuyé sur les chiffres
## Lots
| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après |
|---|---|---|---|---|---|---|---|
| 1 | chef-produit | chef-produit | relecteur | paywalls, product-marketing | notes.md, commandes.csv | offre.md | - |
| 2 | analyste | analyste | relecteur | pricing, projet-entreprise | notes.md, commandes.csv | calculs.md, calculs.py | - |
| 3 | redacteur | redacteur | relecteur | copywriting | lots 1 et 2 | page.md, annonce.md | 1,2 |
| 4 | relecteur | relecteur | - | verifier-le-livrable | tout | rapport | 3 |
## Décisions

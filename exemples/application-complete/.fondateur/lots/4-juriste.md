---
role: juriste
execution: agent
entrees: activite.md, produit.md, .fondateur/00-cadrage.md, .fondateur/lots/1-chef-produit.md
statut: pret
---
## Périmètre
Carte des données, confidentialité, mentions, conditions de commande, obligations (vente directe, retrait, paiement sur place, magasins). Projets à faire valider par un professionnel. Second passage (D3, D6, D17) : textes confrontés à server/ et app/src/, puis reportés dans site/confidentialite.html, conditions.html et aide.html ; mentions.html inchangée.

## Données
Fourni : les quatre entrées, `references/juridique.md`, `references/distribution.md`. Hypothèses : France, particuliers, entreprise individuelle agricole, légumes produits sur place. Lu le 31/12/2026 : deux pages Apple ouvertes ; Légifrance, service-public, EUR-Lex, CNIL et Google en extraits de recherche seulement (ouverture refusée par le proxy là où elle a été tentée).

## Résultats
Livrés : `textes/confidentialite.md`, `textes/mentions.md`, `textes/conditions.md` (à publier), `textes/a-valider.md` (interne).
Pour le lot 6 et le lot 5 :
- trois pages publiques, liées depuis chaque page du site et depuis l'application ; liens internes `confidentialite.md` et `mentions.md` à remplacer par les adresses des pages ; la mention « Projet à faire valider » et les `[à compléter : …]` restent visibles tant qu'ils ne sont pas levés ;
- bouton « Commander avec obligation de paiement » (et pas « Commander » seul), lien vers les conditions et « pas de droit de rétractation : produits frais » avant l'envoi ;
- `allowBackup` coupé sur Android ; aucun SDK de mesure.
Pour le lot 3 et la sécurité : liste à confronter au code, `a-valider.md` §2.
Pour le lot 7 : réponses aux déclarations, §4 ; obligations de magasin, §3.

## Preuves
Cohérence des textes avec produit.md relue à la rédaction : R6, R9, R11, prix, horaires, mercredi 20 h.
Second passage : accord avec le code établi par lecture seule (api.mjs, securite.mjs, base.mjs, commandes.mjs, magasin.mjs, coffre.js, coffre.web.js, parcours.mjs). Le comportement du trousseau iOS après désinstallation vient du commentaire de coffre.js, non essayé.
Non vérifié : rendu des pages modifiées dans un navigateur (320 px, texte à 200 %) ; application construite ; les lignes marquées « extrait » ou « à vérifier ».

## Dépendances
Attend : hébergeur, coordonnées, médiateur, code du serveur et de l'application. Attendent ce lot : 5 (bouton), 6, 7.

## Corrections
D3, D6, D17 reçus, vérifiés dans le code, corrigés dans textes/ et site/ ; à recontrôler par securite et gardien.

## Questions
- Q1 (chef-produit) : le texte « Commander » de produit.md doit devenir « Commander avec obligation de paiement » (L221-14) ? En attendant : le libellé long. Réponse : oui, au titre de l'exigence légale (L221-14, lue en extrait, à confirmer par le professionnel) ; appliqué dans app/src/logique/textes.mjs et ecrans/Commander.js. produit.md garde l'ancien libellé (fichier du chef-produit).
- Q2 (utilisateur) : que devient un panier non retiré, est-il dû ? En attendant : champ à compléter dans les conditions. Réponse : soumise à l'utilisateur
- Q3 (utilisateur) : au café, qui encaisse, et le café reçoit-il une liste de noms ? En attendant : le café ne reçoit aucune donnée par l'application. Réponse : soumise à l'utilisateur

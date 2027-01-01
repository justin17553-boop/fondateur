# chantier : découper un gros travail en lots qui se livrent et se vérifient seuls

**Ouvre ce module quand** la demande touche plusieurs métiers, dépasse une séance, ou quand on dit « par où on commence ? », « fais-moi le plan du projet ».
**Entrées** : la demande, l'existant, les contraintes de temps, de budget et d'accès. **Livrable** : `.fondateur/00-cadrage.md`, avec critères, lots, équipe, jalons et accès manquants.
**Équipe** : `coordinateur` cadre, le PDG enregistre son texte, lance et suit, `verificateur` clôt.

## 1. Fixer l'arrivée

- La demande en une phrase, et le livrable que l'utilisateur ouvrira.
- Trois à dix critères `C1`, `C2`… : quoi observer, où, avec quelle valeur.
- Hors périmètre : ce que la demande pourrait laisser croire et qui ne sera pas fait.
- Un produit neuf passe d'abord par `modules/questions-reponses.md` : `PLAN.md` donne les décisions, ne les redemande pas. Autre chantier : hypothèses réversibles, et une seule question, si tout le reste en dépend.

## 2. Recenser ce qui manque dès le départ

| Besoin | Présent ? | Sans lui, ce qui reste possible | Qui débloque |
|---|---|---|---|
| outil, accès, compte, appareil, donnée, décision | oui / non, vérifié comment | le résultat le plus proche | utilisateur, rôle, prestataire |

Un manque bloque **un lot**, pas le chantier : place ce lot en dernier et fais avancer les autres.

## 3. Découper

Un bon lot a un seul responsable, un fichier livré, un contrôle, et tient dans une séance d'agent. Le **premier lot de code traverse tout** le système, même très mince (un écran, un appel, une donnée, un export) : il montre tôt les erreurs de liaison.

| Lot | Spécialiste | Exécutant | Contrôleur | Modules | Reçoit | Livre | Après | Vague |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | - | A |

- Le contrôleur n'est jamais l'exécutant. Un même agent peut être spécialiste et exécutant d'un petit lot.
- Deux lots vont dans la même vague s'ils passent la grille de `modules/dispatching-parallel-agents.md`.
- Coupe un lot qui a deux livrables ou deux métiers. Fusionne deux lots qui se modifieraient mutuellement.

## 4. Poser les jalons

Un jalon est un état **montrable**, pas une date : « on saisit une facture et elle apparaît dans le journal ». Pour chacun : la preuve attendue, la décision à prendre (continuer, corriger, arrêter), et ce qu'on coupe si l'on prend du retard. Les coupes se choisissent maintenant, pas dans l'urgence. Ce qui engage de l'argent (devis signé, acompte, bail) passe après ce qui peut l'annuler ou le payer : autorisation rendue, aide demandée (`modules/aides-publiques-entreprise.md` §1).

## 5. Suivre

À chaque retour d'agent, vérifie que sa note est dans `.fondateur/lots/` : son statut (`pret`, `bloque`, `conforme`, `non-conforme`) dit où en est le lot. `python3 <dossier Fondateur>/scripts/relais.py etat <projet>` réunit toutes les notes. Une découverte qui change un critère ou un autre lot se note sous `## Décisions`, avec sa raison, avant de relancer qui que ce soit. Un lot est clos quand son contrôleur a rendu `conforme` sur la version livrée.

Travail d'une seule séance et d'un seul métier : saute ce module, une liste de critères suffit.

## Contrôle

- Chaque critère est couvert par au moins un lot, chaque lot sert au moins un critère.
- Chaque lot a un responsable, un livrable, une preuve et un contrôleur différent de l'exécutant.
- Les dépendances ne tournent pas en rond ; le premier lot de code traverse le système, après ce que la personne a demandé à voir d'abord.
- Chaque accès manquant est rattaché au lot qu'il bloque et à la personne qui le débloque.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé.*

# churn-prevention : partir simplement, réparer un paiement, suivre l'état d'un compte

**Ouvre ce module quand** la demande dit « des clients résilient », « fais le bouton Résilier », « la carte a été refusée », « comment relancer un impayé ? », « peut-on mettre en pause ? » ou « que devient le compte après ? ».
**Entrées** : les conditions de vente en vigueur, le parcours actuel, les états de compte dans le code ou l'outil de paiement, la liste des départs avec dates et raisons si elle existe. **Livrable** : `sorties-et-impayes.md` avec les états de compte, le parcours de sortie, le calendrier des impayés, les messages en brouillon et les mesures.
**Équipe** : `analyste` fixe les règles et calcule, `redacteur` écrit les écrans et les brouillons, `verificateur` rejoue chaque état et recompte.

Résilier reste aussi simple que souscrire. On garde un client en réglant son problème, pas en cachant la porte. Aucun message ne part, aucun compte réel n'est modifié. Si les écrans ou les états sont à coder, `developpeur` suit ce document.

## 1. Séparer deux départs

| Départ | Signe | Ce qui aide |
|---|---|---|
| **voulu** | la personne résilie | comprendre la raison, corriger l'offre ou l'accueil |
| **subi** | un paiement échoue, l'accès s'arrête | prévenir, réessayer, laisser le temps |

Les mélanger cache la cause. Traite d'abord le départ subi : la personne voulait rester.

## 2. Poser les états de compte

| État | Accès | La personne voit | En sort par |
|---|---|---|---|
| essai | complet | date de fin et suite | paiement ou fin d'essai |
| actif | complet | prochaine échéance, montant | résiliation, paiement échoué |
| résiliation programmée | complet jusqu'à la fin de la période payée | « Actif jusqu'au 30 avril », bouton « Reprendre » | date atteinte |
| paiement en retard | complet pendant le délai annoncé | ce qui a échoué, date limite, comment régler | paiement ou date limite |
| suspendu | lecture et export | comment rétablir, jusqu'à quand | paiement, résiliation ou date annoncée |
| terminé | export pendant un délai annoncé | date de suppression des données | réabonnement, suppression |

- Chaque changement a une date, une cause et une ligne d'historique.
- **Résilier n'est pas supprimer** : le premier arrête le paiement, le second efface les données. Deux gestes, deux confirmations.
- L'outil de paiement fait foi, lu par le serveur. Le même signal reçu deux fois ne change rien la seconde fois.
- Une pause a une date de reprise, rappelée avant le prélèvement.

## 3. Le parcours de sortie

1. « Résilier votre contrat », visible dans les réglages, à côté de l'offre, et en accès direct depuis le site ou l'application où l'on souscrit, sans obliger à créer un compte. Ni appel, ni conversation, ni justification obligatoires, quel que soit le montant payé. Sans compte, demande seulement : nom, adresse où répondre, référence du contrat, date voulue.
2. Récapitulatif : offre, date d'effet, ce qui s'arrête, ce qui reste, export.
3. Bouton final qui dit ce qu'il fait, par exemple « Notification de la résiliation ».
4. Confirmation à l'écran et par e-mail : reçue le…, fin le…, effets, remboursement s'il y a lieu.

À vérifier à la source officielle, Légifrance, Code de la consommation, pour des particuliers en France :

- résiliation en ligne, sans compte imposé (L. 215-1-1, D. 215-1 à D. 215-3) ;
- avant une reconduction automatique, rappel par courrier ou e-mail dédié, entre trois mois et un mois avant la date limite pour refuser ; sans ce rappel, départ gratuit à tout moment après la reconduction (L. 215-1) ;
- rétractation de 14 jours, sauf exceptions, possible en ligne depuis le 19 juin 2026 : « Renoncer au contrat ici », puis « Confirmer la rétractation », et un accusé de réception (L. 221-18, L. 221-21, D. 221-5).

Entre professionnels, lis le contrat. Autre pays : son droit. Ces règles sont un repère daté, pas un conseil juridique. Écris en tête de `sorties-et-impayes.md` : « Projet préparé avec une IA, à faire valider par un professionnel du droit. » Il relit les conditions, les écrans et les messages avant toute mise en service.

Abonnement pris dans un magasin d'applications : il se résilie dans ce magasin. Donne le lien, et préviens que supprimer l'application n'arrête pas le paiement.

**Demande reçue par message** (« je veux arrêter ») : prépare la résiliation, sans argumenter. N'écris « c'est fait » que si l'outil l'affiche. Sinon : « Demande reçue le…, il reste à… ».

## 4. Une question, une proposition, jamais un barrage

Après le clic sur Résilier, une seule question facultative, avec « Passer », et une proposition au plus, sur le même écran que « Continuer la résiliation », aussi visible.

| Raison donnée | Proposition honnête |
|---|---|
| trop cher | une formule plus petite |
| je m'en sers peu | une pause de 1 à 3 mois, si elle existe |
| il manque une fonction | une façon de faire qui marche aujourd'hui, ou une date confirmée |
| un problème technique | une aide humaine, la résiliation suit son cours |
| je n'en ai plus besoin | rien : merci, et l'export |

- L'entreprise a approuvé chaque proposition. Un rabais se calcule avant (`modules/pricing.md`), sa durée et le prix suivant sont écrits.
- Une offre faite à tous ceux qui partent apprend à menacer de partir.
- Pas de compte à rebours, de culpabilisation, ni de seconde proposition après un refus.

## 5. Un paiement a échoué

| Type | Exemples | Action |
|---|---|---|
| passager | solde insuffisant, banque indisponible | 3 à 5 essais espacés sur 7 à 10 jours, par exemple J+2, J+4, J+7, J+9 |
| à régler par le client | carte expirée, validation demandée | lien pour mettre à jour ou valider, pas d'essai à l'aveugle |
| définitif | carte volée, compte fermé | plus aucun essai sur ce moyen, en demander un autre |

Les réseaux de cartes plafonnent les essais : suis la documentation de l'outil de paiement. Prélèvement SEPA : annonce de la date et du montant 14 jours avant sauf accord, contestation possible 8 semaines après. À vérifier à la source officielle : Banque de France, « Le prélèvement SEPA ».

Avant l'échec : rappel si la carte expire bientôt (30, 15 et 7 jours), annonce du prochain prélèvement annuel.

**Calendrier type, à adapter au contrat** :

| Jour | Compte | Brouillon |
|---|---|---|
| J (échec) | en retard, accès complet | « Le paiement de 19 € n'est pas passé. Pour le régler : [page sécurisée]. » |
| J+3 | en retard, accès complet | rappel, avec la date limite |
| J+7 | en retard, accès complet | « Sans paiement le 12 mars, votre compte passe en lecture seule. Rien n'est effacé. » |
| J+10 | suspendu | comment rétablir, comment exporter, comment résilier |

- Chaque délai et chaque conséquence écrits au client existent dans les conditions **et** dans le code. Sinon, retire la phrase.
- Le paiement passe : les relances s'arrêtent, l'accès revient, un seul message le dit.
- Jamais de numéro de carte demandé par e-mail ou messagerie. Le lien mène à la page de l'outil de paiement.
- Pas de frais de relance ajoutés à un particulier sans vérification : Légifrance, Code des procédures civiles d'exécution, L. 111-8.

## 6. Repérer plus tôt

Signes utiles : usage divisé par deux en 2 à 4 semaines, fonction principale abandonnée, demandes d'aide sans solution, export complet. Réponse : une aide précise, sans écrire « nous avons vu que vous partez ». N'utilise que des données déjà collectées et annoncées, jamais pour changer le prix d'une personne.

## 7. Mesurer

Exemple fictif : 400 clients le 1er mars, 12 en moins parmi eux le 31, dont 7 départs voulus et 5 subis.

- Taux de départ = 12 ÷ 400 = 3 %, soit 1,75 % voulus et 1,25 % subis. Les clients arrivés en mars se comptent à part.
- Recouvrement = paiements récupérés ÷ paiements échoués de la même période, délai terminé : 13 ÷ 20 = 65 %.
- Une proposition acceptée ne compte que si la personne est encore cliente trois mois après.

## Contrôle

- Compter les gestes depuis l'accueil : résilier n'en demande pas plus que souscrire.
- Passer la question et refuser la proposition mènent à la confirmation. L'e-mail simulé contient date de réception, date de fin et effets.
- Résiliation programmée, date avancée en mode test (paiements simulés) : accès jusqu'au bout, puis aucun prélèvement.
- Échec simulé de chaque type : le compte traverse les états aux jours prévus. Le même signal envoyé deux fois donne un seul changement et un seul message.
- Délais identiques dans les brouillons, les conditions et le code.
- Voulus + subis = total, recomptés depuis la liste des clients.
- Chaque règle de droit citée a son lien et sa date de lecture, sinon « non vérifié ».

*Adapté de `churn-prevention` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

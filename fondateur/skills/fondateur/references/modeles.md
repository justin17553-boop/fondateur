# Modèles : le bon niveau pour chaque agent

Chaque fiche porte déjà son modèle : **au lancement, ne passe rien**, sauf dans les cas ci-dessous. La personne n'a rien à régler. Le plafond est Opus ; Fable demande son accord.

## Le réglage de départ

| Niveau | Rôles | Pourquoi |
|---|---|---|
| celui de la session, Opus au plus | coordinateur, chef-produit, designer, developpeur, comptable, materiel, securite, verificateur, contre-verificateur | leur décision commande tout le reste, ou ils sont le dernier filet |
| Sonnet | aiguilleur, casseur, gardien, testeur, relecteur, auditeur-telephone, client-mystere, juriste, analyste, redacteur, prospecteur, deployeur | ils trient, relèvent, mesurent, cherchent, rédigent, à moitié prix ; ce qui leur échappe revient au dernier filet |

**Le premier levier est le nombre d'agents, pas leur modèle** : une équipe consomme plusieurs fois plus qu'un agent seul. Prends la plus petite qui couvre le travail, trois à cinq à la fois. Une seule carte du projet pour tous. Réécris à un agent au lieu d'en lancer un neuf, tant qu'il s'agit du même lot ; au quatrième retour ou pour un autre lot, un agent neuf avec ses notes : relire une longue conversation coûte plus. Aucun agent pour ce qu'une commande fait. Arrête celui dont le travail ne sert plus.

## Quand passer `model` au lancement

Ton modèle est écrit dans ton contexte. Un agent n'est **jamais plus cher que la session sans l'accord de la personne**.

| Situation | Geste |
|---|---|
| ta session est sur Fable | `model: opus` pour les neuf rôles du premier groupe, sauf si elle a autorisé Fable pour eux |
| ta session est sur Haiku | `model: haiku` pour tous ; sujet sensible : une question avant de monter sur Sonnet, jointe à celles du plan pour un produit à créer |
| ta session est sur Sonnet | rien : personne ne monte. Sujet sensible : propose une fois le contrôle final sur Opus, avec le plan pour un produit à créer |
| lot de code bien décrit, vérifiable par une commande, sans argent, compte ni donnée personnelle | `model: sonnet` et `effort: high` pour `developpeur` : sans l'effort, il se trompe plus souvent |
| un seul contrôleur, et une erreur coûterait cher (contrat, santé, paiement) | `model: opus` s'il est sur Sonnet et ta session sur Opus ou Fable |
| masse au même format, contrôlée par un script : fiches, relevés, au-delà d'une vingtaine | `model: haiku` |
| le même défaut revient après deux corrections | un agent neuf avec les notes du précédent, un cran au-dessus sans dépasser ni ta session ni Opus, sinon au même niveau, **une seule fois** par lot. Encore manqué : tranche ou expose le blocage |
| modèle de session inconnu | rien |

Sujet sensible : argent, comptes et mots de passe, données personnelles, suppression, santé, mineurs, appareil dangereux.

## Ce que la personne peut dire

| Elle dit | Effet |
|---|---|
| « économise », « fais attention à ma consommation » | `model: sonnet` aussi pour coordinateur, chef-produit, designer et developpeur (lui avec `effort: high`) ; équipe réduite ; un produit à créer garde ses trois styles, en Sonnet. Comptes, sécurité et contrôle final ne descendent pas |
| « qualité maximale », « c'est très important » | `model: opus` pour les rôles sur Sonnet, si sa session est sur Opus ou Fable ; sinon demande une fois |
| « autorise Fable », « utilise Fable pour… » | `model: fable` pour le rôle ou l'étape qu'elle nomme ; « pour ce projet » ou sans précision : l'étape la plus difficile seulement. Rappelle une fois : deux fois le prix d'Opus, et parfois facturé en plus de l'abonnement |

La phrase vaut pour ce projet : note-la dans `.fondateur/reglages.md`, un fichier que la personne peut lire, changer ou effacer. À la reprise, redis-lui ce choix en une phrase avant de l'appliquer. Pour un autre projet, elle le redit. N'écris rien dans ses préférences Claude, ses réglages ou un fichier `CLAUDE.md`.

## Dire et constater

- N'en parle que si elle le demande, ou si un choix lui coûterait plus cher. « Quels modèles ont travaillé ? » : ceux du tableau, avec tes exceptions ; dans Claude Code, `/tasks` montre celui de chaque agent.
- Un modèle remplacé (limite atteinte, modèle absent du compte ou bloqué) se dit. Un agent arrêté par une limite n'a pas fini : relance-le sur l'autre famille, avec ses notes.
- « Combien ça coûte ? » : `/usage` dans Claude Code, la page d'utilisation dans l'application. Tu ne vois pas le montant : ne l'estime pas.
- Une conversation simple de l'application n'a qu'un modèle, celui que la personne a choisi. Dans Cowork, les agents se lancent, mais leur réglage de modèle n'a pas été vérifié.

*Au 31 décembre 2026, à quantité égale, Sonnet coûte la moitié d'Opus, Fable le double, et Haiku vingt à quarante fois moins tant qu'une demande reste sous 100 000 jetons (page « Pricing » de platform.claude.com). Les prix changent : relis la page avant d'en citer un. `opus` désigne l'Opus le plus récent que connaît Claude Code, Opus 5.6 à cette date ; une version ancienne, une offre Enterprise ou Claude acheté chez un fournisseur cloud peut donner un modèle antérieur.*

# onboarding : conduire à la première action utile

**Ouvre ce module quand** la demande dit « les gens s'inscrivent puis ne reviennent pas », « que montrer au premier lancement ? », « l'écran est vide au début », « fais une visite guidée » ou « les nouveaux ne comprennent pas ».
**Entrées** : l'application en local, le parcours juste après l'inscription, la fiche `contexte-produit.md` si elle existe, les chiffres d'usage s'il y en a. **Livrable** : la première action utile écrite en une phrase, le parcours étape par étape, les écrans vides avec leurs textes, puis le code et le plan de mesure.
**Équipe** : `designer` décide du parcours, `developpeur` construit, `client-mystere` arrive sans aide et dit où il s'arrête.

L'accueil d'un nouvel utilisateur a un seul but : lui faire obtenir un vrai résultat, vite. Tout ce qui n'y mène pas attend.

## 1. Nommer la première action utile

Écris : « Une personne a réussi quand elle a … » avec un verbe et un résultat visible.

| Type (exemples fictifs) | Première action utile | Trop faible |
|---|---|---|
| Devis pour artisans | un devis envoyé à un client | un compte créé |
| Suivi de tâches | une tâche terminée par un collègue invité | un projet vide |
| Outil de boutique en ligne | une première commande reçue | un thème choisi |
| Sport, lecture, langue | une séance finie | un objectif coché |

Ce choix est une **hypothèse**. Pour la vérifier avec des données :

1. Compare ceux qui ont fait l'action pendant les 7 premiers jours et ceux qui ne l'ont pas faite.
2. Regarde qui est encore actif en semaine 4. Les deux périodes ne se recouvrent pas, sinon la réponse est dans la question.
3. Ne garde que les inscrits d'il y a plus de 4 semaines, et donne les effectifs.
4. L'écart montre un lien, pas une cause : les plus motivés font tout. Seul un essai comparé (deux versions montrées au hasard) tranche.

## 2. Retirer avant d'ajouter

Liste chaque écran, champ et clic entre l'inscription et l'action utile. Pour chacun, un seul verdict :

| Verdict | Quand | Exemple |
|---|---|---|
| **garder** | l'action est impossible sans lui | choisir un client |
| **préremplir** | une valeur par défaut convient presque toujours | devise, langue, fuseau |
| **reporter** | utile plus tard | logo, équipe, notifications |
| **supprimer** | personne ne s'en sert | « Quel est votre rôle ? » sans effet sur la suite |

Compte les étapes avant et après. C'est le premier résultat du module.

## 3. Choisir l'entrée

| Forme | Convient quand | Risque |
|---|---|---|
| Directement dans le produit | usage évident, peu de réglages | écran vide sans repère |
| Réglage guidé, 2 à 4 questions | le résultat dépend des réponses | ressemble à un formulaire |
| Exemple déjà rempli | la valeur se voit avec des données | faux et vrai se mélangent |

Dans les 30 premières secondes, une seule action principale à l'écran. Une question posée doit changer visiblement la suite.

## 4. Écrans vides

Un écran vide dit à quoi il sert, montre à quoi il ressemblera, et propose **un** geste. Exemple :

> **Vos devis apparaîtront ici.** Le premier se crée en quatre étapes.
> [Créer un devis]   Voir un exemple

Données d'exemple : étiquetées « Exemple », supprimables d'un geste, exclues des totaux et des exports.

## 5. Guider sans gêner

- **Liste de départ** : 3 à 7 lignes, la plus utile en premier. Une ligne se coche quand l'action est vraiment faite. On peut la fermer et la retrouver dans l'aide.
- **Visite guidée** : pas par défaut. Seulement pour un obstacle constaté, 3 à 5 étapes, fermeture à chaque étape, jamais relancée seule.
- **Aide au bon endroit** : une phrase à côté du geste vaut mieux qu'une bulle au démarrage.
- **Autorisations du téléphone** (notifications, photos, position) : au moment où la personne en a besoin, avec la raison juste avant. Un refus laisse le reste utilisable.
- **Réussite** : confirme-la en mots simples, puis propose une seule suite. Pas de fête à chaque clic.
- Tout se passe au clavier et avec un lecteur d'écran (`modules/ux-accessibility-auditor.md`) ; les mouvements se réduisent.

## 6. Comprendre un blocage

Une action se fait quand trois choses sont réunies : l'envie, la facilité, un signal au bon moment.

| Ce que tu constates | Manque probable | Essaie |
|---|---|---|
| ils ouvrent l'écran et repartent | facilité | retirer un champ, préremplir |
| ils n'ouvrent jamais l'écran | signal | un seul bouton, une ligne dans la liste |
| ils réussissent et ne reviennent pas | envie, ou besoin rare | revoir la promesse, mesurer à la bonne fréquence |

Un outil utilisé une fois par mois ne se juge pas au retour du lendemain.

**Reprendre plus tard** : l'état est conservé, l'écran suivant dit « Il reste deux étapes ». Rappel par e-mail, par exemple après 24 h puis 72 h : brouillon seulement, arrêté dès que l'action est faite, avec un lien pour ne plus en recevoir. Un rappel qui aide à finir une inscription n'est pas une publicité ; dès qu'il vend, il faut l'accord préalable de la personne, et un compte créé sans achat ne suffit pas (`juriste` le relit à la source officielle, la CNIL ; un professionnel du droit valide).

## 7. Mesurer

Part des inscrits qui réussissent l'action, temps médian pour y arriver (la moitié fait plus vite), perte à chaque étape, retour à 1, 7 et 30 jours. Exemple fictif, pour 100 inscrits :

| Étape | Restent | Perdus à cette étape |
|---|---:|---:|
| Compte créé | 100 | |
| Premier client saisi | 80 | 20 sur 100, soit 20 % |
| Devis commencé | 60 | 20 sur 80, soit 25 % |
| Devis envoyé | 24 | 36 sur 60, soit **60 %** |

On corrige d'abord la plus forte perte **relative**, ici l'envoi. Événements et consentement : `modules/analytics.md`. Sans chiffres, regarde trois à cinq personnes essayer sans les aider, et présente le résultat comme une observation.

## Contrôle

- Le `client-mystere`, avec un compte neuf et sans explication, atteint l'action utile ; il note étapes, durée et hésitations.
- Le nombre d'étapes avant et après est écrit, chaque étape restante a son verdict.
- Chaque écran vide du parcours a été ouvert : rôle, aperçu et un geste sont visibles.
- Quitter au milieu, revenir : la saisie et l'étape sont retrouvées.
- Fermer la liste ou la visite : elle ne revient pas seule, et l'aide permet de la rouvrir.
- Supprimer l'exemple ne supprime aucune vraie donnée, et les totaux ne le comptaient pas.
- Autorisation refusée : le parcours continue.

*Adapté de `onboarding` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

# Méthodes transversales

## Cadrage

**Un `PLAN.md` accepté existe** (`modules/questions-reponses.md`) : le cadrage en découle, décisions comprises, sans rien redemander. Une demi-page suffit : demande en une phrase, livrable, destinataires, contraintes, hors périmètre, hypothèses, critères numérotés `C1`, `C2`…, lots.

Un bon critère dit **quoi observer** et **où**. « C3 : le formulaire refuse un e-mail vide et l'explique à côté du champ. »

Un bon lot se livre et se vérifie seul. La personne a choisi par quoi commencer : suis son ordre. Pour le code, commence par le lot qui traverse tout le système, même très mince : il révèle les erreurs de liaison quand elles sont encore faciles à corriger.

## Reprise

1. **Cherche ce qui est accessible** : dossier courant, `PLAN.md` (ce qui est décidé, l'étape en cours, ce qui attend), `.fondateur/` (`reglages.md` compris : redis à la personne le choix qu'il contient avant de l'appliquer), README, journal git, tests, documents fournis.
2. **S'il n'y a rien**, dis-le en une phrase et demande une seule chose : la source de reprise la plus utile (dossier, dépôt, archive ou description). N'invente pas d'historique. Avance quand même sur ce qui ne dépend pas d'un accès, par exemple un modèle d'état des lieux court ou les questions auxquelles la source devra répondre.
3. **S'il y a quelque chose**, distingue ce que les documents affirment de ce que les fichiers montrent. Lance le projet et ses tests avant de modifier.
4. Résume : ce qui marche, ce qui est cassé, ce qui est décidé, le prochain lot. Puis continue ; un style ou un plan qui attendait l'accord de la personne l'attend encore : montre-le de nouveau avant de construire.

## Point de reprise

Pour un travail qui dépasse une session, tiens `.fondateur/REPRISE.md` : objectif, état constaté et date, décisions et raisons, commande de lancement, commande de test, prochain geste, questions ouvertes. Pas de secret, pas de donnée personnelle.

## Documentation

Écris pour la personne qui arrive sans contexte : à quoi ça sert, comment lancer, comment vérifier, limites connues. Exécute chaque commande que tu documentes.

## Contrôle qualité

Avant d'annoncer un résultat :

1. Quelle observation prouverait que c'est vrai ?
2. L'ai-je faite, sur la version livrée, après la dernière modification ?
3. Ai-je lu toute la sortie, y compris les avertissements et le code de retour ?

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `questions-reponses.md` | un produit à créer, un plan à préparer avec la personne |
| `aiguiller.md` | message ajouté en route, demande en plusieurs points |
| `chantier.md` | plusieurs métiers ou plusieurs séances |
| `writing-plans.md` | plan détaillé qu'un autre suivra |
| `executing-plans.md` | suivre un plan existant |
| `dispatching-parallel-agents.md` | lots qui peuvent avancer en même temps |
| `subagent-driven-development.md` | un agent par lot, relu avant le suivant |
| `verification-before-completion.md` | avant de dire « c'est fini » |
| `verifier-le-livrable.md` | avant de remettre le résultat |
| `handoff.md` | passer le travail à une autre personne ou session |
| `apprendre.md` | la personne demande de garder dans son projet la trace d'une erreur résolue |
| `find-skills.md` | la personne demande de chercher un skill public |
| `conseil.md` | choisir entre deux façons de faire |

*La règle « preuve avant affirmation » est adaptée de Superpowers, voir `SOURCES.md`.*

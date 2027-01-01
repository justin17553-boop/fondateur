# Confidentialité

Cette page concerne le plug-in Fondateur, pour Claude. [In English](#in-english). Dernière mise à jour : 1er janvier 2027, version 1.2.1.

## En bref

L'auteur de Fondateur ne reçoit ni vos fichiers, ni vos échanges. Le plug-in n'a ni serveur en ligne, ni compte, ni outil de mesure, ni publicité. Il travaille dans votre session Claude et dans votre dossier. S'il vient de l'annuaire, Anthropic montre à l'auteur des chiffres d'ensemble : installations, versions, utilisations, taux d'erreur.

## Ce qui est lu

Les fichiers du projet que vous confiez à Claude, pour la tâche demandée. S'ils contiennent des données personnelles (clients, prospects, salariés, factures), Fondateur les lit comme le reste. Si votre demande porte sur un service relié à Claude par un connecteur, il y lit ce qui sert et le note dans un fichier du projet. Il a pour consigne de ne jamais recopier un mot de passe, une clé ou un jeton qu'il y trouverait, et de ne garder que les données personnelles que le résultat exige. Si vous cherchez un skill, Claude regarde aussi ceux déjà installés sur votre machine.

## Ce qui est gardé, où et combien de temps

| Quoi | Où | Jusqu'à quand |
|---|---|---|
| votre demande, vos réponses et vos ajouts, mot pour mot, les plans, les contrôles et leurs preuves, les notes de reprise et, si vous le demandez, votre choix de modèles et les erreurs résolues | le dossier `.fondateur/` de votre projet, `PLAN.md`, et parfois `REPRISE.md` ou `CARNET.md` | vous les supprimez |
| des copies de fichiers d'avant les changements | `.fondateur/preuves/` et `.fondateur/retouches/`, ou à côté du fichier s'il contient des données de personnes | vous les supprimez |
| des captures, des journaux de contrôle, et ce que vous demandez dans la fenêtre de retouche | `.fondateur/`, ou un dossier temporaire de votre machine | vous les supprimez, ou votre système vide ses dossiers temporaires |
| vos retouches sur une page à emporter, photos comprises | la mémoire de votre navigateur | vous effacez les données de cette page |

Rien n'est repris d'un projet à l'autre. Fondateur ne tire aucun profil de ce que vous faites, et n'écrit rien dans vos préférences ni dans les réglages de Claude.

## Ce qui sort de votre machine

- **Vers Anthropic.** Vos échanges avec Claude, et les fichiers qu'il lit pour vous, suivent [les règles de confidentialité d'Anthropic](https://www.anthropic.com/privacy). Fondateur n'y change rien.
- **Vers les sites consultés.** Une recherche sur le web ou la lecture d'une page publique envoie les mots cherchés ou l'adresse lue. Claude a pour consigne de n'y mettre ni donnée confidentielle, ni nom de particulier ; le nom d'une entreprise à étudier peut partir.
- **Vers un registre de paquets.** Pour un projet de code, le nom et la version de vos dépendances peuvent partir vers le registre npm, PyPI ou la base OSV, pour connaître leurs failles ou leurs nouvelles versions. Avant l'ajout d'un paquet, son nom part aussi. Votre code ne part pas.
- **Vers les services que votre propre projet appelle**, quand une page ou un test s'exécute pendant un contrôle.
- **Vers GitHub et les services que vous avez déjà connectés à Claude**, sous votre compte, si votre demande porte sur eux.

Aucun message, aucune publication, aucun paiement et aucune déclaration ne partent sans votre accord.

## Données d'autres personnes

Ne donnez que ce qui est utile à la tâche. Vous restez responsable de l'information des personnes et de leurs droits. Fondateur ne prend aucune décision sur une personne.

## Mineurs

Fondateur n'est pas destiné aux moins de 18 ans.

## Questions et changements

Une question : [ouvrez un ticket](https://github.com/justin17553-boop/fondateur/issues), sans donnée personnelle. Les changements de cette page se voient dans [son historique](https://github.com/justin17553-boop/fondateur/commits/main/fondateur/PRIVACY.md).

## In English

This page covers the Fondateur plugin for Claude. Last updated January 1, 2027, version 1.2.1.

- **Collection.** The author receives neither your files nor your conversations. The plugin has no online server, no account, no tracking and no advertising. It works inside your Claude session and your folder. When it comes from the directory, Anthropic shows the author overall figures: installs, versions, runs and error rates.
- **What is read.** The project files you give Claude, for the task you ask for. They may contain personal data. When your request is about a service connected to Claude, it reads what is needed there and saves it in a project file. Fondateur is instructed never to copy a password, key or token it finds, and to keep only the personal data the result needs. If you look for a skill, Claude also reads those already installed on your machine.
- **What is kept.** Your request, answers and additions, word for word, plans, checks, evidence, handover notes, copies of files before changes and, if you ask, your choice of models and notes on solved errors, in the `.fondateur/` folder and `PLAN.md` of your project, sometimes in `REPRISE.md` or `CARNET.md`, until you delete them. The copy of a file that holds people's data stays next to that file. Some captures and logs go to a temporary folder. A take-away editing page keeps your edits and photos in your browser until you clear that page's data. Nothing is carried from one project to another, and no profile is built. Fondateur writes nothing to your preferences or to Claude's settings.
- **What leaves your machine.** Your conversation with Claude and the files it reads follow [Anthropic's privacy policy](https://www.anthropic.com/privacy). A web search or public page visit sends the words searched or the address read. Claude is instructed to include no confidential data and no private person's name; the name of a company you ask about may be sent. For code projects, the names and versions of your dependencies may be sent to the npm registry, PyPI or the OSV database to look for known vulnerabilities or newer versions; your code is not. Your own project may call its own services while a page or test runs. GitHub and the services you already connected to Claude are reached, under your account, when your request is about them. No message, publication, payment or filing leaves without your approval.
- **Other people's data.** Share only what the task needs. You remain responsible for informing people and for their rights. Fondateur makes no decision about a person.
- **Minors.** Fondateur is not intended for people under 18.
- **Contact.** [Open an issue](https://github.com/justin17553-boop/fondateur/issues), without personal data.

{{image bandeau Fondateur : un seul skill pour Claude, une équipe entière au travail.}}

# Fondateur

Vous dites à Claude ce que vous voulez obtenir, avec vos mots. Fondateur choisit les bonnes méthodes et met les bons agents au travail. Quand l'enjeu le demande, un agent qui n'a rien produit contrôle le résultat. Vous le recevez avec ce qui a été vérifié, et ce qui ne l'a pas été.

- **{{nombre methodes}} méthodes**, dont {{nombre code}} pour le code
- **{{nombre agents}} agents**, chacun avec un métier, des droits et un livrable
- **{{nombre scripts}} programmes** qui contrôlent au lieu de croire
- **aucun autre compte** que celui de Claude

[**Le guide illustré, en PDF**](docs/guide-fondateur.pdf) · [Installer](#installer) · [Comment ça marche](#comment-ça-marche) · [Pour coder](#pour-coder) · [Ce qui est prouvé](#ce-qui-est-prouvé) · [In English](#in-english)

## Ce que vous pouvez lui demander

{{demandes-md}}

Ces demandes ont été jouées pendant les essais, sur des données fictives. Elles sont abrégées ici ; les durées ont été mesurées. Le détail est dans le [rapport de recette](RAPPORT-RECETTE.md).

## Installer

### Claude Code

```bash
claude plugin marketplace add {{depot}}
```

```bash
claude plugin install fondateur@fondateur-public
```

Ouvrez ensuite un dossier de travail et tapez `/fondateur:fondateur`, sans rien d'autre. Il regarde le dossier et vous propose trois demandes prêtes à copier. Après, écrivez normalement.

Pour mettre à jour : `claude plugin marketplace update fondateur-public`, puis `claude plugin update fondateur@fondateur-public`, et relancez Claude Code. Pour le retirer : `claude plugin uninstall fondateur@fondateur-public`.

### Application Claude

1. Dans les réglages, rubrique *Capabilities*, vérifiez que l'exécution de code et la création de fichiers sont autorisées.
2. Téléchargez [`fondateur-{{version}}-application.zip`](https://github.com/{{depot}}/raw/main/dist/fondateur-{{version}}-application.zip), sans le décompresser.
3. Dans l'application, ouvrez *Plugins*, puis *Add* et *Upload plugin*. Prenez bien *Plugins* : *Skills* n'installerait pas les agents.
4. Choisissez le ZIP.

Cowork peut lancer les agents. Dans une conversation simple, l'application ne les lance généralement pas : Fondateur tient alors les rôles lui-même, l'un après l'autre, et annonce un auto-contrôle.

Pour un seul projet, ou pour essayer sans installer, voir [les autres façons](fondateur/README.md#installation).

## Comment ça marche

{{image ensemble Vous écrivez une demande. Fondateur la comprend, choisit un parcours et des méthodes, fait travailler les agents, fait vérifier, puis livre. Un défaut trouvé repart à celui qui l'a produit.}}

### La plus petite équipe qui suffit

Une équipe va plus loin, mais elle prend plus de temps et consomme davantage de votre quota. Fondateur choisit donc la taille avant de commencer. Vous pouvez aussi l'imposer : commencez par `/fondateur:fondateur`, et finissez par « fais-le en équipe » ou « fais simple, sans agents ». Devant une alerte de sécurité, « fais contre-vérifier chaque constat » ajoute un second avis.

{{image taille Quatre tailles de travail, avec un exemple mesuré pour chacune : question, directe, accompagnée, équipe.}}

### Vingt agents, trois fonctions

Votre conversation tient le rôle de PDG : elle comprend, choisit, confie, tranche et conclut. Les agents décident, réalisent ou contrôlent.

{{image equipe Les vingt agents rangés par fonction : quatre décident, sept réalisent, neuf contrôlent.}}

### Un défaut ne se perd pas

Voici une vraie session de la recette. Le contrôleur recalcule de son côté, trouve l'erreur, et la renvoie avec la preuve à celui qui l'a faite.

{{image defaut Déroulé réel : le vérificateur trouve un total faux, le PDG transmet, le développeur corrige, le vérificateur rejoue le contrôle.}}

### Une application, minute par minute

« Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. » Voici cette session, à l'échelle du temps. Les barres viennent de la transcription.

{{image session Chronologie d'une session réelle : le chef de produit et le designer cadrent, un développeur et le juriste travaillent ensemble, puis deux autres développeurs, puis quatre contrôleurs, avec des allers-retours jusqu'au vérificateur.}}

![Le site d'une maraîchère fictive, l'écran de commande sur téléphone et sa page de gestion.](exemples/apercus/application.png)

Le site, l'écran de commande et la page de gestion, photographiés en les utilisant. Tout est fictif, et rien n'est publié. Le travail complet, notes de l'équipe comprises, est dans [`exemples/application-complete/`](exemples/application-complete/).

## Pour coder

{{image code Six moments d'un projet de code, avec les méthodes et les outils de chacun : démarrer, construire, réparer, contrôler, faire évoluer, livrer.}}

`projet.py` fait en une commande ce qu'on fait d'habitude à la main. Fondateur le lance au bon moment. Vous pouvez aussi le lancer vous-même, depuis votre projet : `python3 <copie de ce dépôt>/fondateur/scripts/projet.py carte`. Il demande Python 3.9 ou plus, et n'installe rien.

| Commande | Ce qu'elle donne |
|---|---|
| `projet.py carte` | la pile, les commandes, les entrées, les routes, les fichiers dont les autres dépendent, les manques |
| `projet.py impact <fichier>` | qui dépend de ce fichier, et quels tests rejouer |
| `projet.py controle` | tests, types, style, secrets, liens et GitHub Actions, en même temps, dans un seul tableau |
| `projet.py outils` | les outils déjà présents sur la machine, et ce qui manque |

Avant de toucher au fichier des prix d'un petit projet de location de vélos, par exemple :

```text
{{sortie impact}}
```

Quand il manque un outil, Fondateur propose celui qui convient, et demande avant de le télécharger. Chaque commande `npx` ou `uvx` qui télécharge un outil fixe une version vieille d'une semaine environ, ou plus, au lieu de prendre la dernière sortie. Ces commandes sont [rejouées telles quelles](recette/preuves/outils-essayes.txt) sur un projet à défauts plantés, et chacune y retrouve le sien. ripgrep, gitleaks, osv-scanner, hyperfine, lychee, uv et `gh` s'installent à part, dans la version de votre choix. Mises en garde et replis : [la fiche complète](fondateur/references/outils-code.md).

« Lesquels me feraient gagner du temps ? Essaie-les et dis-moi ce qu'ils trouvent. » Sur un petit projet où dix défauts étaient cachés, la réponse arrive en {{duree outils}} : {{mesure outils_joues}} outils téléchargés et joués sur une copie, {{mesure outils_trouves}} défauts retrouvés sur dix. Et un danger que personne n'avait prévu : la sauvegarde efface un dossier de photos posé à côté. Il est arrivé une fois que Fondateur ne s'ouvre pas sur cette demande : `/fondateur:fondateur` au début l'évite.

{{liste-outils}}

### Aller vite, ou aller loin

**Fondateur n'écrit pas plus vite que Claude seul.** Il ajoute des précautions, et une équipe quand l'enjeu le demande. Voici ce que cela coûte et ce que cela rapporte, sur les mêmes demandes et avec le même modèle :

{{vitesse-md}}

Toutes ces demandes ont été tenues, l'API en équipe au second essai : au premier, avant correction du paquet, l'équipe avait dépassé 90 minutes sans finir. Les précautions sont celles que personne n'avait demandées : un retour en arrière enregistré dans git, un contrôle GitHub aux droits réduits, des questions d'essai pour un assistant. Les défauts ont été cherchés par d'autres sessions Claude, qui ignoraient qui avait fait l'API.

- **Pour une petite chose, tout de suite** : « N'utilise pas Fondateur. » à la fin de votre demande. Claude répond seul.
- **Au quotidien** : `/fondateur:fondateur` au début, « Fais simple, sans agents. » à la fin. Vous gardez les méthodes et les outils, sans attendre l'équipe.
- **Avant d'ouvrir au public** : laissez faire l'équipe.
- **En comptabilité**, la relecture n'a pas trouvé l'équipe meilleure que Claude seul. Faites contrôler.

Ces mesures reposent sur peu d'essais : [le détail et ses limites](RAPPORT-RECETTE.md#plus-vite-que-claude-seul-).

## Les {{nombre methodes}} méthodes

Vous n'avez pas à retenir leur nom. Fondateur ouvre celles qui servent, une à trois en général.

{{liste-methodes}}

## Ce qu'il fait seul, ce qu'il vous demande

{{image garde Il fait seul : lire, créer, corriger, tester. Il prépare et vous décidez : envoyer, publier, acheter, supprimer, installer. Il vous dit : ce qui n'a pas été vérifié, ce qu'il a supposé.}}

Fondateur n'a ni serveur ni mesure d'usage : il travaille dans votre session Claude, avec vos permissions. Ce que chaque programme lit et écrit est dans [`fondateur/README.md`](fondateur/README.md#ce-que-le-paquet-exécute).

## Ce qui est prouvé

Une session neuve par demande, des données fictives, et un juge qui exécute le résultat quand c'est possible. La recette complète porte sur la 1.1.0. {{total corriges}} de ses fichiers ont été corrigés en route : chaque demande qui avait lu un texte corrigé a été rejouée, sauf deux de la série au modèle supérieur, et le programme corrigé donne les mêmes sorties qu'avant, à l'ordre de deux lignes près.

La {{version}}, celle de ce dépôt, complète les crédits et durcit deux programmes contre un dossier piégé : [la liste](recette/preuves/differences-1.1.1.txt). {{total exact_phrase}}. Pour celle-là, Fondateur ne s'ouvre pas toujours seul : commencez par `/fondateur`. [Le détail](RAPPORT-RECETTE.md#paquets-testés).

| Sur la version 1.1.0 | Résultat |
|---|---|
| Demandes complètes réussies | **{{total ok}} sur {{total n}}**, dont {{total ok1}} du premier coup |
| Demandes de méthode au résultat juste | **{{total justes}} sur {{nombre methodes}}** ; la méthode elle-même a été ouverte {{total prouves}} fois |
| Agents qui ont travaillé pour de vrai | **{{total agents_vus}} sur {{nombre agents}}** |
| Défauts signalés d'un agent à l'autre | **{{total defauts_total}}**, dont {{total defauts_corriges}} corrigés puis recontrôlés et {{total defauts_tranches}} laissés avec une raison écrite |

**Pas encore prouvé :** les demandes jouées dans l'application Claude, la construction pour iPhone, un vrai téléphone, un vrai lecteur d'écran, Windows, macOS, Firefox et Safari, un dépôt réel sur Google Play ou l'App Store.

Les instructions guident Claude sans garantir deux fois le même résultat. Les comptes et les textes juridiques sont des brouillons à faire valider. Relisez ce qui compte.

## Dans ce dépôt

| Dossier ou fichier | Contenu |
|---|---|
| [`fondateur/`](fondateur/README.md) | le skill, ses méthodes, ses agents et ses programmes |
| [`dist/`](dist/) | `fondateur-{{version}}.zip` pour Claude Code, `fondateur-{{version}}-application.zip` pour l'application, `fondateur.plugin`, qui contient la même chose sans dossier autour, et leurs empreintes |
| [`docs/`](docs/) | le guide, les schémas en PNG et SVG, et leurs sources |
| [`exemples/`](exemples/README.md) | des livrables produits pendant les essais |
| [`recette/`](recette/README.md), [`RAPPORT-RECETTE.md`](RAPPORT-RECETTE.md) | les demandes, le juge, les preuves et le rapport |
| [`CHANGELOG.md`](CHANGELOG.md) | ce qui change à chaque version |

Une idée, un défaut ? Lisez [`CONTRIBUTING.md`](CONTRIBUTING.md), ou [`SECURITY.md`](SECURITY.md) pour un problème de sécurité.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et vendre, en gardant la mention. Quatre méthodes adaptées d'un autre auteur restent sous CC BY-SA 4.0 : qui les modifie et les partage garde la même licence. Quelques passages viennent de sources sous Apache 2.0 et CC BY 4.0. Les polices du guide, dans [`docs/source/polices/`](docs/source/polices/), restent sous SIL Open Font License 1.1, dont le texte est joint. Chaque auteur est cité dans [`THIRD_PARTY_NOTICES.md`](fondateur/THIRD_PARTY_NOTICES.md), et chaque source dans [`SOURCES.md`](fondateur/SOURCES.md).

Projet indépendant, sans lien avec Anthropic. Claude est une marque d'Anthropic ; les autres noms appartiennent à leurs propriétaires.

## In English

**Fondateur** ("founder" in French) is one Claude skill that runs a whole team. Say what you want in your own words. It picks among {{nombre methodes}} methods, puts the right agents to work out of {{nombre agents}} and, when the stakes call for it, has the result checked by an agent that did not build it. You get it with what was verified and what was not. It never sends, publishes or deletes anything without your approval. It is slower than Claude alone: it trades time for care, and you choose how much.

The files are written in French; it answers in the language of your request. Install it with the two commands above, then type `/fondateur:fondateur`.

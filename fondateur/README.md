# Fondateur

Un seul skill pour vos demandes à Claude. Vous décrivez le résultat voulu avec vos mots. Fondateur comprend la demande, choisit les bonnes méthodes parmi 75, fait travailler les agents utiles parmi 20, puis vérifie avant de livrer.

Il est généraliste : comptabilité et tableurs, données, documents, recherche, sites, applications, API, bases de données, GitHub, création visuelle, projets d'entreprise, prospection, textes juridiques à faire valider, préparation pour Google Play et l'App Store, prototypes matériels, organisation d'un événement… Il fonctionne sans compte tiers ni extension.

## Exemples

- « Monte-moi un vrai système pour suivre mes factures, mes achats et ma banque. »
- « Je veux une application, un site qui présente mon activité, et l'application sur Google Play et l'App Store. »
- « Rends cet écran aussi soigné qu'une belle application d'iPhone, sans copier une marque. »
- « Je reprends l'application de quelqu'un : comment ça marche, et qu'est-ce qui est cassé ? »
- « Deux clients ont réservé la dernière place en même temps. Corrige-moi ça une bonne fois. »
- « Dis-moi lesquelles de ces entreprises contacter, et prépare les messages. »
- « Analyse ce tableau et prépare une synthèse pour ma direction. »
- « Samedi j'organise un tournoi : 14 équipes, 3 terrains. Fais-moi le planning. »
- « C'est quoi la différence entre HT et TTC ? »

Une question simple reçoit une réponse simple, sans équipe. Pour un gros travail, comptez de dix minutes à une heure, et jusqu'à deux heures pour une application avec son site et ses fiches de magasins.

## Installation

Deux ZIP, avec les mêmes fichiers rangés autrement. Prenez celui de votre Claude.

| Vous utilisez | ZIP |
|---|---|
| l'application Claude, sur le web ou l'ordinateur, Cowork compris | `fondateur-1.1.1-application.zip` |
| Claude Code | `fondateur-1.1.1.zip` |

Dans le ZIP de l'application, les fichiers cités plus bas (`references/…`, `SOURCES.md`, `THIRD_PARTY_NOTICES.md`) sont dans `skills/fondateur/`.

### Application Claude

1. Dans les réglages, rubrique *Capabilities*, autorisez l'exécution de code et la création de fichiers.
2. Dans la barre latérale, ouvrez *Plugins* (ou *Customize*, puis *Plugins*), puis *Add* et *Upload plugin*. Choisissez `fondateur-1.1.1-application.zip`. Avec un compte Team ou Enterprise, si *Upload plugin* n'apparaît pas, demandez à un propriétaire du compte.
3. Ouvrez une nouvelle conversation et écrivez votre demande.

Passez par *Plugins*, pas par *Skills*, qui n'installerait pas les agents. Les menus changent souvent : [l'aide d'Anthropic](https://support.claude.com/en/articles/12512180-use-skills) fait foi.

Cowork peut lancer les agents. Dans une conversation simple, l'application ne les lance généralement pas : Fondateur tient alors les rôles lui-même, l'un après l'autre, et annonce un auto-contrôle. Ces imports suivent [le format documenté](https://claude.com/docs/plugins/overview). Un premier enregistrement a réussi avec la 1.0.1 ; aucune demande n'y a encore été mesurée.

### Claude Code

Placez-vous dans le dossier qui contient le ZIP.

**Installation personnelle.** La plus simple. Elle ajoute le skill et ses agents à toutes vos sessions :

```bash
mkdir -p ~/.claude/skills && unzip -o fondateur-1.1.1.zip -d ~/.claude/skills
```

La même commande remplace une version précédente.

**Essai sur une session :**

```bash
claude --plugin-dir fondateur-1.1.1.zip
```

**Par catalogue**, depuis un dossier local ou un dépôt GitHub. Créez un dossier neuf, `mon-catalogue`, et décompressez-y le ZIP. À côté du dossier `fondateur/` obtenu, créez le fichier `.claude-plugin/marketplace.json` :

```json
{
  "name": "fondateur-public",
  "owner": { "name": "Contributeurs de Fondateur" },
  "description": "Catalogue du plug-in Fondateur",
  "plugins": [
    { "name": "fondateur", "source": "./fondateur", "description": "Un point d'entrée en langage naturel pour mener un travail de bout en bout." }
  ]
}
```

Placez-vous dans le dossier qui contient `mon-catalogue`, puis lancez les deux commandes. Pour un dépôt GitHub, remplacez `./mon-catalogue` par `proprietaire/depot` :

```bash
claude plugin marketplace add ./mon-catalogue
```

```bash
claude plugin install fondateur@fondateur-public
```

**Dans un projet.** Décompressez `fondateur-1.1.1.zip`, et pas l'autre, dans `.claude/skills/` du projet. Selon la confiance accordée au dossier, les agents peuvent ne pas être enregistrés. Fondateur lit alors leurs fiches dans `agents/` et s'adapte.

N'installez qu'une version. Un plug-in ajouté dans l'application est repris par Claude Code quand vous y utilisez le même compte.

Écrivez ensuite votre demande normalement. Sans idée précise, tapez l'appel seul : Fondateur regarde le dossier et propose trois demandes. Pour forcer l'appel dans Claude Code : `/fondateur` si l'archive est dans un dossier `skills/`, `/fondateur:fondateur` dans les autres cas.

## L'équipe

La session principale tient le rôle de **PDG** : elle comprend la demande, choisit les méthodes, confie les lots, tranche et conclut. Vingt agents travaillent pour elle, chacun avec son métier, ses méthodes et un livrable précis.

| Groupe | Agents | Outils accordés |
|---|---|---|
| Cadrer | `coordinateur` | lecture seule |
| | `chef-produit`, `juriste` | documents, web |
| Concevoir, écrire | `designer`, `redacteur` | documents |
| Réaliser | `developpeur` | fichiers, commandes |
| | `analyste`, `comptable`, `deployeur` | fichiers, commandes, web |
| | `materiel`, `prospecteur` | documents, web |
| Contrôler | `testeur` | fichiers, commandes : il écrit des tests, pas l'application |
| | `verificateur`, `casseur`, `client-mystere`, `auditeur-telephone` | commandes, sans outil d'édition |
| | `relecteur` | lecture seule |
| Protéger | `gardien` | commandes, sans outil d'édition |
| | `securite`, `contre-verificateur` | lecture seule |

Claude Code applique ces droits quand les agents sont enregistrés. Sinon, ce sont des consignes. Un agent qui dispose des commandes peut aussi écrire et utiliser le réseau par ce biais : vos permissions restent la vraie barrière.

**Comment ils travaillent ensemble**

1. Le PDG écrit le cadrage : demande, critères constatables, lots, dépendances.
2. Les lots indépendants avancent en même temps. Chaque agent rend une note : périmètre, données, résultats, preuves, dépendances, corrections.
3. Un contrôleur qui n'a rien produit rejoue le parcours. S'il trouve un défaut, il l'envoie à l'agent responsable, avec le constat et la correction proposée, directement quand Claude Code le permet, sinon par le PDG.
4. Le responsable corrige, le contrôle est rejoué, le PDG conclut. Trois essais au plus par défaut : ensuite le PDG tranche et vous le dit.

Tout est écrit dans `.fondateur/`, à la racine de votre projet. Vous pouvez lire ce dossier, le garder ou le supprimer. Ne le mettez pas en ligne avec un site.

## Pour coder

Un seul outil remplace une vingtaine de gestes : `scripts/projet.py`, lancé par Fondateur au bon moment, ou par vous. Il demande Python 3.9 ou plus et n'installe rien.

| Commande | Ce qu'elle donne |
|---|---|
| `projet.py carte` | la pile, les commandes, les entrées, les routes, les fichiers dont les autres dépendent, les manques |
| `projet.py impact <fichier>` | qui dépend de ce fichier, et quels tests rejouer |
| `projet.py controle` | tests, types, style, secrets, liens et GitHub Actions, tous en même temps, en un seul tableau |
| `projet.py outils` | les outils déjà présents sur la machine, et ce qui manque |

- **Neuf méthodes suivent un projet du premier jour à la mise à jour** : comprendre un code, partir de zéro, base de données, écritures simultanées, git et GitHub, contrôles automatiques, nettoyage, explication pour apprendre, fonction d'IA dans un produit.
- **`references/outils-code.md` donne un outil par besoin**, avec la commande essayée, son repli quand il manque, et les outils qui disent « tout va bien » à tort.
- **Code reçu d'un inconnu** : `python3 -I …/projet.py carte --inconnu` lit le dossier sans rien lancer de ce qu'il contient. Avec la même option, `controle_web.mjs` ignore le Playwright qu'on y aurait posé, et range ses captures ailleurs.

Les agents s'en servent aussi : le PDG dresse la carte une fois et la leur donne, au lieu que chacun explore de son côté.

### Aller vite, ou aller loin

Claude seul répond plus vite. Fondateur ajoute des précautions, et une équipe quand l'enjeu le demande : cela prend du temps. Vous choisissez combien. Mêmes demandes, même modèle, mesurés sur la 1.1.0 :

| | Claude seul | Avec « Fais simple, sans agents. » | Fondateur par défaut |
|---|---|---|---|
| Neuf petites demandes de code, durée moyenne | 26 s | 44 s | 100 s |
| Une API à ouvrir au public | 1 min 56 | 2 min 38 | 20 min |
| Défauts graves trouvés ensuite dans cette API, par d'autres sessions Claude, qui ignoraient qui l'avait faite | 3 et 4 | 3 et 2 | 0 |

**Pour aller vite,** commencez par `/fondateur` et terminez par « Fais simple, sans agents. » Les méthodes et les outils restent, l'équipe non. Sans `/fondateur` au début, cette phrase suffit souvent à ce que Claude réponde sans lui. Pour une petite chose, « N'utilise pas Fondateur. » laisse Claude répondre seul. **Gardez l'équipe** pour ce qui s'ouvre au public. Devant une alerte de sécurité, « Fais contre-vérifier chaque constat. » donne un second avis sur chacun. Ces mesures reposent sur peu d'essais, et l'API en équipe vient du second : au premier, sur un paquet d'avant correction, l'équipe avait dépassé 90 minutes sans finir.

## Les 75 méthodes

Elles sont dans `modules/`, une par fichier : design (`apple-design` et `apple-visual-craft`, pour une finition soignée sans copier une marque), développement, bases de données, git et GitHub, tests, sécurité défensive, référencement, vente, prospection, organisation… `modules/INDEX.md` donne pour chacune son déclencheur et ses rôles. Fondateur ouvre celles qui servent, une à trois en général.

Les deux méthodes Stripe ne s'ouvrent que si vous les demandez. `references/extensions.md` cite aussi des skills, des outils et des connecteurs qui peuvent compléter Fondateur. Il s'en sert s'ils sont déjà là, et n'en installe aucun.

## Configuration facultative

| Élément | Apporte |
|---|---|
| Python 3 | carte et contrôle d'un projet de code, contrôle des comptes, des tableaux et des échanges entre agents |
| Node et Playwright | captures et contrôle mobile et desktop |
| `axe-core` dans le projet | règles d'accessibilité supplémentaires |
| LibreOffice | mise en page des documents Word, Excel et PDF contrôlée |
| SDK Android, ou un Mac avec Xcode | construction des versions Android ou iPhone. Sans eux, le code et le dossier de dépôt sont préparés, pas la version finale |
| Autres skills | méthodes supplémentaires, voir `references/extensions.md` |

Rien de tout cela n'est obligatoire. Quand un outil manque, Fondateur utilise sa méthode intégrée et indique ce qui n'a pas été vérifié.

## Ce que le paquet exécute

Fondateur contient des textes et cinq scripts lisibles, lancés seulement quand une tâche en a besoin.

| Script | Lit | Écrit |
|---|---|---|
| `projet.py` | le projet indiqué, et git sans rien lancer de ce que le dépôt a réglé ; `controle` lance aussi ses tests et ses contrôles, sauf avec `--inconnu` | un journal par contrôle, dans `.fondateur/preuves/` si ce dossier existe, sinon dans un dossier temporaire |
| `tableau.py` | le fichier CSV indiqué | rien |
| `compta.py` | les pièces, le journal et le rapprochement préparés | un export pour le comptable, s'il est demandé |
| `relais.py` | les fichiers du projet | la liste des défauts, dans `.fondateur/` |
| `controle_web.mjs` | la page indiquée, dans un navigateur local, avec le Playwright du dossier courant s'il y en a un, sauf avec `--inconnu` | des captures et un rapport, dans le dossier de sortie ; avec `--inconnu`, un dossier temporaire si vous n'en donnez pas |

Aucun script n'envoie de données, sauf `projet.py controle --reseau`, qui donne la liste des paquets au registre pour connaître leurs failles. `controle_web.mjs` ouvre toutefois la page comme un navigateur : le code de cette page s'exécute et ses propres requêtes partent. Une adresse distante, ou une page locale qui renvoie ailleurs, n'est pas contrôlée sans l'option `--autorise`.

Si une tâche l'exige et si vos permissions l'autorisent, Fondateur et ses agents peuvent télécharger un paquet, une police ou un outil. Fondateur a pour consigne de le signaler à la livraison, et de ne rien installer sur le système sans votre accord.

## Limites

- Aucun envoi, publication, déploiement ni déclaration sans votre accord. La prospection s'arrête au brouillon, une mise en ligne s'arrête avant la publication.
- La comptabilité est un brouillon à faire valider par une personne compétente. Les textes juridiques aussi. Les règles citées sont celles de la France et de l'Union européenne, relevées en décembre 2026.
- Les contrôles automatiques ne remplacent ni un audit d'accessibilité, ni un test de sécurité complet.
- Sans l'appareil, un prototype reste théorique, compilé ou simulé. Fondateur indique le niveau atteint.
- Les instructions guident Claude sans garantir un comportement identique à chaque fois. Relisez ce qui compte.
- Le déclenchement automatique est moins régulier avec les petits modèles. Forcez l'appel si besoin.
- Essayé avec Claude Code sous Linux, et avec Chromium pour les pages. Windows, macOS, Firefox, Safari, les téléphones réels et les lecteurs d'écran n'ont pas été essayés. Dans l'application Claude, aucune demande n'a été mesurée.
- En mode automatique (`claude -p`), Claude Code arrête les agents encore au travail dix minutes après le dernier tour. Pour une grosse demande en équipe, ajoutez `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` devant la commande.
- Les textes sont en français. Fondateur répond dans la langue de la demande.

## Versions

**1.1.1**, décembre 2026

- Sécurité : lancés sans `--inconnu` sur un dossier reçu d'un inconnu, `projet.py carte` et `controle_web.mjs` pouvaient exécuter un programme posé par son auteur. Le premier ne le fait plus ; le second a maintenant la même option, et ne suit plus un lien piégé qui mènerait à un de vos fichiers.
- `projet.py carte` compte chaque fichier neuf, et dit quand un sous-module n'a pas été lu.
- Crédits complétés : la source d'une règle de l'agent casseur, la version d'origine d'une méthode, et la mention des passages adaptés dans quatre références et un programme.
- `SOURCES.md` donne pour chaque outil la version écrite dans les commandes.
- Aucune méthode n'a changé de sens.

**1.1.0**, décembre 2026

- Neuf méthodes de plus pour les projets de code, d'après des sources publiques lues et citées.
- `scripts/projet.py` : la carte d'un projet, les effets d'un changement et tous ses contrôles en une commande.
- Une fiche d'outils essayés sur des projets à défauts plantés, avec leurs pièges.
- Les versions Android se construisent une seule fois, après les contrôles.
- `/fondateur` seul, sans demande : il regarde le dossier ouvert et propose trois demandes prêtes à copier.
- Il s'ouvre plus sûrement sans être appelé par son nom, par exemple pour relire un texte, écrire à un prospect ou revenir en arrière avec git.
- L'aide de `relais.py` s'affiche aussi après le nom d'une action.

**1.0.1**, décembre 2026

- Chaque agent rend une note complète, contrôleurs compris : le script de relais réclame celle qui manque, et le PDG règle ce qui reste signalé avant de livrer.
- Chaque agent lit ses fichiers un par un : lus d'un seul coup, une partie se perdait.
- Un défaut qui se voit en ouvrant le livrable est corrigé, même mineur.
- Le contrôle des pages repère les dates et les montants coupés, et les fenêtres sans nom.
- Une application pour des clients passe toujours par l'agent chargé du téléphone, du clavier et du lecteur d'écran.
- Les autorisations Android sont lues dans le fichier construit et comparées à la fiche du magasin.
- Avant de construire pour Android, une commande d'une seconde repère les bibliothèques trop récentes pour Expo.
- La méthode mobile décrit trois défauts qu'un navigateur ne montre pas : coins perdus, texte caché qui reste visible, erreur hors de l'écran.

**1.0.0**, décembre 2026 : première version.

## Sources et licence

Licence MIT (`LICENSE`), sauf quatre fichiers de `modules/` adaptés de sources sous CC BY-SA 4.0, qui restent sous cette licence, et des passages venus de sources sous Apache 2.0 et CC BY 4.0. `THIRD_PARTY_NOTICES.md` dit lesquels, `SOURCES.md` donne chaque source lue, sa version et la décision prise.

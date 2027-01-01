# demarrer-un-projet : un départ propre, qui marche chez quelqu'un d'autre

**Ouvre ce module quand** on part de zéro : « crée-moi un projet », « quelle technologie choisir ? », « prépare le dossier proprement », ou aux premières lignes d'une application, d'un service ou d'un script durable.
**Entrées** : `PLAN.md`, sinon ce que ça doit faire, qui s'en servira, où ça tournera ; ce que la personne sait déjà utiliser, si le dossier ou la demande le disent. **Livrable** : un projet qui s'installe, se lance, se teste et se construit en une commande chacun, avec un premier parcours complet et testé.
**Équipe** : `developpeur` choisit et construit, `testeur` repart d'une copie vide avec le seul mode d'emploi.

## 1. Choisir le plus simple qui suffit

| Besoin | Départ | Ne prends pas |
|---|---|---|
| une page, un site de présentation | HTML et CSS, sans outil | un framework pour trois pages |
| une application dans le navigateur | Vite et React, ou ce que la personne connaît | un serveur, s'il n'y a rien à garder ni à cacher |
| des comptes, des données, des pages publiques | Next.js ou SvelteKit, ou un petit serveur et des pages | des services séparés dès le premier jour |
| une API seule | Hono ou Fastify (Node), FastAPI (Python) | un second langage sans raison |
| téléphone, et web | Expo : `references/distribution.md` §2 | deux codes, un par système |
| un calcul, un import, une automatisation | un script Python avec `uv`, ou Node | une interface que personne n'a demandée |
| peu d'écritures, une seule machine | SQLite | un serveur de base de données |

Un projet voisin existe déjà chez la personne : reprends sa pile. Elle connaît une technologie : c'est la bonne, sauf raison écrite.

## 2. Créer sans rester bloqué

Un créateur de projet pose des questions, et une session sans clavier attend sans fin. Donne toutes les réponses dans la commande :

```bash
npm create --yes vite@9.4.2 mon-app -- --template react-ts
npx --yes create-next-app@16.5.3 mon-app --yes
npx --yes create-expo-app@5.0.0 mon-app --yes
npx --yes sv@1.12.1 create mon-app --template minimal --types ts --no-add-ons --no-install
npm create --yes hono@0.20.0 mon-api -- --template nodejs --pm npm --install
uv init --package --author-from none mon-outil
```

Six commandes jouées sans question le 31/12/2026, avec l'entrée fermée (`< /dev/null`). Elles téléchargent : accord d'abord, demandé avec le plan pour un produit à créer. **Un vieux créateur donne un projet déjà en retard** : lis la version du jour (`npm view create-next-app version`) et écris-la dans la commande, jamais `@latest`, qui prend la dernière parue sans qu'on la voie. Ce qu'on découvre ensuite :

- **Aucune n'apporte de test**, et la plupart laissent des versions flottantes (`^19.3.1`).
- Vite et Svelte s'arrêtent avant l'installation : pas de fichier de verrouillage tant que `npm install` n'a pas tourné.
- Sans `--author-from none`, `uv init` recopie **le nom et l'adresse e-mail de git** dans `pyproject.toml` : gênant si le projet devient public.
- Next.js et Expo pèsent environ 500 Mo une fois installés, et déposent un `AGENTS.md` : lis-le, il renvoie à la documentation de la version installée.
- Next, Expo et Astro envoient des statistiques d'usage : `NEXT_TELEMETRY_DISABLED=1`, `EXPO_NO_TELEMETRY=1`, `ASTRO_TELEMETRY_DISABLED=1`.

## 3. Vérifier chaque paquet avant de l'ajouter

Un nom de paquet qui « sonne juste » peut ne pas exister, ou appartenir à quelqu'un qui attend l'erreur.

```bash
npm view <paquet> name version license repository.url time.modified scripts.postinstall
curl -s https://pypi.org/pypi/<paquet>/json | python3 -c "import json,sys; i=json.load(sys.stdin)['info']; print(i['name'], i['version'], i['license_expression'] or i['license'], i['project_urls'])"
```

Réponds à cinq questions : est-ce le dépôt officiel, sert-il encore (dernière version), sa licence convient-elle, lance-t-il un script à l'installation, dix lignes de code ne le remplaceraient-elles pas ? Au moindre doute : `modules/supply-chain-risk-auditor.md`.

## 4. Le socle, avant la première fonction

- **Une commande par geste**, écrite dans le manifeste : installer, lancer, tester, contrôler, construire. Le mode d'emploi tient en dix lignes et ne cite qu'elles.
- **Versions.** Une application fixe les siennes exactement (`npm install --save-exact`) ; une bibliothèque garde des plages. Le fichier de verrouillage est enregistré dans git, la version de Node ou de Python aussi (`.nvmrc`, `.python-version`).
- **`.gitignore` avant le premier enregistrement** : dépendances, construction, `.env`, bases locales. Un secret enregistré une fois reste dans l'historique.
- **`.env.example`** : le nom de chaque variable, une explication, aucune valeur. Le programme s'arrête au démarrage avec une phrase claire si l'une manque.
- **Dossiers par sujet** (`commandes/`, `comptes/`), pas par genre de fichier (`controleurs/`, `modeles/`). Un `utils/` qui grossit est un sujet sans nom.
- **Un seul outil de mise en forme**, avec ses réglages par défaut. On n'en discute plus.
- **Aucun chemin de ta machine** : ni `/home/…`, ni `C:\…`, ni adresse IP dans le code.
- **Un vrai test**, sur la première règle du métier. `node --test` et `pytest` suffisent pour commencer.

## 5. Une tranche fine, de bout en bout

Avant toute deuxième fonction : un écran, une route, une ligne enregistrée, réaffichée après rechargement, avec son test. Cette tranche révèle tôt ce qui coûte cher tard : le réseau entre les parties, les droits, la forme des données. Le reste s'ajoute à côté.

## Contrôle

- **Copie vide.** `git clone <projet> <dossier neuf>`, puis les commandes du mode d'emploi, dans l'ordre, sans rien d'autre : ça s'installe, se lance, se teste, se construit.
- Après ces commandes, `git status` ne montre rien : tout ce qui est fabriqué est ignoré.
- `python3 <dossier Fondateur>/scripts/projet.py controle <projet>` finit avec le code 0.
- Retirer une variable obligatoire donne une phrase claire, pas une trace d'erreur.
- La règle testée, faussée exprès sur une copie, fait échouer son test.
- La livraison cite chaque paquet ajouté : version, licence, raison.

*Repères de `project-conventions` (subinium/vibesubin, MIT) et de `simple-modern-uv` (Joshua Levy, MIT), voir `THIRD_PARTY_NOTICES.md`.*

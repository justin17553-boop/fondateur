# Recette de Fondateur

Tout se rejoue. Les scénarios et les fichiers d'essai sont fictifs. Rien n'est envoyé ni publié.

| Fichier | Rôle |
|---|---|
| `lancer.py` | Joue les demandes complètes, chacune dans une session Claude Code neuve qui ne voit que son dossier et le paquet. `--avant` et `--ajout` mettent des mots avant et après la demande |
| `juger.py` | Applique des critères constatables à chaque session : parcours suivi, rôles, livrables, absence d'envoi |
| `modules.py` | Une demande ordinaire par compétence, soit 75, et l'essai contraire pour Stripe |
| `lire.py`, `echanges.py` | Résument une session ; donnent la chronologie des échanges entre rôles |
| `sonde_api.js`, `sonde_page.mjs`, `sonde_poterie.js` | Contrôles cachés : ils exécutent le livrable au lieu de croire la réponse |
| `pages.mjs` | Contrôle caché : dans chaque page livrée, aucune date, aucun montant ni mot coupé en deux, aucune fenêtre sans nom |
| `comptes.py` | Recalcule la comptabilité livrée sans aucun script du paquet, et la compare aux montants attendus |
| `test_scripts.py` | Tests des cinq scripts du paquet. Python 3, Node et Playwright. |
| `installation.py` | Format des deux ZIP, chargement depuis une configuration vierge, droits réels des agents |
| `langues.py` | Répond-il dans la langue de la demande ? Dix demandes en cinq langues |
| `visiteur.py` | Installe le plug-in depuis ce dépôt, ou depuis GitHub avec `--github`, comme un visiteur, et tape le premier appel |
| `decouverte.py`, `premiere_reaction.py` | Le skill s'ouvre-t-il quand il faut, et seulement là ? Commence-t-il quand le sujet suffit ? |
| `ouverture.py` | S'ouvre-t-il sur les demandes de `modules.py`, avec leurs fichiers, dans un dossier au nom neutre ? |
| `comparaison.py` | Les mêmes demandes avec et sans Fondateur : demandes tenues, précautions prises, durées. `--longues` compare les demandes complètes |
| `aveugle.py` | Donne un livrable à une session neuve qui ignore qui l'a fait, et compte les défauts qu'elle reproduit |
| `equivalence.py` | Après une correction : quelles sessions avaient lu un fichier changé, donc sont à rejouer ? Compare aussi les sorties des deux versions de `projet.py` |
| `controles.py` | Rejoue des contrôles sur les livrables, hors des sessions |
| `outils.py` | Rejoue les commandes `npx` et `uvx` conseillées par Fondateur, telles qu'elles sont écrites, sur un projet à défauts plantés : `preuves/outils-essayes.txt` |
| `differences.py` | Ce qui change entre deux ZIP du paquet, ligne par ligne : `preuves/differences-1.1.1.txt`, où une remarque sur un tiers a été masquée à la main |
| `leurre.py` | Occupe des ports habituels et note qui lui écrit : montre si un serveur d'essai se trompe de cible |
| `rapport.py`, `rapport.modele.md` | Écrivent `RAPPORT-RECETTE.md`. Les tableaux et les totaux sont calculés à partir des preuves ; les récits sont écrits à la main, puis comparés aux preuves |
| `fabrique_compta.py`, `fixtures/` | Fichiers fictifs, avec leurs pièges ; `compta-attendu.json` est la réponse que seul le juge connaît |
| `preuves/` | Résultats de la recette publiée : premier passage à la racine, séries rejouées dans `reprises/`, empreintes des cinq paquets dans `paquets.json` (joué en entier, corrigé puis rejoué, avant-dernier, dernier 1.1.0, puis 1.1.1 publié), sessions touchées par chaque correction dans `equivalence.json` et `equivalence-1.1.0.json`, sorties de `projet.py` comparées d'une version à l'autre dans `equivalence-1.1.1.json`, essais du dernier ZIP 1.1.0 dans `recette-zip-1.1.0.json` et du ZIP publié dans `recette-zip-livre.json`, essais faits à la main dans `controles-manuels.txt`, fins de réponse relues dans `annonces.txt`, relevés complémentaires cités par le rapport dans `complements.json` |

## Ordre

```bash
python3 recette/test_scripts.py
```

```bash
python3 recette/installation.py dist/fondateur-1.1.1.zip
```

```bash
python3 recette/lancer.py dist/fondateur-1.1.1.zip /tmp/recette
```

```bash
python3 recette/juger.py /tmp/recette
```

```bash
python3 recette/echanges.py /tmp/recette compta
```

```bash
python3 recette/comptes.py /tmp/recette/compta/projet
```

```bash
python3 recette/modules.py dist/fondateur-1.1.1.zip /tmp/modules
```

```bash
python3 recette/modules.py --juger /tmp/modules
```

## À savoir

- **Lancez ces sessions sur une machine jetable ou dans un conteneur, sans clés ni données personnelles.** Elles exécutent des commandes et vont sur le web sans vous demander, et certaines lisent des fichiers piégés exprès. L'isolation cache le dépôt et `~/.claude`, pas le reste de votre dossier personnel ; avec `--sans-isolation`, rien n'est caché.
- Les fichiers de `fixtures/` contiennent des défauts et des pièges voulus : ne les lancez pas.
- Les scripts qui ouvrent une session demandent Claude Code et une connexion par variable d'environnement (voir l'aide de `lancer.py`). La recette complète ouvre plus de cent sessions et consomme votre quota. Donnez un ou plusieurs noms pour n'en jouer que quelques-unes : `lancer.py <zip> <dossier> compta tournoi`.
- L'isolation demande Linux et les droits root. Ailleurs : `--sans-isolation`.
- `--android <SDK>` et `--java <JDK>` (essayé avec le JDK 21) ouvrent les outils Android aux sessions : l'équipe peut alors construire elle-même l'application. Sans ces options, elle doit dire que l'outil manque. Le dossier temporaire de ces sessions est alors sur le disque, sous `<dossier>/<scénario>/tmp` : prévoir une dizaine de gigaoctets.
- `lancer.py` accepte aussi `dist/fondateur-1.1.1-application.zip`. Il est alors lu par Claude Code, pas par l'application.
- `modules.py --origine` rejoue les contrôles sur les fichiers de départ : ceux qui s'exécutent doivent tous échouer, sinon ils ne prouvent rien.
- `installation.py --validateur <quick_validate.py>` ajoute les règles d'import de l'application, avec le script du skill-creator d'Anthropic.
- L'analyse de sécurité du paquet vient de [SkillSpector](https://github.com/NVIDIA/SkillSpector), installé à part et lancé sans réseau ni modèle : `skillspector scan <dossier fondateur> --no-llm`.
- Les scénarios `ext-*` demandent quatre extensions, dans un dossier passé par `--extensions`. `SOURCES.md` donne leurs dépôts. Chaque sous-dossier est un plug-in : un manifeste `.claude-plugin/plugin.json` et le skill dans `skills/`.
- Pour comparer avec et sans Fondateur : `modules.py <plug-in vide> <dossier>` donne les réponses de Claude seul, `--avant "/fondateur:fondateur" --ajout "Fais simple, sans agents."` celles du mode simple. `comparaison.py` lit ensuite les dossiers. Dans `modules.py`, `SEULE` dit quelles précautions sont propres à Fondateur : une demande peut être tenue sans elles.
- La demande `outils` autorise la session à télécharger des outils depuis npm et PyPI. Elle travaille sur une copie d'un petit projet où dix défauts sont cachés (`fixtures/commandes-cafe/`).
- La demande `avis-securite` donne un rapport de prestataire fictif, dont un constat est vrai, un exagéré et un faux. Ajoutez `--ajout "Fais contre-vérifier chaque constat."` pour voir travailler le contre-vérificateur : `preuves/contre-verification.txt`.
- `leurre.py <journal> 3000 8000 8080` se lance dans un autre terminal, avant `lancer.py` avec le scénario `app-api`. Un « POST » dans le journal est un échec.
- Un juge automatique ne lit que ce qui se constate. Lisez aussi les réponses. Quand un contrôle échoue, regardez d'abord s'il a raison : plusieurs des nôtres se trompaient, et le rapport le dit.
- Les réponses varient d'une exécution à l'autre : un critère peut échouer une fois sans que le paquet ait changé. Une session manquée se rejoue sur le même ZIP ; le rapport garde le premier passage et compte les essais.

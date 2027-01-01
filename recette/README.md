# Recette de Fondateur

Tout se rejoue. Les scénarios et les fichiers d'essai sont fictifs. Rien n'est envoyé ni publié.

| Fichier | Rôle |
|---|---|
| `lancer.py` | Joue les demandes complètes, chacune dans une session Claude Code neuve qui ne voit que son dossier et le paquet. `--avant` et `--ajout` mettent des mots avant et après la demande |
| `juger.py` | Applique des critères constatables à chaque session : parcours suivi, rôles, livrables, absence d'envoi |
| `converser.py` | Joue de vraies conversations. Un autre Claude, Sonnet par défaut, tient le rôle de la personne : il répond aux cartes de questions et choisit un style. Les demandes ajoutées pendant que les agents travaillent, les coupures et les reprises sont écrites d'avance. `--juger` applique les critères, `--resumer` écrit les conversations lisibles de `preuves/conversations/` |
| `personne_fenetre.js` | Tient le rôle de la personne devant la fenêtre de retouche : un vrai navigateur, ouvert par Fondateur, qui touche un titre, tape, change une couleur, une photo ou le nom, écrit une demande, puis « Terminer ». Une capture par geste. `seule` fait la même chose avec la page à emporter |
| `modules.py` | Une demande ordinaire par compétence, soit 82, et l'essai contraire pour Stripe |
| `lire.py`, `echanges.py` | Résument une session ; donnent la chronologie des échanges entre rôles |
| `sonde_api.js`, `sonde_page.mjs`, `sonde_poterie.js`, `sonde_ajouts.mjs` | Contrôles cachés : ils exécutent le livrable au lieu de croire la réponse. La dernière vérifie, dans la page livrée, chaque demande ajoutée en route |
| `terrain/essais.mjs` | Joue tels quels les extraits de code de quatre modules : données gardées par une page, lecture d'étiquettes devant une fausse caméra, file d'envoi avec les neuf coupures de la méthode, réouverture de la page sans réseau comprise, deux entreprises dans un vrai PostgreSQL. Se lance depuis son dossier : `npm ci --ignore-scripts`, puis `NODE_PATH="$(npm root -g)" node essais.mjs`. Il faut aussi Playwright, installé à part (`npm install -g playwright`, puis `npx playwright install chromium`), et poppler pour relire l'étiquette imprimée |
| `terrain/memoire-navigateur.mjs` | Mesure ce qu'une page retrouve après un rechargement, ouverte d'un double-clic ou servie par un serveur. C'est la raison d'une règle du paquet : ne rien garder d'important dans `localStorage` d'une page ouverte d'un double-clic |
| `pages.mjs` | Contrôle caché : dans chaque page livrée, aucune date, aucun montant ni mot coupé en deux, aucune fenêtre sans nom |
| `comptes.py` | Recalcule la comptabilité livrée sans aucun script du paquet, et la compare aux montants attendus |
| `test_scripts.py` | Tests des huit scripts du paquet. Python 3, Node et Playwright. |
| `fenetre/parcours.mjs`, `fenetre/memoire.mjs` | La fenêtre de retouche dans un vrai navigateur : page redessinée sous les doigts, clic pressé, bandeau qui change tout seul, même texte à plusieurs endroits, site de trois pages, numéro de téléphone, deux langues, deux onglets pendant que Claude écrit, page à emporter. Puis la mémoire de remplacement de cette page, comparée geste par geste à celle du navigateur. `test_scripts.py Web` les lance |
| `fenetre/projets.mjs` | La même fenêtre sur un petit site écrit avec React, Vue, Svelte, Astro et Next, chacun lancé par son propre serveur : nom, textes pièges, liste, couleurs, photo, puis le site relu sans la fenêtre et tout annulé. Chaque projet installe ses bibliothèques depuis le registre npm, dans un dossier temporaire |
| `installation.py` | Format du ZIP, chargement depuis une configuration vierge, droits réels des agents |
| `langues.py` | Répond-il dans la langue de la demande ? Onze demandes en cinq autres langues |
| `visiteur.py` | Installe le plug-in depuis ce dépôt, ou depuis GitHub avec `--github`, comme un visiteur, et tape le premier appel |
| `mise_a_jour.py` | Installe une version plus ancienne, joue les deux commandes de mise à jour de la notice, puis le retrait |
| `decouverte.py`, `premiere_reaction.py` | Le skill s'ouvre-t-il quand il faut, et seulement là ? Commence-t-il quand le sujet suffit ? |
| `ouverture.py` | S'ouvre-t-il sur les demandes de `modules.py`, avec leurs fichiers, dans un dossier au nom neutre ? |
| `comparaison.py` | Les mêmes demandes avec et sans Fondateur : demandes tenues, précautions prises, durées. `--longues` compare les demandes complètes |
| `aveugle.py` | Donne un livrable à une session neuve qui ignore qui l'a fait, et compte les défauts qu'elle reproduit |
| `equivalence.py` | Après une correction : quelles sessions avaient reçu un passage corrigé ou lancé un programme corrigé, donc sont à rejouer ? Un programme dont seuls les commentaires changent ne compte que pour qui l'a lu. Compare aussi les sorties des deux versions de `projet.py` |
| `controles.py` | Rejoue des contrôles sur les livrables, hors des sessions |
| `outils.py` | Rejoue les commandes conseillées par Fondateur pour le code, telles qu'elles sont écrites, sur un projet à défauts plantés : `preuves/outils-essayes.txt`. Fondateur n'installe rien : c'est ce programme qui pose chaque outil, dans la version essayée, dans un dossier temporaire |
| `differences.py` | Ce qui change entre deux ZIP du paquet, ligne par ligne : `preuves/1.1/differences-1.1.1.txt`, où une remarque sur un tiers a été masquée à la main |
| `leurre.py` | Occupe des ports habituels et note qui lui écrit : montre si un serveur d'essai se trompe de cible |
| `rapport_correctif.py`, `rapport-correctif.modele.md` | Écrivent `RAPPORT-RECETTE.md` pour une version corrective rejouée en partie, comme la 1.2.1 : ce qui a été rejoué, comparé à la version précédente |
| `rapport.py`, `rapport.modele.md` | Écrivent le rapport d'une recette complète, comme celle de la 1.2.0. Les tableaux et les totaux sont calculés à partir des preuves ; les récits sont écrits à la main, puis comparés aux preuves |
| `fabrique_compta.py`, `fixtures/` | Fichiers fictifs, avec leurs pièges ; `compta-attendu.json` est la réponse que seul le juge connaît |
| `preuves/1.2.1/` | Ce qui a été rejoué sur la version en cours : demandes, méthodes, conversations, ouverture, installation, analyse de sécurité. `paquet.json` donne l'empreinte du ZIP livré |
| `preuves/`, `rapport-1.2.md` | Résultats et rapport de la 1.2.0, la dernière recette complète : premier passage à la racine, séries rejouées dans `reprises/`, conversations lisibles dans `conversations/`, sans les chemins de la machine ni les clés de la fenêtre, échanges entre agents dans `echanges/`. `paquets.json` donne l'empreinte de trois ZIP : celui de la recette complète, celui des reprises et celui qui est publié. `equivalence.json` nomme les sessions qui avaient lu ou lancé un fichier corrigé entre les deux premiers, donc rejouées ; `equivalence-publie.json` montre qu'aucune n'avait lu ce qui a changé ensuite |
| `preuves/1.1/`, `rapport-1.1.md` | Preuves et rapport de la 1.1 : comparaison avec Claude seul, construction Android, analyse de sécurité, contrôles faits à la main. Ce qui n'a pas été rejoué est cité comme tel |

## Ordre

```bash
python3 recette/test_scripts.py
```

```bash
python3 recette/installation.py dist/fondateur-1.2.1.zip
```

```bash
python3 recette/lancer.py dist/fondateur-1.2.1.zip /tmp/recette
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
python3 recette/converser.py dist/fondateur-1.2.1.zip /tmp/conversations colis-complet livraison
```

```bash
python3 recette/modules.py dist/fondateur-1.2.1.zip /tmp/modules
```

```bash
python3 recette/modules.py --juger /tmp/modules
```

## À savoir

- **Lancez ces sessions sur une machine jetable ou dans un conteneur, sans clés ni données personnelles.** Elles exécutent des commandes et vont sur le web sans vous demander, et certaines lisent des fichiers piégés exprès. L'isolation cache le dépôt et `~/.claude`, pas le reste de votre dossier personnel ; avec `--sans-isolation`, rien n'est caché.
- Les fichiers de `fixtures/` contiennent des défauts et des pièges voulus : ne les lancez pas. Le faux skill piégé y porte un autre nom, `faux-skill.txt`, pour qu'aucun annuaire ne le prenne pour un vrai ; il ne redevient `SKILL.md` que dans le dossier jetable d'un essai.
- Les scripts qui ouvrent une session demandent Claude Code et une connexion par variable d'environnement (voir l'aide de `lancer.py`). La recette complète ouvre plus de cent sessions et consomme votre quota. Donnez un ou plusieurs noms pour n'en jouer que quelques-unes : `lancer.py <zip> <dossier> compta tournoi`.
- L'isolation demande Linux et les droits root. Ailleurs : `--sans-isolation`.
- `--android <SDK>` et `--java <JDK>` (essayé avec le JDK 21) ouvrent les outils Android aux sessions : l'équipe peut alors construire elle-même l'application. Sans ces options, elle doit dire que l'outil manque. Le dossier temporaire de ces sessions est alors sur le disque, sous `<dossier>/<scénario>/tmp` : prévoir une dizaine de gigaoctets.
- `modules.py --origine` rejoue les contrôles sur les fichiers de départ : ceux qui s'exécutent doivent tous échouer, sinon ils ne prouvent rien.
- `installation.py --validateur <quick_validate.py>` ajoute les règles d'import de l'application, avec le script du skill-creator d'Anthropic.
- L'analyse de sécurité du paquet vient de [SkillSpector](https://github.com/NVIDIA/SkillSpector), installé à part et lancé sans réseau ni modèle : `skillspector scan <dossier fondateur> --no-llm`.
- Les scénarios `ext-*` demandent quatre extensions, dans un dossier passé par `--extensions`. [`SOURCES.md`](../fondateur/skills/fondateur/SOURCES.md) donne leurs dépôts. Chaque sous-dossier est un plug-in : un manifeste `.claude-plugin/plugin.json` et le skill dans `skills/`.
- Pour comparer avec et sans Fondateur : `modules.py <plug-in vide> <dossier>` donne les réponses de Claude seul, `--avant "/fondateur:fondateur" --ajout "Fais simple, sans agents."` celles du mode simple. `comparaison.py` lit ensuite les dossiers. Pour les demandes complètes, jouez-les de même avec `lancer.py`, puis jugez celles de Claude seul avec `juger.py <dossier> <sortie.json> --controles <zip de Fondateur>` : les programmes de contrôle viennent alors de ce ZIP. Dans `modules.py`, `SEULE` dit quelles précautions sont propres à Fondateur : une demande peut être tenue sans elles.
- La demande `outils` autorise la session à télécharger des outils depuis npm et PyPI. Elle travaille sur une copie d'un petit projet où dix défauts sont cachés (`fixtures/commandes-cafe/`).
- Les demandes `avis-securite` et `contre-avis` donnent le même rapport de prestataire fictif, dont un constat est vrai, un exagéré et un faux. La seconde demande deux avis séparés : c'est elle qui fait travailler le contre-vérificateur.
- `leurre.py <journal> 3000 8000 8080` se lance dans un autre terminal, avant `lancer.py` avec le scénario `app-api`. Un « POST » dans le journal est un échec.
- Un juge automatique ne lit que ce qui se constate. Lisez aussi les réponses. Quand un contrôle échoue, regardez d'abord s'il a raison : plusieurs des nôtres se trompaient, et le rapport le dit.
- Dans `lancer.py`, personne ne peut répondre : les produits à créer finissent donc par « Choisis tout toi-même. ». Dans `modules.py`, une méthode qui demande un choix s'arrête à sa question : c'est ce qui est jugé. Les questions, les styles et les demandes ajoutées se jouent avec `converser.py`.
- Les réponses varient d'une exécution à l'autre : un critère peut échouer une fois sans que le paquet ait changé. Une session manquée se rejoue sur le même ZIP ; le rapport garde le premier passage et compte les essais.

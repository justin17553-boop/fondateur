# supply-chain-risk-auditor : les composants des autres dans ton projet

**Ouvre ce module quand** on demande « mes dépendances sont-elles à jour et sûres ? », « ce paquet est-il abandonné ? », « j'ai reçu une alerte sur une bibliothèque », ou avant une livraison ou l'ajout d'un paquet.
**Entrées** : le projet avec sa liste de dépendances et son fichier de verrouillage, l'accord pour interroger les registres si un paquet est interne. **Livrable** : les constats par paquet et par version, un tableau de couverture qui dit ce qui n'a pas pu être évalué, et une liste d'actions ordonnée. Rien n'est mis à jour.
**Équipe** : `securite` lit les fichiers et juge, `developpeur` applique les mises à jour acceptées, `contre-verificateur` rejuge les constats sur les sorties brutes. Aucun des deux juges ne lance de commande : le PDG le fait pour eux, ou `gardien` si sa mission l'autorise à joindre le registre.

Une **dépendance** est un morceau de code écrit par d'autres que ton projet télécharge. Le **fichier de verrouillage** (`package-lock.json`, `uv.lock`…) fixe la version exacte de chacune, y compris celles amenées par les autres, dites indirectes.

## 1. Deux règles

- Une donnée absente n'est jamais une preuve de risque.
- Une mesure qui n'a pas eu lieu n'est jamais un résultat sain.

D'où trois états : **évalué, rien trouvé** ; **évalué, signalé** ; **non évaluable, parce que…**. « Aucune alerte » s'écrit toujours avec son compte : « 0 alerte sur 214 paquets évalués, 3 non évaluables ». Ne donne jamais de mémoire un nombre de mainteneurs, de téléchargements ou une faille.

## 2. Ce qui se lit sans rien lancer

| La version vient | Ce que tu peux affirmer |
|---|---|
| du fichier de verrouillage | « la version installée est concernée » |
| d'un numéro figé, `==1.4.2` | « la version demandée est concernée » |
| d'une fourchette sans verrou, `^1.4` ou `>=2` | seulement l'état de la dernière version publiée |
| d'un dépôt, d'un dossier local | non évaluable. Ne cherche pas ce nom au registre : un paquet public du même nom est un autre paquet |

Dans `package-lock.json`, cherche : `"hasInstallScript": true` (un script tourne à l'installation), `"deprecated"` (abandonné par ses auteurs), `"resolved"` hors de `registry.npmjs.org`, `"integrity"` absente (contenu non contrôlé), `"dev": true` (outil de développement seulement).

## 3. Commandes lancées pour `securite`

Elles n'installent rien. Mais elles **envoient les noms et versions des paquets**, noms internes compris, à un registre ou à une base publique : annonce-le. Paquets publics seulement : la question posée vaut accord. Un nom interne ou un registre privé : attends le sien. Range la sortie brute, la date et le code de retour dans `.fondateur/preuves/`.

| Commande | Donne |
|---|---|
| `npm audit --package-lock-only --json` | failles connues, directes et indirectes |
| `npm audit --package-lock-only --omit=dev` | les mêmes, sans les outils de développement |
| `npm ls <paquet> --package-lock-only` | quelle dépendance directe l'amène |
| `npm outdated` | versions actuelle, compatible et dernière, d'après `node_modules` |
| `npm view <paquet> deprecated repository.url` | abandon annoncé, dépôt d'origine |
| `npm view <paquet> time --json` | date de chaque version |
| `pip-audit -r requirements.txt --no-deps --disable-pip -f json` | failles connues en Python, versions figées seulement |
| `osv-scanner scan source --lockfile=<fichier>` | autres verrous : yarn, pnpm, poetry, Go, Rust |

`pip-audit` et `osv-scanner` s'installent à part, avec accord. Cinq pièges :

- `npm audit` rend le code 1 si une faille est trouvée **ou** si le registre ne répond pas. Une sortie JSON avec `"error"` et sans `"metadata"` n'est pas un résultat.
- `npm outdated`, sans paquets installés, affiche `MISSING` et passe sous silence les outils de développement. Il rend le code 1 dès qu'un paquet est en retard.
- `pip-audit`, sans `--no-deps --disable-pip`, télécharge les paquets et peut exécuter leur code.
- `pip-audit` peut afficher deux fois le même avis : compte par paquet, version et numéro.
- `time.modified` bouge sans nouvelle version : prends la date de la dernière version.

Pendant l'examen, jamais la correction automatique (le mot `fix` de npm, l'option `--fix` de pip-audit) ni `--force` : elles installent d'autres versions et modifient le projet.

## 4. Juger

| Critère | Signale quand |
|---|---|
| Faille connue | la version exacte est dans la plage touchée |
| Abandon | version dépréciée ou retirée, dépôt archivé (bandeau sur sa page, ouverte par le PDG), ou aucune activité depuis plus de **2 ans** (à 1 an, on signale des bibliothèques finies et saines) |
| Un seul publieur | un seul compte humain peut publier. Visible sur npm seulement (`npm view <paquet> maintainers` ; garde le nombre, pas les adresses) |
| Script d'installation | `hasInstallScript` dans le verrou |

Téléchargements et politique de sécurité : information, jamais constat. Pour chaque faille, ajoute ton **jugement**, écrit comme tel : sert-elle en service ou seulement au développement ? le code du projet appelle-t-il la partie touchée (cherche l'import) ? la correction est-elle une version compatible ou majeure ? La gravité de l'avis n'est pas la gravité ici.

## 5. Ce que ces outils ne voient pas

- une faille pas encore publiée, un paquet piégé hier et pas encore signalé ;
- si ton code atteint vraiment la partie touchée ;
- le code copié à la main (`vendor/`, `lib/`) et les scripts chargés par une adresse web ;
- la version de Node ou de Python, l'image de conteneur, les actions d'intégration continue, les extensions d'un site ;
- un nom presque identique à celui d'un paquet connu : compare avec la documentation officielle ;
- les licences, et ton propre code (`modules/security-audit.md`).

Recopie dans le rapport les lignes qui concernent ce projet, avec « non examiné ».

## 6. Proposer, dans cet ordre

1. Faille critique ou haute, en service, corrigée par une version compatible : une mise à jour à la fois, tests, puis verrou enregistré.
2. Même faille, version majeure : ce qui casse, essai sur une copie, protection en attendant.
3. Sans correction : retirer l'usage, remplacer, ou surveiller avec une date.
4. Abandon : un remplaçant dont tu as **vérifié** au registre le nom exact, la dernière version et la licence.
5. Script d'installation : essaie `npm ci --ignore-scripts` sur une copie. Si le projet se construit et passe ses tests, garde-le.

Ajout d'un paquet : peut-on s'en passer ? Sinon, mêmes critères **avant** de l'installer, plus le nombre de paquets qu'il amène.

## Contrôle

- Évalués, signalés et non évaluables sont comptés, et rapportés au total du verrou.
- Chaque faille cite paquet, version, origine de la version, numéro d'avis, version corrigée et dépendance directe qui l'amène.
- Chaque chiffre se retrouve dans une sortie enregistrée, datée, avec son code de retour.
- La même commande, relancée le même jour par le PDG, donne les mêmes avis, ou l'écart est expliqué.
- Mesures et jugements sont séparés.
- `git status --short` : ni la liste des dépendances ni le verrou n'ont changé pendant l'examen.

*Adapté de `supply-chain-risk-auditor` (Trail of Bits), traduit et condensé. Ce fichier reste sous licence CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.fr), voir `THIRD_PARTY_NOTICES.md`.*

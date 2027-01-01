# Contribuer

Les remarques les plus utiles viennent d'une vraie demande. Ouvrez un ticket avec la phrase que vous avez écrite, ce que vous attendiez et ce que vous avez reçu. N'y mettez ni donnée personnelle, ni mot de passe, ni fichier de client.

## Où se trouve quoi

| Vous voulez changer | Ouvrez |
|---|---|
| la façon de comprendre et de répartir une demande | `fondateur/skills/fondateur/SKILL.md` |
| une méthode | `fondateur/skills/fondateur/modules/<nom>.md` |
| le métier ou les droits d'un agent | `fondateur/agents/<nom>.md` |
| les règles du travail à plusieurs | `fondateur/skills/fondateur/references/relais.md` |
| un script | `fondateur/skills/fondateur/scripts/`, et son test dans `recette/test_scripts.py` |
| la notice du plug-in, lue par l'annuaire de Claude | `fondateur/README.md` et `fondateur/PRIVACY.md` |
| la page d'accueil, le guide ou un schéma | `docs/source/` (`accueil.md` donne `README.md`), puis `python3 outils/documents.py` |

Dans le plug-in, `fondateur/skills/fondateur/modules/INDEX.md` et `fondateur/skills/fondateur/agents/` sont fabriqués par `outils/construire.py` : le second est une copie de `fondateur/agents/`, pour les sessions qui ne chargent que le skill. `README.md`, `RAPPORT-RECETTE.md`, le guide et les schémas sont fabriqués par d'autres programmes. Ne les modifiez pas à la main.

## Avant de proposer un changement

Il faut Python 3.10 ou plus, et Node. Les tests `Web` et `outils/documents.py` demandent aussi Playwright et Chromium : sans eux, ils échouent. Pour les schémas, `outils/documents.py` demande en plus `pdftocairo`, fourni par Poppler. Lancez ces deux commandes :

```bash
python3 outils/construire.py --valider
```

```bash
python3 recette/test_scripts.py
```

La première vérifie les liens, les droits des agents, les attributions, l'absence de secrets et l'absence de toute commande qui télécharge ou installe. Elle compare aussi les fichiers fabriqués : sans `--valider`, elle les réécrit, puis construit le ZIP. La seconde joue chaque script sur des défauts plantés ; sans Playwright, donnez-lui les noms des autres groupes, comme le fait `.github/workflows/controle.yml`. Pour rejouer une demande complète dans une session neuve, voir [`recette/README.md`](recette/README.md) : à faire sur une machine jetable, car la session exécute des commandes sans demander. Cela consomme votre forfait Claude.

## Ajouter une méthode

1. Vérifiez qu'aucune méthode existante ne convient, dans `fondateur/skills/fondateur/modules/INDEX.md`.
2. Écrivez-la avec vos mots, sur le modèle d'une autre : quand l'ouvrir, entrées, livrable, équipe, gestes, contrôle.
3. Décrivez-la dans `outils/inventaire.json` et ajoutez-la au tableau d'aiguillage de `SKILL.md`.
4. Ajoutez une demande et son contrôle dans `recette/modules.py`. Le contrôle doit échouer sur les fichiers de départ.
5. Si vous vous appuyez sur une source, notez son auteur, sa version et sa licence dans `SOURCES.md` et `THIRD_PARTY_NOTICES.md`, à côté de `SKILL.md`. Une source sans licence claire reste un lien.

## Ce qui sera refusé

- un envoi, une publication ou un paiement sans l'accord de la personne ;
- une commande qui télécharge ou installe : un outil absent se nomme, avec sa version, et se demande à la personne ;
- une consigne qui exige ou qui écarte un autre skill ;
- une technique d'attaque : la sécurité reste défensive ;
- une donnée réelle dans un exemple ou un essai.

En proposant un changement, vous acceptez qu'il soit distribué sous la licence du fichier concerné : MIT, ou CC BY-SA 4.0 pour les quatre méthodes qui le précisent.

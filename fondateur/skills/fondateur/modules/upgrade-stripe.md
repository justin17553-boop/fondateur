# upgrade-stripe : étudier un changement de version Stripe, sans le faire

**Ouvre ce module quand**, et seulement quand, l'utilisateur demande **nommément** Stripe et cette aide : « que se passe-t-il si je passe à la nouvelle version de Stripe ? », « Stripe m'annonce un changement d'API ». Un projet qui contient un paiement ne suffit pas. Arrivé ici pour une autre raison, referme-le.
**Entrées** : le code et son fichier de verrouillage, la version visée si l'utilisateur en a une, la liste de ses webhooks recopiée de son tableau de bord. **Livrable** : une note d'étude avec l'existant, la cible, les effets fichier par fichier, le plan d'essai, le retour arrière et les questions. **Aucune mise à jour n'est faite.**
**Équipe** : `gardien` fixe la cible, les risques et les essais permis, `developpeur` relève l'existant, lit les changements et écrit la note, `testeur` joue les essais locaux et contrôle la note. Aucun des trois n'a le web : le PDG lit les pages officielles et leur donne les extraits datés.

Pendant l'étude : pas de mise à jour de paquet, pas de changement de webhook, pas de clé réelle. Tout ce qui suit dépend de la date : à vérifier dans la documentation officielle, docs.stripe.com.

## 1. Fixer la cible

- L'utilisateur l'a donnée : prends-la. Sinon, lis la phrase « The current version is » sur la page `/api/versioning` de docs.stripe.com. À défaut, le `CHANGELOG.md` du dépôt officiel de la bibliothèque (`stripe/stripe-node`, `stripe/stripe-python`…) dit quelle version d'API accompagne chaque parution.
- Note la source et la date de lecture. Rien de lisible : écris « version non vérifiée ». Ne devine jamais un numéro.
- Un numéro s'écrit `AAAA-MM-JJ.nom`. Même nom : version mensuelle, annoncée sans rupture. Nouveau nom, deux fois par an : peut casser.
- Ni retour à une version plus ancienne, ni version d'essai (« preview »), sauf demande expresse.

## 2. Relever ce qui est fixé aujourd'hui

| Endroit | Où regarder |
|---|---|
| Client du serveur | `apiVersion` en Node, `stripe_version` ou `api_version` en Python, Ruby, PHP |
| Appel isolé | mêmes options sur un seul appel, en-tête `Stripe-Version`, adresse `api.stripe.com` écrite à la main |
| Bibliothèque du serveur | paquet `stripe` dans le fichier de verrouillage |
| Page de paiement | adresse `js.stripe.com/<nom>/stripe.js`, paquet `@stripe/stripe-js` |
| Applications mobiles | dépendance Stripe iOS, Android ou React Native |
| Webhooks | tableau de bord : version et format de chaque destination |
| Compte | version par défaut, tableau de bord |

```
grep -rnE "apiVersion|api_version|stripe_version|Stripe-Version|(js|api)\.stripe\.com" . \
  --exclude-dir=node_modules --exclude-dir=.git \
  | sed -E 's/((sk|rk)_(test|live)_|whsec_)[A-Za-z0-9]+/\1.../g'      # masque une clé écrite sur la même ligne
```

**Piège principal.** Si le code n'écrit aucune version, la bibliothèque envoie celle de **sa propre parution**. C'est vrai depuis les versions 12 (Node), 6 (Python), 9 (Ruby) et 12 (PHP) du paquet Stripe ; avant, c'était la version du compte. Mettre à jour le paquet change donc l'API sans que rien ne le dise. Recommande toujours une version écrite dans le code. En Java, Go et .NET, la version est fixée par la bibliothèque : on change la bibliothèque, jamais le numéro seul.

## 3. Lire tout ce qui sépare les deux versions

Lis chaque version intermédiaire, pas seulement la dernière : pages `/changelog` et `/upgrades` de docs.stripe.com, puis le guide de migration de la bibliothèque sur son dépôt officiel. Dans son journal, le signe ⚠️ marque une rupture.

| Sans effet sur un code correct | Peut casser |
|---|---|
| nouvelle ressource, paramètre facultatif en plus | champ ou paramètre renommé ou retiré |
| propriété en plus dans une réponse | comportement différent pour le même appel |
| nouvel événement, identifiant plus long | version minimale de Node ou de Python relevée |

Pour chaque rupture, cherche le nom dans le code et note `fichier:ligne`, ou « non utilisé ici ». Exemple lu dans le journal officiel : l'API `2026-09-30.endive` retire `payment_method_types` de la création des sessions et des paiements.

## 4. Décider pièce par pièce

- **Serveur** : Node, Python, Ruby, PHP, la bibliothèque **et** la version écrite changent ensemble.
- **Page de paiement** : chaque grande version de Stripe.js est liée à une version d'API, sans réglage possible. L'ancienne v3 est annoncée comme toujours prise en charge : pas d'urgence.
- **Mobiles** : iOS et Android suivent MAJEUR.MINEUR.CORRECTIF. En React Native (`0.x.y`), un changement de `x` peut casser. Ces applications acceptent la version d'API du serveur, sauf mention contraire.
- **Webhooks** : un message complet (« snapshot ») est écrit dans la version de **sa destination**, qui ne suit pas le code. Un message léger (« thin ») n'a pas de version : n'y touche pas. Quand la version d'une destination ne peut pas être modifiée, il en faut une nouvelle : le serveur accepte les deux secrets pendant le passage, puis l'utilisateur désactive l'ancienne, sinon chaque message arrive deux fois.
- **Base de données** : identifiants Stripe jusqu'à 255 caractères, majuscules et minuscules distinguées.

Une pièce déjà à la cible est notée « inchangée ». Ordre conseillé : rendre d'abord le serveur tolérant (deux formats, deux secrets, messages en double), puis le reste, une pièce à la fois.

## 5. Écrire le plan d'essai, jouer la partie locale

**Sans réseau, tout de suite**, sur une copie, par `testeur` :

- donner au même récepteur un message signé fictif à l'ancien format, puis au nouveau (`stripe.webhooks.generateTestHeaderString` en Node) ;
- un type d'événement inconnu est accepté et ignoré ; le même message reçu deux fois n'a qu'un effet ;
- un identifiant de 255 caractères est rangé et relu en entier ;
- avec l'accord, installer la bibliothèque visée dans la copie, puis rejouer les tests et le contrôle des types.

**Dans un bac à sable Stripe**, avec l'accord et la clé de test de l'utilisateur : ajouter l'en-tête `Stripe-Version: <cible>` aux appels réellement utilisés, sans changer le compte. Parcours : payé, refusé, remboursé, renouvelé, résilié. Compare champ par champ avec la version actuelle.

## 6. Prévoir le retour

| Pièce | Retour |
|---|---|
| Bibliothèque et version écrite | l'ancien fichier de verrouillage et l'ancienne ligne |
| Version par défaut du compte | retour possible pendant 72 heures dans Workbench, à vérifier sur la page `/upgrades` |
| Webhook | garder l'ancienne destination, désactivée, jusqu'à la fin du suivi |

## 7. Rendre la note

```
Étude Stripe du <date>. Rien n'a été modifié.
Existant : API …, bibliothèque …, Stripe.js …, mobiles …, webhooks …
Cible : … (source : <page>, lue le …) ou « non vérifiée »
| Changement | Version | Effet ici | fichier:ligne | Essai | Retour |
Sans effet ici : <nombre>, liste en fin de note
Avis : attendre / monter par étapes / monter, parce que …
Questions : …
```

La note s'arrête là. La mise à jour est une autre demande, avec son propre accord.

## Contrôle

- Avant d'y ranger la note, le projet est inchangé : même empreinte qu'au début de l'étude, ou même `git status --short`, `.fondateur/` mis à part.
- La cible a une source et une date, ou la mention « non vérifiée ».
- Les sept lignes du tableau 2 sont remplies, « absent » compris.
- Chaque rupture lue est suivie de `fichier:ligne` ou de « non utilisé ici », avec la recherche qui le montre.
- Les essais locaux montrent leur sortie ; ceux du bac à sable sont marqués « fait » ou « à faire ».
- La note ne contient aucune clé ni aucun secret de webhook.

*Adapté de `upgrade-stripe` (Stripe, MIT), voir `THIRD_PARTY_NOTICES.md`.*

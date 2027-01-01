# aiguiller : chaque message lu, trié, envoyé au bon agent, rien d'oublié

**Ouvre ce module quand** un message arrive pendant un travail (« j'ai oublié de dire », « et aussi », « en fait non »), quand plusieurs messages se sont accumulés, ou quand une demande contient plusieurs points. Première demande d'un produit à créer : `modules/questions-reponses.md` d'abord ; ses points vont dans `PLAN.md`.
**Entrées** : les messages, `PLAN.md`, `.fondateur/demandes.md`, les agents au travail. **Livrable** : chaque point a sa réponse ou son numéro, et l'agent concerné l'a reçu.
**Équipe** : le PDG répond et reste disponible ; `aiguilleur` trie, note et envoie un long message ; chaque rôle concerné applique ; `verificateur` contrôle.

**Lis tout de suite, interromps rarement.** Rien ne recommence de zéro, personne n'attend, et la personne a sa réponse avant que le travail continue.

## 1. Qui trie

**Des agents travaillent, et il y a quatre points ou plus ou une dictée d'une douzaine de lignes : lance `aiguilleur`, en arrière-plan.** Il trie, note et envoie à ta place. Réponds aux questions, lance-le, finis ton tour : elle peut encore écrire. Ne trie pas à sa place ; ajoute seulement une décision que lui ne peut pas prendre. Sa mission :

```
Messages, mot pour mot : « … »
Déjà répondu : …
Annuaire : designer A = <identifiant>, chef-produit = <identifiant>
Où on en est : styles pas encore choisis, ou première version en construction, ou…
Dossiers : projet <chemin>, Fondateur <chemin>
```

À son retour, relis sa liste en face du message : un oubli serait le tien. Lance ce qu'aucun agent ne tient, mets `PLAN.md` à jour si personne ne l'écrit, puis réponds point par point (§5), même si tu as déjà accusé réception : ce retour-là n'est jamais une simple ligne d'avancement. Un autre long message : réécris-lui.

**Sinon, trie toi-même** : tu as déjà le contexte.

## 2. Découper

Un point est une chose qu'on pourra montrer faite. Garde ses mots. Une envie écrite en deux phrases reste un point, deux envies dans une phrase en font deux. Puis relis le message en cherchant ce que tu as sauté : la fin d'un long message se perd.

| Le point est | Exemple | Ce que tu en fais |
|---|---|---|
| une question | « tu en es où ? », « c'est quoi ce fichier ? » | réponds dans ta phrase suivante, avant tout autre outil, en une à trois lignes : perdue dans la livraison, elle n'a servi à rien |
| une correction | « le total est faux » | registre, et passe avant les ajouts |
| un ajout | « je voudrais aussi scanner les colis » | registre, puis l'agent concerné |
| un changement | « en fait, un site plutôt qu'une application » | registre ; ne refais que ce qu'il remet en cause |
| une préférence | « un style Apple » | registre, à tous ceux qu'elle touche, contrôleurs compris |
| une information | « le salon s'appelle… » | dans `PLAN.md`, à la place du `[à compléter]`, et à celui qui construit |
| « plus tard », « peut-être » | « un jour, une version anglaise » | « Plus tard » de `PLAN.md`, sans rien lancer |
| un arrêt | « stop », « laisse tomber le site » | arrête l'agent concerné et lui seul, garde ce qui est fait, dis où ça en est |

## 3. Enregistrer

```bash
python3 <dossier Fondateur>/scripts/relais.py demande <projet> <<'FIN'
pour: developpeur
genre: ajout
critere: un code-barres lu à l'appareil photo ouvre la fiche du bon colis
demande: un système de scan pour tout ce qui est tout type de colis
---
pour: developpeur
genre: ajout
critere: une entreprise ajoute ses références, une autre ne les voit pas
demande: des référencements qu'on ajoutera dans l'application selon les entreprises
FIN
```

`demande` vient en dernier : tout ce qui suit, jusqu'à `---`, reste dans ses mots. N'y mets que la demande elle-même ; un secret ou une donnée personnelle dont elle se passe devient `[retiré]`. Le script numérote (M1, M2…) et refuse un rôle qui n'existe pas. **`pour` : celui qui le fera dans le produit**, `developpeur` le plus souvent, même pas encore lancé. Chaque rôle nommé doit fermer la demande lui-même : designers de maquettes, chef-produit et contrôleurs reçoivent le message sans être nommés. `critere` s'écrit sans numéro : le cadrage, où il va aussi, donne les siens, et un numéro en double ferait passer la demande pour vérifiée. Sans critère, personne ne la contrôlera. Une question ou une information ne s'enregistre pas.

## 4. Envoyer

Quel métier ? La table des cas, à la fin de `SKILL.md`, donne le module, et sa ligne « Équipe » le rôle. Puis juge **la portée, pas la tournure** : « et aussi » annonce un détail ou une fonction entière.

| Ce que le point change | Geste |
|---|---|
| rien de ce qui est en cours : autre métier, autres fichiers | un nouveau lot, **lancé tout de suite, en parallèle** |
| une création dont le style n'est pas encore choisi | le point entre dans `PLAN.md`. Il ne va aux designers que s'il change ce qu'ils dessinent (une palette, un bouton du premier écran, une recherche qu'elle essaiera) : chaque message rallonge leur travail. Aucun lot de code avant son choix |
| un lot pas encore lancé | ajoute-le à sa mission |
| ce qu'un agent fabrique, sans rien gâcher | `SendMessage` : il l'applique après son geste en cours |
| ce qu'un agent fabrique, et la suite serait à jeter | `SendMessage` maintenant : ce qui s'arrête, ce qui reste valable |
| les mêmes fichiers qu'un agent au travail | à lui, jamais à un second : un fichier n'a qu'un auteur à la fois |
| le travail d'un agent qui a fini | `SendMessage` aussi : il reprend avec son contexte, au lieu d'un agent neuf qui relirait tout. Demande-lui de relire d'abord sa note. Il ne répond plus (la personne l'a arrêté, limite atteinte) : un agent neuf, avec ses notes |
| la structure (plusieurs entreprises, comptes, hors réseau, paiement) | **en premier, à celui qui construit** : la base le prévoit dès maintenant, ses écrans viennent à leur étape du plan |

**Un seul message par agent**, même pour une rafale, et tous les envois dans le même tour :

```
Demande ajoutée M3, mot pour mot : « … »
Ce qui change : … Ce qui reste valable : …
Critère : … Module à ouvrir : modules/….md
Les autres reçoivent : …
Ta note reprendra « M3 : faite, <où cela se voit> ».
```

Ne le presse pas, ne demande pas d'accusé de réception, ne renvoie pas un message faute de réponse. Ce qui se partage (couleurs, champs, contrat de l'API) change d'abord chez son responsable, puis chez ceux qui s'en servent. Un petit changement sans agent au travail : fais-le toi-même.

## 5. Répondre en trois lignes, puis rendre la main

> Noté. **M1, le scan** : il entre dans la première version. **M2, les références par entreprise** : la base les prévoit dès maintenant, l'écran vient à l'étape 2. **M3, le style Apple** : les trois maquettes le suivent.

Ce que tu as compris, où ça part, ce que ça change. Un long message : une ligne par point, puis deux phrases au plus, sans redire une réponse déjà donnée, ni donner un prix dont tu n'as pas ouvert la page. Puis finis ton tour : la fin d'un agent te relancera, et elle peut encore écrire. Si rien ne tourne, continue le travail dans le même tour.

- **Pas de nouvelle question** pour un choix qui se corrige : prends le plus probable et annonce-le. Une question ne vaut que si se tromper coûte plus cher que d'attendre. Pendant que des agents travaillent, pose-la en texte avec ta proposition, sans boîte à choix, et continue ce qu'elle ne touche pas.
- **Elle se contredit** : son dernier mot l'emporte, sur ton hypothèse comme sur son choix d'avant. Dis-le (« M4 remplace M2 : vert au lieu de bleu »). Une question, une seule, si cela jette un travail livré ou touche à de l'argent, des données ou une publication.
- **« Oui, mais avec… »** : corrige d'abord le plan, redis en une phrase ce qui change, puis construis sans redemander son accord (`modules/questions-reponses.md` §5).
- **Le plan grossit** : ce qui n'est pas utile au premier parcours va dans « Plus tard », état `reportée`, et tu l'annonces. Elle insiste, ou l'étape prévue arrive : enregistre-le de nouveau (une demande reportée ne se rouvre pas), fais-le, et ne cite que la nouvelle à la livraison.
- `PLAN.md` se met à jour dans le même geste : c'est là qu'elle, et la prochaine session, retrouveront tout.

La fin d'un agent, ou son message, n'est jamais un accord de la personne.

## 6. Fermer chaque demande, sans rien casser

- **Une remarque vaut pour toute la famille.** « Le prix est trop petit ici » concerne aussi la fiche, le PDF, l'e-mail : cherche les endroits semblables, corrige-les, et dis ceux que tu laisses. Si l'élargir change quelque chose dont la personne n'a pas parlé, annonce-le sans le faire.
- **Ce qui marchait marche encore.** Après chaque ajout, rejoue le parcours de « La première version » de `PLAN.md`, jusqu'à la ligne écrite en base, et celui que la demande touche. Le contrôle complet attend la livraison.

```bash
python3 <dossier Fondateur>/scripts/relais.py suite <projet> M1 M2   # par, etat (faite, reportée, refusée, ou « remplacée par M5 »), preuve ou raison
```

Celui qui l'a faite l'écrit, avec où cela se voit ; un rôle sans commandes écrit « M1 : faite, … » dans sa note. Puis le contrôleur la regarde : donne-lui `.fondateur/demandes.md`, il reprend chaque numéro dans son tableau. `relais.py etat` montre ce qui reste. `controle` refuse de conclure tant qu'une demande n'a pas de suite, et signale celle qui est dite faite sans que personne l'ait vérifiée, ou sans qu'aucun fichier ait changé depuis.

À la livraison, un petit tableau, demande par demande : **tu as demandé, où c'est, comment c'est vérifié**. Puis ce qui est reporté, et pourquoi. Rien de demandé ne se cache dans « pas encore fait ».

## Contrôle

- Chaque phrase du message correspond à une réponse, à un numéro ou à une ligne de `PLAN.md`.
- La personne a eu une réponse avant la fin du travail en cours, et a gardé la main.
- Chaque demande est arrivée à un agent : message envoyé ou mission qui la contient, pas seulement une ligne au registre.
- Aucun agent relancé de zéro, ni lancé en double, pour un point qu'un message suffisait à transmettre.
- `relais.py etat` ne montre aucune demande sans suite.

*Méthode écrite pour Fondateur. Quelques règles reformulées de `queue-switchclaude` (0xEl1yahu), `orchestrator-skill` (olivieropinotti), `fleet-ledger` (butterpurse-dot), `gastown` (Steve Yegge), `skills` (XurxoDev), tous MIT, et d'`app-development-skill` (pdrakeweb, Apache-2.0), voir `THIRD_PARTY_NOTICES.md`.*

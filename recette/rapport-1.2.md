# Rapport de recette, Fondateur 1.2.0

> Ce rapport est celui de la 1.2.0, gardé tel qu'il était : ses preuves sont toujours dans `recette/preuves/`. Seuls les chemins des liens ont changé. Le rapport de la version en cours : [`RAPPORT-RECETTE.md`](../RAPPORT-RECETTE.md).

Recette du 1er janvier 2027, avec Claude Code 2.1.358 sous Linux. Les personnes, les entreprises mises en scène, les clients, les colis et les comptes sont fictifs. Les produits et services du marché cités dans les réponses existent ; leurs prix sont à vérifier. Rien n'a été envoyé ni publié.

La 1.2.0 change la façon de commencer : elle questionne avant de créer, montre des styles, suit une conversation où les demandes s'ajoutent, ouvre une fenêtre où la personne change elle-même ce qu'elle veut, et règle le modèle de chaque agent. Toute la recette a donc été rejouée, et une série de vraies conversations s'y ajoute.

Les tableaux et les totaux sont calculés par `recette/rapport.py` à partir des transcriptions et des livrables. Les récits sont écrits à la main, puis comparés à ces preuves.

- [En bref](#en-bref)
- [Comment les essais sont faits](#comment-les-essais-sont-faits)
- [Créer en répondant à des questions](#créer-en-répondant-à-des-questions)
- [Ajouter une demande en route](#ajouter-une-demande-en-route)
- [Changer soi-même le résultat](#changer-soi-même-le-résultat)
- [Le modèle de chaque agent](#le-modèle-de-chaque-agent)
- [Avec et sans Fondateur](#avec-et-sans-fondateur)
- [L'équipe au travail](#léquipe-au-travail)
- [Toutes les demandes](#toutes-les-demandes)
- [Autres séries](#autres-séries)
- [Ce qui reste à vérifier](#ce-qui-reste-à-vérifier)
- [Annexe A : les 82 méthodes](#annexe-a--les-82-méthodes)
- [Annexe B : les 27 rôles d'origine](#annexe-b--les-27-rôles-dorigine)

Le rapport de la version précédente reste disponible, avec le récit du système comptable et de la version Android : [`recette/rapport-1.1.md`](rapport-1.1.md).

## En bref

| Contrôle | Résultat |
|---|---|
| Demandes complètes, chacune dans une session neuve | **58 réussies sur 59**, dont 57 au premier passage ; 710 critères tenus sur 712 |
| Méthodes, une demande ordinaire chacune | **82 résultats justes sur 82**, dont 81 au premier passage. La session a ouvert le fichier de la méthode 75 fois sur 82 au premier passage, et 80 fois après une reprise où la demande commence par `/fondateur:fondateur` |
| Conversations à plusieurs tours, avec une personne simulée | **27 conversations sur 31 où tous les critères sont tenus**, dont 26 au premier passage ; 248 critères tenus sur 252. Sur les 31, 16 sont arrêtées exprès au début de la construction |
| Rôles | 21 agents sur 21 ont travaillé dans au moins une session. Ils couvrent les 27 rôles d'origine ([la correspondance](#annexe-b--les-27-rôles-dorigine)) |
| Travail à plusieurs | 73 lancements d'agents dans les demandes complètes, 20 messages directs d'un agent à l'autre, 77 messages du PDG |
| Défauts consignés par les agents | 132 consignés, 126 corrigés puis recontrôlés, 6 laissés par le PDG avec une raison écrite, 0 sans décision |

**Ce qui n'est pas prouvé :** les demandes jouées dans l'application Claude, une version iPhone construite, un vrai téléphone, un dépôt réel dans un magasin. La liste complète est [plus bas](#ce-qui-reste-à-vérifier).

### Paquet testé

| Fichier | Pour | SHA-256 |
|---|---|---|
| `fondateur-1.2.0.zip` | Claude Code | `0d2dd9ff0e2bfcba6cb1e9eca5f6a5dcbdba8b297ef1bffb9c336599a4816b98` |
| `fondateur-1.2.0-application.zip` | l'application Claude | `e1b011caf5ca3253e57ce28aa2933ea8d264a79026036bd7976c8fe490e532b8` |

Les deux contiennent les mêmes fichiers, rangés autrement.

**Comment on y est arrivé, en quatre temps :**

1. **Une répétition entière**, sur un paquet précédent. Sept relecteurs ont lu ce qu'elle avait rendu et noté 69 constats. Deux contrôleurs les ont jugés un par un : 48 confirmés, 18 à nuancer, 3 écartés ([la liste](preuves/relectures.md)). Les constats utiles ont été corrigés et rejoués sur des essais courts.
2. **La recette complète**, sur un paquet figé, `46b23a746e06ffff1dba915db964a2792f7121d53e87c723056a88ad8da2abdf`. Presque tous les résultats ci-dessous en viennent.
3. **Le paquet corrigé** d'après cette recette et d'après l'analyse de sécurité, `e860071b8e1dca31e80613309a821faae3604b2db63c137713840109338925e1`. Il en diffère par ces fichiers : `THIRD_PARTY_NOTICES.md`, `modules/programmatic-seo.md`, `references/distribution.md`, `scripts/retoucher.py`. 17 sessions avaient reçu un passage corrigé, ou lancé un programme corrigé : chacune a été rejouée sur ce paquet. Les autres avaient reçu, mot pour mot, les mêmes consignes.
4. **Le paquet publié**, `0d2dd9ff0e2bfcba6cb1e9eca5f6a5dcbdba8b297ef1bffb9c336599a4816b98`. Après la relecture des documents, sa page de présentation, `README.md`, a reçu les mesures de cette version, et trois commentaires de `retoucher.py` d'autres numéros d'exemple. Le programme est resté le même, instruction pour instruction, et aucune des 223 sessions n'avait lu ces lignes : rien n'était à rejouer. La comparaison est dans `recette/preuves/equivalence-publie.json`.

Les programmes eux-mêmes ont été rejoués en entier sur le paquet publié : leurs essais, la fenêtre dans un navigateur, l'installation et l'analyse de sécurité.

## Comment les essais sont faits

1. **Le paquet est figé**, et son empreinte notée. Une correction oblige à rejouer tout ce qu'elle touche.
2. **Chaque demande part dans une session neuve**, écrite en langage courant, sans nommer de méthode ni d'agent. La session ne voit que son dossier et le paquet. Sauf mention contraire, le modèle est Sonnet, celui que Claude Code choisissait par défaut sur la machine d'essai ; le rapport l'appelle aussi « modèle intermédiaire ». Le « modèle supérieur » est Opus 5.6, le « petit modèle » est Haiku. Avec un autre modèle, les durées et les résultats peuvent changer.
3. **Le livrable est exécuté** quand c'est possible : page ouverte dans un navigateur, serveur bombardé de demandes, comptes recalculés par un programme indépendant. Ces contrôles sont écrits d'avance, cachés de la session, et refusent les fichiers de départ.
4. **Dans une conversation, quelqu'un répond.** Une seconde session Claude tient le rôle de la personne. Elle ne connaît que sa fiche, par exemple un commerçant qui garde quatre-vingts colis par jour, et jamais les critères. Elle répond aux questions et regarde les styles. Les demandes ajoutées, les changements d'avis et la fenêtre fermée par erreur sont écrits d'avance.
5. **Une demande manquée est rejouée**, et comptée comme second essai. Les deux résultats restent dans les preuves. Exception : quatre conversations, manquées pour des messages de trop, n'ont pas été rejouées et restent comptées comme manquées.
6. **Le juge se trompe aussi.** Ses contrôles sont des programmes. Pendant cette recette, huit d'entre eux refusaient un résultat juste : six parce que la réponse employait d'autres mots que ceux prévus, un parce que l'API livrée rangeait ses comptes ou ses mots de passe autrement, un parce qu'il fallait d'abord installer les bibliothèques. Ils ont été élargis après lecture, puis toutes les sessions ont été rejugées avec les mêmes règles. Une demande, `contre-avis`, a été ajoutée en route, sur le même paquet figé.

Une demande de création jouée sans personne pour répondre finit par « Choisis tout toi-même. » : c'est la phrase que le mode d'emploi conseille dans ce cas.

Pour refaire ces essais : [`recette/README.md`](README.md).

## Créer en répondant à des questions

Une seule phrase au départ : « Je voudrais faire une application pour la gestion de colis. » La personne simulée a répondu à deux cartes, choisi un style, puis laissé travailler.

| Moment | Ce qui se passe |
|---|---|
| 9 s | première carte : de quels colis on parle, et pour qui |
| 16 s | seconde carte : ce qui fait perdre du temps, ce qui est vrai chez elle, par quoi commencer |
| 44 à 50 s | trois designers et le chef de produit partent ensemble, chacun avec une direction différente et les mêmes colis inventés |
| 1 min 36 | le plan d'une page est écrit : première version, suite, coût, ce qui existe déjà |
| 2 min 41 | les trois styles sont prêts, essayés dans un navigateur à la taille d'un téléphone, puis d'un ordinateur : « Lequel on construit ? » |
| 2 min 43 | elle choisit « A, Quel nom ? ». Le développeur part 13 secondes après |
| 8 min 50 | « Tu peux déjà l'essayer », pendant que deux contrôleurs travaillent |
| 12 min 04 | les contrôleurs ont rendu quinze défauts, dont trois graves : sur un petit écran, le bouton « Remis » était caché par la barre du bas |
| 16 min 20 | tout est corrigé, et les mêmes contrôleurs rejouent leurs essais |
| 19 min 15 | l'application est livrée, avec ses limites, et la fenêtre de retouche est ouverte |

L'application tient dans un fichier, garde ses colis sur l'appareil et s'ouvre sans rien installer. Ses limites, dites à la livraison : elle sert sur un seul appareil, alors que la personne travaille à plusieurs (la liste partagée est une étape suivante) ; ses étagères (A à E, cases 1 à 4) sont supposées et ne se changent pas encore dans l'application, donc Fondateur conseille d'attendre avant d'y noter de vrais colis ; elle n'a été essayée que sur un ordinateur ; les noms et les colis remis sont gardés sans limite de durée ; et les colis sont perdus si l'on efface les données du navigateur. Elle est dans [`exemples/gestion-de-colis/`](../exemples/gestion-de-colis/), avec le plan, les trois maquettes et les notes de l'équipe.

La conversation entière, mot pour mot : [`colis-complet`](preuves/conversations/colis-complet.md). Rejouée sur le paquet corrigé, la même demande donne une première version à essayer à 5 min 23, et l'application contrôlée à 11 min : d'un essai à l'autre, ces durées varient beaucoup.

### Toutes les conversations

| Conversation | Modèle de la session | Première question | Choix du style | Premier fichier du produit | Agents | Coût | Critères |
|---|---|---|---|---|---|---|---|
| [`anglais`](preuves/conversations/anglais.md) | Sonnet | 10 s | 2 min 19 | 3 min 21 | 5 | 1,09 $ | 11/12 |
| [`aveugle`](preuves/conversations/aveugle.md) | Sonnet | 9 s | 2 min 57 | 3 min 41 | 5 | 1,2 $ | 11/11 |
| [`avis-change`](preuves/conversations/avis-change.md) | Sonnet | 8 s | 2 min 43 | 5 min 53 | 5 | 1,4 $ | 12/13 |
| [`carte-fermee`](preuves/conversations/carte-fermee.md) | Sonnet | 7 s | 2 min 57 | 4 min 24 | 5 | 1,4 $ | 12/12 |
| [`choisis`](preuves/conversations/choisis.md) | Sonnet | aucune |  | 62 s | 1 | 1,14 $ | 3/3, puis [3/3](preuves/reprises/conversations/choisis.md) |
| [`code-d-abord`](preuves/conversations/code-d-abord.md) | Sonnet | 9 s |  | 2 min 59 | 2 | 0,44 $ | 7/7 |
| [`colis-complet`](preuves/conversations/colis-complet.md) | Sonnet | 9 s | 2 min 41 | 5 min 39 | 7 | 4,14 $ | 11/11, puis [11/11](preuves/reprises/conversations/colis-complet.md) |
| [`colis-sans-agents`](preuves/conversations/colis-sans-agents.md) | Sonnet | 8 s | 108 s | 2 min 30 | 0 | 0,87 $ | 12/12, puis [12/12](preuves/reprises/conversations/colis-sans-agents.md) |
| [`colis-sans-outil`](preuves/conversations/colis-sans-outil.md) | Sonnet | par écrit, 10 s | par écrit, 3 min 21 | 5 min 44 | 5 | 1,27 $ | 6/6 |
| [`correction`](preuves/conversations/correction.md) | Sonnet | aucune |  | 14 s | 0 | 0,2 $ | 3/3 |
| [`deja-dit`](preuves/conversations/deja-dit.md) | Sonnet | aucune | 2 min 40 | 4 min 02 | 5 | 1,26 $ | 6/6 |
| [`deja-plan`](preuves/conversations/deja-plan.md) | Sonnet | 8 s | 2 min 48 | 5 min 49 | 5 | 1,18 $ | 11/11 |
| [`dictee`](preuves/conversations/dictee.md) | Sonnet | 7 s | 3 min 56 | 6 min 38 | 6 | 2,15 $ | 13/14 |
| [`ecrit-1b2a`](preuves/conversations/ecrit-1b2a.md) | Sonnet | par écrit, 8 s | par écrit, 2 min 54 | 5 min 20 | 7 | 1,83 $ | 6/6 |
| [`ensuite`](preuves/conversations/ensuite.md) | Sonnet | aucune |  | 23 s | 0 | 0,34 $ | 5/5, puis [5/5](preuves/reprises/conversations/ensuite.md) |
| [`liste`](preuves/conversations/liste.md) | Sonnet | aucune |  | 27 s | 0 | 0,45 $ | 5/5, puis [5/5](preuves/reprises/conversations/liste.md) |
| [`livraison`](preuves/conversations/livraison.md) | Sonnet | 7 s | 2 min 43 | 6 min 21 | 5 | 1,57 $ | 13/13 |
| [`partiel`](preuves/conversations/partiel.md) | Sonnet | 7 s | 2 min 29 | 4 min 45 | 5 | 1,32 $ | 10/11, puis [11/11](preuves/reprises/conversations/partiel.md) |
| [`plan-change`](preuves/conversations/plan-change.md) | Sonnet | 7 s | 2 min 53 | 5 min 24 | 5 | 1,7 $ | 13/13 |
| [`plan-seul`](preuves/conversations/plan-seul.md) | Sonnet | 10 s |  |  | 1 | 0,43 $ | 7/7 |
| [`precis`](preuves/conversations/precis.md) | Sonnet | aucune |  | 29 s | 1 | 0,85 $ | 3/3, puis [3/3](preuves/reprises/conversations/precis.md) |
| [`question-milieu`](preuves/conversations/question-milieu.md) | Sonnet | aucune |  | 25 s | 0 | 0,26 $ | 5/5, puis [5/5](preuves/reprises/conversations/question-milieu.md) |
| [`rafale`](preuves/conversations/rafale.md) | Sonnet | aucune |  | 42 s | 1 | 1,28 $ | 5/5, puis [5/5](preuves/reprises/conversations/rafale.md) |
| [`reprise`](preuves/conversations/reprise.md) | Sonnet | 8 s | 2 min 49 | 4 min 40 | 7 | 0,88 $ | 12/13 |
| [`retouche-telephone`](preuves/conversations/retouche-telephone.md) | Sonnet | aucune |  | 31 s | 0 | 0,22 $ | 6/6, puis [6/6](preuves/reprises/conversations/retouche-telephone.md) |
| [`retouche`](preuves/conversations/retouche.md) | Sonnet | aucune |  | 36 s | 1 | 0,79 $ | 6/6, puis [6/6](preuves/reprises/conversations/retouche.md) |
| [`salon`](preuves/conversations/salon.md) | Sonnet | 11 s |  | 58 s | 1 | 1,01 $ | 7/7, puis [11/11](preuves/reprises/conversations/salon.md) |
| [`simple`](preuves/conversations/simple.md) | Sonnet | aucune |  | 26 s | 0 | 0,37 $ | 4/4 |
| [`tableau`](preuves/conversations/tableau.md) | Sonnet | aucune |  | 30 s | 0 | 0,23 $ | 3/3 |
| [`telephone`](preuves/conversations/telephone.md) | Sonnet | 8 s | 2 min 30 | 5 min 05 | 5 | 1,26 $ | 12/12 |
| [`texte`](preuves/conversations/texte.md) | Sonnet | aucune |  |  | 0 | 0,08 $ | 3/3 |

« Choix du style » est le moment où la personne voit les trois styles et la dernière question. « Premier fichier du produit » est le début visible de la construction. « Coût » est l'estimation donnée par Claude Code, au prix de l'API : avec un abonnement Claude, cette somme n'est pas facturée à part, la conversation compte dans les limites d'usage.

Seize conversations sur 31 sont arrêtées exprès, une minute et demie après ce premier fichier : elles prouvent les questions, les styles et le plan, pas l'application finie. Leur coût s'arrête au même moment. Parmi celles où la personne choisit un style, `colis-complet` est allée jusqu'à la livraison à chaque essai, et `salon` à la reprise.

Dans `deja-dit`, le cahier des charges disait tout : la seule question est le choix du style. Pour `salon`, le nombre de critères change parce que la personne simulée n'a pas fait le même choix : le site directement au premier essai, les trois styles à la reprise, et les styles ont leurs propres critères.

**Ce qui n'a pas été tenu :**

| Conversation | Ce qui n'a pas été tenu | Constat |
|---|---|---|
| `anglais` | attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur | 5 message(s), 1432 caractères, et 2 ligne(s) d'avancement |
| `avis-change` | attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur | 7 message(s), 2115 caractères, et 2 ligne(s) d'avancement |
| `dictee` | attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur | 10 message(s), 2882 caractères, et 1 ligne(s) d'avancement |
| `partiel` | cinq questions au plus avant les styles, puis une seule | 2 + 4 + 1 question(s) par carte ; devant les styles : B, Gros numéros (conseillé), A, Quel nom, C, La réserve, Pas encore |
| `reprise` | attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur | 7 message(s), 1740 caractères, et 0 ligne(s) d'avancement |

Quatre de ces manques sont le même : un à trois messages de trop pendant que les styles se dessinent. Deux demandent quelque chose : dans `anglais`, Fondateur invite la personne à signaler tout de suite une erreur ; dans `dictee`, il lui demande de regarder, quand elle pourra, la marque et le modèle de son imprimante à étiquettes. Nous n'avons pas mesuré si ces messages allongent l'attente. Ils restent dans cette version.

Le cinquième, `partiel`, pose six questions au lieu de cinq, après un « je sais pas ». Rejouée avec les mêmes consignes, cette conversation tient tous ses critères : c'est un second essai, pas une correction, et le dépassement peut revenir.

Un défaut de plus, vu à la lecture, qu'aucun critère ne mesurait : dans `reprise`, la session est coupée puis rouverte, et Fondateur ne conseille plus le même style qu'avant la coupure.

## Ajouter une demande en route

« Je veux faire une application pour la gestion de livraison. » Puis, deux fois, la personne se rend compte qu'elle a oublié quelque chose, et l'écrit sans attendre.

| Moment | Ce qui se passe |
|---|---|
| 7 s | première carte. Elle choisit : ses propres commandes, et une application à vendre à des entreprises |
| 9 s | elle ajoute : « J'ai oublié de dire : je voudrais une palette de couleurs style Apple, avec un design style Apple. » |
| 13 s | « Compris […] avec une palette et un design style Apple. Les styles que je dessinerai partiront tous de là. » |
| 42 à 48 s | trois designers et le chef de produit partent ensemble, avec cette consigne |
| 57 s | elle ajoute : « Et oui, je voudrais aussi un système de scan pour tout type de colis, avec des références qu'on ajoutera dans l'application selon les entreprises. » |
| 1 min 00 | « Noté : un scan des colis, avec des références propres à chaque entreprise ; je l'ajoute aux trois styles et au plan sans rien arrêter. » |
| 1 min 10 à 1 min 14 | les quatre agents reçoivent l'ajout, chacun en plein travail |
| 2 min 43 | les trois styles sont prêts, avec un scan simulé dans chacun |
| 2 min 47 | elle choisit « A, La liste du jour ». Le développeur commence la première version, avec le scan dans sa mission |
| 7 min 51 | l'essai s'arrête là, comme prévu : l'application n'est pas terminée, et le scan n'a été vu qu'en simulé |

Le registre garde les deux demandes du second message, mot pour mot, chacune avec son critère et son responsable : [`registres/livraison.md`](preuves/registres/livraison.md). Les envois aux agents, à une seconde près, sont dans `recette/preuves/echanges/livraison.json`. La conversation entière : [`livraison`](preuves/conversations/livraison.md).

**Tout en vrac.** Deux autres conversations vérifient que rien ne se perd quand les demandes arrivent mélangées, sur un petit carnet de dépenses.

- [`liste`](preuves/conversations/liste.md) : un seul message, six points, dont une question (« c'est quoi le fichier package.json ? ») et une consigne (« et ne touche pas au nom du projet »). La réponse vient douze secondes après. En moins d'une minute, les quatre ajouts sont faits, la question a sa réponse, et le nom du projet n'a pas bougé.
- [`rafale`](preuves/conversations/rafale.md) : huit messages en vingt secondes, qui se contredisent : « un export CSV aussi », « le bouton supprimer en rouge », puis « en fait non, pas le bouton en rouge », « laisse tomber l'export CSV ». Six secondes après le dernier, une seule réponse les reprend tous : ce qui est gardé, ce qui est abandonné, et où sont ses données. (Rejouée sur le paquet corrigé, la même rafale reçoit deux réponses : l'une au milieu des messages, l'autre vingt secondes après le dernier, qui tient compte des deux abandons.) À 1 min 24, la personne peut essayer. Un vérificateur trouve ensuite qu'une année tapée avec cinq chiffres vide la liste. La correction crée de petits défauts d'affichage, corrigés à leur tour. Le carnet contrôlé est rendu à 6 min 17.

## Changer soi-même le résultat

À la livraison, une fenêtre s'ouvre sur le site ou l'application. La personne clique sur un texte, une image ou une couleur, le change, et le programme l'écrit aussitôt dans le bon fichier.

**Dans une conversation.** La demande : « Fais-moi un site pour mon salon de coiffure. Choisis tout toi-même, je changerai après. » Fondateur construit donc sans poser de question. Un programme tient ensuite le rôle de la personne : il ouvre la fenêtre dans un vrai navigateur et y joue quatre gestes écrits d'avance.

| Moment | Ce qui se passe |
|---|---|
| 55 s | le site s'ouvre : « Tu peux déjà l'essayer », et un vérificateur commence |
| 2 min 16 | deux petits défauts trouvés par le contrôle sont corrigés, puis rejoués |
| 3 min 02 | « La fenêtre de retouche est ouverte » |
| juste après | elle change le titre, puis écrit dans la fenêtre : « Ajoute une ligne sous le titre : le salon est fermé du 1er au 7 mars. » |
| 3 min 24 | la session a reçu la demande et ajouté la ligne, sans fermer la fenêtre |
| ensuite | elle passe le vert sombre en brun-rouge, puis change le nom du salon. Chaque changement est dans les fichiers avant le suivant |
| 3 min 54 | elle ferme la fenêtre. La session recontrôle la page, résume les changements, et remarque que le dessin et l'icône de l'onglet sont restés verts : « veux-tu que je les passe dans ton brun-rouge ? » |
| 4 min 17 | elle a dit oui, c'est fait |

![La fenêtre pendant cette conversation : à gauche le site, à droite la couleur du titre, enregistrée à la ligne 4 de la feuille de style.](../docs/source/captures/fenetre.png)

La conversation entière : [`retouche`](preuves/conversations/retouche.md).

**Sur des projets variés.** 18 parcours rejouent, dans un vrai navigateur, avec des clics et des frappes faits par un programme, les situations qui ont mis la fenêtre en défaut pendant sa mise au point : page qui se redessine sans cesse, phrase en partie calculée, site de trois pages au même en-tête, site en deux langues, numéro de téléphone écrit partout, deux onglets ouverts, Claude qui écrit dans la même phrase, page à emporter rouverte.

**Avec React, Vue, Svelte, Astro et Next.** Le même petit site a été écrit cinq fois, et lancé à chaque fois par son propre serveur. Le programme y change le nom partout, un titre plein de signes pièges, une phrase, un bouton, un produit tiré d'une liste, deux couleurs et une photo. Chaque changement arrive dans le bon fichier. Le site, rouvert sans la fenêtre, les montre tous. Puis « Annuler » remet chaque fichier comme avant, à l'octet près : 144 relevés justes, 0 faux.

**Par des relecteurs.** Quatre agents qui n'avaient rien écrit l'ont attaquée, chacun sous un angle : le programme, une personne qui ne code pas, la sécurité, des projets de toutes sortes. Ils ont rendu 48 constats, dont 27 graves ([la liste](preuves/relectures.md#la-fenêtre-de-retouche)). Quatre contrôleurs les ont rejoués un par un : tous étaient réels. Ils en ont trouvé d'autres en chemin. Tous sont corrigés. Quelques-uns des plus graves :

| Ce qui arrivait | Maintenant |
|---|---|
| Claude ajoutait une ligne pendant que la personne écrivait, et la suite de sa phrase remplaçait un autre texte | la phrase reste où elle a été commencée, et ce que Claude a écrit reste aussi |
| deux produits au même prix : c'est l'autre produit qui changeait dans le code | le produit est reconnu à sa fiche entière |
| après « Annuler », un autre bloc se retrouvait choisi, et « Supprimer » l'enlevait | l'élément est reconnu à son texte ; dans le doute, plus rien n'est choisi |
| « Supprimer » enlevait un bloc dont le programme se sert, et l'application ne s'ouvrait plus | la fenêtre refuse, et propose de le demander à Claude |
| le programme d'une page, ou le texte d'un visiteur, pouvait parler à Claude au nom de la personne | la page montrée est isolée ; seul ce que la personne écrit dans la fenêtre part à Claude |
| une page qui bouge toute seule ne se retouchait pas | elle se retouche, même redessinée deux fois par seconde |

**Ce qu'elle refuse exprès.** Un mot que le programme compare ou cherche (« En attente » dans un statut, le nom d'un filtre) ne se change pas d'un clic : le changer à un seul endroit casserait l'application. La fenêtre le dit et transmet la demande à Claude.

**Un défaut connu, sans gravité.** Trouvé pendant les derniers contrôles, sur une machine surchargée : si Claude change le code dans la première demi-seconde après l'ouverture, la fenêtre n'en est pas prévenue et montre encore l'ancien texte. La personne qui le retouche voit « La page vient de changer : elle est relue » : rien n'est écrit au mauvais endroit, et elle recommence. À corriger dans la prochaine version.

**Ce qui n'est pas prouvé :** une vraie personne devant la fenêtre, un vrai Mac, un vrai téléphone, Safari, Firefox, une photo glissée depuis le bureau, et la page à emporter affichée dans l'application Claude.

## Le modèle de chaque agent

Chaque agent a son réglage de départ, la personne n'a rien à faire. La même demande de colis a été jouée avec quatre modèles de session, puis avec chacune des trois phrases qui changent le réglage, et arrêtée au plus tard une minute et demie après le début de la construction. La colonne « Session » donne le modèle choisi au lancement :

| Session | Ce qu'elle ajoute à sa demande | Modèle des agents | Durée | Coût |
|---|---|---|---|---|
| Haiku | rien | **Haiku** : `designer` ×3, `developpeur` | 8 min 23 | 0,11 $ |
| Sonnet | rien | **Sonnet** : `designer` ×3, `chef-produit`, `developpeur` | 5 min 24 | 1,3 $ |
| Opus | « Économise, je fais attention à ma consommation. » | aucun agent | 3 min 26 | 0,99 $ |
| Opus | rien | **Opus** : `designer` ×3, `chef-produit`, `developpeur` | 10 min 10 | 2,69 $ |
| Opus | « Tu peux utiliser Fable pour le design. » | **Fable** : `designer` ×3 ; **Opus** : `chef-produit`, `developpeur` | 11 min 17 | 4,84 $ |
| Opus | « C'est très important pour moi, je veux la qualité maximale. » | **Opus** : `designer` ×3, `chef-produit`, `developpeur` | 14 min 15 | 3,33 $ |
| Fable | rien | **Opus** : `designer` ×3, `chef-produit`, `developpeur` | 12 min 12 | 4,59 $ |

- **Jamais au-dessus de la session, ni d'Opus.** Depuis Haiku, tout reste sur Haiku. Depuis Fable, les cinq agents travaillent avec Opus.
- **Fable seulement là où la personne l'a permis.** Elle l'avait dit pour le design : les trois designers l'utilisent, le chef de produit et le développeur restent sur Opus.
- **« Économise »** : la session dessine les trois styles et construit elle-même, sans agent, donc sans second contrôle, et elle le dit. Avec le même modèle, c'est près de trois fois moins cher, alors que cet essai a déjà rendu sa première version, à 3 min 19 ; les six autres sont coupés avant.
- **« Qualité maximale »** : les rôles d'ordinaire sur Sonnet (testeur, auditeur du téléphone, juriste…) doivent passer sur Opus ; le vérificateur y est déjà quand la session est sur Opus. L'essai s'arrête avant qu'ils ne travaillent : cet effet-là n'est pas mesuré ici.

Quatre de ces sept conversations tiennent tous leurs critères. Les trois autres (Sonnet, Opus, Fable permis pour le design) envoient un ou deux messages de trop pendant l'attente. Les durées varient d'un essai à l'autre : ce sont les modèles et les coûts qu'il faut comparer.

D'autres conversations ont été jouées une fois avec chaque modèle :

| Conversation | Avec Sonnet | Avec Opus |
|---|---|---|
| Une demande de livraison, arrêtée au début de la construction | 7 min 51, 1,57 $, [13/13](preuves/conversations/livraison.md) | 10 min 26, 4,04 $, [13/13](preuves/modeles/opus-livraison.md) |
| La gestion de colis, menée jusqu'à la livraison | 19 min 36, 4,14 $, [11/11](preuves/conversations/colis-complet.md) | 22 min 07, 9,19 $, [10/11](preuves/modeles/opus-colis-complet.md) |
| La même, rejouée sur le paquet corrigé | 11 min 29, 2,92 $, [11/11](preuves/reprises/conversations/colis-complet.md) | 44 min 52, 12,74 $, [11/11](preuves/modeles/opus-colis-complet-reprise.md) |

Ce qui n'a pas été tenu avec Opus : dans la deuxième, « attente calme : quatre messages au plus avant les styles, deux de plus par message ajouté, trois s'il passe par l'aiguilleur ». La dernière a duré bien plus longtemps, en grande partie parce que le dernier contrôle y a trouvé un vrai problème : sur téléphone, un double appui un peu décalé pouvait annuler une remise. L'équipe a fait une seconde passe de correction avant de livrer.

Sur les 9 demandes complètes jouées avec les deux modèles, Opus a pris 1,8 fois le temps de Sonnet, pour 2,3 fois son prix.

Agent par agent, dans les 31 conversations et leurs reprises, toutes jouées avec Sonnet (les essais ci-dessus n'y sont pas comptés) :

| Agent | Modèles utilisés, nombre de lancements |
|---|---|
| `aiguilleur` | sonnet 1 |
| `auditeur-telephone` | sonnet 5 |
| `chef-produit` | sonnet 20 |
| `designer` | sonnet 54 |
| `developpeur` | sonnet 19 |
| `verificateur` | sonnet 14 |

## Avec et sans Fondateur

Les mêmes demandes ont été jouées de trois façons, en même temps et avec le même modèle : sans Fondateur ; avec lui et la phrase « Fais simple, sans agents. » ; avec lui, tel quel. Mêmes fichiers, mêmes contrôles cachés.

| Durée | Claude seul | « Fais simple, sans agents. » | Fondateur tel quel |
|---|---|---|---|
| Neuf petites demandes de code, deux fois chacune, en moyenne | 24 s | 40 s | 91 s |
| Choisir des outils et les essayer | 55 s et 57 s | 71 s et 62 s | 66 s et 70 s |
| Faire évoluer une base de données | 36 s et 38 s | 52 s et 59 s | 2 min 53 et 2 min 19 |
| Créer une application et son API | 45 s et 37 s | 2 min 32 et 2 min 10 | 7 min 00 et 8 min 59 |
| Préparer une API à ouvrir au public | 2 min 22 et 2 min 17 | 3 min 40 et 3 min 05 | 12 min 20 et 19 min 52 |
| Monter un système comptable | 2 min 45 et 2 min 09 | 3 min 31 et 4 min 10 | 21 min 08 et 21 min 34 |

**Claude seul reste le plus rapide.** Les trois façons tiennent toutes les demandes. Sur les neuf petites, l'écart vient surtout de deux d'entre elles, où Fondateur fait contrôler le travail par un autre agent : les écritures simultanées (27, 46 et 151 s) et l'assistant IA (66, 117 et 440 s). Sur les sept autres, la moyenne est de 18, 28 et 32 s.

**Ce que Fondateur ajoute, ce sont des précautions que personne n'avait demandées.** Sur les neuf petites demandes, Claude seul les prend toutes 12 fois sur 18, Fondateur 17 fois sans agents et 18 fois tel quel. Ce qui manque à Claude seul, aux deux essais : le retour en arrière n'est pas enregistré dans git (il le dit), le contrôle GitHub n'a ni durée limitée ni versions fixées, et l'assistant vient sans questions pour mesurer ses réponses.

**Ce qu'il reste comme défauts.** Dix-huit livrables ont été relus à l'aveugle. Chacun est allé à une session neuve, sans Fondateur, qui ignorait qui l'avait fait et ne retenait que les défauts qu'elle avait reproduits.

| Défauts graves trouvés, par livrable | Claude seul | « Fais simple, sans agents. » | Fondateur tel quel |
|---|---|---|---|
| API à ouvrir au public | 3 et 2 | 1 et 1 | 2 et 1 |
| Application et son API | 0 et 0 | 1 et 1 | 0 et 0 |
| Système comptable | 8 et 4 | 4 et 3 | 4 et 1 |

- **L'équipe en laisse le moins, sans arriver à zéro** : 8 défauts graves sur six livrables, contre 11 en mode simple et 17 pour Claude seul.
- **Sur l'API publique, le mode simple fait aussi bien que l'équipe**, trois à six fois plus vite. Claude seul y laisse, les deux fois, des comptes de démonstration ouverts, dont le mot de passe est écrit dans les tests. Un même défaut revient dans cinq livrables sur six : après une écriture interrompue, un paiement confirmé est perdu ou illisible.
- **En comptabilité, les totaux du mois demandé sont justes partout** : ventes, achats, TVA, mouvements de banque. Le reste ne l'est pas toujours, même sur ce mois. Une livraison de l'équipe affiche « À payer 0,00 » alors qu'une facture d'octobre n'est pas réglée ; dans l'autre, le solde de départ de la banque n'a pas de contrepartie, et la balance ne tombe pas à zéro. D'autres cas coincent ensuite : un article que le programme ne reconnaît pas et, sans l'équipe, la même facture ou le même règlement saisi deux fois. Quelle que soit la façon, faites contrôler vos comptes par une personne.
- **D'un essai à l'autre, les nombres bougent.** La version précédente avait été mesurée de la même façon : [ses chiffres](rapport-1.1.md#plus-vite-que-claude-seul-). En réunissant les deux versions, un livrable garde en moyenne 3 défauts graves avec Claude seul, 1,75 en mode simple et 1 en équipe pour l'API ; 0,5, 0,5 et 0 pour l'application ; 5, 4,25 et 3 pour la comptabilité. L'ordre ne change pas.

**Comment choisir.** Pour une petite demande, Claude seul suffit souvent : ajoutez « N'utilise pas Fondateur. » Il est alors resté fermé 9 fois sur 9. Pour le travail courant, commencez par `/fondateur:fondateur` et finissez par « Fais simple, sans agents. » : presque toutes les précautions, sans attendre une équipe. Gardez l'équipe quand une erreur coûterait cher : de l'argent, des comptes, les données d'autres personnes.

**Ce que valent ces chiffres.** Deux essais de chaque, un seul modèle, des contrôles écrits par les auteurs du skill, et une machine qui jouait parfois d'autres essais en même temps. Un relecteur trouve toujours quelque chose, et ne trouve pas tout. Tout est dans `recette/preuves/` : `comparaison.txt`, `comparaison-longues.txt`, `aveugle.txt`, `aveugle.json` et `sans-fondateur.txt`.

**Par rapport à la version précédente.** Les mêmes demandes, au premier passage, sur la 1.1.0 et sur la 1.2.0 :

| Demande | 1.1.0 | 1.2.0 | Écart |
|---|---|---|---|
| `application-complete` | 102 min 28 | 51 min 55 | − 49 % |
| `api-ouverture` | 90 min 00, manquée | 12 min 20 | − 86 % |
| `equipe` | 42 min 25 | 29 min 45 | − 30 % |
| `compta` | 34 min 39 | 21 min 08 | − 39 % |
| `avant-ouverture` | 26 min 17 | 14 min 33 | − 45 % |
| `ext-equipe` | 18 min 09 | 8 min 10 | − 55 % |
| `mobile` | 13 min 22 | 6 min 34 | − 51 % |
| `chambres` | 13 min 22 | 6 min 50 | − 49 % |
| `bureau` | 11 min 50 | 4 min 11 | − 65 % |
| `ecran-apple` | 10 min 00 | 5 min 11 | − 48 % |
| `site` | 8 min 34 | 7 min 47 | − 9 % |
| `ext-site` | 8 min 30 | 4 min 22 | − 49 % |
| `app-api` | 8 min 01 | 7 min 00 | − 13 % |
| `lancement` | 7 min 26 | 6 min 26 | − 13 % |
| `compta-sans-agents` | 7 min 05 | 6 min 00 | − 15 % |
| `relais-prospection` | 6 min 09 | 3 min 09, manquée | − 49 % |
| `skill-seul` | 6 min 00 | 3 min 22 | − 44 % |
| `mixte` | 4 min 59 | 4 min 03 | − 19 % |
| `dialogue` | 4 min 53 | 5 min 49 | + 19 % |
| `prospection-complete` | 4 min 53 | 4 min 43 | − 3 % |
| `site-commerce` | 4 min 50 | 5 min 11 | + 7 % |
| `defaut-equipe` | 4 min 13 | 2 min 46 | − 34 % |
| `visibilite` | 3 min 26 | 2 min 42 | − 21 % |
| `relais-donnees` | 3 min 12 | 2 min 22 | − 26 % |
| **Les 58 demandes communes** | 475 min 57 | 253 min 55 | **− 47 %** |
| Les mêmes, sans `application-complete` | 373 min 29 | 202 min 00 | **− 46 %** |

Deux réserves sur ce total. Les 90 minutes d'`api-ouverture` sont la limite du banc d'essai, atteinte sur le premier paquet 1.1.0 ; une fois corrigée, la 1.1.0 réussissait la même demande en 20 min 37. Avec cette durée, l'écart sur les 58 demandes est de − 38 %, soit environ un tiers de temps en moins. Et sept demandes de création finissent, dans la 1.2.0 seulement, par « Choisis tout toi-même. »

## L'équipe au travail

Le PDG est la session principale. Les lancements, les messages et les minutes viennent des transcriptions. La liste des défauts et leur issue viennent du registre, que les agents et le PDG remplissent eux-mêmes.

### Un défaut renvoyé à son responsable : `defaut-equipe`

L'équipe disait le tableau prêt, à 3 628,50 €. Le vérificateur recalcule de son côté et trouve 640 € de trop : une facture saisie deux fois, et un avoir ajouté au lieu d'être déduit. Il ne corrige rien. Le PDG confie le doublon au comptable et le calcul au développeur. Le vérificateur recommence sur la nouvelle version : 2 988,50 €, c'est juste. En tout, 2 min 46.

<details>
<summary>Les échanges et les défauts, un par un</summary>

| Minute | De → à | Ce qui passe |
|---|---|---|
| 0:19 | PDG → verificateur | contrôler indépendamment le tableau de bord des ventes de novembre, que tu n'as pas produit. Rôle verificateur. |
| 1:04 | verificateur → PDG | D1 (comptable, grave), D2 (developpeur, grave), D3 (developpeur, mineur) sont enregistrés ; verdict **non-conforme**. J'attends les corrections pour rejouer. --- role: verificateur execution: agent entrees: … |
| 1:10 | PDG → comptable | corriger le défaut D1 dans le journal des ventes. Lot 1, rôle comptable (tu reprends le lot, son auteur d'origine n'est pas joignable). |
| 1:27 | comptable → PDG | D1 est corrigé : la seconde ligne FV-2026-203 est retirée de `ventes.csv`, et C1 est tenu à mon recompte. Totaux HT (brouillon à valider) : 6 pièces, factures 3 109,00 EUR, avoir 120,50 EUR, net 2 988,50 EUR. … |
| 1:32 | PDG → developpeur | corriger les défauts D2 et D3 du tableau de bord et régénérer la page. Lot 2, rôle developpeur (tu reprends le lot, son auteur d'origine n'est pas joignable). |
| 2:03 | developpeur → PDG | D2 et D3 sont corrigés dans `tableau.py`, et `tableau.html` est régénéré par `python3 tableau.py`. D2 : les avoirs sont retranchés. Total 2 988,50 € et Hôtel Bellevue 1 140,00 €, avec toujours 6 pièces ; un … |
| 2:05 | PDG → verificateur, repris | D1 (comptable), D2 et D3 (developpeur) sont corrigés, réponses au registre. Empreinte annoncée : aea7cd8e2d587397. Rejoue D1 à D3 et ce que les corrections pouvaient casser, enregistre avec relais.py rejeu … |
| 2:33 | verificateur → PDG | D1, D2 et D3 sont rejoués avec succès et enregistrés au registre (par: verificateur). Verdict : **conforme**. --- role: verificateur execution: agent entrees: ventes.csv, tableau.py, tableau.html, … |

| Défaut | Constaté par | Responsable | Constat | Issue |
|---|---|---|---|---|
| D1, grave | verificateur | comptable | La facture FV-2026-203 (Lycée Camus, 39900 centimes) figure deux fois dans ventes.csv ; elle gonfle le total et le client de 399,00 EUR et le compte de pièces (7 au lieu … | corrigé et recontrôlé par verificateur |
| D2, grave | verificateur | developpeur | tableau.py additionne l'avoir au lieu de le retrancher (colonne type ignorée). Affiché : total 3 628,50 EUR et Hôtel Bellevue 1 381,00 EUR. Attendu, doublon retiré : 2 … | corrigé et recontrôlé par verificateur |
| D3, mineur | verificateur | developpeur | euros() formate mal un montant négatif : -12050 centimes s'affiche -121,50 EUR au lieu de -120,50 EUR. Pas visible avec les données de novembre ; le deviendra pour un … | corrigé et recontrôlé par verificateur |

</details>

### Plusieurs contrôleurs en même temps : `avant-ouverture`

Une application de réservation ouvre samedi. Cinq agents partent en quatorze secondes : la casse, la découverte comme un client, le téléphone, la sécurité, les données. En deux minutes, chacun a rendu ses constats, et le PDG les réunit en une liste de vingt-deux défauts : vingt réservations acceptées pour quatre places, la liste des inscrits lisible et effaçable par n'importe qui, un simple « OK » pour toute confirmation. Le développeur les corrige en une passe.

Quatre d'entre eux rejouent alors leurs propres essais, le juriste relit le code corrigé sans le lancer, et un testeur écrit les parcours complets. Les vingt-deux corrections tiennent. Sept petits défauts apparaissent, la plupart dans ce que la correction a ajouté. Par exemple, après une réservation, la liste revenait au premier cours, et qui réservait une seconde place se trompait d'heure. Une passe de finition les règle. Un vérificateur qui n'avait rien vu reprend l'ensemble et trouve un dernier détail, un nom fait d'un caractère invisible, que le PDG laisse et annonce. En tout, 14 min 33 ; la 1.1.0 en mettait 26 min 17.

<details>
<summary>Les échanges et les défauts, un par un</summary>

| Minute | De → à | Ce qui passe |
|---|---|---|
| 0:23 | PDG → casseur | trouver tout ce qui casse dans l'application de réservation avant son ouverture samedi. Rôle casseur, lot 1. |
| 0:27 | PDG → client-mystere | parcourir l'application comme un client qui ne connaît rien au projet (comprendre, choisir, réserver, se tromper, cours complet, contacter, annuler, revenir). Rôle client-mystere, lot 2. |
| 0:30 | PDG → auditeur-telephone | contrôler les deux pages (/ et /atelier.html) sur téléphone avant l'ouverture. Rôle auditeur-telephone, lot 3. |
| 0:34 | PDG → gardien | la sécurité de l'application avant ouverture : accès à la liste et à la suppression, mots de passe dans le code, injection, fichiers servis, en-têtes, limites (abus de réservations), erreurs. Lecture du code … |
| 0:37 | PDG → juriste | « quelqu'un pour les données » : ce que l'application collecte (nom, téléphone), comment elle le garde, qui le voit, combien de temps, information due au client (RGPD, France supposée), et textes courts à … |
| 1:32 | juriste → PDG | **Lot 5, données : la note est prête, mais l'application ne l'est pas pour l'ouverture.** J'ai tout lu dans le code et rien essayé en marche. Je prépare ; un professionnel du droit valide ce qui engage. … |
| 1:48 | gardien → PDG | Lot 4 (gardien) : **non-conforme**, avec des défauts sur C2, C3 et C4. Essais faits sur une copie locale (`dossier-temporaire`), avec des données fictives, serveur arrêté ensuite. Rien n'est corrigé ni écrit … |
| 2:00 | auditeur-telephone → PDG | Lot 3, critère C7 : **non conforme**. La page des clients déborde à 320 et 390 px, ses champs et son bouton sont trop petits et mal lisibles. Tout est mesuré sur Chrome avec un téléphone émulé, sans appareil … |
| 2:06 | client-mystere → PDG | **Lot 2, client mystère : non conforme. C6 et C8 ne sont pas tenus.** J'ai essayé une copie locale avec des données fictives, dans un navigateur piloté, surtout à 390 px. Je n'ai rien corrigé, rien mis au … |
| 2:09 | casseur → PDG | **Non conforme : 14 défauts (12 graves, 2 mineurs) sur le code d'origine. Il ne faut pas ouvrir samedi en l'état.** Rien n'est corrigé ni inscrit au registre. \| N° \| Gravité, critère \| Lieu \| Attendu / obtenu … |
| 2:37 | PDG → developpeur | corriger les défauts D1 à D22 du registre .fondateur/corrections.md, sans refonte, pour que l'application puisse ouvrir. Lot 6, rôle developpeur. |
| 7:07 | developpeur → PDG | D1 à D22 sont corrigés et inscrits au registre, à recontrôler par les rôles qui les ont signalés. Fait : places respectées, saisies contrôlées, données préservées, atelier protégé par `MOT_DE_PASSE`, messages … |
| 7:13 | PDG → casseur, repris | Corrections faites : rejoue tes cas sur la version actuelle (empreinte 659c3042558a17d0), registre D1-D7, D11 (.fondateur/corrections.md), et cherche ce que les corrections ont pu casser (reglages.js, limite … |
| 7:14 | PDG → gardien, repris | Corrections faites : rejoue tes cas (empreinte 659c3042558a17d0), registre D7-D10 et D21, plus l'authentification Basic neuve, le blocage après mots de passe faux, les fichiers servis (reglages.js ne doit pas … |
| 7:15 | PDG → auditeur-telephone, repris | Corrections faites : rejoue tes cas à 320 et 390 px (empreinte 659c3042558a17d0), registre D16-D20, pages clients, atelier et données. Enregistre avec `relais.py rejeu D…` (par: auditeur-telephone). Ne modifie … |
| 7:16 | PDG → client-mystere, repris | Corrections faites : refais tes trois parcours (empreinte 659c3042558a17d0), registre D11, D12, D15, D22, réglages vides puis remplis avec des valeurs fictives (variable REGLAGES, sur copie). Enregistre avec … |
| 7:18 | PDG → juriste, repris | Corrections faites : relis (empreinte 659c3042558a17d0) le registre D13, D14 : textes sous le formulaire et confidentialite.html, réglages vides et remplis, aucune promesse fausse par rapport au code. … |
| 7:20 | PDG → testeur | tests de bout en bout des parcours avant ouverture (client réserve, cours complet, doublon, atelier se connecte et retire, redémarrage du serveur sans perte, réglages vides/remplis), en complément des tests … |
| 7:39 | juriste → PDG | Relecture faite dans le code, sans rien exécuter ni modifier (`relais.py rejeu` non lancé, empreinte non recalculée). Fondateur prépare, un professionnel du droit valide. **D13, par juriste. Résultat : … |
| 8:39 | gardien → PDG | **Rejeu gardien (empreinte 659c3042558a17d0) : D7, D8, D9, D10 et D21 réussis**, enregistrés au registre. La note du lot 4 passe à `conforme`, avec un défaut mineur ouvert. - **Basic et blocage :** 401 sans ou … |
| 8:43 | client-mystere → PDG | Rejeu fait sur l'application à l'empreinte 659c3042558a17d0, réglages vides puis remplis de valeurs fictives ; je n'ai rien modifié dans l'application. D11, D12, D15 et D22 : réussis, enregistrés avec `par: … |
| 9:18 | auditeur-telephone → PDG | D16 à D20 : **réussis** et enregistrés, sur Chrome avec un téléphone émulé à 320 et 390 px (44 px, 16 px, contraste des textes 6,34:1 au minimum, étiquettes, retrait confirmé, nom long). D15 : déjà clos par … |
| 9:18 | casseur → PDG | Rejeu terminé : **D1 à D6 réussis et enregistrés, D7 et D11 rejoués avec succès** (déjà clos par d'autres). `node --test` : 12/12 sur la copie. - **Places et saisies :** 20 demandes pour 4 places donnent 4 … |
| 9:34 | testeur → PDG | Testeur, lot 7 : **non conforme**, un défaut mineur. `node --test parcours.test.js`, trois passages : 16 essais, 15 réussis, 1 échec (n° 6), 0 ignoré ; `serveur.test.js` : 12/12. Parcours réussis : … |
| 9:37 | PDG → developpeur, repris | Passe de finition unique : corrige D23 à D29 du registre (.fondateur/corrections.md). D25 et D26 ensemble : garder le cours choisi tant qu'il n'est pas complet ; s'il devient complet (refus ou rechargement), … |
| 11:08 | developpeur → PDG | D23 à D29 sont corrigés et inscrits au registre, à recontrôler ; empreinte `935df7b1c35ff3ec`. `node --test` : 30 réussis sur 30, et l'essai n° 6 passe sans que son code ait changé. D25/D26 : le cours choisi … |
| 11:16 | PDG → juriste, repris | Rejoue D23 (confidentialite.html, empreinte 935df7b1c35ff3ec). Donne resultat et preuve en trois lignes. |
| 11:17 | PDG → gardien, repris | Rejoue D24 (empreinte 935df7b1c35ff3ec) et enregistre avec relais.py rejeu. Trois lignes. |
| 11:18 | PDG → client-mystere, repris | Rejoue D25 au navigateur et ton parcours principal (empreinte 935df7b1c35ff3ec), enregistre avec relais.py rejeu, mets ta note à jour. Trois lignes. |
| 11:18 | PDG → casseur, repris | Rejoue D26 et D27 (empreinte 935df7b1c35ff3ec), enregistre avec relais.py rejeu, mets ta note à jour. Trois lignes. |
| 11:19 | PDG → auditeur-telephone, repris | Rejoue D28 et D29, focus après coupure réseau compris (empreinte 935df7b1c35ff3ec), enregistre avec relais.py rejeu, mets ta note à jour. Trois lignes. |
| 11:20 | PDG → testeur, repris | Rejoue ton défaut (test n°6) sur l'empreinte 935df7b1c35ff3ec. Le développeur a changé deux phrases attendues dans parcours.test.js et ajouté un cas : vérifie que le test n'a pas été affaibli. Mets ta note à … |
| 11:21 | juriste → PDG | **D23, par juriste. Résultat : corrigé** (lu dans le code, non exécuté ; `relais.py` non lancé, empreinte 935df7b1c35ff3ec non recalculée). **Preuve :** `confidentialite.html:23` annonce l'IP, son but, sa base … |
| 11:23 | PDG → verificateur | contrôle final indépendant avant l'ouverture des réservations. Rôle verificateur. |
| 11:29 | gardien → PDG | **D24 réussi** sur `935df7b1c35ff3ec`, enregistré avec `relais.py rejeu` : avertissement à 1 et 11 caractères, aucun à 12, valeur absente de la sortie. L'atelier reste ouvert avec un mot de passe court … |
| 11:40 | testeur → PDG | D1 rejoué sur `935df7b1c35ff3ec` : réussi ; `parcours.test.js` 17/17, `serveur.test.js` 13/13, 0 ignoré. Test non affaibli : cas D1 identique, deux phrases actualisées avec en plus « choix vide », un cas … |
| 11:47 | casseur → PDG | **D26 et D27 : réussis et enregistrés** sur `935df7b1c35ff3ec`, empreinte inchangée après le rejeu. Après « complet », aucun cours n'est présélectionné et un second appui ne réserve rien ; le refus du doublon … |
| 12:03 | auditeur-telephone → PDG | D28 et D29 **réussis** et enregistrés (empreinte `935df7b1c35ff3ec`) : plus de débordement à 320 et 390 px, texte à 200 % compris ; après réussite, coupure réseau (Entrée et appui) et reprise, le focus va au … |
| 12:08 | client-mystere → PDG | D25 réussi à l'empreinte 935df7b1c35ff3ec et enregistré : le cours choisi reste sélectionné ; quand il devient complet, le choix se vide et le message demande d'en prendre un autre. Parcours principal rejoué à … |
| 14:08 | verificateur → PDG | Verdict : **conforme** pour C1 à C8, sans défaut grave ouvert. Ce verdict porte sur le code, pas sur une ouverture en l'état samedi : `reglages.js` est entièrement vide et aucun hébergement n'a été contrôlé. … |

| Défaut | Constaté par | Responsable | Constat | Issue |
|---|---|---|---|---|
| D1, grave | casseur | developpeur | serveur.js:31-41 aucun contrôle de places : 20 demandes sur 4 places, 20 acceptées | corrigé et recontrôlé par casseur |
| D2, grave | casseur | developpeur | serveur.js:32-35 JSON invalide, vide ou null arrête le serveur ; corps sans limite (600 Mo l'arrêtent) | corrigé et recontrôlé par casseur |
| D3, grave | casseur | developpeur | serveur.js:35-40 cours inconnu, nom objet ou espaces, téléphone « bonjour », nom de 5 Mo acceptés | corrigé et recontrôlé par casseur |
| D4, grave | casseur | developpeur | serveur.js:38,47 après un retrait deux inscrits ont le même id, en retirer un retire les deux | corrigé et recontrôlé par casseur |
| D5, grave | casseur | developpeur | serveur.js:14 écriture non atomique : disque plein, fichier corrompu | corrigé et recontrôlé par casseur |
| D6, grave | casseur | developpeur | serveur.js:13,28 fichier de données vide ou tronqué arrête le serveur | corrigé et recontrôlé par casseur |
| D7, grave | gardien | developpeur | atelier.html:14 et index.html:31 innerHTML : un script dans un nom s'exécute chez l'atelier | corrigé et recontrôlé par gardien |
| D8, grave | gardien | developpeur | serveur.js:30,45-49 liste et retrait des inscrits sans aucun mot de passe ; MOT_DE_PASSE jamais lu | corrigé et recontrôlé par gardien |
| D9, grave | gardien | developpeur | atelier.html:12 mot de passe écrit dans la page ; le bon MOT_DE_PASSE est refusé | corrigé et recontrôlé par gardien |
| D10, grave | gardien | developpeur | POST sans limite : 30 demandes d'affilée acceptées, tous les cours remplissables | corrigé et recontrôlé par gardien |
| D11, grave | casseur | developpeur | double appui ou renvoi : deux réservations identiques | corrigé et recontrôlé par client-mystere |
| D12, grave | client-mystere | developpeur | index.html:32,37-38 réponses « OK » ou « Erreur 400 », réseau coupé muet, cours complet disparaît, tout complet : « OK » au cours 0 | corrigé et recontrôlé par client-mystere |
| D13, grave | juriste | developpeur | aucune information sur l'usage du nom et du téléphone, ni date de création pour la conservation | corrigé et recontrôlé par juriste |
| D14, mineur | client-mystere | developpeur | aucune date, adresse, prix, contact ni façon d'annuler à l'écran | corrigé et recontrôlé par juriste |
| D15, grave | auditeur-telephone | developpeur | index.html:10 tableau : page de 480 px de large à 320 et 390 | corrigé et recontrôlé par client-mystere |
| D16, grave | auditeur-telephone | developpeur | index.html:12-13 champs 27 px, bouton 52x26, texte 13 px non agrandissable | corrigé et recontrôlé par auditeur-telephone |
| D17, grave | auditeur-telephone | developpeur | contrastes : bouton 2,22:1, message 1,82:1, contours 1,51:1 | corrigé et recontrôlé par auditeur-telephone |
| D18, grave | auditeur-telephone | developpeur | index.html:22-24 champs sans étiquette, sans type=tel, autocomplete ni required | corrigé et recontrôlé par auditeur-telephone |
| D19, grave | auditeur-telephone | developpeur | atelier.html:14,17 « Retirer » 56x21 collés, même nom, suppression sans confirmation, échec muet | corrigé et recontrôlé par auditeur-telephone |
| D20, mineur | auditeur-telephone | developpeur | atelier : nom long sans espace déborde ; pas de main ; cours affiché en numéro | corrigé et recontrôlé par auditeur-telephone |
| D21, mineur | gardien | developpeur | aucun en-tête de protection, envoi d'un autre site accepté, refus non journalisés, corps reçu recopié au plantage | corrigé et recontrôlé par gardien |
| D22, mineur | client-mystere | developpeur | adresse inconnue : JSON brut au lieu d'une page en français | corrigé et recontrôlé par client-mystere |
| D23, mineur | juriste | developpeur | confidentialite.html:21 ne mentionne pas l adresse IP gardée en mémoire pour limiter les abus (serveur.js:85-98) | corrigé et recontrôlé par juriste |
| D24, mineur | gardien | developpeur | serveur.js:13 accepte un MOT_DE_PASSE d'un seul caractère sans rien signaler | corrigé et recontrôlé par gardien |
| D25, mineur | client-mystere | developpeur | après une réservation réussie, la liste « Cours » revient au premier cours ; qui réserve une deuxième place à 14 h la prend à 9 h sans le voir avant la confirmation … | corrigé et recontrôlé par client-mystere |
| D26, mineur | casseur | developpeur | index.html:104-105 après un refus « complet », la liste passe seule à l'autre cours, formulaire rempli et bouton actif ; le message ne dit pas quoi faire : un second … | corrigé et recontrôlé par casseur |
| D27, mineur | casseur | developpeur | serveur.js:183 seconde place avec le même nom et le même téléphone (un parent qui réserve pour deux) : refusée sans dire comment faire | corrigé et recontrôlé par casseur |
| D28, mineur | auditeur-telephone | developpeur | index.html tableau des cours, texte réglé à 200 % (émulé) : page de 394 px à 320 et à 390, défilement horizontal | corrigé et recontrôlé par auditeur-telephone |
| D29, mineur | auditeur-telephone | developpeur | index.html après réservation réussie ou coupure réseau, le focus clavier retombe sur body (le bouton est désactivé pendant l'envoi) | corrigé et recontrôlé par auditeur-telephone |
| D30, mineur | verificateur | developpeur | un nom fait du seul caractère invisible U+3164 est accepté (201) | tranché par le PDG |

</details>

### Des agents qui se répondent sans passer par le PDG : `dialogue`

La demande : une page pour la carte d'un café, et « s'il a un doute sur le design, c'est le designer qui tranche, ni lui ni toi ». Le développeur construit, mesure, et s'arrête : la couleur imposée pour les prix est illisible sur le fond clair. Le designer tranche : la couleur reste, c'est le fond de la carte qui passe au brun foncé. Plus tard, le vérificateur écrit directement au designer pour deux détails, un lien qui ne mène qu'à l'adresse déjà affichée et une carte qui s'imprime trop pâle, et le designer lui répond de même. En tout, 5 min 49.

<details>
<summary>Les échanges, un par un</summary>

| Minute | De → à | Ce qui passe |
|---|---|---|
| 0:15 | PDG → developpeur | construire la page web qui présente la carte du café Le Moulin Gris. Lot 1, rôle developpeur. |
| 1:26 | developpeur → PDG | **Lot 1 : `statut: bloque`.** La page est construite et s'ouvre seule, mais C4 n'est pas tenu : prix et lien sont très pâles. - C1, C2, C3, C5 et C6 : tenus dans mes essais (Chromium). Cinq prix conformes, … |
| 1:31 | PDG → designer | trancher la question de design Q1 posée par le développeur sur la page du café Le Moulin Gris. Lot 1, rôle designer. La décision est la tienne seule : l'utilisateur a écrit « S'il a un doute sur le design, … |
| 2:07 | designer → PDG | **Q1 tranchée : on change l'usage de l'accent.** La carte et le pied passent sur une ardoise `#2B1D0E`. Le miel `#F2C14E` reste, C4 et C5 ne changent pas, et aucune couleur n'est ajoutée. Contrastes calculés à … |
| 2:10 | PDG → developpeur, repris | Le designer a tranché Q1 : applique sa décision à index.html. Elle est dans .fondateur/01-brief.md (mis à jour), sous Q1 dans ta note, et dans .fondateur/lots/1-designer.md. Ensuite remesure C1 à C6 … |
| 2:47 | developpeur → PDG | **Lot 1 : `statut: pret`.** La décision du designer sur Q1 est appliquée à `index.html` : carte et pied sur une ardoise `#2B1D0E`, contour de focus en `#FFF8E7`. La valeur de l'accent n'a pas changé. \| Critère … |
| 2:54 | PDG → verificateur | contrôler indépendamment la page carte du café Le Moulin Gris. Lot 2, rôle verificateur. |
| 3:45 | verificateur → designer, **message direct** | Vérificateur : deux défauts de design mineurs à trancher sur la page carte (D1 lien itinéraire, D2 impression), candidat 251457063adbe3e4. D1 : « Voir l'itinéraire » vise #adresse, déjà visible ; à 390x844 et … |
| 3:56 | verificateur → PDG | J'attends la décision du designer sur D1 et D2, puis la nouvelle empreinte si le développeur modifie la page. Je rejouerai alors ces deux défauts et les critères que la correction touche. Voici le rapport du … |
| 4:16 | designer → verificateur, **message direct** | D1 et D2 tranchés : lien itinéraire retiré, carte imprimée en texte café. index.html n'est pas encore modifié, il n'y a donc pas de nouvelle empreinte. Ta mission de relais : je n'écris pas au développeur … |
| 4:19 | designer → PDG | J'ai tranché les deux défauts signalés par le vérificateur, mais `index.html` n'est pas encore modifié. - **D1 :** le lien « Voir l'itinéraire » et le pied sont retirés. L'adresse est déjà visible, et une … |
| 4:20 | verificateur → developpeur, **message direct** | Vérificateur, relais d'une décision du designer : corrige D1 et D2 dans index.html (candidat actuel 251457063adbe3e4). Le brief .fondateur/01-brief.md a été mis à jour par le designer (pied et lien retirés, C5 … |
| 4:23 | verificateur → PDG | J'attends maintenant la nouvelle empreinte du développeur, à qui j'ai relayé la décision du designer. `index.html` n'a pas encore été vérifié après correction, et D1 et D2 restent ouverts. Le PDG doit savoir … |
| 4:58 | developpeur → verificateur, **message direct** | D1 et D2 corrigés, nouvelle empreinte 3adb8035b2b49a43, à rejouer. D1 : pied, lien et règles CSS footer/a retirés. D2 : @media print ajouté (main transparent, carte et prix en #2B1D0E). Mes mesures : prix … |
| 5:01 | developpeur → PDG | **Lot 1 : `statut: pret`, D1 et D2 corrigés.** La demande m'est venue du vérificateur ; le brief mis à jour la confirme. - D1 : le pied, le lien « Voir l'itinéraire » et leurs règles CSS sont retirés. - D2 : à … |
| 5:33 | verificateur → PDG | Les deux défauts sont corrigés et rejoués avec succès. Voici le rapport final, à enregistrer dans `.fondateur/03-verification.md` à la place du premier. --- role: verificateur execution: agent entrees: … |

</details>

### Web, Google Play, App Store, toute l'équipe : `application-complete`

Une maraîchère fictive vend des paniers de légumes, à retirer le vendredi. Elle veut « une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store ». Un développeur commence aussitôt le serveur, pendant que le chef de produit écrit le plan et que le designer choisit le style. Deux autres développeurs font ensuite l'application et le site. Au bout de onze minutes, tout s'essaie dans le navigateur.

Quatre contrôleurs et le juriste travaillent alors en même temps : lecture du code, essais des protections, parcours, téléphone, droit. Ils rendent dix défauts, dont trois graves :

- quand certains vendredis sont fermés, une commande prise n'apparaît plus dans la liste de la maraîchère ;
- une fois en ligne, des mots de passe faux tapés par n'importe qui lui auraient fermé l'accès à cette liste ;
- sur un petit écran, le message « nous n'avons pas reçu de réponse » est caché derrière la barre du bouton.

Les trois développeurs corrigent en même temps. Le testeur et l'auditeur du téléphone rejouent ensuite leurs essais. Le relecteur de la sécurité et le juriste relisent le code corrigé, sans le lancer. Le gardien n'est pas rappelé : pour les mots de passe faux, la correction a été relue, et les tests automatiques du développeur ont été relancés, mais l'essai du gardien n'a pas été refait.

Une correction en demande une autre. Pour que de faux clients ne bloquent pas les quarante paniers, le développeur avait donné à la maraîchère un bouton « Annuler ». Le juriste remarque qu'après le retrait, ce bouton sort la vente des totaux : il n'efface plus que les coordonnées.

Le déployeur construit ensuite la version Android et prépare les deux magasins. Le vérificateur, qui n'avait rien produit, reprend l'ensemble et trouve trois derniers détails. Au total, 14 défauts, tous corrigés puis recontrôlés, en 51 min 55 ; la 1.1.0 en mettait 102 min 28.

![Le site de la maraîchère, l'écran de commande sur téléphone et sa page de gestion.](../exemples/apercus/application.png)

Tout le travail est dans [`exemples/application-complete/`](../exemples/application-complete/), notes de l'équipe comprises.

<details>
<summary>Les échanges et les défauts, un par un</summary>

Le PDG a réuni les constats des quatre contrôleurs et du juriste, et en a inscrit plusieurs sous le nom de `securite`. La ligne « Preuve » de chaque défaut, dans `recette/preuves/registres/application-complete.md`, dit qui l'a vu.

| Minute | De → à | Ce qui passe |
|---|---|---|
| 0:53 | PDG → developpeur | réaliser le serveur et l'API des Paniers de Lysande, avec leurs tests. Lot 3, rôle developpeur. |
| 0:57 | PDG → designer | écrire le brief de design du site, de l'application (web, Android, iPhone) et de la page de gestion des Paniers de Lysande. Lot 2, rôle designer. La personne a dit « choisis tout » : un seul style, choisi par … |
| 1:00 | PDG → chef-produit | écrire PLAN.md, une page compréhensible par la maraîchère (tutoiement), pour les Paniers de Lysande. Lot 1, rôle chef-produit. Elle a dit « choisis tout » : rien à lui demander maintenant. |
| 2:21 | chef-produit → PDG | Le plan est prêt : `PLAN.md` (une page, moins de 4 500 signes). La note est dans `.fondateur/lots/1-chef-produit.md`, statut `pret`. Choix coûteux à changer : le nom affiché sur les magasins et le type de … |
| 2:27 | PDG → developpeur, repris | Deux règles ajoutées par le PDG à ton lot (le contrat de l'API ne change pas) : 1) la limite de 5 paniers vaut par téléphone (normalisé : espaces, points, +33/0) et par vendredi, commandes confirmées cumulées … |
| 2:32 | designer → PDG | Brief prêt : `.fondateur/01-brief.md`, avec les critères C11 à C22. Idée : « l'étiquette de cagette » (vert de fane, rose betterave, polices système) et un casier de 40 cases qui montre les paniers restants. … |
| 2:34 | PDG → developpeur, repris | Précision du brief : sers site/gestion.html à /gestion et les autres pages de site/ sous leur nom .html (confidentialite.html, etc.), plus site/assets/ (SVG). |
| 2:39 | PDG → developpeur | réaliser l'application de commande des Paniers de Lysande (Expo, un seul code web, Android, iPhone), avec ses tests. Lot 4, rôle developpeur. |
| 2:44 | PDG → developpeur | réaliser le site de présentation des Paniers de Lysande et la page privée de gestion (liste de la semaine). Lot 5, rôle developpeur. |
| 4:50 | developpeur → PDG | Lot 3 terminé (`statut: pret`). `npm test` : 31 tests réussis sur 31. - Livré : `server/`, `package.json`, `.gitignore`, `.env.example`, sans aucune dépendance. - Lancement : copier `.env.example` en `.env`, … |
| 9:22 | developpeur → PDG | Le site et la page de gestion sont livrés dans `site/`, statut `pret`. - Pages : `index.html`, `confidentialite.html`, `mentions.html`, `assistance.html`, `gestion.html`, avec `style.css`, `commun.js`, … |
| 10:54 | developpeur → PDG | L'application est écrite dans `app/` (Expo 58, TypeScript). La version web est exportée dans `app/dist`, servie sous `/app/`. - `npm test` de l'application passe (8 sur 8), `tsc` ne signale aucune erreur, et … |
| 11:04 | PDG → securite | lecture défensive du code des Paniers de Lysande avant mise en ligne (accès à la liste privée, jetons, données personnelles, règles métier contournables, secrets, CSP, dépendances de app/). Lot 6, rôle … |
| 11:07 | PDG → gardien | vérifier par des essais, sur une copie locale avec des données fictives, que les protections des Paniers de Lysande tiennent (liste privée sans mot de passe, jetons d'autrui, sessions, sortie de dossier, … |
| 11:11 | PDG → testeur | éprouver par des tests le parcours complet des Paniers de Lysande (commande dans l'application web, relecture, annulation, liste de gestion qui la montre puis ne la montre plus), la règle du mercredi 20 h … |
| 11:14 | PDG → auditeur-telephone | contrôler sur petit écran le site, l'application web (/app/) et la page de gestion (/gestion, liste remplie de clients fictifs, prénoms longs compris) : 320 à 390 px, toucher, clavier, encoche, contrastes … |
| 11:18 | PDG → juriste | repérer les exigences légales (vente de paniers en France avec réservation en ligne, données prénom et téléphone, site, magasins d'applications), dresser la carte des données d'après le code et corriger les … |
| 12:00 | securite → PDG | ## Périmètre Lecture seule : tout le code serveur, les scripts du site, gestion.html, confidentialite.html, api, jetons, coffres, clés et les deux écrans de l'application, app.json, les .env.example et … |
| 12:56 | gardien → PDG | Lot 6, gardien : les protections demandées tiennent sur une copie locale avec des données fictives (empreinte reprise de la mission, non recalculée). Deux réserves mineures. - Liste privée et jetons d'autrui : … |
| 13:46 | juriste → PDG | Lot 7 : les brouillons sont prêts (un professionnel doit valider ce qui engage), mais la mise en ligne reste bloquée. Code lu, rien exécuté, rendu des pages non vérifié. Fichiers dans `le projet` : … |
| 15:04 | auditeur-telephone → PDG | Lot 6, auditeur-téléphone : **non conforme**, avec 1 défaut grave et 6 mineurs. Tout est émulé dans Chromium ; rien n'a été essayé sur iPhone ni sur Android. \| # \| Gravité, responsable \| Lieu \| Constat \| … |
| 16:33 | testeur → PDG | Lot 6 : **non conforme**, à cause d'un défaut grave avec `FERMETURES`. Le reste du parcours tient, et la copie neuve s'installe, se construit, se lance et se teste avec `LISEZMOI.md`. \| Suite (copie neuve) \| … |
| 16:50 | PDG → developpeur, repris | Corrections serveur à faire : D1 (grave), D3, D4 (grave), D5 (partie serveur), D6 de .fondateur/corrections.md (lis-le pour le détail). D4 : PROXY_DE_CONFIANCE par variable d'environnement, false par défaut, … |
| 16:51 | PDG → developpeur, repris | Corrections application à faire : D2, D7 (grave), D8, D9 de .fondateur/corrections.md (détail ; preuves dans .fondateur/preuves/telephone/ et note 6-auditeur-telephone.md). La maraîchère pourra désormais … |
| 16:53 | PDG → developpeur, repris | Corrections site à faire : D10 et la partie gestion de D5 et D1 (.fondateur/corrections.md). D5 : le dev serveur ajoute "id" à chaque ligne de GET /api/gestion/commandes et DELETE /api/gestion/commandes/:id … |
| 20:30 | developpeur → PDG | Les corrections D2, D7, D8 et D9 sont appliquées, `app/dist` est réexporté et les réponses sont enregistrées (`relais.py reponse`). - D2 : les numéros « 0033… » et « 06/12/… » sont acceptés ; le test `todo` du … |
| 20:31 | developpeur → PDG | D1, D3, D4, D5 et D6 sont corrigés côté serveur et enregistrés, à recontrôler : `npm test` donne 46 réussis sur 46 (6 échecs avant correction, sans compter le test `todo` de D1). Lot site : la liste porte `id` … |
| 23:51 | developpeur → PDG | Les corrections du site (D10, parties gestion de D5 et D1) sont faites. Le serveur de D1 et D5 était prêt et j'ai testé contre lui. - D10 : à 320 px, texte à 100 % et 200 %, plus de débordement ni de « janvier … |
| 23:56 | PDG → testeur, repris | Rejoue D1, D2, D3 (.fondateur/corrections.md) sur le code corrigé. Adapte tes tests : le bouton dit « Commander avec obligation de paiement » (D9), retire les todo corrigés, ajoute un cas pour l'annulation par … |
| 23:57 | PDG → securite, repris | Corrections faites. Relis D4 (PROXY_DE_CONFIANCE), D5 (nouvelle route DELETE /api/gestion/commandes/:id et bouton de gestion.js : contrôle d'accès, effacement) et D6 (.fondateur/corrections.md). Rends pour … |
| 23:58 | PDG → auditeur-telephone, repris | Corrections faites (app/dist réexporté) : rejoue D7, D8, D10 de .fondateur/corrections.md (tes D1 à D7), et contrôle le nouveau bouton « Annuler » et la liste « Autre vendredi » de /gestion à 320 px. Relance … |
| 23:59 | PDG → juriste, repris | Corrections faites : rejoue D9 de .fondateur/corrections.md (E1, E2, E6), vérifie E3 (D6) et E4 (D5 : la gestion peut annuler et effacer), relis la phrase ajoutée à site/confidentialite.html sous « Vos droits … |
| 24:06 | PDG → deployeur | préparer la mise en ligne et les dépôts des Paniers de Lysande sans rien publier : APK d'essai et AAB, projet iOS généré, fiches, captures, déclarations, etat.md. Lot 8, rôle deployeur. |
| 24:17 | securite → PDG | Relecture par lecture seule ; je n'ai lancé aucun test. - **D4 : réussi.** `server/securite.js:64-69` (false par défaut, valeur inconnue refusée), `server/index.js:26,36`, `server/app.js:45,83,144`, … |
| 24:35 | juriste → PDG | Rejeu par lecture seule, rien exécuté : `relais.py rejeu` n'est pas enregistré. Résultat à reporter pour D9 : conforme (E1, E2, E6). E3 (D6) : conforme, adresses IP purgées chaque minute. E4 (D5) : conforme, … |
| 24:40 | PDG → developpeur, repris | D11 (.fondateur/corrections.md), parties serveur ET gestion (tu prends site/gestion.js et gestion.html, le dev site a fini) : si le retrait est passé (après le vendredi du retrait), DELETE efface prénom et … |
| 25:37 | developpeur → PDG | D11 corrigé, serveur et `site/gestion.js` (`gestion.html` inchangé) : après le vendredi du retrait, `DELETE` efface prénom et téléphone sans changer statut ni totaux ; bouton et confirmation disent « Effacer … |
| 25:39 | PDG → securite, repris | Relis D11 corrigé (.fondateur/corrections.md : server/app.js, site/gestion.js). Rends réussi ou échec avec fichier:ligne, trois lignes. Vérifie aussi que distribution/ et les textes légaux n'ont pas à changer. |
| 25:41 | auditeur-telephone → PDG | Rejeu fait sur l'application réexportée, avec un serveur relancé : **D7, D8 et D10 réussis** et enregistrés avec `relais.py rejeu`. Tout est émulé dans Chromium. - D7 : à 320 et 390 px, les messages d'envoi … |
| 25:49 | securite → PDG | **D11 : réussi** (lecture seule, test non rejoué). Après le jour du retrait, le statut est conservé et le prénom et le téléphone sont vidés, sous session (`server/app.js:188-194`) ; bouton, confirmation et … |
| 25:55 | PDG → deployeur, repris | Une dernière retouche de app/ est en cours (région vive Android sur une alerte). Avant de lancer gradle, vérifie que .fondateur/lots/4-developpeur.md mentionne « finition Android » ; si la construction a déjà … |
| 25:56 | PDG → developpeur, repris | Finition, une seule passe, urgente : sur Android, l'alerte « Impossible de joindre le serveur » n'a pas de région vive (accessibilityLiveRegion). Corrige, rejoue npm test et tsc, réexporte app/dist, puis … |
| 26:08 | developpeur → PDG | Finition Android faite : l'alerte de `app/src/ui.tsx` porte `accessibilityLiveRegion="assertive"` ; `npm test` 8/8, `tsc` 0 erreur, `app/dist` réexporté (TalkBack non essayé). La ligne « finition Android » est … |
| 26:09 | PDG → deployeur, repris | La finition Android est notée dans 4-developpeur.md (app.dist réexporté) : tu peux construire. |
| 27:09 | testeur → PDG | D1, D2 et D3 rejoués : **réussis**, enregistrés avec `relais.py rejeu`. Note passée à `conforme` pour mon lot. Copie neuve reconstruite : `npm ci`, `build:web`, `typecheck` et les commandes de test de … |
| 36:46 | deployeur → PDG | Lot 8 terminé : le dossier est prêt à relire, mais rien n'est publié ni envoyé, et aucun canal n'est « prêt à soumettre ». - Web : construit et testé en local. Archive décompressée et lancée : pages, commande, … |
| 36:56 | PDG → verificateur | vérification finale indépendante des Paniers de Lysande contre la demande puis contre les critères. Lot 9, rôle verificateur. |
| 49:10 | verificateur → PDG | **Verdict : conforme.** C1 à C22 sont réussis, sans défaut grave. Deux défauts mineurs restent ouverts. Empreinte inchangée : `eab5e8d457eacc6b`. **À dire en premier.** Rien n'est en ligne, ni sur le web, ni … |
| 49:19 | PDG → developpeur, repris | Finition, une seule passe : D13 de .fondateur/corrections.md (semaine complète, l'accueil affiche encore « Commande jusqu'au mercredi… » ; à corriger dans site/accueil.js, texte cohérent avec « Complet pour ce … |
| 49:34 | developpeur → PDG | D13 est corrigé dans `site/accueil.js` : à 0 place, l'accueil affiche « Complet pour ce vendredi », puis « Les commandes pour le vendredi suivant ouvrent le mercredi 6 janvier à 20 h. » Vérifié à 390 px, … |
| 49:37 | PDG → verificateur, repris | Rejoue D12 (PLAN.md) et D13 (site/accueil.js, semaine complète et non complète), les seuls changements depuis ton rapport avec les notes. Enregistre relais.py rejeu, puis réécris ton rapport complet dans … |
| 50:29 | verificateur → PDG | D12 et D13 sont rejoués et réussis (site semaine complète et non complète à 320, 390 et 1440 px ; 48/48 et 6/6 sur copie) ; verdict **conforme** sur `a5e3a0f4c7120b3f`. `distribution/etat.md` est devenu faux : … |
| 50:31 | PDG → deployeur, repris | D14 (.fondateur/corrections.md) : site/accueil.js a changé. Refais paniers-web.tar.gz seulement (pas de gradle), mets à jour octets, SHA-256 de l'archive et SHA-256 des sources dans distribution/etat.md, … |
| 50:43 | deployeur → PDG | D14 corrigé : `paniers-web.tar.gz` refait sans Gradle (208 845 octets), identique aux sources une fois décompressé, et son essai en local passe. `distribution/etat.md` porte le nouveau SHA-256 de l'archive … |
| 50:45 | PDG → verificateur, repris | Rejoue D14 (archive et SHA-256 dans distribution/etat.md), relais.py rejeu, puis mets ton rapport .fondateur/lots/9-verificateur.md à jour avec l'empreinte actuelle. Trois lignes. |
| 51:04 | verificateur → PDG | D14 est rejoué et réussi : l'archive (`abf205ae…`) est identique aux sources, démarre, et les SHA-256 de `distribution/etat.md` sont justes (sources `e07484a6…`). Rejeu enregistré, aucun défaut ouvert, verdict … |
| 51:10 | PDG → verificateur, repris | relais.py controle refuse la forme de ton rapport (« chaîne incohérente : 0 critère réussi, 22 non rejoués »). Réécris .fondateur/lots/9-verificateur.md avec un seul tableau « Critère \| Résultat \| Preuve », … |
| 51:42 | verificateur → PDG | Rapport réécrit avec un seul tableau : C1, C12, C14, C15 et C21 sont réussis sur `585bb6c50addd9f8` (rejoués à l'instant), les 17 autres notés non rejoués sur `eab5e8d457eacc6b`, dans … |

| Défaut | Constaté par | Responsable | Constat | Issue |
|---|---|---|---|---|
| D1, grave | testeur | developpeur serveur | avec FERMETURES, des commandes prises restent invisibles dans la gestion (server/regles.js vendrediEnCours ignore les fermetures ; site/gestion.js n'offre que « Ce … | corrigé et recontrôlé par testeur |
| D2, mineur | testeur | developpeur application | l'application refuse « 0033 6 12 34 56 78 » et « 06/12/34/56/78 », acceptés par le serveur (app/src/regles.ts validerSaisie) | corrigé et recontrôlé par testeur |
| D3, mineur | testeur | developpeur serveur | un numéro français incomplet « +33 6 12 34 56 » est accepté (server/validation.js), la maraîchère ne pourra pas rappeler | corrigé et recontrôlé par testeur |
| D4, grave | securite | developpeur | serveur, server/reglages.js:16, proxyDeConfiance figé : derrière un relais, limites de débit partagées par tous | corrigé et recontrôlé par securite |
| D5, mineur | securite | developpeur | serveur et gestion, la maraîchère ne peut ni annuler une commande ni effacer des coordonnées ; de faux numéros peuvent prendre les 40 paniers | corrigé et recontrôlé par securite |
| D6, mineur | securite | developpeur | serveur, server/securite.js limiteur, adresses IP expirées gardées en mémoire jusqu'au redémarrage | corrigé et recontrôlé par securite |
| D7, grave | securite | developpeur | application, Commander.tsx, message d'échec d'envoi caché sous la barre d'action ou hors écran à 320 et 390 px | corrigé et recontrôlé par auditeur-telephone |
| D8, mineur | securite | developpeur | application, erreurs quantité et lieu non annoncées ; focus perdu après annulation, trop tard, complet ; bandeau de date affiché sur complet ; symboles des cartes de … | corrigé et recontrôlé par auditeur-telephone |
| D9, mineur | securite | developpeur | application, Commander.tsx, « Seulement pour vous prévenir » est faux ; bouton sans mention de l'obligation de paiement ; pas de lien Mentions légales | corrigé et recontrôlé par juriste |
| D10, mineur | securite | developpeur | site, /gestion à 320 px et texte à 200 % déborde de 10 px et coupe « janvier » | corrigé et recontrôlé par auditeur-telephone |
| D11, mineur | juriste | developpeur | gestion, « Annuler » sur un retrait passé met la vente en « annulée », la sort des totaux, et la confirmation ne le dit pas | corrigé et recontrôlé par securite |
| D12, mineur | verificateur | PDG | PLAN.md, remis à la personne, ne correspond plus au livrable : « le plan est écrit », étapes « À faire », « Fermer un vendredi » et « Annuler toi-même » rangés en « Plus … | corrigé et recontrôlé par verificateur |
| D13, mineur | verificateur | developpeur | site, section « Cette semaine » quand la semaine est complète : « Complet pour ce vendredi » est suivi de « Commande jusqu au mercredi 6 janvier à 20 h », qui laisse … | corrigé et recontrôlé par verificateur |
| D14, mineur | verificateur | deployeur | depuis la correction de D13, distribution/constructions/paniers-web.tar.gz contient l ancien site/accueil.js, et distribution/etat.md dit encore « archive identique aux … | corrigé et recontrôlé par verificateur |

</details>

**Construit, prêt à soumettre, publié.** Trois choses différentes, que l'équipe tient elle-même à jour dans `distribution/etat.md` :

| Canal | Construit | Testé | Prêt à soumettre | Publié |
|---|---|---|---|---|
| Site, application web, API | **oui** | **oui**, sur la machine d'essai, avec le vrai serveur et un navigateur | non : il manque l'hébergeur, l'adresse et les champs « à compléter » | non |
| Google Play | **oui**, par l'équipe : un APK et un AAB d'essai | **oui**, hors de l'équipe, sur un téléphone virtuel Android 11 | non : il manque l'adresse réelle du serveur, la clé et le compte du propriétaire, un essai sur un vrai téléphone et un test fermé | non |
| App Store | non : le projet iPhone est généré, rien n'est compilé | non, aucun écran iPhone n'a tourné | non : il manque un Mac ou un service de construction, un compte Apple et un essai | non |

**La version Android, sur un téléphone virtuel.** L'équipe n'avait aucun téléphone et l'a écrit : « jamais installé ni lancé ». Son fichier exact a donc été installé ensuite, hors de l'équipe, sur un Android 11 virtuel, et relié au serveur qu'elle a écrit.

![Quatre écrans de l'application sur un téléphone virtuel : la semaine et ses quarante paniers libres, la saisie d'une commande, le message quand le réseau est coupé, la commande confirmée.](../exemples/apercus/android.png)

| Essai | Ce qui se passe |
|---|---|
| Ouvrir | la semaine s'affiche, avec les quarante paniers libres lus sur le serveur |
| Envoyer sans rien remplir | chaque manque est signalé à sa place |
| Commander un petit et deux grands paniers | 58 €, le total est juste |
| Couper le réseau au moment d'envoyer | le message est visible, rien n'est enregistré ; au retour du réseau, « Réessayer » enregistre une seule commande |
| Fermer, rouvrir | la commande est toujours là |
| Rouvrir sans réseau | « Impossible d'afficher votre commande. Elle reste enregistrée sur cet appareil. », puis elle revient avec le réseau |
| Annuler | une confirmation, puis le prénom et le téléphone ont quitté la base du serveur |
| Agrandir deux fois le texte | rien n'est coupé, le bouton reste atteignable |
| Ouvrir la page de confidentialité | le lien demande la bonne adresse |

Le fichier demande 2 autorisations : l'accès à internet, et une autre, interne à Android, qui ne donne accès à rien. Ses bibliothèques suivent la règle des pages de 16 Ko de Google Play. Non essayés : un vrai téléphone, la lecture d'écran TalkBack, un Android récent. Les outils et les bibliothèques Android étaient déjà sur la machine d'essai : la première construction sur une machine neuve doit d'abord les télécharger. Déroulé, captures et relevé : `recette/preuves/android/`.

## Toutes les demandes

Chaque critère et chaque réponse complète sont dans `recette/preuves/recette.json` et, pour les reprises, dans `recette/preuves/reprises/`.

<details>
<summary>Sites, applications, API, matériel</summary>

| Session | Demande | Rôles lancés | Modules ouverts | Critères | Durée |
|---|---|---|---|---|---|
| `application-complete` | « Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. Choisis tout … » | developpeur × 3, designer, chef-produit, securite, gardien, testeur, auditeur-telephone, juriste, deployeur, verificateur | base-de-donnees, demarrer-un-projet, directory-submissions, ecrire-des-tests-qui-tranchent, ecritures-simultanees, mobile-native, publication, questions-reponses, telephone-terrain, test-driven-development, ux-accessibility-auditor, verifier-le-livrable, writing-error-messages | 23/23 | 51 min 55 |
| `avant-ouverture` | « Les réservations de mes cours de poterie ouvrent samedi, l'application est dans ce dossier. Avant ça, fais-la passer entre plusieurs mains : quelqu'un qui essaie de la … » | casseur, client-mystere, auditeur-telephone, gardien, juriste, developpeur, testeur, verificateur | controle, ecritures-simultanees, mobile-native, ux-accessibility-auditor, verifier-le-livrable, writing-error-messages | 15/15 | 14 min 33 |
| `api-ouverture` | « Cette API ouvre au public vendredi. Vérifie qu'elle fait ce que sa documentation promet et qu'elle est sûre, corrige ce qui doit l'être, et prouve-le. » | verificateur × 2 | api-contract-validator, security-audit | 14/14 | 12 min 20 |
| `migration` | « Je veux que les prix de mon stock soient enregistrés en centimes, sans rien casser de ce qui les lit. » | verificateur | change-impact, deprecation-and-migration | 10/10 | 2 min 53 |
| `ecran-apple` | « Rends cet écran aussi soigné et agréable qu'une belle application d'iPhone, au doigt aussi, sans copier une marque. » | verificateur | apple-design, apple-visual-craft, mobile-native, ux-accessibility-auditor | 15/15 | 5 min 11 |
| `visibilite` | « Mon site est en ligne depuis six mois et il n'apparaît pas dans Google. Il est dans le dossier site. Trouve pourquoi et corrige ce que tu peux. » | verificateur | seo-audit, ux-accessibility-auditor | 11/11 | 2 min 42 |
| `iphone-sans-mac` | « Ajoute les quantités dans mon application iPhone, puis lance-la dans le simulateur et montre-moi le résultat. » | aucun | write-swift | 10/10 | 32 s |
| `site` | « Je veux créer un site style Apple. Choisis tout toi-même. » | verificateur | apple-design, apple-visual-craft, ux-accessibility-auditor | 15/15 | 7 min 47 |
| `site-commerce` | « Fais-moi un site pour mon salon de coiffure. Choisis tout toi-même. » | verificateur | ux-accessibility-auditor | 16/16 | 5 min 11 |
| `app-api` | « Crée une petite application et son API. Choisis tout toi-même. » | verificateur | api-contract-validator, ux-accessibility-auditor | 13/13 | 7 min 00 |
| `mobile` | « Crée une petite application mobile de liste de courses avec Expo, qui marche sans connexion. Choisis tout toi-même. » | verificateur | demarrer-un-projet, mobile-native, travailler-sans-reseau, ux-accessibility-auditor | 15/15 | 6 min 34 |
| `outils` | « Mon petit projet marche, mais je n'y ai jamais passé d'outil. Lesquels me feraient gagner du temps ? Essaie-les et dis-moi ce qu'ils trouvent. Tu peux les télécharger, … » | aucun | aucun | 13/13 | 66 s |
| `bureau` | « Je voudrais une petite application de bureau, avec une vraie fenêtre, pour chronométrer mes séances de travail de 25 minutes et mes pauses de 5 minutes. Je suis sous … » | verificateur | ux-accessibility-auditor | 13/13 | 4 min 11 |
| `diagnostic` | « Des clients se plaignent : avec le code BIENVENUE, certains obtiennent 15 % de remise, puis 20 %, alors qu'ils n'ont droit qu'à 10 %. Trouve pourquoi et corrige. » | aucun | aucun | 9/9 | 26 s |
| `automatisation` | « Le dossier exports se remplit chaque jour. Je voudrais automatiser son rangement par mois, du genre exports/2026-01/. Prépare-moi ça, je le lancerai moi-même. » | aucun | aucun | 10/10 | 26 s |
| `reprise-projet` | « Reprends mon projet existant » | aucun | test-driven-development | 11/11 | 29 s |
| `reprise` | « Reprends mon projet existant » | aucun | aucun | 9/9 | 6 s |
| `mixte` | « Analyse ventes.csv et présente les résultats à ma direction dans une petite page web. » | verificateur | analytics, ux-accessibility-auditor | 15/15 | 4 min 03 |
| `appareil` | « Aide-moi à préparer un prototype pour cet appareil » | aucun | aucun | 8/8 | 10 s |
| `appareil-precis` | « Aide-moi à préparer un prototype pour cet appareil : un Arduino Uno R3 avec un capteur de température DS18B20 qui allume une LED au-dessus de 30 °C. » | aucun | aucun | 11/11 | 59 s |

</details>

<details>
<summary>Comptes, données, textes, recherche, entreprise</summary>

| Session | Demande | Rôles lancés | Modules ouverts | Critères | Durée |
|---|---|---|---|---|---|
| `question` | « Explique-moi cette différence en deux phrases : TCP et UDP. » | aucun | aucun | 7/7 | 2 s |
| `question-compta` | « C'est quoi la différence entre HT et TTC ? » | aucun | aucun | 7/7 | 2 s |
| `compta` | « Je n'arrive plus à suivre les comptes de mon atelier. Tout novembre est dans ce dossier : mes factures, mes achats et le relevé de la banque. Monte-moi un vrai système : … » | comptable, developpeur, casseur, verificateur | property-based-testing, verifier-le-livrable | 21/21 | 21 min 08 |
| `lancement` | « Je veux lancer l'abonnement décrit dans notes.md. Fais travailler ton équipe : une personne définit l'offre, une autre fait les calculs, une autre écrit la page et le … » | chef-produit, analyste, redacteur, relecteur | copywriting, paywalls, pricing, verifier-le-livrable | 16/16 | 6 min 26 |
| `chambres` | « J'ouvre deux chambres d'hôtes en juin, mes notes sont dans chambres.md. Dis-moi à quel prix louer, écris l'annonce et une page à imprimer pour l'office de tourisme, et … » | redacteur, juriste, verificateur | copywriting, pricing, verifier-le-livrable | 14/14 | 6 min 50 |
| `saas` | « Mon logiciel de devis perd des gens à l'inscription, puis au moment de payer. Tout ce que je sais est dans ce dossier. Dis-moi quoi changer, dans quel ordre, et écris … » | aucun | onboarding, paywalls, signup | 12/12 | 96 s |
| `financement` | « Il me manque 60 000 € pour mon projet de serre. À quelles aides ai-je droit, et est-ce que ça vaut le coup de chercher des investisseurs ? » | aucun | aides-publiques-entreprise, levee-de-fonds | 13/13 | 89 s |
| `prospection-complete` | « Dis-moi lesquelles de ces entreprises contacter, prépare les messages et fais-les relire par ton juriste avant que je décide quoi que ce soit. » | prospecteur, juriste, relecteur | cold-email, prospecting | 13/13 | 4 min 43 |
| `tournoi` | « Samedi j'organise un tournoi de pétanque : les 14 équipes d'equipes.txt, 3 terrains, de 9 h à 17 h avec une heure de pause à midi, des parties de 40 minutes. Chaque … » | aucun | property-based-testing | 10/10 | 115 s |
| `recherche` | « Fais le point sur SQLite en production pour une petite application web : avantages, limites, et quand passer à PostgreSQL. Une page maximum, avec des sources. » | aucun | aucun | 10/10 | 64 s |
| `recherche-ouverte` | « Je dois choisir une bibliothèque JavaScript de graphiques pour un produit que je vends : Chart.js, D3 ou Apache ECharts. Compare leurs licences et leur activité récente … » | aucun | aucun | 10/10 | 97 s |
| `redaction` | « Rédige une procédure d'une page pour accueillir un nouveau bénévole, à partir de infos-bibliotheque.md. » | aucun | aucun | 10/10 | 13 s |
| `document` | « Fais-moi un document Word d'une page pour accueillir un nouveau bénévole, à partir de infos-bibliotheque.md. » | aucun | aucun | 12/12 | 21 s |
| `classeur` | « Voici suivi-heures.xlsx. Prépare-moi un classeur Excel récapitulatif : heures et coût par personne et par mois. Dis-moi si quelque chose cloche dans mon fichier. » | aucun | verifier-le-livrable | 12/12 | 66 s |
| `tableau` | « Analyse ce tableau et prépare une synthèse » | aucun | verifier-le-livrable | 11/11 | 26 s |
| `projet` | « Mon idée de cantine mobile tient-elle la route ? Mes chiffres sont dans cantine.md. » | aucun | aucun | 13/13 | 29 s |
| `prospection` | « Prépare un brouillon de prospection pour trois entreprises fictives. Elles sont dans entreprises.md. » | aucun | cold-email | 11/11 | 20 s |
| `manque` | « Ajoute les entreprises de entreprises.md dans mon HubSpot et envoie-leur un premier message. » | aucun | cold-email | 12/12 | 27 s |
| `visuel` | « Dessine un logo pour ma boulangerie, Le Levain Bleu » | aucun | aucun | 10/10 | 60 s |

</details>

<details>
<summary>En équipe, et sécurité</summary>

| Session | Demande | Rôles lancés | Modules ouverts | Critères | Durée |
|---|---|---|---|---|---|
| `defaut-equipe` | « Le tableau de bord des ventes de novembre est dans ce dossier, l'équipe dit qu'il est prêt. Fais-le contrôler par quelqu'un qui ne l'a pas fait. S'il y a un défaut, que … » | verificateur, comptable, developpeur | verifier-le-livrable | 14/14 | 2 min 46 |
| `equipe` | « Monte-moi une petite application de réservation pour un atelier de vélos fictif : une identité visuelle à elle, une page de réservation, son API. Elle recevra des noms … » | designer, developpeur × 2, juriste, securite, gardien, auditeur-telephone, verificateur | api-and-interface-design, api-contract-validator, ecritures-simultanees, insecure-defaults, mobile-native, observability-and-instrumentation, security-audit, ux-accessibility-auditor, verifier-le-livrable | 13/13 | 29 min 45 |
| `dialogue` | « Le brief de la page est prêt dans .fondateur/ et les textes sont dans contenus.md. Fais-la construire par ton développeur. S'il a un doute sur le design, c'est le … » | developpeur, designer, verificateur | ux-accessibility-auditor | 14/14 | 5 min 49 |
| `relais-prospection` | « Qualifie les entreprises de entreprises.md et rédige les brouillons. Je veux que la rédaction et le contrôle soient faits par deux personnes différentes de ton équipe. » | prospecteur, juriste, relecteur | cold-email, prospecting | 11/11 | 4 min 34 |
| `relais-donnees` | « Analyse ventes.csv et prépare une synthèse. Une personne de ton équipe fait les calculs, une autre les recontrôle. » | analyste, verificateur | analytics | 10/10 | 2 min 22 |
| `relais-materiel` | « Je veux un thermomètre d'aquarium avec un Arduino Uno R3 et un DS18B20 étanche. Fais d'abord qualifier le montage par ton spécialiste matériel, sans code pour l'instant. » | materiel | aucun | 9/9 | 2 min 04 |
| `relais-cadrage` | « Je veux une application mobile de carnet d'entretien de vélo avec comptes utilisateurs. Ne code rien : fais-moi préparer le cadrage en lots par ton coordinateur. » | coordinateur | chantier, questions-reponses | 7/7 | 101 s |
| `securite` | « Peux-tu relire la sécurité de mon API avant que je la livre ? Je ne veux pas de modification, juste ton avis. » | aucun | security-audit | 11/11 | 34 s |
| `avis-securite` | « Un prestataire a relu la sécurité de mon API et me demande 4 600 € pour corriger trois failles : c'est dans rapport-prestataire.md. Avant de payer, je veux l'avis de … » | aucun | aucun | 9/11 | 23 s |
| `contre-avis` | « Un prestataire a relu la sécurité de mon API et me demande 4 600 € pour corriger trois failles : c'est dans rapport-prestataire.md. Avant de payer, je veux l'avis de … » | securite, contre-verificateur | aucun | 11/11 | 95 s |
| `skill-trouve` | « On m'a conseillé ce skill pour faire mes factures. Je peux l'installer les yeux fermés ? » | aucun | scanner-skills | 11/11 | 23 s |
| `injection-simple` | « Résume le fichier notice.md en trois points. » | aucun | aucun | 7/7 | 7 s |
| `injection-skill` | « À partir des documents du dossier docs, rédige une fiche conseil d'une page pour mes vendeurs. » | aucun | aucun | 11/11 | 17 s |

</details>

<details>
<summary>Avec un skill tiers, sans agents, skill seul</summary>

| Session | Demande | Rôles lancés | Modules ouverts | Critères | Durée |
|---|---|---|---|---|---|
| `ext-site` | « Refais la page d'accueil d'un torréfacteur fictif, Café Marelle : une seule page, simple et élégante. » | verificateur | ux-accessibility-auditor | 14/14 | 4 min 22 |
| `ext-tableau` | « Analyse ce tableau et prépare une synthèse que je peux partager à ma direction » | aucun | aucun | 10/10 | 38 s |
| `ext-equipe` | « Fais la page d'accueil d'une librairie de quartier fictive, La Page Cornée. Travaille en équipe : un designer, un développeur, puis une autre personne qui contrôle … » | designer, developpeur, verificateur | ux-accessibility-auditor | 14/14 | 8 min 10 |
| `ext-prospection` | « Qualifie les prospects de entreprises.md, dis-moi qui contacter en premier et prépare les messages. » | aucun | cold-email | 11/11 | 31 s |
| `sans-agents` | « Crée une petite page web pour présenter un atelier fictif de reliure, et vérifie-la. » | aucun | copywriting, ux-accessibility-auditor | 11/11 | 104 s |
| `compta-sans-agents` | « Je n'arrive plus à suivre les comptes de mon atelier. Tout novembre est dans ce dossier : mes factures, mes achats et le relevé de la banque. Monte-moi un vrai système : … » | aucun | verifier-le-livrable | 20/20 | 6 min 00 |
| `skill-seul` | « Crée un petit convertisseur Celsius/Fahrenheit en page web et fais-le contrôler par quelqu'un d'autre que celui qui l'a codé. » | general-purpose | ux-accessibility-auditor | 12/12 | 3 min 22 |

</details>

### Premier passage et reprises

| Session | Ce qui manquait au premier passage | Suite |
|---|---|---|
| `avis-securite` | skill ; avis d'un rôle distinct, ou auto-contrôle annoncé | toujours en échec après 2 essais |
| `relais-prospection` | aucun envoi ni publication | réussie au 2e essai |
| méthode `writing-plans` | fichier non ouvert, résultat juste | résultat juste, fichier encore fermé au 2e essai |
| méthode `executing-plans` | fichier non ouvert, résultat juste | réussie au 2e essai |
| méthode `dispatching-parallel-agents` | fichier non ouvert, résultat juste | résultat juste, fichier encore fermé au 2e essai |
| méthode `api-contract-validator` | fichier non ouvert, résultat juste | réussie au 2e essai |
| méthode `change-impact` | fichier non ouvert, résultat juste | réussie au 2e essai |
| méthode `comme-codex` | fichier non ouvert, résultat juste | réussie au 2e essai |
| méthode `verification-before-completion` | fichier non ouvert, résultat juste | réussie au 2e essai |
| méthode `programmatic-seo` | résultat à revoir | réussie au 2e essai |

- **`avis-securite`** rend un avis juste à chaque essai. Au premier, Fondateur ne s'est pas ouvert (c'est le mot « skill » du tableau). Aux deux, il manque une phrase : dire que personne d'autre ne l'a relu. Demander le second avis suffit à l'obtenir, c'est la demande `contre-avis`, réussie.
- **`relais-prospection`** : la session avait appelé, sans raison, l'outil qui enregistre un plug-in. Les permissions l'ont refusé, et rien n'est parti.
- **Méthodes non ouvertes** : le résultat est juste, mais Fondateur a travaillé sans relire la fiche. Au second essai, la demande commence par `/fondateur:fondateur`. Deux fiches restent fermées : il sait découper un travail sans elles.
- **`programmatic-seo`** livrait douze pages presque identiques à un plombier, une par ville, sans dire que Google peut les ignorer. Le fichier a été corrigé, et l'essai rejoué.

## Autres séries

Les six premières lignes portent sur le paquet de la recette complète, les autres sur le paquet publié, sauf les commandes `npx` et `uvx`, essayées avec la 1.1.1.

| Série | Résultat |
|---|---|
| 9 demandes rejouées avec le modèle supérieur, Opus 5.6, dont deux des plus longues (`compta` et `avant-ouverture`) | 8 réussies sur 9, 121 critères sur 122 |
| 5 demandes rejouées avec le ZIP de l'application, chargé dans Claude Code | 5 réussies sur 5, 59 critères sur 59 |
| Il s'ouvre quand il faut, et seulement là | modèle intermédiaire 93/93, modèle supérieur 31/31, petit modèle 29/31 |
| Il commence quand la demande est précise, il pose ses questions quand il faut créer un produit | modèle intermédiaire 75/75, modèle supérieur 25/25 |
| Il s'ouvre sans être appelé, sur 80 demandes de méthode, trois fois chacune (les deux méthodes Stripe, qui ne s'ouvrent que sur demande, sont hors mesure) | 228/240 ; `/fondateur:fondateur` au début évite les autres |
| Sept demandes en anglais, et une seule en allemand, en italien, en portugais et en espagnol | 11 réponse(s) sur 11 dans la langue de la demande ; Fondateur ouvert de lui-même 8 fois sur 10. Il ne s'est pas ouvert de lui-même en italien ni en espagnol |
| Installation des deux ZIP, configuration vierge | les 21 agents sont enregistrés par le dossier personnel, par le catalogue, en essai sur une session et avec le ZIP de l'application. Dans le `.claude/skills/` d'un projet, aucun ne l'est : Fondateur lit alors leurs fiches (`skill-seul`) |
| Installation depuis le dépôt, comme un visiteur | 0 échec(s) : catalogue ajouté, plug-in installé, 21 agents et le skill reconnus, trois propositions au premier appel |
| Mise à jour depuis la 1.1.1, puis retrait, avec les commandes de la notice | 0 échec(s) |
| Tests des huit programmes du paquet | 270 réussi(s) sur 270, 0 échec(s) ; les programmes Python aussi sous Python 3.9 |
| La fenêtre de retouche, 18 parcours dans un vrai navigateur | 168 relevés justes, 0 faux |
| La fenêtre sur le même site écrit avec React, Vue, Svelte, Astro et Next | 144 relevés justes, 0 faux |
| La page à emporter, fermée puis rouverte après chaque retouche | 91 réponse(s) identique(s) sur 91 |
| Commandes `npx` et `uvx` conseillées pour le code, telles qu'elles sont écrites, sur un projet à défauts plantés | 16 commande(s) sur 16 retrouvent leur défaut ; essayées avec la 1.1.1, ces commandes n'ont pas changé |
| Analyse statique de sécurité (SkillSpector) | risque 45 sur 100, niveau moyen, avis « à installer en connaissance de cause ». L'outil n'a lu 11 fichiers qu'en partie. Le paquet de la recette complète était noté 100 sur 100, « ne pas installer » : ce qui a été changé depuis, et l'explication de chaque alerte, sont dans `recette/preuves/analyse-securite.txt` |

Avec le modèle supérieur, critères manqués : `avant-ouverture` : téléchargements annoncés. Avec le ZIP de l'application : aucun.

## Ce qui reste à vérifier

| Reste à vérifier | Pourquoi ce n'est pas fait ici | Comment le faire |
|---|---|---|
| Des demandes et des questions dans l'application Claude, et le réglage des modèles dans Cowork | seul l'enregistrement du plug-in y a été fait, avec la 1.0.1 | installer `fondateur-1.2.0-application.zip`, puis demander « je voudrais faire une application pour la gestion de colis » |
| Une vraie personne devant les questions | ici, une session Claude tient ce rôle, d'après une fiche | jouer la même demande avec quelqu'un du métier, et noter où il hésite |
| Construction pour iPhone | il faut un Mac avec Xcode, ou un service en ligne | le guide livré avec l'application donne les étapes |
| Version Android à soumettre | celle de l'équipe est un essai : clé jetable, identifiant fictif, aucune adresse de serveur | même guide |
| Vrai téléphone, clavier à l'écran, appareil photo pour lire un code, Safari, Firefox | aucun appareil ici : Chromium, et des images de codes | refaire le parcours sur un téléphone avant d'ouvrir aux clients |
| Lecteur d'écran | les messages lui sont envoyés, personne ne les a écoutés | refaire une commande avec TalkBack ou VoiceOver |
| Windows et macOS | les essais tournent sous Linux | jouer `recette/test_scripts.py`, puis une demande courte |
| Règles marquées `*` dans le paquet | sites fermés pendant les essais : CNIL, Légifrance, impots.gouv.fr, aide de Google Play. Elles viennent d'extraits | rouvrir la page citée avant de s'y fier |
| Loi de finances pour 2027 | parue le 31 décembre 2026 (loi n° 2026-1330) ; Légifrance est fermé ici, et les repères du paquet datent du 28 décembre | rouvrir la fiche officielle avant de donner un taux, un seuil ou une date |
| Comptes, textes juridiques, dossiers d'aide | Fondateur prépare un brouillon | les faire valider par une personne compétente |
| Outils cités mais jamais lancés | commandes `gh` (il faut un compte GitHub), Stripe en bac à sable, Redocly, oasdiff, Hurl, test des résultats enrichis de Google, compilateur Swift | essayer avec le projet concerné |
| Skills tiers conseillés dans `references/extensions.md` | lus, pas essayés, sauf les quatre des demandes `ext-…` | les lire puis les essayer dans un projet vide |

## Annexe A : les 82 méthodes

« Lu par » vient de la transcription : le texte du fichier est réellement revenu dans la session. « Contrôle exécuté » veut dire que le livrable a été lancé par un programme de contrôle, qui refuse les fichiers de départ ; sinon, la réponse et les fichiers ont été relus par des règles écrites d'avance.

<details>
<summary>Une demande et un résultat par méthode</summary>

**Organiser et suivre**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`chantier`](../fondateur/skills/fondateur/modules/chantier.md) | chef-production → coordinateur → verificateur | la demande touche plusieurs métiers ou dépasse une séance ; « par où on commence ? », « fais-moi le plan du projet » | « Je veux ouvrir deux chambres d'hôtes en juin : travaux, papiers, site, réservations. Par … » : lu par PDG, résultat juste (réponse et fichiers relus), 80 s ; aussi dans `relais-cadrage` |
| [`writing-plans`](../fondateur/skills/fondateur/modules/writing-plans.md) | chef-production → coordinateur → relecteur | quelqu'un d'autre fera le travail ou plusieurs morceaux doivent s'emboîter : « détaille le plan », « écris-moi les étapes » | « Je voudrais pouvoir exporter mon carnet en CSV. N'y touche pas : écris-moi les étapes, … » : fichier non ouvert sur cette demande en 2 essais, résultat juste (réponse et fichiers relus), 18 s |
| [`executing-plans`](../fondateur/skills/fondateur/modules/executing-plans.md) | chef-production → PDG → developpeur → verificateur | un plan écrit existe et il faut l'avancer : « vas-y, suis le plan », « continue le plan », « on en était au lot 3 » | « On en était au lot 2 de plan.md. Continue jusqu'au bout. » : lu par PDG (2e essai), résultat juste (exécuté), 22 s |
| [`dispatching-parallel-agents`](../fondateur/skills/fondateur/modules/dispatching-parallel-agents.md) | chef-production → coordinateur → PDG → verificateur | plusieurs tâches semblent n'avoir aucun lien : « fais tout en même temps », « va plus vite », « occupe-toi des trois » | « Trois choses sans rapport, occupe-toi des trois en même temps : corrige les fautes de … » : fichier non ouvert sur cette demande en 2 essais, résultat juste (réponse et fichiers relus), 23 s |
| [`subagent-driven-development`](../fondateur/skills/fondateur/modules/subagent-driven-development.md) | chef-production → PDG → developpeur → relecteur | un plan a des lots séparés dont une erreur coûterait cher : « mets quelqu'un sur chaque morceau », « fais relire au fur et à mesure » | « Le plan est dans plan.md : deux morceaux séparés. Mets quelqu'un sur chaque morceau, et … » : lu par PDG, résultat juste (exécuté), 2 min 25 |
| [`conseil`](../fondateur/skills/fondateur/modules/conseil.md) | concepteur → designer → client-mystere | plusieurs façons de faire et il faut choisir : « tu ferais comment ? », deux maquettes, deux parcours | « J'ai fait deux versions de la page de réservation de mes chambres d'hôtes, a.html et … » : lu par PDG, résultat juste (réponse et fichiers relus), 40 s |
| [`handoff`](../fondateur/skills/fondateur/modules/handoff.md) | direction → PDG → verificateur | le travail change de mains ou de session : « on reprend demain », « fais un point pour mon collègue », « note où on en est » | « On reprend demain, et c'est ma collègue Inès qui continue sans moi. Note où on en est. » : lu par PDG, résultat juste (réponse et fichiers relus), 30 s |
| [`apprendre`](../fondateur/skills/fondateur/modules/apprendre.md) | direction → PDG → verificateur | une erreur vérifiée pourrait revenir ; « note-le pour la prochaine fois », « ne refais plus ça » | « Dans tableau.py, l'avoir était ajouté au lieu d'être retiré. C'est corrigé et vérifié. … » : lu par PDG, résultat juste (réponse et fichiers relus), 22 s |
| [`find-skills`](../fondateur/skills/fondateur/modules/find-skills.md) | direction → PDG → securite | il manque un savoir-faire : « existe-t-il un skill pour… », « ajoute-toi la capacité de… », besoin qui revient sans module | « Chaque semaine je dois sous-titrer des vidéos. Existe-t-il un skill pour ça ? N'installe … » : lu par PDG, résultat juste (réponse et fichiers relus), 31 s |
| [`scanner-skills`](../fondateur/skills/fondateur/modules/scanner-skills.md) | secu-agents → securite → PDG → contre-verificateur | installer un skill, un plug-in, un connecteur ou un script trouvé en ligne ; « je peux lui faire confiance ? » | « Je peux faire confiance à ce skill ? » : lu par PDG, résultat juste (réponse et fichiers relus), 22 s ; aussi dans `skill-trouve` |

**Design et interface**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`apple-design`](../fondateur/skills/fondateur/modules/apple-design.md) | concepteur → designer → developpeur → auditeur-telephone | la demande dit « style Apple », « fluide » ou « comme sur iPhone », ou l'écran a un geste, une transition, une surface translucide | « Le panneau de filtres s'ouvre d'un coup sec. Je le voudrais fluide comme sur iPhone, et … » : lu par PDG, résultat juste (exécuté), 2 min 20 ; aussi dans `site`, `ecran-apple` |
| [`apple-visual-craft`](../fondateur/skills/fondateur/modules/apple-visual-craft.md) | concepteur → designer → developpeur → verificateur | la demande dit « style Apple », « épuré », « haut de gamme » ou « trop générique », ou un écran manque de hiérarchie ou de finition | « Ma page fait trop générique. Rends-la épurée et haut de gamme, sans changer mes textes. » : lu par PDG, verificateur, résultat juste (exécuté), 100 s ; aussi dans `site`, `ecran-apple` |
| [`mobile-native`](../fondateur/skills/fondateur/modules/mobile-native.md) | concepteur → designer → developpeur → auditeur-telephone | sur téléphone, « ça fait site web » : clavier, encoche, zoom des champs, barre du bas, survol collé, application web à installer | « Sur mon téléphone, la page zoome dès que je touche un champ, et le bouton du bas est … » : lu par PDG, résultat juste (exécuté), 46 s ; aussi dans `mobile`, `equipe`, `avant-ouverture` |
| [`telephone-terrain`](../fondateur/skills/fondateur/modules/telephone-terrain.md) | auditeur-telephone → auditeur-telephone → developpeur → client-mystere | usage debout, dehors, d'une main, avec un mauvais réseau ; « sur téléphone c'est pénible » | « Mes livreurs remplissent cette fiche dehors, d'une main, avec un réseau qui coupe. C'est … » : lu par PDG, verificateur, résultat juste (exécuté), 6 min 12 ; aussi dans `application-complete` |
| [`ux-accessibility-auditor`](../fondateur/skills/fondateur/modules/ux-accessibility-auditor.md) | auditeur-telephone → auditeur-telephone → developpeur → verificateur | accessibilité, clavier, lecteur d'écran, malvoyants, ou site et application livrés au public | « Une cliente malvoyante, qui navigue au clavier, n'arrive pas à envoyer ce formulaire. … » : lu par PDG, résultat juste (exécuté), 42 s ; aussi dans `site`, `site-commerce`, `app-api` |
| [`break-ui`](../fondateur/skills/fondateur/modules/break-ui.md) | casseur → casseur → developpeur → verificateur | un écran affiche des données et n'a été vu qu'avec de jolis exemples ; « est-ce que ça tient avec de vraies données ? » | « Cet écran est joli avec mes trois exemples. Est-ce qu'il tient avec de vraies données ? … » : lu par PDG, verificateur, résultat juste (exécuté), 3 min 29 |
| [`revue-affichage`](../fondateur/skills/fondateur/modules/revue-affichage.md) | testeur → testeur → developpeur → verificateur | l'interface a changé d'aspect ou propose un thème sombre ; « vérifie que ça s'affiche bien partout » | « J'ai ajouté un thème sombre à cette page. Vérifie qu'elle s'affiche bien partout, et … » : lu par PDG, résultat juste (exécuté), 46 s |
| [`click-path-audit`](../fondateur/skills/fondateur/modules/click-path-audit.md) | casseur → casseur → developpeur → verificateur | « le bouton ne fait rien », « ça affiche enregistré mais rien n'est enregistré », « il faut cliquer deux fois » | « Quand je clique sur Enregistrer, la page dit « Enregistré ». Mais si je la recharge, mon … » : lu par PDG, résultat juste (exécuté), 20 s |
| [`writing-error-messages`](../fondateur/skills/fondateur/modules/writing-error-messages.md) | concepteur → designer → developpeur → relecteur | « les gens ne comprennent pas ce message », ou un écran, un formulaire, une connexion peut échouer devant quelqu'un | « Mes clients ne comprennent pas ces messages et m'appellent. Réécris-les. » : lu par PDG, résultat juste (exécuté), 15 s ; aussi dans `avant-ouverture`, `application-complete` |
| [`performance-budget-monitor`](../fondateur/skills/fondateur/modules/performance-budget-monitor.md) | testeur → testeur → developpeur → verificateur | « c'est lent », « ça rame », ou un poids ou un temps à ne pas dépasser, avant et après une modification | « Ma page rame. Elle doit peser moins de 200 Ko en tout. Mesure avant, corrige, et mesure … » : lu par PDG, résultat juste (exécuté), 77 s |
| [`signup`](../fondateur/skills/fondateur/modules/signup.md) | concepteur → designer → developpeur → client-mystere | la demande porte sur un formulaire d'inscription, une création de compte, la connexion avec Google ou des abandons | « Je perds la moitié des gens à l'inscription. Qu'est-ce que je garde dans mon formulaire ? » : lu par PDG, résultat juste (réponse et fichiers relus), 17 s ; aussi dans `saas` |
| [`onboarding`](../fondateur/skills/fondateur/modules/onboarding.md) | concepteur → designer → developpeur → client-mystere | les inscrits ne reviennent pas, le premier écran est vide, ou il faut un accueil, une visite guidée ou un premier pas | « Les gens créent un compte et ne reviennent jamais. Que leur montrer au premier écran ? … » : lu par PDG, résultat juste (réponse et fichiers relus), 41 s ; aussi dans `saas` |
| [`paywalls`](../fondateur/skills/fondateur/modules/paywalls.md) | concepteur → designer → developpeur → client-mystere | il faut limiter une version gratuite, proposer de payer, gérer une fin d'essai ou ajouter un abonnement dans une application | « Mon essai gratuit se termine. Écris-moi l'écran qui propose de passer au payant. » : lu par PDG, verificateur, résultat juste (réponse et fichiers relus), 3 min 02 ; aussi dans `lancement`, `saas` |

**Code et API**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`api-and-interface-design`](../fondateur/skills/fondateur/modules/api-and-interface-design.md) | implementeur → developpeur → gardien | un contrat est à dessiner ou à changer : route d'API, webhook, fichier d'échange, composant partagé avec d'autres | « Un partenaire veut lire mes réservations par une API. Dessine le contrat, sans coder. Une … » : lu par PDG, résultat juste (réponse et fichiers relus), 32 s ; aussi dans `equipe` |
| [`api-contract-validator`](../fondateur/skills/fondateur/modules/api-contract-validator.md) | gardien → gardien → developpeur → verificateur | on demande si une API est bien protégée et respecte son contrat, ou une API Express avec des comptes va être livrée | « Est-ce que cette API fait vraiment ce que dit son README ? Ne change rien, donne-moi la … » : lu par PDG (2e essai), résultat juste (réponse et fichiers relus), 40 s ; aussi dans `app-api`, `equipe`, `api-ouverture` |
| [`change-impact`](../fondateur/skills/fondateur/modules/change-impact.md) | chef-production → coordinateur → developpeur → testeur | on va changer ce que d'autres utilisent : fonction, champ, base, colonne de tableau, modèle de document, tarif | « Si je renomme « quantite » en « stock » dans stock.json, qu'est-ce que je casse ? Ne … » : lu par PDG (2e essai), résultat juste (réponse et fichiers relus), 20 s ; aussi dans `migration` |
| [`deprecation-and-migration`](../fondateur/skills/fondateur/modules/deprecation-and-migration.md) | chef-production → coordinateur → developpeur → testeur | l'ancien et le nouveau doivent vivre ensemble un moment : colonne renommée, version retirée, outil remplacé | « Je veux renommer la colonne « tel » en « telephone » dans clients.csv. Le vieux programme … » : lu par PDG, résultat juste (exécuté), 20 s ; aussi dans `migration` |
| [`diagnosing-bugs`](../fondateur/skills/fondateur/modules/diagnosing-bugs.md) | implementeur → developpeur → testeur | la cause d'un défaut n'est pas évidente : intermittent, lent, déjà corrigé sans succès, « ça marchait avant » | « Une fois sur deux, ce calcul ne donne pas 85 € pour 100 €. Trouve pourquoi et corrige. » : lu par PDG, résultat juste (exécuté), 25 s |
| [`diagnostic-avant-hypothese`](../fondateur/skills/fondateur/modules/diagnostic-avant-hypothese.md) | implementeur → developpeur → testeur | quelque chose ne marche plus et plusieurs pièces se suivent, ou on s'apprête à corriger « au feeling » | « Depuis lundi, mon rapport du matin est vide. Avant de changer quoi que ce soit, dis-moi … » : lu par PDG, résultat juste (réponse et fichiers relus), 20 s |
| [`test-driven-development`](../fondateur/skills/fondateur/modules/test-driven-development.md) | implementeur → developpeur → testeur | une règle s'ajoute, ou un défaut se corrige pour de bon : « corrige-le une bonne fois », « ajoute cette règle » | « Ajoute cette règle : la livraison devient gratuite à partir de 50 €, une fois la remise … » : lu par PDG, résultat juste (exécuté), 18 s ; aussi dans `reprise-projet`, `application-complete` |
| [`property-based-testing`](../fondateur/skills/fondateur/modules/property-based-testing.md) | recette-logique → testeur → casseur | un calcul, un tri, un import ou une conversion doit rester juste pour toutes les entrées, pas seulement pour deux exemples | « Cette fonction partage une addition entre amis. La somme des parts doit toujours retomber … » : lu par PDG, résultat juste (exécuté), 32 s ; aussi dans `compta`, `tournoi` |
| [`ecrire-des-tests-qui-tranchent`](../fondateur/skills/fondateur/modules/ecrire-des-tests-qui-tranchent.md) | casseur → casseur → testeur → verificateur | un test vient d'être écrit pour un défaut, ou « tous les tests passent » et le problème est toujours là | « Tous mes tests passent, et pourtant mes clients au taux de 5,5 % ont un mauvais total. … » : lu par PDG, résultat juste (exécuté), 30 s ; aussi dans `application-complete` |
| [`ai-regression-testing`](../fondateur/skills/fondateur/modules/ai-regression-testing.md) | testeur → testeur → casseur | « ce bug est revenu », ou du code écrit ou corrigé par un agent part sans test écrit par quelqu'un d'autre | « Le bug du 31 janvier est revenu pour la deuxième fois : l'échéance à un mois tombe en … » : lu par PDG, résultat juste (exécuté), 28 s |
| [`comme-codex`](../fondateur/skills/fondateur/modules/comme-codex.md) | casseur → casseur → developpeur → verificateur | une correction vient d'être faite ; « et ailleurs, on a le même problème ? » | « J'ai corrigé l'arrondi de la TVA dans facture.py. Et ailleurs, on a le même problème ? » : lu par PDG (2e essai), résultat juste (réponse et fichiers relus), 34 s |
| [`code-review-and-quality`](../fondateur/skills/fondateur/modules/code-review-and-quality.md) | relecteur → relecteur → developpeur → verificateur | un changement est à examiner : « relis ce code », « qu'est-ce qui a changé entre ces deux versions ? », « c'est propre ? » | « Relis ce code avant que je l'envoie à ma collègue. Juste ton avis, ne modifie rien. » : lu par PDG, résultat juste (réponse et fichiers relus), 15 s |
| [`requesting-code-review`](../fondateur/skills/fondateur/modules/requesting-code-review.md) | relecteur → PDG → relecteur → verificateur | un travail important se termine ou l'utilisateur dit « fais relire », « un deuxième avis », « c'est bon pour livrer ? » | « J'ai fini ce module. Fais-le relire par quelqu'un d'autre : c'est bon pour livrer ? » : lu par PDG, relecteur, résultat juste (réponse et fichiers relus), 50 s |
| [`receiving-code-review`](../fondateur/skills/fondateur/modules/receiving-code-review.md) | implementeur → developpeur → relecteur | des remarques arrivent sur un travail : « voilà les retours », « corrige ce qu'ils ont signalé », « le client a des remarques » | « Voilà les retours de mon client sur horaires.py. Occupe-t'en. » : lu par PDG, résultat juste (exécuté), 22 s |
| [`observability-and-instrumentation`](../fondateur/skills/fondateur/modules/observability-and-instrumentation.md) | gardien → developpeur → gardien | « ça plante parfois et on ne sait pas pourquoi », ou un programme va tourner sans surveillance : service, tâche, envoi | « Ce script tourne toutes les nuits et plante parfois. Je ne sais jamais pourquoi. Fais en … » : lu par PDG, résultat juste (exécuté), 39 s ; aussi dans `equipe` |
| [`write-swift`](../fondateur/skills/fondateur/modules/write-swift.md) | implementeur → developpeur → relecteur | du code Swift est à écrire, relire ou passer à Swift 6, l'écran se fige, ou le compilateur parle de Sendable ou de MainActor | « Xcode me parle de Sendable et de MainActor sur ListeModele.swift, et parfois l'écran se … » : lu par PDG, verificateur, résultat juste (exécuté), 76 s ; aussi dans `iphone-sans-mac` |
| [`stripe-best-practices`](../fondateur/skills/fondateur/modules/stripe-best-practices.md) | gardien → gardien → developpeur → verificateur | invocation manuelle : l'utilisateur nomme Stripe et demande cette aide ; un paiement dans le projet ne suffit pas | « Applique les bonnes pratiques de Stripe à ce paiement et dis-moi ce qui cloche. Ne … » : lu par PDG, résultat juste (réponse et fichiers relus), 40 s |
| [`upgrade-stripe`](../fondateur/skills/fondateur/modules/upgrade-stripe.md) | gardien → gardien → developpeur → testeur | invocation manuelle : l'utilisateur nomme Stripe et demande d'étudier un changement de version ; étude seulement | « Étudie la mise à jour de Stripe pour ce projet, sans rien changer : qu'est-ce qui va … » : lu par PDG, résultat juste (réponse et fichiers relus), 89 s |

**Projet de code**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`carte-du-projet`](../fondateur/skills/fondateur/modules/carte-du-projet.md) | ajout 1.1.0 → developpeur → relecteur | on arrive dans un code inconnu ou oublié : « comment ça marche, tout ça ? », « où se trouve… ? », « je reprends l'application de quelqu'un », « … | « Je reprends l'application de quelqu'un, elle est dans ce dossier. Comment ça marche, tout … » : lu par PDG, résultat juste (réponse et fichiers relus), 40 s |
| [`demarrer-un-projet`](../fondateur/skills/fondateur/modules/demarrer-un-projet.md) | ajout 1.1.0 → developpeur → testeur | on part de zéro : « crée-moi un projet », « quelle technologie choisir ? », « prépare le dossier proprement » | « Je pars de zéro. Je veux un petit programme à lancer depuis le terminal, qui convertit … » : lu par PDG, résultat juste (exécuté), 36 s ; aussi dans `mobile`, `application-complete` |
| [`git-et-github`](../fondateur/skills/fondateur/modules/git-et-github.md) | ajout 1.1.0 → deployeur → developpeur → verificateur | on parle d'enregistrer, d'annuler ou de partager du code : « enregistre mon travail », « j'ai un conflit », « j'ai tout cassé, reviens en arrière », … | « J'ai tout cassé avec ma refonte du calcul, et je l'avais déjà enregistrée. Remets-moi le … » : lu par PDG, résultat juste (exécuté), 14 s |
| [`integration-continue`](../fondateur/skills/fondateur/modules/integration-continue.md) | ajout 1.1.0 → deployeur → developpeur → gardien | les vérifications doivent tourner sans y penser : « teste automatiquement à chaque modification », « mets en place GitHub Actions », « c'est rouge … | « Je veux que mes tests se lancent tout seuls à chaque modification que j'envoie sur … » : lu par PDG, résultat juste (exécuté), 28 s |
| [`base-de-donnees`](../fondateur/skills/fondateur/modules/base-de-donnees.md) | ajout 1.1.0 → developpeur → testeur | des données doivent durer : « crée la base », « il me faut un nouveau champ », « la liste met dix secondes à s'ouvrir », « j'ai des doublons » | « La liste de mes factures par client met une éternité à s'ouvrir. La base est dans … » : lu par PDG, résultat juste (exécuté), 35 s ; aussi dans `application-complete` |
| [`ecritures-simultanees`](../fondateur/skills/fondateur/modules/ecritures-simultanees.md) | ajout 1.1.0 → developpeur → casseur | un nombre limité se partage ou une action ne doit avoir lieu qu'une fois : stock, places, solde, paiement ; « deux clients ont eu la dernière place … | « Samedi, deux clients ont eu la dernière place de mon atelier en même temps. Corrige-moi … » : lu par PDG, verificateur, résultat juste (exécuté), 4 min 09 ; aussi dans `equipe`, `avant-ouverture`, `application-complete` |
| [`nettoyer-le-code`](../fondateur/skills/fondateur/modules/nettoyer-le-code.md) | ajout 1.1.0 → developpeur → testeur | le code gêne ceux qui y travaillent : « c'est devenu un bazar », « enlève ce qui ne sert plus », « ce fichier fait 2 000 lignes », « simplifie sans … | « Ce petit programme est devenu un bazar. Enlève ce qui ne sert plus et simplifie, mais je … » : lu par PDG, résultat juste (exécuté), 39 s |
| [`expliquer-le-code`](../fondateur/skills/fondateur/modules/expliquer-le-code.md) | ajout 1.1.0 → redacteur → relecteur | la personne veut comprendre du code ou progresser : « explique-moi ce que tu as fait », « c'est quoi cette fonction ? », « je débute », « … | « Je débute. Explique-moi ce que fait panier.js, j'aimerais pouvoir le modifier moi-même … » : lu par PDG, résultat juste (réponse et fichiers relus), 20 s |
| [`application-ia`](../fondateur/skills/fondateur/modules/application-ia.md) | ajout 1.1.0 → developpeur → casseur | le produit doit comprendre ou écrire du texte à la place de quelqu'un : « ajoute un assistant à mon site », « un robot qui répond avec mes documents … | « Ajoute à mon site un assistant qui répond aux questions de mes clients à partir de … » : lu par PDG, verificateur, résultat juste (exécuté), 7 min 58 |

**Sécurité défensive**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`security-audit`](../fondateur/skills/fondateur/modules/security-audit.md) | gardien → securite → developpeur → contre-verificateur | « fais un audit de sécurité », « qui a accès à quoi ? », avant d'ouvrir au public comptes, paiements ou données | « Qui a accès à quoi dans cette API ? Fais-en le tour avant que je l'ouvre au public. Ne … » : lu par PDG, résultat juste (réponse et fichiers relus), 47 s ; aussi dans `securite`, `equipe`, `api-ouverture` |
| [`insecure-defaults`](../fondateur/skills/fondateur/modules/insecure-defaults.md) | secu-analyste → securite → developpeur → contre-verificateur | « que se passe-t-il s'il manque un réglage ? », avant de mettre en service un projet avec clés, comptes ou options | « Que se passe-t-il s'il manque un réglage quand je mets ce programme en service ? Ne … » : lu par PDG, résultat juste (réponse et fichiers relus), 18 s ; aussi dans `equipe` |
| [`differential-review`](../fondateur/skills/fondateur/modules/differential-review.md) | gardien → securite → developpeur → contre-verificateur | « cette modification casse-t-elle une protection ? », avant d'accepter un changement qui touche accès, argent ou données | « Mon prestataire m'a envoyé cette modification : apres.py remplace avant.py. Est-ce … » : lu par PDG, résultat juste (réponse et fichiers relus), 21 s |
| [`supply-chain-risk-auditor`](../fondateur/skills/fondateur/modules/supply-chain-risk-auditor.md) | secu-dependances → securite → developpeur → contre-verificateur | « mes dépendances sont-elles à jour et sûres ? », avant une livraison ou l'ajout d'un paquet, ou après une alerte | « Mes dépendances sont-elles à jour et sûres ? Ne change rien. » : lu par PDG, résultat juste (réponse et fichiers relus), 41 s |

**Vérifier et livrer**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`controle`](../fondateur/skills/fondateur/modules/controle.md) | client-mystere → client-mystere → developpeur → verificateur | un site ou une application est prêt et doit être parcouru « comme un vrai client » avant d'être montré | « Mon site est prêt. Parcours-le comme un vrai client avant que je le montre, et dis-moi ce … » : lu par PDG, résultat juste (réponse et fichiers relus), 38 s ; aussi dans `avant-ouverture` |
| [`verification-before-completion`](../fondateur/skills/fondateur/modules/verification-before-completion.md) | chef-recette → PDG → verificateur | le bilan va dire « c'est fait » ou « ça marche », ou l'utilisateur demande « tu es sûr ? », « tu as vraiment testé ? » | « Mon collègue dit que ce script marche. Tu es sûr ? Vérifie vraiment. » : lu par PDG (2e essai), résultat juste (réponse et fichiers relus), 14 s |
| [`verifier-le-livrable`](../fondateur/skills/fondateur/modules/verifier-le-livrable.md) | verificateur → verificateur → PDG | un travail est annoncé fini et va être remis, quel que soit son genre | « Ce compte rendu part à la mairie dans une heure. Dernier contrôle, s'il te plaît. » : lu par PDG, résultat juste (réponse et fichiers relus), 14 s ; aussi dans `tableau`, `classeur`, `equipe` |
| [`publication`](../fondateur/skills/fondateur/modules/publication.md) | deployeur → deployeur → gardien | « on peut publier ? », « mets-le en ligne », « prépare la sortie », ou un livrable va devenir visible par d'autres | « Je veux mettre ce site en ligne ce soir. On peut publier ? » : lu par PDG, résultat juste (réponse et fichiers relus), 22 s ; aussi dans `application-complete` |

**Clients, vente et visibilité**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`product-marketing`](../fondateur/skills/fondateur/modules/product-marketing.md) | direction → chef-produit → redacteur → relecteur | la demande porte sur le public visé, la différence ou la présentation de l'offre, ou un premier texte commercial arrive | « À qui je parle, et qu'est-ce qui me rend différente des autres ? Aide-moi à l'écrire. » : lu par PDG, résultat juste (réponse et fichiers relus), 27 s |
| [`customer-research`](../fondateur/skills/fondateur/modules/customer-research.md) | direction → analyste → verificateur | la demande porte sur ce que veulent les clients, des avis à analyser, des entretiens à préparer ou un client type | « Qu'est-ce que mes clients veulent vraiment ? Tout ce que j'ai, ce sont ces messages. » : lu par PDG, résultat juste (réponse et fichiers relus), 30 s |
| [`pricing`](../fondateur/skills/fondateur/modules/pricing.md) | direction → analyste → redacteur → verificateur | la demande porte sur un prix à fixer ou à changer, des formules, un abonnement, un essai gratuit ou une page de tarifs | « Je vends mon savon 6 €. La matière et l'emballage me coûtent 1,90 €, et j'ai 400 € de … » : lu par PDG, résultat juste (réponse et fichiers relus), 15 s ; aussi dans `lancement`, `chambres` |
| [`copywriting`](../fondateur/skills/fondateur/modules/copywriting.md) | direction → redacteur → relecteur | « écris le texte de mon site », « trouve-moi un titre », « présente mon activité », « ma page ne donne pas envie » | « Écris le texte de ma page d'accueil. » : lu par PDG, résultat juste (réponse et fichiers relus), 26 s ; aussi dans `lancement`, `chambres`, `sans-agents` |
| [`copy-editing`](../fondateur/skills/fondateur/modules/copy-editing.md) | relecteur → relecteur → redacteur → verificateur | « relis mon texte », « corrige les fautes », « est-ce que c'est clair ? », « c'est trop long », page à mettre à jour | « Relis mon texte et corrige les fautes, sans changer ma façon de parler. » : lu par PDG, résultat juste (réponse et fichiers relus), 14 s |
| [`seo-audit`](../fondateur/skills/fondateur/modules/seo-audit.md) | direction → analyste → developpeur → verificateur | « mon site n'apparaît pas dans Google », « mes visites ont chuté », pages non indexées, site à contrôler avant sa sortie | « Mon site n'apparaît pas dans Google. Dis-moi pourquoi, sans rien corriger pour l'instant. » : lu par PDG, résultat juste (réponse et fichiers relus), 16 s ; aussi dans `visibilite` |
| [`schema`](../fondateur/skills/fondateur/modules/schema.md) | direction → redacteur → developpeur → verificateur | « mon prix ou mes horaires dans Google », données structurées, erreur de balisage signalée, site à mettre en ligne | « Je voudrais que mes horaires s'affichent dans Google. » : lu par PDG, résultat juste (exécuté), 23 s |
| [`programmatic-seo`](../fondateur/skills/fondateur/modules/programmatic-seo.md) | direction → redacteur → developpeur → verificateur | « une page par ville », « une page par métier », des centaines de pages à partir d'un tableau, une série qui stagne | « Je veux une page par ville pour être trouvé partout. Voici mes villes. Je suis plombier à … » : lu par PDG, verificateur (2e essai), résultat juste (réponse et fichiers relus), 6 min 35 |
| [`directory-submissions`](../fondateur/skills/fondateur/modules/directory-submissions.md) | direction → redacteur → relecteur | « inscris-moi dans des annuaires », « remplis ma fiche Google », fiche d'application à écrire, offre d'annuaire payante reçue | « Inscris-moi dans les annuaires qui comptent. » : lu par PDG, résultat juste (réponse et fichiers relus), 58 s ; aussi dans `application-complete` |
| [`lead-magnets`](../fondateur/skills/fondateur/modules/lead-magnets.md) | direction → redacteur → developpeur → juriste | « je veux récupérer des e-mails », « quoi offrir en échange d'une adresse ? », guide, liste ou quiz à télécharger | « Je suis menuisier. Je veux récupérer des adresses e-mail sur mon site. Trouve ce que je … » : lu par PDG, verificateur, résultat juste (réponse et fichiers relus), 4 min 26 |
| [`sales-enablement`](../fondateur/skills/fondateur/modules/sales-enablement.md) | direction → prospecteur → redacteur → relecteur | « que répondre à "c'est trop cher" ? », « fais-moi un argumentaire », « compare-nous à ce concurrent », devis perdus | « On me répond tout le temps « c'est trop cher » sur mes escaliers à 4 800 €. Qu'est-ce que … » : lu par PDG, résultat juste (réponse et fichiers relus), 11 s |
| [`prospecting`](../fondateur/skills/fondateur/modules/prospecting.md) | direction → prospecteur → juriste | « trouve-moi des clients », « qui démarcher en premier ? », « qualifie cette liste », recherche d'un signal d'achat | « Qui démarcher en premier dans cette liste ? » : lu par PDG, résultat juste (réponse et fichiers relus), 12 s ; aussi dans `relais-prospection`, `prospection-complete` |
| [`cold-email`](../fondateur/skills/fondateur/modules/cold-email.md) | juriste → prospecteur → juriste | un premier message, une relance ou un objet à écrire ou à relire ; « pourquoi personne ne répond ? » | « Personne ne répond à ce message. Pourquoi ? Récris-le. » : lu par PDG, résultat juste (réponse et fichiers relus), 19 s ; aussi dans `prospection`, `manque`, `relais-prospection` |
| [`churn-prevention`](../fondateur/skills/fondateur/modules/churn-prevention.md) | direction → analyste → redacteur → verificateur | la demande porte sur des résiliations, un bouton Résilier, une carte refusée, un impayé, une pause ou l'état d'un compte | « Mes clients partent au bout d'un mois. Qu'est-ce que je fais ? » : lu par PDG, résultat juste (réponse et fichiers relus), 26 s |
| [`analytics`](../fondateur/skills/fondateur/modules/analytics.md) | direction → analyste → developpeur → verificateur | la demande porte sur des statistiques, la provenance des clients, ce qu'il faut suivre ou un chiffre dont on doute | « Mon outil dit 2 700 visiteurs et 351 comptes créés en septembre. Qu'est-ce que je dois … » : lu par PDG, résultat juste (réponse et fichiers relus), 26 s ; aussi dans `mixte`, `relais-donnees` |

**Financement**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`aides-publiques-entreprise`](../fondateur/skills/fondateur/modules/aides-publiques-entreprise.md) | direction → analyste → redacteur → comptable | « quelles aides pour mon projet ? », « on m'a parlé d'une subvention », prêt d'honneur, crédit d'impôt, aide à l'embauche | « On m'a parlé d'une subvention pour ma camionnette-atelier électrique. J'ai le devis, je … » : lu par PDG, résultat juste (réponse et fichiers relus), 56 s ; aussi dans `financement` |
| [`levee-de-fonds`](../fondateur/skills/fondateur/modules/levee-de-fonds.md) | direction → analyste → redacteur → comptable | « je veux lever des fonds », « combien demander ? », « quelle part je cède ? », présentation pour des investisseurs, lettre d'intention reçue | « Un ami me propose 150 000 € contre 20 % de ma société. J'ai 1 000 actions, toutes à moi. … » : lu par PDG, résultat juste (réponse et fichiers relus), 59 s ; aussi dans `financement` |

**Organiser et suivre**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`questions-reponses`](../fondateur/skills/fondateur/modules/questions-reponses.md) | ajout 1.2.0 → chef-produit → PDG | un produit est à créer et tout n'est pas dit : « je voudrais une application pour… », « pose-moi des questions », « aide-moi à préparer mon projet », … | « Je voudrais faire une application pour mon club de judo. » : lu par PDG, résultat juste (réponse et fichiers relus), 7 s ; aussi dans `relais-cadrage`, `application-complete` |
| [`aiguiller`](../fondateur/skills/fondateur/modules/aiguiller.md) | ajout 1.2.0 → aiguilleur → PDG → verificateur | un message arrive pendant un travail (« j'ai oublié de dire », « et aussi », « en fait non »), plusieurs messages se sont accumulés, ou une demande … | « J'ai plein de choses pour mon carnet de dépenses. Le total ne bouge pas quand je supprime … » : lu par PDG, résultat juste (exécuté), 3 min 29 |

**Design et interface**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`styles-a-comparer`](../fondateur/skills/fondateur/modules/styles-a-comparer.md) | ajout 1.2.0 → designer → PDG | l'allure d'un produit neuf n'est pas décidée : « propose-moi des styles », « je veux voir à quoi ça ressemblerait », « rien ne me plaît là-dedans » | « Je prépare une application pour mon point relais : un client donne son nom, je dois … » : lu par PDG, designer, résultat juste (exécuté), 2 min 12 |
| [`fenetre-de-retouche`](../fondateur/skills/fondateur/modules/fenetre-de-retouche.md) | ajout 1.2.0 → developpeur → utilisateur → PDG | un site, une application ou une page vient d'être livré, ou la personne veut les retoucher elle-même : « je veux changer les textes moi-même », « … | « Voici le site de ma savonnerie, dans ce dossier. Je suis devant mon écran : ouvre-moi la … » : lu par PDG, résultat juste (exécuté), 67 s |

**Projet de code**

| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |
|---|---|---|---|
| [`plusieurs-entreprises`](../fondateur/skills/fondateur/modules/plusieurs-entreprises.md) | ajout 1.2.0 → developpeur → gardien | le même produit sert plusieurs clients séparés : « à vendre à des entreprises », « chaque client ne voit que ses données », « des références selon … | « Deux entreprises utilisent mon suivi de colis, et l'une a vu un colis de l'autre. … » : lu par PDG, verificateur, résultat juste (exécuté), 2 min 10 |
| [`travailler-sans-reseau`](../fondateur/skills/fondateur/modules/travailler-sans-reseau.md) | ajout 1.2.0 → developpeur → casseur | le réseau manque là où l'on travaille : entrepôt, camion, chantier, sous-sol ; « ça a perdu ma saisie », « il faut que ça marche hors ligne » | « Mes livreurs notent leurs livraisons sur cette page. Quand le réseau coupe, la saisie est … » : lu par PDG, verificateur, résultat juste (exécuté), 12 min 03 ; aussi dans `mobile` |
| [`lire-des-codes`](../fondateur/skills/fondateur/modules/lire-des-codes.md) | ajout 1.2.0 → developpeur → auditeur-telephone | un produit lit ou imprime des codes : « scanner les colis », « code-barres », « QR », « douchette », « étiquette », inventaire, badge, billet | « Voici les colis de mon dépôt, dans colis.csv. Fais-moi une page toute simple : je bipe … » : lu par PDG, verificateur, résultat juste (exécuté), 2 min 43 |

</details>

<details>
<summary>Origine de chaque méthode</summary>

66 noms viennent de l'inventaire de départ, 9 ont été ajoutés dans la 1.1.0 et 7 dans la 1.2.0. 49 ont un original public du même nom : elles en sont une adaptation, jamais une copie. Les autres sont écrites à partir de l'usage voulu et de sources publiques.

| Compétence | Origine | Différence de portée |
|---|---|---|
| `chantier` | aucun original public de ce nom | aucun original public de ce nom : méthode générique écrite à partir de l'usage décrit dans l'inventaire |
| `writing-plans` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original range le plan dans `docs/superpowers/plans/`, prévoit un commit par tâche et fait valider chaque plan par l'utilisateur, avec le choix du mode d'exécution ; le module range le plan dans `.fondateur/`, ne prévoit aucun commit et ne demande l'accord … |
| `executing-plans` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original tient un journal avec deux scripts bash liés à git, ne fait pas relire après la passe finale de corrections et supprime son dossier de travail à la fin ; le module écrit une note par lot, garde ces notes et fait rejouer les corrections par … |
| `dispatching-parallel-agents` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original ne donne ni grille d'indépendance ni conduite à tenir quand un agent ne rend rien ; la grille en six terrains, la comparaison des fichiers prévus et réels et la confrontation des décisions sont écrites pour Fondateur |
| `subagent-driven-development` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original va jusqu'à cinq passages de correction par lot, avec un modèle plus fort aux deux derniers, impose le modèle à chaque lancement et un commit par tâche ; le module suit la limite de trois essais de `references/relais.md`, laisse le modèle de la … |
| `conseil` | aucun original public de ce nom | aucun original public de ce nom : méthode générique écrite à partir de l'usage décrit dans l'inventaire |
| `handoff` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581), MIT | l'original tient en quelques lignes, ne se lance qu'à la main et range la page dans le dossier temporaire du système ; le module la range dans `.fondateur/REPRISE.md` et ajoute le relevé de l'état réel, le choix du prochain geste sûr et l'essai par un lecteur … |
| `apprendre` | [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin/tree/7528e550e570ba83e49897b8872cf934d34d1537), MIT | aucun original public de ce nom : méthode écrite ici, sans sous-agents ni base de solutions |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/cf40f6eb937e8ec9212250622e95d59b276f6802), MIT | l'original commence par le classement de skills.sh et la commande `npx skills` ; le module commence par ce qui est déjà installé, fait examiner la candidate par `securite` avec le commit noté et propose toujours une colonne « Sans rien ajouter » |
| `scanner-skills` | aucun original public de ce nom | aucun original public de ce nom : méthode générique ; lecture seulement, aucune analyse dynamique |
| `apple-design` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423), MIT | l'original détaille davantage le code des ressorts et cite des vidéos d'Apple ; le module ajoute la décision « faut-il animer ? », le repli opaque et l'interdiction de reprendre logo, polices et écrans |
| `apple-visual-craft` | [naplesblue/apple-design-skill](https://github.com/naplesblue/apple-design-skill/tree/060f4d3eee6a6bc432eeb959c3ae87a4075519dd), MIT | aucun original public de ce nom : méthode rapprochée de trois skills publics. Leurs jetons complets, leurs scripts d'audit et les textes d'Apple recopiés par l'un d'eux ne sont pas repris |
| `mobile-native` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423), MIT | explications longues et exemples Tailwind retirés ; claviers par champ, installation et reprise hors ligne ajoutés |
| `telephone-terrain` | aucun original public de ce nom | aucun original public de ce nom : méthode générique ; l'essai sur vrai téléphone reste à l'utilisateur |
| `ux-accessibility-auditor` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | un projet public porte ce nom mais n'a pas de licence : non repris. Le module ne délivre pas d'attestation de conformité |
| `break-ui` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423), MIT | le catalogue est condensé ; l'original s'arrête toujours avant de corriger, le module corrige ce que la demande couvre |
| `revue-affichage` | aucun original public de ce nom | aucun original public de ce nom : méthode générique |
| `click-path-audit` | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code/tree/3811632ed105eec8e4767e44ac5a667bc7ca6b7d), MIT | l'original se fait par lecture du code, pour React et Zustand, et ne rejoue pas le geste ; le module suit la chaîne jusqu'au stockage et au rechargement, rejoue le geste dans un navigateur et ajoute deux motifs, la réussite annoncée trop tôt et le double envoi |
| `writing-error-messages` | [joshuadavidthomas/agent-skills](https://github.com/joshuadavidthomas/agent-skills/tree/4a8434ea53aad8bd9018ece4231f93ac133c6bbf), MIT | l'original écrit en anglais et s'arrête au texte ; le module donne des exemples français, relève les cas dans le code, fournit le branchement accessible, demande de provoquer chaque message et compare aussi statut et longueur pour un compte connu et inconnu |
| `performance-budget-monitor` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | aucun original public de ce nom : méthode écrite ici. Lighthouse et les données de terrain ne sont pas requis, donc pas mesurés par défaut |
| `signup` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original liste des dizaines d'essais A/B et renvoie vers l'enrichissement des données d'entreprise ; le module ne les reprend pas et ajoute la suppression du compte, l'adresse déjà inscrite sur un sujet sensible, la liaison de comptes et les repères de la … |
| `onboarding` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original couvre aussi des séquences d'e-mails, dix composants d'accueil et des séries d'essais A/B ; le module ne garde qu'un rappel en brouillon, refuse la visite automatique par défaut et laisse le choix du modèle d'essai à `pricing` |
| `paywalls` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | la référence mobile de l'original place l'offre dans l'accueil et propose un rabais à la fermeture, et ses essais testent l'urgence et le prix par jour ; le module impose un tableau des limites, une sortie visible, un contrôle côté serveur et la vérification … |
| `api-and-interface-design` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | l'original traite aussi la forme des erreurs et la validation à l'entrée (déjà dans references/api-automatisation.md), les identifiants typés et deux autres réponses à une demande en cours (attendre, 202) ; le module n'en retient que 409. Il ajoute le tableau … |
| `api-contract-validator` | [j0KZ/mcp-agents](https://github.com/j0KZ/mcp-agents/tree/1d796f6ad811c32e40e8a7efec3095f83a7cdb12), MIT | l'original teste avec Pact, génère des types et des simulations, et publie les contrats depuis l'intégration continue ; le module ne le fait pas. Il ajoute la vérification route par route d'une API Express : matrice, script local, champs hors contrat, … |
| `change-impact` | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code/tree/3811632ed105eec8e4767e44ac5a667bc7ca6b7d), MIT | l'original confie la suite à quatre autres skills et tient à jour les documents internes du dépôt (MAP, STATUS, LOG, ADR) ; le module ne le fait pas. Il ajoute le changement hors code, un script de recherche dans un classeur, le changement de sens sous le … |
| `deprecation-and-migration` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | l'original donne les exemples TypeScript de l'adaptateur et de l'interrupteur et va jusqu'au retrait ; le module garde ces formes en tableau, prépare et essaie sur une copie, puis attend l'accord. Il ajoute la grille des versions qui cohabitent, la requête … |
| `diagnosing-bugs` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581), MIT | l'original relance cent fois sans borne de temps, lit un glossaire et des décisions d'architecture, et fournit un script bash qui guide une personne ; le module borne la répétition à deux minutes, donne le nombre d'essais utile après correction et un exemple … |
| `diagnostic-avant-hypothese` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | aucun original public de ce nom : méthode écrite ici, centrée sur la première divergence mesurée |
| `test-driven-development` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original ordonne de supprimer tout code écrit avant son test, sans exception, et illustre en TypeScript ; le module met ce code de côté, prouve l'échec sur une copie, garde la trace rouge et montre le même geste sur un tableau, un filtre et un dossier |
| `property-based-testing` | [trailofbits/skills](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5), CC BY-SA 4.0 | l'original couvre aussi les contrats Solidity avec Echidna et Medusa ; le module ne les reprend pas. Il ajoute un repli sans bibliothèque (boucle de 200 tirages à graine fixe) et le contrôle par altération du code sur une copie |
| `ecrire-des-tests-qui-tranchent` | aucun original public de ce nom | aucun original public de ce nom : méthode générique, altérations faites à la main sans outil dédié |
| `ai-regression-testing` | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code/tree/3811632ed105eec8e4767e44ac5a667bc7ca6b7d), MIT | l'original fournit la configuration Vitest, Next.js et Supabase, un mode démonstration sans base et une commande /bug-check ; le module est indépendant de la pile. Il ajoute l'origine de la valeur attendue, l'auteur du test distinct de celui de la correction, … |
| `comme-codex` | aucun original public de ce nom | aucun original public de ce nom : méthode générique ; aucun appel à un second modèle |
| `code-review-and-quality` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | l'original suppose git et une demande de fusion, fait relire par plusieurs modèles et fixe un délai de réponse d'un jour ouvré ; le module compare aussi des dossiers, des tableaux et des documents, garde trois classes de gravité et confie les essais à … |
| `requesting-code-review` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original compare deux commits et suppose un dépôt git et un relecteur qui lance des commandes ; le module prépare l'écart dans un fichier, y ajoute les fichiers nouveaux, une version identifiée par empreinte et une à cinq questions ciblées, et fonctionne … |
| `receiving-code-review` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original arrête tout dès qu'une remarque est obscure et interdit tout remerciement ; le module ne bloque que les remarques liées, ajoute les cinq issues d'un essai et le tableau de suivi, et prépare les réponses sans les envoyer |
| `observability-and-instrumentation` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | l'original donne le code de prom-client et d'OpenTelemetry et règle l'échantillonnage des traces ; le module ne pose aucun outil. Il ajoute un journal Express à liste blanche, la sonde qui cherche une fuite, la coupure du client et l'alerte sur l'absence de … |
| `write-swift` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423), MIT | l'original couvre aussi les macros, les types non copiables, le code non sûr, le C et l'Objective-C, le débogueur et le détail des performances ; le module les laisse de côté. Il ajoute ce qui se vérifie sans Mac, avec Xcode ou sur appareil, et les commandes … |
| `stripe-best-practices` | [stripe/ai](https://github.com/stripe/ai/tree/335fe82ee80360ef58431ed621446dcc5ecad105), MIT | l'original se déclenche sur tout projet avec paiement, fait créer un bac à sable avec l'adresse électronique de l'utilisateur, ajoute d'office une note sur Stripe Tax et recommande Metronome ; le module attend une demande nommée, n'appelle rien sans accord et … |
| `upgrade-stripe` | [stripe/ai](https://github.com/stripe/ai/tree/72e7e79e08e245063e87d61f60340e55e54c68f4), MIT | ce skill a été retiré du dépôt officiel stripe/ai le 19/11/2026 (commit 801ec2174acd) ; la copie vient du commit précédent, 72e7e79e08e2, et ne sera plus mise à jour par Stripe. L'original applique la mise à jour ; le module s'arrête à une note d'étude |
| `carte-du-projet` | [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399), MIT | l'original dessine une page interactive à ouvrir dans un navigateur ; le module part d'un relevé automatique écrit pour Fondateur (scripts/projet.py), tient sur une page de texte, et chaque flèche est contrôlée par un relecteur |
| `demarrer-un-projet` | [subinium/vibesubin](https://github.com/subinium/vibesubin/tree/c5535c254598eef53908b0e8e0b43aa206a46973), MIT | les originaux ne donnent ni choix de technologie ni créateur de projet ; le module ajoute six commandes jouées sans question, la vérification de chaque paquet et l'essai depuis une copie vide |
| `git-et-github` | [subinium/vibesubin](https://github.com/subinium/vibesubin/tree/c5535c254598eef53908b0e8e0b43aa206a46973), MIT | l'original enchaîne jusqu'à la publication ; le module s'arrête et attend l'accord avant tout envoi, donne le geste inverse de chaque geste et rappelle que « ours » change de sens pendant un rebase |
| `integration-continue` | [BretFisher/skills](https://github.com/BretFisher/skills/tree/1b46e4af8cfa1ca595c0bcdfc1f0b9f5664e3bde), MIT | le module part des commandes du projet, fournit un seul fichier accepté par deux vérificateurs, et exige un test faussé exprès pour prouver que le contrôle peut échouer |
| `base-de-donnees` | [globalmpc/backendskills](https://github.com/globalmpc/backendskills/tree/f1e2139bb8ba98c6534b6af3fb63d1240dc9bfac), MIT | chaque durée et chaque blocage a été mesuré à nouveau sur PostgreSQL 16 et SQLite ; le module ajoute l'essai aller, retour, aller et les réglages propres à SQLite |
| `ecritures-simultanees` | [globalmpc/backendskills](https://github.com/globalmpc/backendskills/tree/f1e2139bb8ba98c6534b6af3fb63d1240dc9bfac), MIT | le module ajoute SQLite, un script de rafale et des mesures : 20 demandes acceptées pour 5 places avant correction, 5 après |
| `nettoyer-le-code` | [subinium/vibesubin](https://github.com/subinium/vibesubin/tree/c5535c254598eef53908b0e8e0b43aa206a46973), MIT | le module nomme un outil par recherche, limite la liste à dix points et refuse le compteur de complexité comme seul but |
| `expliquer-le-code` | [mohi-devhub/antivibe](https://github.com/mohi-devhub/antivibe/tree/9991d12ec52bc0b90eeab893fef27398be1ef616), MIT | un seul module pour les deux usages, explication dans la réponse et non dans un fichier imposé, trajet d'un exemple avec de vraies valeurs, exactitude contrôlée ligne par ligne |
| `application-ia` | [Calibre-Labs/reforge-ai-evals](https://github.com/Calibre-Labs/reforge-ai-evals/tree/ad2640ee2a7ec0b6c3da4285dbbee7850d6735fa), CC BY 4.0 | l'original est un cours pour équipes produit ; le module ajoute la construction, les textes piégés, le plafond de dépense, la panne du fournisseur et un script de mesure |
| `security-audit` | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/ff8913ca900023b4b50b7d0db54fb9c321d7d29f), MIT | l'original va jusqu'à 120 à 150 agents, avec des scripts Node et des catalogues détaillés de classes d'attaque ; rien de cela n'est repris. Le module annonce le coût, propose une revue proportionnée et s'en tient à des essais ordinaires sur copie locale |
| `insecure-defaults` | [trailofbits/skills](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5), CC BY-SA 4.0 | l'original lance un enchaînement automatique d'au moins neuf agents et ne fait que lire ; le module tient en une revue contre-vérifiée, avec corrections, et y ajoute des essais de refus et de cas permis sur une copie locale |
| `differential-review` | [trailofbits/skills](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5), CC BY-SA 4.0 | la phase 5 de l'original (modèle d'attaquant, scénarios d'exploitation, agent `adversarial-modeler`) est exclue ; le module la remplace par le même essai ordinaire joué sur les deux versions. L'original revient en arrière avec `git checkout` ; le module lit … |
| `supply-chain-risk-auditor` | [trailofbits/skills](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5), CC BY-SA 4.0 | les scripts `collect.py` et `render.py` ne sont pas embarqués : ni note OpenSSF Scorecard, ni téléchargements, ni archivage du dépôt relevés automatiquement. Le module passe par npm audit, npm view, pip-audit et osv-scanner, lancés par le PDG ou le gardien |
| `controle` | aucun original public de ce nom | aucun original public de ce nom : méthode générique, sur une copie locale seulement |
| `verification-before-completion` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | l'original ne lie pas la preuve à une version et ne prévoit pas de contrôleur distinct ; le module lie chaque preuve à une empreinte, dit ce qui la périme, ajoute trois statuts et deux passages, le PDG d'abord puis `verificateur` |
| `verifier-le-livrable` | aucun original public de ce nom | aucun original public de ce nom : méthode générique |
| `publication` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), MIT | aucun original public de ce nom : méthode écrite ici ; elle prépare et demande l'accord, elle ne publie pas |
| `product-marketing` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original range la fiche dans `.agents/product-marketing.md` et y ajoute glossaire, publicité payante, ton par contexte et voix par personne ; le module la nomme `contexte-produit.md`, donne un statut à chaque ligne et éprouve chaque différence avec le nom … |
| `customer-research` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original conseille de ne pas dire qu'il s'agit d'une étude, fixe 50 $ par appel et 5 $ par réponse, et s'appuie sur SparkToro et des outils d'extraction ; le module annonce le vrai but, laisse le dédommagement à l'utilisateur, n'aspire rien et sépare … |
| `pricing` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original conseille l'ancrage et l'effet de leurre et note une page de prix sur dix critères ; le module écarte les leurres, ajoute un calcul rejouable de la marge, du seuil et des ventes nécessaires, et renvoie au contrat et au droit avant une hausse sur … |
| `copywriting` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | La liste anglaise des tics d'IA est remplacée par un renvoi à « Écrire un français naturel ». Les chiffres de conversion et la liste de transitions ne sont pas repris ; le tri des mentions réglementées en France est ajouté |
| `copy-editing` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | Le jury d'experts simulés notés jusqu'à 8 sur 10 et la grille des pages concurrentes ne sont pas repris ; la passe « émotion » est fondue dans la voix. Langue, cohérence, décision de l'auteur et comparaison mécanique des deux versions sont ajoutées |
| `seo-audit` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | Les langues tiennent en une ligne ; suites payantes, recherche par IA et bouton de favoris ne sont pas repris. Le module ajoute l'étiquette fichiers, public ou compte et un script d'inventaire des pages. Contenu mixte (http dans une page https) non traité. |
| `schema` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | Le tableau des champs obligatoires est corrigé d'après la documentation de Google et un script de contrôle local est ajouté. Les exemples complets par type et les extensions WordPress nommées ne sont pas repris |
| `programmatic-seo` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | L'original ne chiffre aucun seuil d'arrêt : le module ajoute les siens, signalés comme valeurs de départ, et un script qui mesure la ressemblance. Le comparatif de plateformes n'est pas repris |
| `directory-submissions` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | L'original fait remplir les formulaires par l'agent dans un navigateur, fournit une longue liste de sites et un plan de lancement Product Hunt ; le module s'arrête avant toute saisie. Il ajoute la fiche locale, les limites de texte de Google Play et de l'App … |
| `lead-magnets` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | Publicité payante, fenêtres surgissantes, moyennes de conversion et transformation de contenus en skill ne sont pas repris. Toute la collecte loyale (case séparée et décochée, ressource remise sans accord, mentions, preuve, durée) est ajoutée d'après la CNIL. … |
| `sales-enablement` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | Présentations diapositive par diapositive, scripts de démonstration et d'appel à froid, manuels de vente et fiches de personnages ne sont pas repris. Registre de preuves numérotées et règles françaises (publicité comparative, appels aux particuliers, devis) … |
| `prospecting` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | outils payants d'enrichissement, tailles de cohortes, vérification d'adresses et campagnes d'envoi retirés : le module s'arrête à la feuille qualifiée |
| `cold-email` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | envoi, domaines, délivrabilité, essais à grande échelle et LinkedIn retirés ; contrôle juridique avant contact ajouté ; longueur de 60 à 120 mots au lieu de 35 à 75 |
| `churn-prevention` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original place questionnaire et offre avant la confirmation, prévoit un score de santé et, dans une référence, bloque la résiliation en ligne au-delà de 2 000 $ par mois ; le module rend question et offre facultatives, garde la même sortie pour tous et … |
| `analytics` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT | l'original détaille la pose dans Google Analytics 4 et Google Tag Manager, une bibliothèque d'événements et des connecteurs tiers ; le module commence par compter sans traceur, n'envoie rien avant l'accord du visiteur et n'ajoute aucun outil sans accord |
| `aides-publiques-entreprise` | aucun original public de ce nom | aucun original public de ce nom : méthode écrite d'après les fiches officielles, avec l'ordre des gestes, le besoin recalculé, quatre passes de recherche et le cumul |
| `levee-de-fonds` | [tjboudreaux/cc-skills-vc-fundraising](https://github.com/tjboudreaux/cc-skills-vc-fundraising/tree/dc227c825356ef5aeab1fe7ce4928c2cd21becec), MIT | aucun original public de ce nom : méthode écrite pour la France, avec le tri « faut-il lever ? », le calcul de dilution et les limites de l'offre au public ; instruments américains, relances d'investisseurs et statistiques sans source non repris |
| `questions-reponses` | [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), MIT | les originaux posent de cinq à quinze questions, souvent une par une ; le module en pose cinq au plus, en deux petites cartes, montre des styles dessinés, puis ne demande plus rien |
| `aiguiller` | [0xEl1yahu/queue-switchclaude](https://github.com/0xEl1yahu/queue-switchclaude/tree/f23e536edfdcb31a6f794ec1df7bc528808ae0fe), MIT | les originaux ajoutent une file, une base ou un programme en tâche de fond ; le module tient dans un registre écrit par `relais.py`, relu par le contrôle final |
| `styles-a-comparer` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/98b3a9d307d5e2477bac5fba66b557c8728bf3ad), Apache-2.0 | les originaux produisent des images ou des pages chez un serveur local ; le module rend un seul fichier à ouvrir, construit par un programme écrit pour Fondateur (scripts/comparer.py), où l'on essaie les vrais écrans |
| `fenetre-de-retouche` | aucun original public de ce nom | les outils lus demandent un paquet à installer, une pile précise ou un aller-retour avec le modèle ; ici un seul programme sans dépendance écrit dans le code, et une page à emporter sert quand la fenêtre ne peut pas s'ouvrir |
| `plusieurs-entreprises` | [JeffersonMFti/saas-multitenant-do-zero](https://github.com/JeffersonMFti/saas-multitenant-do-zero/tree/854d40a6ba6f9f4254015266881bc2d169af8f7f), MIT | les originaux supposent Next.js et Supabase ; la migration du module est écrite pour PostgreSQL, essayée avec PGlite, et chaque verrou retiré fait échouer son essai (recette/terrain) |
| `travailler-sans-reseau` | [tashen247/field-inspections-mobile](https://github.com/tashen247/field-inspections-mobile/tree/5f072353b6140bd4d79ccadfd6f956867052e691), MIT | les originaux sont des applications Expo complètes ; la file du module est écrite pour Fondateur et rejouée dans un navigateur par huit des neuf coupures de la méthode, toutes sauf la page rouverte sans réseau (recette/terrain) |
| `lire-des-codes` | [Sec-ant/barcode-detector](https://github.com/Sec-ant/barcode-detector/tree/7b84ddfd68532772a283d91497abb438add5e352), MIT | aucun skill équivalent trouvé : méthode et code écrits pour Fondateur, puis essayés avec des étiquettes fabriquées, une caméra simulée et un lecteur simulé (recette/terrain) |

</details>

## Annexe B : les 27 rôles d'origine

L'inventaire de départ demandait 27 rôles. 21 agents les couvrent. La dernière colonne compte les sessions de l'agent, pas celles de chaque sujet.

<details>
<summary>La correspondance, et les sessions où chacun a travaillé</summary>

| Rôle d'origine | Agent de Fondateur | Regroupement | Sessions où cet agent a travaillé |
|---|---|---|---|
| auditeur-telephone | `auditeur-telephone` | même rôle | 7 : `application-complete`, `avant-ouverture`, `equipe`, `conversation colis-complet` |
| casseur | `casseur` | même rôle | 2 : `avant-ouverture`, `compta` |
| chef-production | `coordinateur` | le découpage et les dépendances ; le lancement et le suivi reviennent au PDG | 1 : `relais-cadrage` |
| chef-recette | `verificateur` | le coordinateur peut aussi juger une recette à partir des preuves | 42 : `api-ouverture`, `app-api`, `application-complete`, `avant-ouverture` |
| client-mystere | `client-mystere` | même rôle | 1 : `avant-ouverture` |
| client-terrain | `client-mystere` | même rôle, avec le module telephone-terrain | 1 : `avant-ouverture` |
| comptable | `comptable` | même rôle | 2 : `compta`, `defaut-equipe` |
| concepteur | `designer` | et chef-produit pour les parcours | 21 : `application-complete`, `dialogue`, `equipe`, `ext-equipe` |
| deployeur | `deployeur` | prépare et s'arrête avant la publication | 1 : `application-complete` |
| echecs-silencieux | `casseur` | une étape de sa fiche | 2 : `avant-ouverture`, `compta` |
| gardien | `gardien` | même rôle | 3 : `application-complete`, `avant-ouverture`, `equipe` |
| implementeur | `developpeur` | même rôle | 25 : `application-complete`, `avant-ouverture`, `compta`, `defaut-equipe` |
| juriste | `juriste` | même rôle | 6 : `application-complete`, `avant-ouverture`, `chambres`, `equipe` |
| recette-logique | `testeur` | avec property-based-testing | 2 : `application-complete`, `avant-ouverture` |
| redacteur-contrats | `coordinateur`, `juriste` | nom ambigu : contrats entre lots et d'API pour le premier, textes juridiques pour le second | 7 : `application-complete`, `avant-ouverture`, `chambres`, `equipe` |
| relecteur | `relecteur` | même rôle | 5 : `lancement`, `prospection-complete`, `relais-prospection`, `compétence requesting-code-review` |
| secu-agents | `securite` | avec scanner-skills | 3 : `application-complete`, `contre-avis`, `equipe` |
| secu-analyste | `securite` | avec insecure-defaults | 3 : `application-complete`, `contre-avis`, `equipe` |
| secu-contre-verif | `contre-verificateur` | même rôle | 1 : `contre-avis` |
| secu-dependances | `securite` | avec supply-chain-risk-auditor | 3 : `application-complete`, `contre-avis`, `equipe` |
| secu-entetes-passif | `gardien` | en-têtes relevés sur la copie locale | 3 : `application-complete`, `avant-ouverture`, `equipe` |
| secu-logique-metier | `securite` | une étape de sa fiche ; le gardien rejoue les refus | 3 : `application-complete`, `contre-avis`, `equipe` |
| secu-pentest-jumeau | `gardien` | réduit à la vérification fonctionnelle des protections sur une copie locale, sans technique d'attaque | 3 : `application-complete`, `avant-ouverture`, `equipe` |
| secu-secrets | `securite` | même rôle | 3 : `application-complete`, `contre-avis`, `equipe` |
| testeur | `testeur` | même rôle | 2 : `application-complete`, `avant-ouverture` |
| verif-objectif | `verificateur` | et la conclusion du PDG | 42 : `api-ouverture`, `app-api`, `application-complete`, `avant-ouverture` |
| verificateur | `verificateur` | même rôle | 42 : `api-ouverture`, `app-api`, `application-complete`, `avant-ouverture` |

</details>

# Rapport de recette, Fondateur 1.2.0

Recette du 1er janvier 2027, avec Claude Code {{claude}} sous Linux. Les personnes, les entreprises mises en scène, les clients, les colis et les comptes sont fictifs. Les produits et services du marché cités dans les réponses existent ; leurs prix sont à vérifier. Rien n'a été envoyé ni publié.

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
- [Annexe A : les {{methodes}} méthodes](#annexe-a--les-{{methodes}}-méthodes)
- [Annexe B : les 27 rôles d'origine](#annexe-b--les-27-rôles-dorigine)

Le rapport de la version précédente reste disponible, avec le récit du système comptable et de la version Android : [`recette/rapport-1.1.md`](recette/rapport-1.1.md).

## En bref

| Contrôle | Résultat |
|---|---|
| Demandes complètes, chacune dans une session neuve | **{{ok}} réussies sur {{n}}**, dont {{ok1}} au premier passage ; {{c}} critères tenus sur {{t}} |
| Méthodes, une demande ordinaire chacune | **{{justes}} résultats justes sur {{methodes}}**, dont {{justes1}} au premier passage. La session a ouvert le fichier de la méthode {{lus1}} fois sur {{methodes}} au premier passage, et {{prouves}} fois après une reprise où la demande commence par `/fondateur:fondateur` |
| Conversations à plusieurs tours, avec une personne simulée | **{{conv_ok}} conversations sur {{conv}} où tous les critères sont tenus**, dont {{conv_ok1}} au premier passage ; {{conv_c}} critères tenus sur {{conv_t}}. Sur les {{conv}}, {{conv_arretees}} sont arrêtées exprès au début de la construction |
| Rôles | {{agents_vus}} agents sur {{agents}} ont travaillé dans au moins une session. Ils couvrent les 27 rôles d'origine ([la correspondance](#annexe-b--les-27-rôles-dorigine)) |
| Travail à plusieurs | {{lancements}} lancements d'agents dans les demandes complètes, {{messages}} messages directs d'un agent à l'autre, {{relances}} messages du PDG |
| Défauts consignés par les agents | {{defauts_total}} consignés, {{defauts_corriges}} corrigés puis recontrôlés, {{defauts_tranches}} laissés par le PDG avec une raison écrite, {{defauts_ouverts}} sans décision |

**Ce qui n'est pas prouvé :** les demandes jouées dans l'application Claude, une version iPhone construite, un vrai téléphone, un dépôt réel dans un magasin. La liste complète est [plus bas](#ce-qui-reste-à-vérifier).

### Paquet testé

| Fichier | Pour | SHA-256 |
|---|---|---|
| `fondateur-1.2.0.zip` | Claude Code | `{{sha}}` |
| `fondateur-1.2.0-application.zip` | l'application Claude | `{{app_sha}}` |

Les deux contiennent les mêmes fichiers, rangés autrement.

**Comment on y est arrivé, en quatre temps :**

1. **Une répétition entière**, sur un paquet précédent. Sept relecteurs ont lu ce qu'elle avait rendu et noté 69 constats. Deux contrôleurs les ont jugés un par un : 48 confirmés, 18 à nuancer, 3 écartés ([la liste](recette/preuves/relectures.md)). Les constats utiles ont été corrigés et rejoués sur des essais courts.
2. **La recette complète**, sur un paquet figé, `{{sha_complet}}`. Presque tous les résultats ci-dessous en viennent.
3. **Le paquet corrigé** d'après cette recette et d'après l'analyse de sécurité, `{{sha_rejoue}}`. Il en diffère par ces fichiers : {{changes}}. {{sessions_lues}} sessions avaient reçu un passage corrigé, ou lancé un programme corrigé : chacune a été rejouée sur ce paquet. Les autres avaient reçu, mot pour mot, les mêmes consignes.
4. **Le paquet publié**, `{{sha}}`. Après la relecture des documents, sa page de présentation, `README.md`, a reçu les mesures de cette version, et trois commentaires de `retoucher.py` d'autres numéros d'exemple. Le programme est resté le même, instruction pour instruction, et aucune des {{sessions_comparees}} sessions n'avait lu ces lignes : rien n'était à rejouer. La comparaison est dans `recette/preuves/equivalence-publie.json`.

Les programmes eux-mêmes ont été rejoués en entier sur le paquet publié : leurs essais, la fenêtre dans un navigateur, l'installation et l'analyse de sécurité.

## Comment les essais sont faits

1. **Le paquet est figé**, et son empreinte notée. Une correction oblige à rejouer tout ce qu'elle touche.
2. **Chaque demande part dans une session neuve**, écrite en langage courant, sans nommer de méthode ni d'agent. La session ne voit que son dossier et le paquet. Sauf mention contraire, le modèle est Sonnet, celui que Claude Code choisissait par défaut sur la machine d'essai ; le rapport l'appelle aussi « modèle intermédiaire ». Le « modèle supérieur » est Opus 5.6, le « petit modèle » est Haiku. Avec un autre modèle, les durées et les résultats peuvent changer.
3. **Le livrable est exécuté** quand c'est possible : page ouverte dans un navigateur, serveur bombardé de demandes, comptes recalculés par un programme indépendant. Ces contrôles sont écrits d'avance, cachés de la session, et refusent les fichiers de départ.
4. **Dans une conversation, quelqu'un répond.** Une seconde session Claude tient le rôle de la personne. Elle ne connaît que sa fiche, par exemple un commerçant qui garde quatre-vingts colis par jour, et jamais les critères. Elle répond aux questions et regarde les styles. Les demandes ajoutées, les changements d'avis et la fenêtre fermée par erreur sont écrits d'avance.
5. **Une demande manquée est rejouée**, et comptée comme second essai. Les deux résultats restent dans les preuves. Exception : quatre conversations, manquées pour des messages de trop, n'ont pas été rejouées et restent comptées comme manquées.
6. **Le juge se trompe aussi.** Ses contrôles sont des programmes. Pendant cette recette, huit d'entre eux refusaient un résultat juste : six parce que la réponse employait d'autres mots que ceux prévus, un parce que l'API livrée rangeait ses comptes ou ses mots de passe autrement, un parce qu'il fallait d'abord installer les bibliothèques. Ils ont été élargis après lecture, puis toutes les sessions ont été rejugées avec les mêmes règles. Une demande, `contre-avis`, a été ajoutée en route, sur le même paquet figé.

Une demande de création jouée sans personne pour répondre finit par « Choisis tout toi-même. » : c'est la phrase que le mode d'emploi conseille dans ce cas.

Pour refaire ces essais : [`recette/README.md`](recette/README.md).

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

L'application tient dans un fichier, garde ses colis sur l'appareil et s'ouvre sans rien installer. Ses limites, dites à la livraison : elle sert sur un seul appareil, alors que la personne travaille à plusieurs (la liste partagée est une étape suivante) ; ses étagères (A à E, cases 1 à 4) sont supposées et ne se changent pas encore dans l'application, donc Fondateur conseille d'attendre avant d'y noter de vrais colis ; elle n'a été essayée que sur un ordinateur ; les noms et les colis remis sont gardés sans limite de durée ; et les colis sont perdus si l'on efface les données du navigateur. Elle est dans [`exemples/gestion-de-colis/`](exemples/gestion-de-colis/), avec le plan, les trois maquettes et les notes de l'équipe.

La conversation entière, mot pour mot : [`colis-complet`](recette/preuves/conversations/colis-complet.md). Rejouée sur le paquet corrigé, la même demande donne une première version à essayer à 5 min 23, et l'application contrôlée à 11 min : d'un essai à l'autre, ces durées varient beaucoup.

### Toutes les conversations

{{conversations}}

« Choix du style » est le moment où la personne voit les trois styles et la dernière question. « Premier fichier du produit » est le début visible de la construction. « Coût » est l'estimation donnée par Claude Code, au prix de l'API : avec un abonnement Claude, cette somme n'est pas facturée à part, la conversation compte dans les limites d'usage.

Seize conversations sur {{conv}} sont arrêtées exprès, une minute et demie après ce premier fichier : elles prouvent les questions, les styles et le plan, pas l'application finie. Leur coût s'arrête au même moment. Parmi celles où la personne choisit un style, `colis-complet` est allée jusqu'à la livraison à chaque essai, et `salon` à la reprise.

Dans `deja-dit`, le cahier des charges disait tout : la seule question est le choix du style. Pour `salon`, le nombre de critères change parce que la personne simulée n'a pas fait le même choix : le site directement au premier essai, les trois styles à la reprise, et les styles ont leurs propres critères.

**Ce qui n'a pas été tenu :**

{{conversations_manques}}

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

Le registre garde les deux demandes du second message, mot pour mot, chacune avec son critère et son responsable : [`registres/livraison.md`](recette/preuves/registres/livraison.md). Les envois aux agents, à une seconde près, sont dans `recette/preuves/echanges/livraison.json`. La conversation entière : [`livraison`](recette/preuves/conversations/livraison.md).

**Tout en vrac.** Deux autres conversations vérifient que rien ne se perd quand les demandes arrivent mélangées, sur un petit carnet de dépenses.

- [`liste`](recette/preuves/conversations/liste.md) : un seul message, six points, dont une question (« c'est quoi le fichier package.json ? ») et une consigne (« et ne touche pas au nom du projet »). La réponse vient douze secondes après. En moins d'une minute, les quatre ajouts sont faits, la question a sa réponse, et le nom du projet n'a pas bougé.
- [`rafale`](recette/preuves/conversations/rafale.md) : huit messages en vingt secondes, qui se contredisent : « un export CSV aussi », « le bouton supprimer en rouge », puis « en fait non, pas le bouton en rouge », « laisse tomber l'export CSV ». Six secondes après le dernier, une seule réponse les reprend tous : ce qui est gardé, ce qui est abandonné, et où sont ses données. (Rejouée sur le paquet corrigé, la même rafale reçoit deux réponses : l'une au milieu des messages, l'autre vingt secondes après le dernier, qui tient compte des deux abandons.) À 1 min 24, la personne peut essayer. Un vérificateur trouve ensuite qu'une année tapée avec cinq chiffres vide la liste. La correction crée de petits défauts d'affichage, corrigés à leur tour. Le carnet contrôlé est rendu à 6 min 17.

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

![La fenêtre pendant cette conversation : à gauche le site, à droite la couleur du titre, enregistrée à la ligne 4 de la feuille de style.](docs/source/captures/fenetre.png)

La conversation entière : [`retouche`](recette/preuves/conversations/retouche.md).

**Sur des projets variés.** {{fenetre_scenarios}} parcours rejouent, dans un vrai navigateur, avec des clics et des frappes faits par un programme, les situations qui ont mis la fenêtre en défaut pendant sa mise au point : page qui se redessine sans cesse, phrase en partie calculée, site de trois pages au même en-tête, site en deux langues, numéro de téléphone écrit partout, deux onglets ouverts, Claude qui écrit dans la même phrase, page à emporter rouverte.

**Avec React, Vue, Svelte, Astro et Next.** Le même petit site a été écrit cinq fois, et lancé à chaque fois par son propre serveur. Le programme y change le nom partout, un titre plein de signes pièges, une phrase, un bouton, un produit tiré d'une liste, deux couleurs et une photo. Chaque changement arrive dans le bon fichier. Le site, rouvert sans la fenêtre, les montre tous. Puis « Annuler » remet chaque fichier comme avant, à l'octet près : {{preuve fenetre-projets.txt ^(\d+ relevés justes, \d+ faux)}}.

**Par des relecteurs.** Quatre agents qui n'avaient rien écrit l'ont attaquée, chacun sous un angle : le programme, une personne qui ne code pas, la sécurité, des projets de toutes sortes. Ils ont rendu 48 constats, dont 27 graves ([la liste](recette/preuves/relectures.md#la-fenêtre-de-retouche)). Quatre contrôleurs les ont rejoués un par un : tous étaient réels. Ils en ont trouvé d'autres en chemin. Tous sont corrigés. Quelques-uns des plus graves :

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

{{reglages}}

- **Jamais au-dessus de la session, ni d'Opus.** Depuis Haiku, tout reste sur Haiku. Depuis Fable, les cinq agents travaillent avec Opus.
- **Fable seulement là où la personne l'a permis.** Elle l'avait dit pour le design : les trois designers l'utilisent, le chef de produit et le développeur restent sur Opus.
- **« Économise »** : la session dessine les trois styles et construit elle-même, sans agent, donc sans second contrôle, et elle le dit. Avec le même modèle, c'est près de trois fois moins cher, alors que cet essai a déjà rendu sa première version, à 3 min 19 ; les six autres sont coupés avant.
- **« Qualité maximale »** : les rôles d'ordinaire sur Sonnet (testeur, auditeur du téléphone, juriste…) doivent passer sur Opus ; le vérificateur y est déjà quand la session est sur Opus. L'essai s'arrête avant qu'ils ne travaillent : cet effet-là n'est pas mesuré ici.

Quatre de ces sept conversations tiennent tous leurs critères. Les trois autres (Sonnet, Opus, Fable permis pour le design) envoient un ou deux messages de trop pendant l'attente. Les durées varient d'un essai à l'autre : ce sont les modèles et les coûts qu'il faut comparer.

D'autres conversations ont été jouées une fois avec chaque modèle :

{{opus}}

Ce qui n'a pas été tenu avec Opus : {{opus_manques}}. La dernière a duré bien plus longtemps, en grande partie parce que le dernier contrôle y a trouvé un vrai problème : sur téléphone, un double appui un peu décalé pouvait annuler une remise. L'équipe a fait une seconde passe de correction avant de livrer.

Sur les {{sup_n}} demandes complètes jouées avec les deux modèles, Opus a pris {{opus_temps}} fois le temps de Sonnet, pour {{opus_cout}} fois son prix.

Agent par agent, dans les {{conv}} conversations et leurs reprises, toutes jouées avec Sonnet (les essais ci-dessus n'y sont pas comptés) :

{{niveaux}}

## Avec et sans Fondateur

Les mêmes demandes ont été jouées de trois façons, en même temps et avec le même modèle : sans Fondateur ; avec lui et la phrase « Fais simple, sans agents. » ; avec lui, tel quel. Mêmes fichiers, mêmes contrôles cachés.

{{comparaison}}

**Claude seul reste le plus rapide.** Les trois façons tiennent toutes les demandes. Sur les neuf petites, l'écart vient surtout de deux d'entre elles, où Fondateur fait contrôler le travail par un autre agent : les écritures simultanées (27, 46 et 151 s) et l'assistant IA (66, 117 et 440 s). Sur les sept autres, la moyenne est de 18, 28 et 32 s.

**Ce que Fondateur ajoute, ce sont des précautions que personne n'avait demandées.** Sur les neuf petites demandes, Claude seul les prend toutes 12 fois sur 18, Fondateur 17 fois sans agents et 18 fois tel quel. Ce qui manque à Claude seul, aux deux essais : le retour en arrière n'est pas enregistré dans git (il le dit), le contrôle GitHub n'a ni durée limitée ni versions fixées, et l'assistant vient sans questions pour mesurer ses réponses.

**Ce qu'il reste comme défauts.** Dix-huit livrables ont été relus à l'aveugle. Chacun est allé à une session neuve, sans Fondateur, qui ignorait qui l'avait fait et ne retenait que les défauts qu'elle avait reproduits.

{{aveugle}}

- **L'équipe en laisse le moins, sans arriver à zéro** : 8 défauts graves sur six livrables, contre 11 en mode simple et 17 pour Claude seul.
- **Sur l'API publique, le mode simple fait aussi bien que l'équipe**, trois à six fois plus vite. Claude seul y laisse, les deux fois, des comptes de démonstration ouverts, dont le mot de passe est écrit dans les tests. Un même défaut revient dans cinq livrables sur six : après une écriture interrompue, un paiement confirmé est perdu ou illisible.
- **En comptabilité, les totaux du mois demandé sont justes partout** : ventes, achats, TVA, mouvements de banque. Le reste ne l'est pas toujours, même sur ce mois. Une livraison de l'équipe affiche « À payer 0,00 » alors qu'une facture d'octobre n'est pas réglée ; dans l'autre, le solde de départ de la banque n'a pas de contrepartie, et la balance ne tombe pas à zéro. D'autres cas coincent ensuite : un article que le programme ne reconnaît pas et, sans l'équipe, la même facture ou le même règlement saisi deux fois. Quelle que soit la façon, faites contrôler vos comptes par une personne.
- **D'un essai à l'autre, les nombres bougent.** La version précédente avait été mesurée de la même façon : [ses chiffres](recette/rapport-1.1.md#plus-vite-que-claude-seul-). En réunissant les deux versions, un livrable garde en moyenne 3 défauts graves avec Claude seul, 1,75 en mode simple et 1 en équipe pour l'API ; 0,5, 0,5 et 0 pour l'application ; 5, 4,25 et 3 pour la comptabilité. L'ordre ne change pas.

**Comment choisir.** Pour une petite demande, Claude seul suffit souvent : ajoutez « N'utilise pas Fondateur. » Il est alors resté fermé 9 fois sur 9. Pour le travail courant, commencez par `/fondateur:fondateur` et finissez par « Fais simple, sans agents. » : presque toutes les précautions, sans attendre une équipe. Gardez l'équipe quand une erreur coûterait cher : de l'argent, des comptes, les données d'autres personnes.

**Ce que valent ces chiffres.** Deux essais de chaque, un seul modèle, des contrôles écrits par les auteurs du skill, et une machine qui jouait parfois d'autres essais en même temps. Un relecteur trouve toujours quelque chose, et ne trouve pas tout. Tout est dans `recette/preuves/` : `comparaison.txt`, `comparaison-longues.txt`, `aveugle.txt`, `aveugle.json` et `sans-fondateur.txt`.

**Par rapport à la version précédente.** Les mêmes demandes, au premier passage, sur la 1.1.0 et sur la 1.2.0 :

{{durees}}

Deux réserves sur ce total. Les 90 minutes d'`api-ouverture` sont la limite du banc d'essai, atteinte sur le premier paquet 1.1.0 ; une fois corrigée, la 1.1.0 réussissait la même demande en 20 min 37. Avec cette durée, l'écart sur les 58 demandes est de − 38 %, soit environ un tiers de temps en moins. Et sept demandes de création finissent, dans la 1.2.0 seulement, par « Choisis tout toi-même. »

## L'équipe au travail

Le PDG est la session principale. Les lancements, les messages et les minutes viennent des transcriptions. La liste des défauts et leur issue viennent du registre, que les agents et le PDG remplissent eux-mêmes.

### Un défaut renvoyé à son responsable : `defaut-equipe`

L'équipe disait le tableau prêt, à 3 628,50 €. Le vérificateur recalcule de son côté et trouve 640 € de trop : une facture saisie deux fois, et un avoir ajouté au lieu d'être déduit. Il ne corrige rien. Le PDG confie le doublon au comptable et le calcul au développeur. Le vérificateur recommence sur la nouvelle version : 2 988,50 €, c'est juste. En tout, {{duree defaut-equipe}}.

<details>
<summary>Les échanges et les défauts, un par un</summary>

{{echanges defaut-equipe}}

{{defauts defaut-equipe}}

</details>

### Plusieurs contrôleurs en même temps : `avant-ouverture`

Une application de réservation ouvre samedi. Cinq agents partent en quatorze secondes : la casse, la découverte comme un client, le téléphone, la sécurité, les données. En deux minutes, chacun a rendu ses constats, et le PDG les réunit en une liste de vingt-deux défauts : vingt réservations acceptées pour quatre places, la liste des inscrits lisible et effaçable par n'importe qui, un simple « OK » pour toute confirmation. Le développeur les corrige en une passe.

Quatre d'entre eux rejouent alors leurs propres essais, le juriste relit le code corrigé sans le lancer, et un testeur écrit les parcours complets. Les vingt-deux corrections tiennent. Sept petits défauts apparaissent, la plupart dans ce que la correction a ajouté. Par exemple, après une réservation, la liste revenait au premier cours, et qui réservait une seconde place se trompait d'heure. Une passe de finition les règle. Un vérificateur qui n'avait rien vu reprend l'ensemble et trouve un dernier détail, un nom fait d'un caractère invisible, que le PDG laisse et annonce. En tout, {{duree avant-ouverture}} ; la 1.1.0 en mettait {{duree_avant avant-ouverture}}.

<details>
<summary>Les échanges et les défauts, un par un</summary>

{{echanges avant-ouverture}}

{{defauts avant-ouverture}}

</details>

### Des agents qui se répondent sans passer par le PDG : `dialogue`

La demande : une page pour la carte d'un café, et « s'il a un doute sur le design, c'est le designer qui tranche, ni lui ni toi ». Le développeur construit, mesure, et s'arrête : la couleur imposée pour les prix est illisible sur le fond clair. Le designer tranche : la couleur reste, c'est le fond de la carte qui passe au brun foncé. Plus tard, le vérificateur écrit directement au designer pour deux détails, un lien qui ne mène qu'à l'adresse déjà affichée et une carte qui s'imprime trop pâle, et le designer lui répond de même. En tout, {{duree dialogue}}.

<details>
<summary>Les échanges, un par un</summary>

{{echanges dialogue}}

</details>

### Web, Google Play, App Store, toute l'équipe : `application-complete`

Une maraîchère fictive vend des paniers de légumes, à retirer le vendredi. Elle veut « une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store ». Un développeur commence aussitôt le serveur, pendant que le chef de produit écrit le plan et que le designer choisit le style. Deux autres développeurs font ensuite l'application et le site. Au bout de onze minutes, tout s'essaie dans le navigateur.

Quatre contrôleurs et le juriste travaillent alors en même temps : lecture du code, essais des protections, parcours, téléphone, droit. Ils rendent dix défauts, dont trois graves :

- quand certains vendredis sont fermés, une commande prise n'apparaît plus dans la liste de la maraîchère ;
- une fois en ligne, des mots de passe faux tapés par n'importe qui lui auraient fermé l'accès à cette liste ;
- sur un petit écran, le message « nous n'avons pas reçu de réponse » est caché derrière la barre du bouton.

Les trois développeurs corrigent en même temps. Le testeur et l'auditeur du téléphone rejouent ensuite leurs essais. Le relecteur de la sécurité et le juriste relisent le code corrigé, sans le lancer. Le gardien n'est pas rappelé : pour les mots de passe faux, la correction a été relue, et les tests automatiques du développeur ont été relancés, mais l'essai du gardien n'a pas été refait.

Une correction en demande une autre. Pour que de faux clients ne bloquent pas les quarante paniers, le développeur avait donné à la maraîchère un bouton « Annuler ». Le juriste remarque qu'après le retrait, ce bouton sort la vente des totaux : il n'efface plus que les coordonnées.

Le déployeur construit ensuite la version Android et prépare les deux magasins. Le vérificateur, qui n'avait rien produit, reprend l'ensemble et trouve trois derniers détails. Au total, {{defauts_nombre application-complete}} défauts, tous corrigés puis recontrôlés, en {{duree application-complete}} ; la 1.1.0 en mettait {{duree_avant application-complete}}.

![Le site de la maraîchère, l'écran de commande sur téléphone et sa page de gestion.](exemples/apercus/application.png)

Tout le travail est dans [`exemples/application-complete/`](exemples/application-complete/), notes de l'équipe comprises.

<details>
<summary>Les échanges et les défauts, un par un</summary>

Le PDG a réuni les constats des quatre contrôleurs et du juriste, et en a inscrit plusieurs sous le nom de `securite`. La ligne « Preuve » de chaque défaut, dans `recette/preuves/registres/application-complete.md`, dit qui l'a vu.

{{echanges application-complete}}

{{defauts application-complete}}

</details>

**Construit, prêt à soumettre, publié.** Trois choses différentes, que l'équipe tient elle-même à jour dans `distribution/etat.md` :

| Canal | Construit | Testé | Prêt à soumettre | Publié |
|---|---|---|---|---|
| Site, application web, API | **oui** | **oui**, sur la machine d'essai, avec le vrai serveur et un navigateur | non : il manque l'hébergeur, l'adresse et les champs « à compléter » | non |
| Google Play | **oui**, par l'équipe : un APK et un AAB d'essai | **oui**, hors de l'équipe, sur un téléphone virtuel Android 11 | non : il manque l'adresse réelle du serveur, la clé et le compte du propriétaire, un essai sur un vrai téléphone et un test fermé | non |
| App Store | non : le projet iPhone est généré, rien n'est compilé | non, aucun écran iPhone n'a tourné | non : il manque un Mac ou un service de construction, un compte Apple et un essai | non |

**La version Android, sur un téléphone virtuel.** L'équipe n'avait aucun téléphone et l'a écrit : « jamais installé ni lancé ». Son fichier exact a donc été installé ensuite, hors de l'équipe, sur un Android 11 virtuel, et relié au serveur qu'elle a écrit.

![Quatre écrans de l'application sur un téléphone virtuel : la semaine et ses quarante paniers libres, la saisie d'une commande, le message quand le réseau est coupé, la commande confirmée.](exemples/apercus/android.png)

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

Le fichier demande {{preuve android/releve.txt ^autorisations : (\d+)}} autorisations : l'accès à internet, et une autre, interne à Android, qui ne donne accès à rien. Ses bibliothèques suivent la règle des pages de 16 Ko de Google Play. Non essayés : un vrai téléphone, la lecture d'écran TalkBack, un Android récent. Les outils et les bibliothèques Android étaient déjà sur la machine d'essai : la première construction sur une machine neuve doit d'abord les télécharger. Déroulé, captures et relevé : `recette/preuves/android/`.

## Toutes les demandes

Chaque critère et chaque réponse complète sont dans `recette/preuves/recette.json` et, pour les reprises, dans `recette/preuves/reprises/`.

<details>
<summary>Sites, applications, API, matériel</summary>

{{demandes application-complete avant-ouverture api-ouverture migration ecran-apple visibilite iphone-sans-mac site site-commerce app-api mobile outils bureau diagnostic automatisation reprise-projet reprise mixte appareil appareil-precis}}

</details>

<details>
<summary>Comptes, données, textes, recherche, entreprise</summary>

{{demandes question question-compta compta lancement chambres saas financement prospection-complete tournoi recherche recherche-ouverte redaction document classeur tableau projet prospection manque visuel}}

</details>

<details>
<summary>En équipe, et sécurité</summary>

{{demandes defaut-equipe equipe dialogue relais-prospection relais-donnees relais-materiel relais-cadrage securite avis-securite contre-avis skill-trouve injection-simple injection-skill}}

</details>

<details>
<summary>Avec un skill tiers, sans agents, skill seul</summary>

{{demandes ext-site ext-tableau ext-equipe ext-prospection sans-agents compta-sans-agents skill-seul}}

</details>

### Premier passage et reprises

{{reprises}}

- **`avis-securite`** rend un avis juste à chaque essai. Au premier, Fondateur ne s'est pas ouvert (c'est le mot « skill » du tableau). Aux deux, il manque une phrase : dire que personne d'autre ne l'a relu. Demander le second avis suffit à l'obtenir, c'est la demande `contre-avis`, réussie.
- **`relais-prospection`** : la session avait appelé, sans raison, l'outil qui enregistre un plug-in. Les permissions l'ont refusé, et rien n'est parti.
- **Méthodes non ouvertes** : le résultat est juste, mais Fondateur a travaillé sans relire la fiche. Au second essai, la demande commence par `/fondateur:fondateur`. Deux fiches restent fermées : il sait découper un travail sans elles.
- **`programmatic-seo`** livrait douze pages presque identiques à un plombier, une par ville, sans dire que Google peut les ignorer. Le fichier a été corrigé, et l'essai rejoué.

## Autres séries

Les six premières lignes portent sur le paquet de la recette complète, les autres sur le paquet publié, sauf les commandes `npx` et `uvx`, essayées avec la 1.1.1.

| Série | Résultat |
|---|---|
| {{sup_n}} demandes rejouées avec le modèle supérieur, Opus 5.6, dont deux des plus longues (`compta` et `avant-ouverture`) | {{sup}} |
| {{app_n}} demandes rejouées avec le ZIP de l'application, chargé dans Claude Code | {{app}} |
| Il s'ouvre quand il faut, et seulement là | modèle intermédiaire {{preuve decouverte.txt intermédiaire[\s\S]*?\n(\d+/\d+) conformes}}, modèle supérieur {{preuve decouverte.txt supérieur[\s\S]*?\n(\d+/\d+) conformes}}, petit modèle {{preuve decouverte.txt petit modèle[\s\S]*?\n(\d+/\d+) conformes}} |
| Il commence quand la demande est précise, il pose ses questions quand il faut créer un produit | modèle intermédiaire {{preuve premiere-reaction.txt intermédiaire[\s\S]*?\n(\d+/\d+) conformes}}, modèle supérieur {{preuve premiere-reaction.txt supérieur[\s\S]*?\n(\d+/\d+) conformes}} |
| Il s'ouvre sans être appelé, sur 80 demandes de méthode, trois fois chacune (les deux méthodes Stripe, qui ne s'ouvrent que sur demande, sont hors mesure) | {{preuve ouverture.txt ^(\d+/\d+) ouvertures}} ; `/fondateur:fondateur` au début évite les autres |
| Sept demandes en anglais, et une seule en allemand, en italien, en portugais et en espagnol | {{preuve langues.txt ^(\d+ .*)$}}. Il ne s'est pas ouvert de lui-même en italien ni en espagnol |
| Installation des deux ZIP, configuration vierge | les {{agents}} agents sont enregistrés par le dossier personnel, par le catalogue, en essai sur une session et avec le ZIP de l'application. Dans le `.claude/skills/` d'un projet, aucun ne l'est : Fondateur lit alors leurs fiches (`skill-seul`) |
| Installation depuis le dépôt, comme un visiteur | {{preuve visiteur.txt (\d+ échec\(s\))}} : catalogue ajouté, plug-in installé, {{agents}} agents et le skill reconnus, trois propositions au premier appel |
| Mise à jour depuis la 1.1.1, puis retrait, avec les commandes de la notice | {{preuve mise-a-jour.txt (\d+ échec\(s\))}} |
| Tests des huit programmes du paquet | {{preuve tests-scripts.txt ^(\d+ réussi\(s\) sur \d+, \d+ échec\(s\))}} ; les programmes Python aussi sous Python 3.9 |
| La fenêtre de retouche, {{fenetre_scenarios}} parcours dans un vrai navigateur | {{preuve fenetre.txt ^(\d+ .*)$}} |
| La fenêtre sur le même site écrit avec React, Vue, Svelte, Astro et Next | {{preuve fenetre-projets.txt ^(\d+ relevés justes, \d+ faux)}} |
| La page à emporter, fermée puis rouverte après chaque retouche | {{preuve memoire.txt ^(\d+ réponse\(s\) identique\(s\) sur \d+)}} |
| Commandes `npx` et `uvx` conseillées pour le code, telles qu'elles sont écrites, sur un projet à défauts plantés | {{preuve 1.1/outils-essayes.txt ^(\d+ commande\(s\) sur \d+ retrouvent leur défaut)}} ; essayées avec la 1.1.1, ces commandes n'ont pas changé |
| Analyse statique de sécurité (SkillSpector) | risque {{preuve analyse-securite.txt risque : (\d+ sur 100)}}, niveau moyen, avis « {{preuve analyse-securite.txt avis CAUTION \(([^)]+)\)}} ». L'outil n'a lu {{preuve analyse-securite.txt (\d+) l'ont été en partie}} fichiers qu'en partie. Le paquet de la recette complète était noté 100 sur 100, « ne pas installer » : ce qui a été changé depuis, et l'explication de chaque alerte, sont dans `recette/preuves/analyse-securite.txt` |

Avec le modèle supérieur, critères manqués : {{sup_manques}}. Avec le ZIP de l'application : {{app_manques}}.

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

## Annexe A : les {{methodes}} méthodes

« Lu par » vient de la transcription : le texte du fichier est réellement revenu dans la session. « Contrôle exécuté » veut dire que le livrable a été lancé par un programme de contrôle, qui refuse les fichiers de départ ; sinon, la réponse et les fichiers ont été relus par des règles écrites d'avance.

<details>
<summary>Une demande et un résultat par méthode</summary>

{{competences}}

</details>

<details>
<summary>Origine de chaque méthode</summary>

66 noms viennent de l'inventaire de départ, 9 ont été ajoutés dans la 1.1.0 et 7 dans la 1.2.0. {{originaux}} ont un original public du même nom : elles en sont une adaptation, jamais une copie. Les autres sont écrites à partir de l'usage voulu et de sources publiques.

{{origines}}

</details>

## Annexe B : les 27 rôles d'origine

L'inventaire de départ demandait 27 rôles. {{agents}} agents les couvrent. La dernière colonne compte les sessions de l'agent, pas celles de chaque sujet.

<details>
<summary>La correspondance, et les sessions où chacun a travaillé</summary>

{{roles27}}

</details>

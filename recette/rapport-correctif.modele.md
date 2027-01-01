# Rapport de recette, Fondateur {{version}}

Recette du 1er janvier 2027, avec Claude Code {{claude}} sous Linux. Les personnes, les entreprises mises en scène, les clients, les colis et les comptes sont fictifs. Rien n'a été envoyé ni publié.

La {{version}} réécrit la présentation et les consignes pour suivre les règles de l'annuaire officiel de Claude, et range le plug-in autrement. Elle n'ajoute qu'une chose : la marche à suivre pour un devis. Ces consignes sont ce que Claude lit : {{n}} demandes complètes sur {{n_total}}, {{met}} méthodes sur {{methodes}} et {{conv}} conversations ont donc été rejouées, celles que les changements touchent le plus, et comparées à la 1.2.0. Le reste ne l'a pas été : [la liste est plus bas](#ce-qui-na-pas-été-rejoué).

La dernière recette complète, avec les conversations, la comparaison avec Claude seul et le récit de l'équipe au travail, est celle de la 1.2.0 : [`recette/rapport-1.2.md`](recette/rapport-1.2.md).

Les tableaux et les totaux sont calculés par `recette/rapport_correctif.py` à partir des preuves de [`recette/preuves/1.2.1/`](recette/preuves/1.2.1/).

- [En bref](#en-bref)
- [Le paquet testé](#le-paquet-testé)
- [Ce qui a manqué](#ce-qui-a-manqué)
- [Les demandes complètes](#les-demandes-complètes)
- [Les conversations rejouées](#les-conversations-rejouées)
- [Ce qui n'a pas été rejoué](#ce-qui-na-pas-été-rejoué)
- [Ce qui reste à vérifier](#ce-qui-reste-à-vérifier)
- [Annexe : les méthodes rejouées](#annexe--les-méthodes-rejouées)

## En bref

| Contrôle | 1.2.0, mêmes essais | {{version}} |
|---|---|---|
| Demandes complètes réussies, chacune dans une session neuve | {{okc}} sur {{nc}}, dont {{okc1}} au premier passage | **{{ok}} sur {{n}}**, dont {{ok1}} au premier passage ; {{c}} critères tenus sur {{t}} |
| Demandes de méthode au résultat juste, au premier passage | {{justesc1}} sur {{met}} | {{justes1}} sur {{met}}, et **{{justes}} sur {{met}}** avec les reprises |
| Fichier de la méthode ouvert au premier passage | {{lusc}} sur {{met}} | {{lus}} sur {{met}} |
| Demandes complètes où le skill s'est ouvert de lui-même, au premier passage | {{skc}} | **{{sk}}** |
| Demandes de méthode où il s'ouvre de lui-même, mesure à part | {{preuve /ouverture.txt ^(\d+/\d+) ouvertures}} | {{preuve ouverture.txt ^(\d+/\d+) ouvertures}}, un seul passage, sur la même présentation avant le gel |
| Durée des demandes complètes, bout à bout | {{temps0}} | {{temps}} ({{ecart}}) |
| Conversations rejouées où tous les critères sont tenus | | {{conv_ok}} sur {{conv}} ; {{conv_c}} critères tenus sur {{conv_t}} |
| Défauts consignés par les agents | | {{defauts}}, dont {{corriges}} corrigés puis recontrôlés et {{tranches}} laissés avec une raison écrite |

La durée totale baisse en partie pour une raison moins bonne : des demandes ont été traitées sans la méthode, ou laissées à un autre skill.

**Ce que la présentation plus sobre coûte :** Fondateur s'ouvre un peu moins souvent de lui-même. Claude répond alors seul, souvent juste, mais sans la méthode ni le contrôle final. Pour être sûr de l'avoir, commencez par `/fondateur:fondateur`.

Cinq règles du juge ont été corrigées après lecture des sessions, et ont servi à rejuger toutes les séries de la {{version}} : deux skills d'autres auteurs, à qui Fondateur laisse maintenant la place quand ils sont nommés ; un numéro absent laissé en blanc dans un devis à imprimer ; les outils installés dans un environnement à part, qui n'étaient pas comptés ; un fichier d'essai cherché sous son ancien nom ; un plan écrit à la demande de la personne, compté à tort comme un produit. Les corrections du paquet, elles, n'ont pas eu de contre-vérification indépendante.

## Le paquet testé

`{{fichier}}`, SHA-256 `{{sha}}`.

| Contrôle | Résultat | Preuve |
|---|---|---|
| Validation de Claude Code, mode strict, catalogue et profil de l'annuaire public | réussie ; l'annuaire joue d'autres contrôles que ceux-là | [installation.txt](recette/preuves/1.2.1/installation.txt) |
| Installation dans une configuration vierge | six façons sur sept donnent le skill et ses 21 agents. Copier le dossier dans `.claude/skills/` d'un projet ne marche pas : passez par le catalogue, avec `--scope project` | [installation.txt](recette/preuves/1.2.1/installation.txt) |
| Essais des huit programmes | {{preuve tests-scripts.txt ^(\d+ réussi\(s\) sur \d+)}} | [tests-scripts.txt](recette/preuves/1.2.1/tests-scripts.txt) |
| Analyse de sécurité, SkillSpector | {{preuve analyse-securite.txt (\d+ sur 100)}}, risque moyen ; 45 pour la 1.2.0 | [analyse-securite.txt](recette/preuves/1.2.1/analyse-securite.txt) |

## Ce qui a manqué

{{manques}}

## Les demandes complètes

Une session neuve par demande, avec le modèle intermédiaire, Sonnet. La durée est celle du premier passage. Une demande seule peut varier du simple au double d'un passage à l'autre : c'est le total qui se compare.

{{demandes}}

## Les conversations rejouées

Un autre Claude y tient le rôle de la personne : il répond aux questions et choisit un style.

{{conversations}}

## Ce qui n'a pas été rejoué

- Demandes complètes : {{absentes}}.
- Méthodes : {{met_absentes}}.
- La comparaison avec Claude seul, le contrôle à l'aveugle des gros travaux et le réglage des modèles. La {{version}} ne change ni l'équipe, ni les méthodes de travail, ni les programmes qu'elles lancent : ces mesures restent celles de la 1.2.0.
- Les autres conversations de la 1.2.0, {{total_conv0}} en tout.

## Ce qui reste à vérifier

- Une demande jouée dans l'application Claude ou dans Cowork.
- Un vrai Mac, Windows, un vrai téléphone, un vrai lecteur d'écran, Safari et Firefox.
- La construction pour iPhone, qui demande un Mac ou un service en ligne.
- Un dépôt réel sur Google Play ou sur l'App Store.
- L'examen du plug-in par l'annuaire officiel : il n'a pas encore été proposé.

## Annexe : les méthodes rejouées

Une demande ordinaire par méthode, dans une session neuve. « Méthode ouverte » dit si la session a lu le fichier de la méthode au premier passage ; le résultat est jugé à part.

{{table_methodes}}

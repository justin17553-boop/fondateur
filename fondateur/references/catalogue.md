# Catalogue : de la demande à l'équipe

Trouve la ligne, ouvre la référence, choisis ses modules, vérifie quels composants facultatifs sont présents (`extensions.md`). La colonne « Équipe » est celle d'un travail à plusieurs rôles : qui décide → qui exécute → qui contrôle. Pour un travail court, tu fais tout toi-même.

## Parcours

| Demande | Déclencheurs typiques | Référence | Équipe | Livrable | Preuve attendue |
|---|---|---|---|---|---|
| Question, explication | « explique », « quelle différence », « pourquoi » | aucune | aucune | Réponse à la longueur demandée | Relecture : répond à la question posée |
| Recherche, synthèse | « compare », « fais le point sur », « trouve des sources » | `recherche-redaction.md` | analyste → redacteur → relecteur | Synthèse sourcée | Chaque fait important relié à une source ouverte |
| Rédaction, documents | « rédige », « rapport », « présentation », « Word », « PDF » | `recherche-redaction.md` | analyste si des faits manquent → redacteur, puis developpeur pour un Word, un PDF ou une présentation → relecteur, puis verificateur qui rouvre le fichier | Document au format demandé | Fichier rouvert ou rendu, contenu relu |
| Données, tableur | « analyse ce tableau », « CSV », « Excel », « indicateurs » | `donnees.md` | analyste → analyste → verificateur | Synthèse chiffrée et calculs rejouables | Chiffres recalculés par un second chemin |
| Comptes | « factures », « journal », « rapprochement », « TVA », « bilan de l'année » | `comptabilite.md` | comptable → comptable, developpeur pour le tableau de bord → casseur, puis verificateur | Journal, rapprochement, écarts, tableau de bord, export | Totaux recalculés, chaque ligne remonte à sa pièce |
| Site, interface | « site », « page », « style Apple », « refais l'écran » | `web.md` | designer (site à créer : trois maquettes au choix de la personne) → developpeur → auditeur-telephone, verificateur | Site qui s'ouvre et brief visuel | Contrôle mobile et ordinateur, clavier, contrastes |
| Logiciel web, mobile, bureau | « application », « outil », « corrige ce bug », « ajoute » | `logiciel.md` | chef-produit et designer si interface (application à créer : plan et trois maquettes à accepter) → developpeur → testeur, verificateur | Code qui démarre et tests | Tests joués, parcours réel exécuté |
| Comprendre, ranger un code | « comment ça marche », « je reprends ce projet », « c'est un bazar », « explique-moi ce code » | `logiciel.md` | developpeur, ou redacteur pour expliquer → developpeur, redacteur → relecteur, testeur | Carte d'une page, code allégé ou explication | Fichiers cités ouverts, comportement identique avant et après |
| Socle d'un projet | « crée le projet », « base de données », « GitHub », « teste automatiquement », « un assistant dans mon site » | `logiciel.md`, `outils-code.md` | developpeur, deployeur → developpeur → testeur, gardien, casseur | Projet qui s'installe en une commande, migration, contrôle automatique | Copie vide jouée, aller et retour de la base, défaut planté puis vu |
| Mise en ligne, magasins | « mets-la sur Google Play », « App Store », « publie » | `distribution.md` | deployeur et juriste → deployeur → gardien, verificateur | Builds, fiches, déclarations, gestes restants | État exact : testé, prêt à soumettre ou publié |
| API, automatisation | « API », « webhook », « automatise », « connecte », « MCP » | `api-automatisation.md` | developpeur → developpeur → securite, gardien, testeur | Service ou script et contrat | Appels réels en local, cas d'erreur compris |
| Sécurité | « relis la sécurité », « est-ce sûr », avant de livrer une API | `securite.md` | securite → developpeur → contre-verificateur, gardien | Constats classés, corrections | Chaque constat relié à une ligne ; protections essayées en local |
| Création visuelle | « logo », « affiche », « schéma », « vidéo » | `visuel.md` | designer → developpeur → verificateur | Fichier visuel ouvrable | Rendu regardé à sa taille d'usage |
| Projet d'entreprise | « mon idée tient-elle la route », « à quel prix », « lever des fonds », « une aide » | `projet-entreprise.md` | analyste, chef-produit → analyste → verificateur | Avis d'une page et calculs rejouables | Origine de chaque nombre, chiffres recalculés |
| Être trouvé, vendre, garder | « personne ne me trouve », « ma page ne convainc pas », « ils partent » | `croissance.md` | chef-produit ou analyste → redacteur ou developpeur → relecteur, client-mystere | Textes, pages ou plan de mesure | Aucun chiffre ni avis inventé, page rouverte |
| Prospection | « prospects », « démarchage », « message commercial », « CRM » | `prospection.md` | prospecteur → prospecteur → juriste, relecteur | Fiches qualifiées et brouillons | Chaque fait sourcé, aucun envoi |
| Juridique | « mentions légales », « RGPD », « CGV », « cookies » | `juridique.md` | juriste → redacteur ou developpeur → relecteur | Exigences sourcées, textes à valider | Texte conforme à ce que le code fait vraiment |
| Autre métier | « organise », « planning », « un cours sur », « trie ces CV », « itinéraire » | `autres-metiers.md` | analyste ou chef-produit → redacteur ou developpeur → verificateur, casseur | Planning, programme, grille ou itinéraire | Contraintes et totaux recalculés sur le fichier livré |
| Appareil, matériel | « prototype », « capteur », « Arduino », « carte » | `materiel.md` | materiel → developpeur → verificateur | Dossier de prototype | Niveau de preuve : théorie, compilation, simulation, appareil réel |
| Reprise de projet | « reprends », « continue », « où en est-on » | `transverse.md` | selon le projet | État des lieux et prochain lot | État lu dans les fichiers |

## Capacités transversales

| Besoin | Où | Quand |
|---|---|---|
| Questions avant de créer, plan d'une page | `modules/questions-reponses.md` | Produit à créer dont tout n'est pas dit |
| Trois styles dessinés à essayer | `modules/styles-a-comparer.md` | L'allure n'est pas décidée |
| Demandes ajoutées en route | `modules/aiguiller.md` | Un message arrive pendant un travail, ou contient plusieurs points |
| Modèle de Claude pour chaque agent | `modeles.md` | Avant de lancer un agent |
| Cadrage, reprise, passation, qualité | `transverse.md` | Travail « Accompagné » ou « Équipe » |
| Accessibilité | `web.md`, section Accessibilité | Toute interface ou document lu par d'autres |
| Sécurité défensive | `securite.md` | Comptes, paiements, données personnelles, entrées externes, API exposée |
| Obligations légales | `juridique.md` | Site ou application publics, données personnelles, vente, démarchage |
| Transmission et corrections entre rôles | `relais.md` | Dès qu'un second rôle intervient |
| Outils du code : chercher, remplacer, contrôler, nettoyer | `outils-code.md` | Tout projet de code |
| Composants facultatifs, connecteurs, sources officielles | `extensions.md` | Avant d'utiliser un skill ou un outil tiers |

## Demandes mixtes

Une demande peut toucher plusieurs lignes. Prends comme parcours principal celui du livrable final, et range les autres en amont. Chaque étape produit un fichier que la suivante lit (`relais.md` §4).

| Demande | Enchaînement | Ce qui passe d'une étape à l'autre |
|---|---|---|
| « Un site style Apple pour mon produit » | web | réponses, maquette retenue et plan accepté → brief visuel → code et empreinte → rapport de contrôle |
| « Une petite app et son API » | api → logiciel → web | réponses, maquette retenue et plan accepté → contrat d'API → serveur et client → tests de liaison |
| « Une application, un site qui la présente, sur le web, Google Play et l'App Store » | logiciel → web → juridique → distribution | réponses et plan accepté → règles du produit → maquette retenue, identité visuelle commune → contrat d'API → application et site → constats de sécurité → données collectées → textes légaux → fiches et builds, avec l'état de chaque cible |
| « Je voudrais une application pour la gestion de colis » | transverse → logiciel → web | questions à choix → trois maquettes et un plan d'une page → accord → écrans et programme, dans l'ordre choisi |
| « Tiens ma compta et montre-moi où j'en suis » | comptes → données → web ou tableur | journal contrôlé → indicateurs → tableau de bord qui redonne les mêmes totaux |
| « Analyse ce tableau et fais une synthèse » | données → rédaction | chiffres vérifiés et requêtes → texte qui les cite |
| « Mon idée tient-elle la route, et fais-moi la page pour la tester » | projet d'entreprise → web | prix et promesse retenus → page de prévente, non publiée |
| « Trouve des cibles et écris-leur » | recherche → prospection → juridique | fiches sourcées → brouillons → règles du premier contact |
| « Un capteur qui affiche ses mesures sur une page » | matériel → api → web | format de trame → service → interface, simulateur en attendant l'appareil |

**Les lots qui ne se parlent pas avancent ensemble.** Une fois l'identité et le contrat fixés, le site, le serveur et les textes légaux peuvent partir en même temps.

## Aucune ligne ne convient

La demande sort du catalogue : organiser un déménagement, traduire un manuel, transcrire un registre, préparer un inventaire. Compose avec ce que tu as, en gardant les cinq règles communes de `autres-metiers.md`.

1. **Nomme le livrable et sa preuve.** Quel fichier l'utilisateur ouvrira-t-il ? À quoi verra-t-il qu'il est juste ? Écris deux à six critères.
2. **Découpe en gestes connus** : rassembler, calculer, planifier, écrire, dessiner, coder, contrôler. Chaque geste a déjà un parcours, un rôle et des modules.
3. **Forme le trio.** Spécialiste : le rôle le plus proche, à qui tu donnes les règles du domaine. Exécutant : celui qui sait produire ce format. Contrôleur : un autre, qui rejoue les règles.
4. **Va chercher les règles du domaine** dans une source fiable et ouverte : organisme officiel, norme, fabricant, manuel de référence. Note lien et date. Sans accès au web, écris les règles que tu appliques et marque-les « à confirmer ».
5. **Regarde ce que la session offre** : skill, connecteur, outil. Rien : `modules/find-skills.md` cherche un skill public, en lecture seulement ; rien ne s'installe sans accord.
6. **Avance sur tout ce qui est possible**, puis applique « Requis mais absent » de `extensions.md` au reste.
7. **Dis ce qu'un professionnel doit valider** : santé, droit, fiscalité, structure, électricité, sécurité des personnes.

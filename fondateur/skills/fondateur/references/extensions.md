# Composants facultatifs

Aucun n'est requis, aucun n'est dans ce paquet. Un composant est « présent » s'il apparaît dans la liste des skills, agents ou outils de la session, ou si sa commande répond. Fondateur n'en installe aucun et n'en ouvre aucun d'office : chaque ligne dit à quoi un composant peut servir, pas quand le charger. Il sert si la personne le demande ou l'accepte, ou s'il fabrique le format demandé ; sans lui, la colonne « Repli intégré » suffit. Fondateur n'empêche pas Claude d'utiliser les autres skills et outils de la session. Aucun composant ne lève les règles sur les envois, les secrets et l'honnêteté d'exécution. La colonne « Rôle » dit à qui le donner en équipe : `relais.md` §3 explique comment. Un outil en ligne de commande va à un rôle qui a des commandes. Un connecteur ou un serveur MCP reste à toi : un rôle du plug-in n'a que les outils écrits dans sa fiche (§3).

Les commits lus, licences et chemins exacts sont dans `SOURCES.md`. Les outils de tous les jours pour le code (recherche, remplacement, style, types, code mort, secrets) ont leur propre fiche : `outils-code.md`.

## 1. Skills

| Composant | Peut servir pour | Rôle | Apport | Repli intégré |
|---|---|---|---|---|
| frontend-design (Anthropic) | création ou refonte d'interface | designer | direction visuelle distinctive | `web.md` §1-2 |
| unslop (heydamir) | écran existant à l'allure générique, à reprendre | developpeur | reprise en neuf passes, valeurs exactes | `web.md` §1 et §4 |
| web-design-guidelines (Vercel) | revue d'une interface existante | verificateur, auditeur-telephone | règles d'interface ligne par ligne | `web.md` §4 |
| react-best-practices (Vercel) | projet React ou Next.js | developpeur | performance et rendu | documentation de la version, `logiciel.md` |
| webapp-testing (Anthropic) | interface locale à tester, Python + Playwright | developpeur, testeur, verificateur | scripts de parcours, gestion du serveur | `scripts/controle_web.mjs` |
| playwright-cli, Playwright MCP (Microsoft) | navigateur piloté disponible | testeur, client-mystere, verificateur, PDG | parcours interactif ; les rôles prennent `playwright-cli`, toi seul peux ouvrir le MCP | `scripts/controle_web.mjs`, sinon relecture |
| axe-core (Deque) | paquet installé dans le projet ou l'hôte | auditeur-telephone | règles d'accessibilité automatiques | contrôles du script, clavier |
| superpowers | travail de code long, plusieurs lots | PDG, developpeur | plans et exécution disciplinée | `logiciel.md`, `relais.md` |
| docx, pdf, pptx, xlsx (Anthropic) | fichier bureautique demandé | developpeur, comptable, analyste | création et relecture fidèles ; le `redacteur` écrit le texte, mais n'a pas de commandes pour fabriquer ou rouvrir le fichier | bibliothèque déjà installée, sinon HTML, Markdown, CSV |
| brand-docs (ferdinandobons) : brand-docx, brand-pptx, brand-xlsx | modèle Word, PowerPoint ou Excel de l'entreprise à respecter | developpeur | documents construits depuis le modèle | copie du modèle, puis docx, pptx, xlsx |
| humanizer-fr (ferr079) | texte français à relire, ou qui « sonne IA » | redacteur | vingt-neuf tics avec exemples | `recherche-redaction.md`, « Écrire un français naturel » |
| validate-data (Anthropic, plug-in `data`) | analyse à partager | analyste, verificateur | relecture méthodologique | `donnees.md` §2-3 |
| DuckDB | gros CSV, Parquet, jointures | analyste, comptable | SQL local rapide | `scripts/tableau.py`, SQLite |
| mcp-builder (Anthropic) | serveur MCP à créer | developpeur | guide et évaluation | `api-automatisation.md` |
| Skills Supabase, Cloudflare, AWS | projet déjà sur ce fournisseur | developpeur | bonnes pratiques du service | documentation officielle ; aucun déploiement sans accord |
| Skills Flutter, Expo, Dimillian (Swift, dont `swiftui-liquid-glass` pour le verre d'Apple), awesome-android-agent-skills | pile mobile correspondante | developpeur | tests et mise en page propres à la pile | `logiciel.md` ; publication sur magasin seulement avec accord |
| ios-simulator-skill (conorluddy) | application iOS, sur un Mac avec Xcode | developpeur, testeur | construction et parcours dans le simulateur | tests unitaires, « non essayé sur iOS » |
| agent-skills (Osmani) : skill api-and-interface-design, agent security-auditor | API publique, revue de sécurité | developpeur, securite | critères supplémentaires ; l'agent peut écrire et exécuter, lui demander une lecture seule | `api-automatisation.md`, `securite.md` |
| security-audit (Cloudflare) | audit complet d'un code, demandé en toutes lettres | PDG avec accord | revue par unités, puis contrôle des constats ; beaucoup d'agents, coût à annoncer | `securite.md` et `modules/security-audit.md` |
| technical-writer (riekelt) | documentation technique longue, décisions, procédures | redacteur | gabarits spécialisés | `recherche-redaction.md`, `transverse.md` |
| founder-skill (Schincariol) : founder-cfo, founder-competitors, founder-pricing | idée d'entreprise à étudier | analyste | calcul de rentabilité, grille de concurrents, fourchette de prix | `projet-entreprise.md` |
| marketing-skills (Haines) : prospecting, cold-email, copywriting, seo-audit | prospection, textes ou référencement avec ses outils de données | prospecteur, redacteur, analyste | exemples plus nombreux, segmentation, enrichissement | `prospection.md`, `croissance.md` et leurs modules ; l'arrêt au brouillon reste valable |
| logo-design (kaankiziltug) | logo, icône d'application | designer, developpeur | méthode, planche d'essais, exports ; les marques de sa banque servent à l'étude, pas à la copie | `visuel.md` |
| canvas-design (Anthropic) | affiche, visuel imprimé | designer, developpeur | composition | `visuel.md` |
| Mermaid | schéma à rendre | developpeur | rendu de diagrammes | SVG |
| Remotion | schéma ou interface à animer, écrits en code | developpeur | rend l'animation en fichier vidéo, sans modèle d'IA qui génère des images ou des sons ; licence du moteur à vérifier | storyboard, animation CSS |
| ffmpeg-skill (kajisho5) | vidéo ou son existants à monter | developpeur | coupe, recadrage, sous-titres, contrôle du résultat ; s'installe comme un programme, accord nécessaire | commande `ffmpeg`, sinon marche à suivre |
| arduino-cli, Zephyr | carte prise en charge | developpeur | compilation | simulateur, « non compilé » |
| mcu-skills (alexex1993) | carte STM32, ESP32, nRF, RP2, AVR présente dans le skill | materiel, developpeur | pièges propres à la carte | fiche technique, `materiel.md` |
| esp32-workbench (agodianel) | projet ESP32 | materiel, developpeur | contrôle des broches par puce, lecture des plantages ; ajoute un serveur MCP et un contrôle à chaque modification | fiche technique, `materiel.md` |
| embedded-review (ylongw) | relecture de firmware C/C++ | verificateur | mémoire, interruptions, RTOS ; au-delà de 100 lignes, son mode par défaut envoie aussi le code à un second modèle, chez un autre éditeur : demander le mode à un seul modèle, sauf accord | `materiel.md`, rôle verificateur |
| KiCad | schéma ou circuit imprimé à contrôler | developpeur, materiel | règles électriques et de tracé : le premier lance le contrôle, le second lit le rapport | tableau de câblage, `materiel.md` |
| material-3 (hamen) | interface Android | designer | jetons, tailles d'écran, Compose et Flutter ; le pendant Android d'`apple-design` | `web.md`, `modules/telephone-terrain.md` |
| color-expert (meodai) | palette ou charte complète | designer | rôles de couleur, thème sombre | `web.md` §2 et §4 |
| rgaa (DINUM) | « RGAA », service public | auditeur-telephone | 106 critères, « non testé » par défaut | `modules/ux-accessibility-auditor.md` |
| modern-web-guidance (Google Chrome) | interface en HTML, CSS ou JavaScript | developpeur | fonctions récentes, prise en charge et repli ; envoie des statistiques d'usage, sa page dit comment les couper | `web.md` §3 |
| pg-aiguide (Timescale) | base PostgreSQL | developpeur | types, index, migrations sans blocage | `modules/deprecation-and-migration.md` |
| Capawesome : capacitor-expert, capacitor-app-upgrades | application web emballée pour les magasins | developpeur | versions exigées, extensions, montée de version | `distribution.md` §2-3 |
| play-policy-insights (Google, `android/skills`) | déclarations de Google Play | deployeur, juriste | types de données et règles, avec leur adresse | `distribution.md` §4 |
| app-store-preflight-skills (truongduy2611), app-store-review (furkancingoz) | avant l'envoi à Apple, ou après un refus | deployeur | motifs de refus par genre d'application, réponse à un refus | `distribution.md` §4 et §7 |
| listing-kit (bilal-) | fiches et captures de magasin | deployeur | limites des deux magasins dans un fichier daté | `distribution.md` §4 |
| eu-web-compliance (Kayzen), en-regle (aminem2001) | site ou application pour la France ou l'Europe | juriste | registre de règles daté et sourcé, qui se lit sans rien lancer ; leurs scripts écrivent dans le projet et dans `.claude/` : Fondateur ne les lance pas, la personne le fait si elle le souhaite | `juridique.md` |
| legal-skills-france (Tough-Respawn) | brouillon de contrat ou de courrier en droit français | juriste | trames et points à vérifier ; aucun juriste ne les a relus : le texte reste un brouillon, à faire valider par un avocat ou un juriste avant tout envoi. Un litige en cours va directement à l'avocat | `juridique.md` |
| OriginSkill (originlabs-app) | facture, TVA, clôture, aides, levée de fonds, impayés, embauche, organisme de formation en France | comptable, juriste | règles datées avec leur source, à vérifier à la source officielle ; le résultat est un brouillon à faire valider par un expert-comptable ou un juriste ; ses renvois publicitaires ne sont pas repris | `comptabilite.md` §9, `autres-metiers.md`, `modules/aides-publiques-entreprise.md`, `modules/levee-de-fonds.md` |
| spreadsheet-auditor (petehottelet) | classeur reçu à relire | verificateur, analyste | sommes trop courtes, formules incohérentes ; une alerte sur quatre est fausse selon l'auteur | `donnees.md` §1 |
| K-Dense : paper-lookup, citation-management, statistical-analysis | bibliographie, étude, enquête | analyste | références retrouvées dans des bases savantes, test choisi d'après la question ; n'y mets pas l'adresse de l'utilisateur | `recherche-redaction.md`, `donnees.md` §2 |
| trip-planner (skywain) | itinéraire | analyste | horaires et prix par outil, contrôle du plan | `autres-metiers.md` |
| golive (mikehasa) | mettre une application en ligne sur les comptes de l'utilisateur : hébergeur, base, paiement, domaine | deployeur | montage guidé, accord distinct pour le réel, le domaine et l'effacement ; l'utilisateur se connecte lui-même | `distribution.md` §6, `modules/publication.md` |
| docker-pro (Bret Fisher) | conteneur, Dockerfile, Compose | developpeur, deployeur | images petites et réglages sûrs | documentation officielle |
| database-sentinel (Farenhytee) | base Supabase, Firebase, MongoDB, PostgreSQL ou MySQL ouverte à une application | gardien, securite | droits table par table ; demande des accès : sur une copie, avec accord | `modules/base-de-donnees.md` §5 |
| agent-device (Callstack) | application sur téléphone virtuel ou branché | testeur, auditeur-telephone | gestes, captures et journaux en ligne de commande ; programme à installer, accord nécessaire | navigateur à 390 px, « émulé » |
| floorplan (haydenschmitty) | carte d'un code à parcourir à l'écran | developpeur | page interactive des parties, fichiers et routes, écrite dans le projet | `modules/carte-du-projet.md` |
| diagram-design (Cathryn Lavery), archify (tt-a1i) | schéma d'architecture ou de parcours très soigné | designer, developpeur | modèles de schémas, exports | `visuel.md` |
| reforge-ai-evals (Calibre) | assistant ou fonction d'IA à évaluer sérieusement | developpeur, casseur | règles, grille d'exemples, comparaison avec des notes humaines | `modules/application-ia.md` |
| playwright-presenter (Vitaliy Potapov) | montrer une application web à quelqu'un qui ne code pas | testeur | film d'une minute du vrai parcours, avec sous-titres ; échoue si l'application rate le geste ; demande l'accord avant d'installer | captures de `scripts/controle_web.mjs` |
| email-best-practices (Resend) | l'application envoie des e-mails : confirmation, code, mot de passe oublié | developpeur, redacteur | contenu et durée de chaque e-mail, renvoi, double envoi, adresses à ne plus contacter | `api-automatisation.md`, boîte d'essai locale |
| maplibre-agent-skills (MapLibre) | carte avec des points ou des tournées | developpeur | carte libre sans compte, gros fichiers, fonds de carte ; pages web seulement, pas React Native ni Expo | liste d'adresses ; les fonds d'OpenStreetMap ne se copient pas pour un usage sans réseau |
| powersync (powersync-ja) | plusieurs personnes modifient les mêmes fiches sans réseau | developpeur | moteur de synchronisation et ses règles d'accès ; service à héberger ou payant | `modules/travailler-sans-reseau.md` |
| cc-safety-net (kenryu42) | la personne demande un garde-fou contre les commandes qui détruisent | PDG | bloque la commande avant son exécution ; il modifie les réglages de Claude : Fondateur le cite, la personne l'installe elle-même | `modules/git-et-github.md` §3 |

## 2. Programmes, s'ils sont déjà installés

| Composant | Peut servir pour | Rôle | Apport | Repli intégré |
|---|---|---|---|---|
| hledger | journal comptable à recouper | comptable, verificateur | second calcul indépendant ; refuse une écriture déséquilibrée | `scripts/compta.py` |
| pdfplumber | PDF numérique | comptable, analyste | texte, tableaux, position de chaque mot | skill pdf, sinon lecture de la page |
| OCRmyPDF, Tesseract | pièce scannée confidentielle | comptable | lecture sur la machine, sans envoi | lecture de l'image, champs « à confirmer » |
| docling | lot de documents complexes | analyste | mise en page et tableaux ; télécharge 1 à 2 Go de modèles au premier lancement : demande l'accord avant | les deux lignes précédentes |
| factur-x, Mustang | facture électronique | comptable | extrait et contrôle la partie structurée ; le paquet npm `mustang` n'a aucun rapport | lecture du PDF, « structure non validée » |
| OfficeCLI, LibreOffice | document bureautique livré | verificateur, developpeur | le voir comme le destinataire ; le premier se met à jour seul : demande avant de changer ce réglage | rendu HTML, « non ouvert dans Office » |
| pandera | import répété d'un tableau | developpeur | règles rejouées à chaque import, ligne en faute nommée | `scripts/tableau.py` et un test |
| Schemathesis | API avec contrat OpenAPI | testeur | entrées limites et réponses hors contrat ; service local seulement | `modules/api-contract-validator.md` |
| Maestro | application sur émulateur ou téléphone | testeur | un même parcours Android, iOS et web ; `optional: true` cache un échec | navigateur à 390 px, « émulé » |
| Lighthouse | vitesse d'une page | testeur | mesure comparable d'une version à l'autre | `scripts/controle_web.mjs` |
| bundletool | fichier `.aab` | deployeur | contenu, version et tailles, sans compte | `unzip -l` pour la liste des fichiers, `aapt2` sur l'APK ; le reste « non vérifié » |
| fastlane | fiches et captures de magasin | deployeur | range et contrôle les fiches (`validate_only`) ; **publie en production si rien n'est précisé** : `track: internal`, `release_status: draft` | dossier de fiches à la main |
| fallow | JavaScript ou TypeScript : code mort, copies et complexité d'un coup | developpeur | essayé : retrouve ce que trouvent knip et jscpd ; Node 22 | `outils-code.md` §2 |
| repomix | donner un projet entier à lire à une autre IA | developpeur | un seul fichier ; son contrôle de secrets en a laissé passer un : relis, puis attends l'accord de la personne avant tout envoi | `projet.py carte` |

## 3. Connecteurs et données publiques

- **Officiel ou non ?** Son nom, dans le registre MCP, porte le domaine de l'éditeur (`com.stripe/…`) ou son compte GitHub (`io.github.microsoft/…`) ; à défaut, l'éditeur le signe dans l'annuaire de Claude (`claude.com/marketplace`). La passerelle d'un tiers voit passer données et accès : dis-le à la personne, qui choisit.
- **Toi seul t'en sers, et seulement si la demande porte sur ce service.** Lis ce qu'il faut, enregistre dans un fichier du projet, hors de `.fondateur/`, seulement les champs utiles, sans donnée personnelle dont le travail se passe, et donne son chemin au rôle.
- **Lire d'abord.** Créer, modifier, envoyer ou payer par un connecteur est un geste à montrer et à faire accepter, même si l'accès le permet.
- **Avec le compte de l'utilisateur**, s'il l'a branché : Stripe, Notion, Atlassian, Canva, Figma, Airtable, Supabase, monday, Vercel, PayPal, GitHub. Sur la machine : Playwright, DuckDB, Chrome DevTools (`ChromeDevTools/chrome-devtools-mcp`, réseau et vitesse d'une page). Documentation d'une bibliothèque à la bonne version : Context7 (Upstash), qui reçoit la question.
- **Banque et comptabilité françaises**, seulement si la personne a déjà branché le connecteur de l'éditeur et demande de s'en servir : Pennylane (lecture seule, forfait payant) et Qonto. Fondateur ne les branche pas. Qonto permet **aussi** de créer factures, cartes et demandes de virement : lis et prépare seulement. La personne crée et valide elle-même une carte, un paiement ou un virement, dans son espace Qonto.
- **Données publiques françaises, quand la demande en a besoin et en le disant d'abord** : data.gouv.fr (son connecteur, s'il est déjà branché), recherche-entreprises.api.gouv.fr (un fournisseur ou un prospect), geo.api.gouv.fr (communes), calendrier.api.gouv.fr (jours fériés). Ces services sont à l'État, pas à Fondateur. La requête part vers eux : ni donnée confidentielle, ni nom de particulier.
- **Aucun connecteur officiel trouvé** (relevé du 28/12/2026) pour App Store Connect et Google Play : prépare les fichiers à importer et la liste des gestes.

## Requis mais absent

Quand la demande dépend vraiment d'un composant absent (envoyer dans un CRM, produire un `.fig`, flasher une carte) :

1. Dis lequel manque et ce qu'il empêche, en une phrase.
2. Livre le plus proche résultat utile : fichier prêt à importer, brouillon, simulateur, instructions exactes.
3. Donne le geste qui débloque la suite.

N'écris jamais que l'action a été faite.

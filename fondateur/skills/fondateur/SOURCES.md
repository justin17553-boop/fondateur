# Sources

Relevé du 28 décembre 2026, complété le 31 pour les versions 1.1.0 et 1.2.0. La recherche GitHub a listé 390 dépôts (skills, agents, outils pour assistants), puis 658 autres par métier : comptabilité, tableurs, documents, magasins d'applications, droit, tests, données publiques, équipes d'agents. Une centaine a été ouverte et lue, en lecture seule.

Pour la 1.1.0, une troisième recherche a listé 1 102 dépôts autour du code, certains déjà vus : 25 ont été copiés et lus, une trentaine d'outils en ligne de commande ont été essayés sur des projets à défauts plantés (partie 3).

**Lire n'est pas essayer.** Aucun skill tiers n'a tourné pendant le deuxième ni le troisième relevé ; seuls ceux marqués « essayé » l'ont été, sur des données fictives. « Commit » est la révision lue.

| Décision | Sens |
|---|---|
| repris | contenu réécrit et embarqué, avec attribution dans `THIRD_PARTY_NOTICES.md` |
| reconnu | cité ; utilisé si l'utilisateur le demande ou l'accepte ; jamais embarqué ni installé (`references/extensions.md`) |
| lu | a servi à comparer, rien n'en est repris |
| écarté | non retenu, avec la raison |

## 1. Repris dans les 82 modules

| Source | Commit | Licence | Modules (en italique : quelques repères seulement) |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `52e78c716af7` | MIT | signup, onboarding, paywalls, product-marketing, customer-research, pricing, copywriting, copy-editing, seo-audit, schema, programmatic-seo, directory-submissions, lead-magnets, sales-enablement, prospecting, cold-email, churn-prevention, analytics |
| [obra/superpowers](https://github.com/obra/superpowers) | `522986dabe61` | MIT | writing-plans, executing-plans, dispatching-parallel-agents, subagent-driven-development, *questions-reponses*, *diagnostic-avant-hypothese*, test-driven-development, requesting-code-review, receiving-code-review, verification-before-completion |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `702dac3bb228` | MIT | *ux-accessibility-auditor*, *performance-budget-monitor*, api-and-interface-design, deprecation-and-migration, code-review-and-quality, observability-and-instrumentation, *publication* |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `3ee2f065beba` | MIT | apple-design, mobile-native, break-ui, write-swift |
| [trailofbits/skills](https://github.com/trailofbits/skills) | `c8b882174a4a` | CC BY-SA 4.0 | property-based-testing, insecure-defaults, differential-review, supply-chain-risk-auditor |
| [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) | `3811632ed105` | MIT | click-path-audit, change-impact, ai-regression-testing |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `558baad362af` | MIT | handoff, diagnosing-bugs, *questions-reponses*, *styles-a-comparer* |
| [retieedra-profound/skills-marketing-library](https://github.com/retieedra-profound/skills-marketing-library) | `0c52eaafdf00` | MIT | copywriting, copy-editing |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | `7528e550e570` | MIT | *apprendre* |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | `cf40f6eb937e` | MIT | find-skills |
| [naplesblue/apple-design-skill](https://github.com/naplesblue/apple-design-skill) | `060f4d3eee6a` | MIT | *apple-visual-craft* |
| [qiaoxun08/apple-ui-craft-skill](https://github.com/qiaoxun08/apple-ui-craft-skill) | `830fe907e892` | MIT | *apple-visual-craft* |
| [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill) | `1a49b2289d23` | MIT | *apple-visual-craft* |
| [joshuadavidthomas/agent-skills](https://github.com/joshuadavidthomas/agent-skills) | `4a8434ea53aa` | MIT | writing-error-messages |
| [jeremylongshore/claude-code-plugins-plus-skills](https://github.com/jeremylongshore/claude-code-plugins-plus-skills) | `de6667096852` | MIT | *performance-budget-monitor* |
| [j0KZ/mcp-agents](https://github.com/j0KZ/mcp-agents) | `1d796f6ad811` | MIT | api-contract-validator |
| [stripe/ai](https://github.com/stripe/ai) | `335fe82ee803` | MIT | stripe-best-practices |
| [stripe/ai](https://github.com/stripe/ai) | `72e7e79e08e2` | MIT | upgrade-stripe |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | `ff8913ca9000` | MIT | security-audit |
| [tjboudreaux/cc-skills-vc-fundraising](https://github.com/tjboudreaux/cc-skills-vc-fundraising) | `dc227c825356` | MIT | *levee-de-fonds* |
| [Jakeschincariol/seed-skill](https://github.com/Jakeschincariol/seed-skill) | `fde88957238b` | MIT | *levee-de-fonds* |
| [subinium/vibesubin](https://github.com/subinium/vibesubin) | `c5535c254598` | MIT | git-et-github, integration-continue, nettoyer-le-code, *demarrer-un-projet* |
| [globalmpc/backendskills](https://github.com/globalmpc/backendskills) | `f1e2139bb8ba` | MIT | base-de-donnees, ecritures-simultanees |
| [BretFisher/skills](https://github.com/BretFisher/skills) | `1b46e4af8cfa` | MIT | integration-continue |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | `94f81b463b76` | MIT | carte-du-projet |
| [mohi-devhub/antivibe](https://github.com/mohi-devhub/antivibe) | `9991d12ec52b` | MIT | expliquer-le-code |
| [nykooi1/vibe-wise](https://github.com/nykooi1/vibe-wise) | `eefb53df406a` | MIT | expliquer-le-code |
| [Calibre-Labs/reforge-ai-evals](https://github.com/Calibre-Labs/reforge-ai-evals) | `ad2640ee2a7e` | textes : CC BY 4.0 ; code : MIT | *application-ia* |
| [jlevy/simple-modern-uv](https://github.com/jlevy/simple-modern-uv) | `f5532a5facba` | MIT | *demarrer-un-projet* |
| [kenryu42/cc-safety-net](https://github.com/kenryu42/cc-safety-net) | `13ad120bc542` | MIT | *git-et-github* |
| [Farenhytee/database-sentinel](https://github.com/Farenhytee/database-sentinel) | `8ee8883591ce` | MIT ; trois dossiers sous AGPL-3.0, non repris | *base-de-donnees* |
| [saurabhkumar8112/cyclomatic-complexity-skill](https://github.com/saurabhkumar8112/cyclomatic-complexity-skill) | `567886f48506` | Apache-2.0 | *nettoyer-le-code* |
| [github/spec-kit](https://github.com/github/spec-kit) | `571736d35db0` | MIT | *questions-reponses* |
| [gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done) | `bdcaab2c752d` | MIT | *questions-reponses* |
| [garrytan/gstack](https://github.com/garrytan/gstack) | `9d992431514c` | MIT | *questions-reponses*, *styles-a-comparer* |
| [masalopezjorge/proto-kit](https://github.com/masalopezjorge/proto-kit) | `cad40088caff` | MIT | *questions-reponses* |
| [tzafrir/human-in-the-loop](https://github.com/tzafrir/human-in-the-loop) | `d8df5ff0ddc0` | MIT | *questions-reponses* |
| [oil-oil/oil-ui](https://github.com/oil-oil/oil-ui) | `38950fa93346` | MIT | *styles-a-comparer* |
| [adrianpartain59/tenfold](https://github.com/adrianpartain59/tenfold) | `9a1d3c04f63d` | MIT | *styles-a-comparer* |
| [0xEl1yahu/queue-switchclaude](https://github.com/0xEl1yahu/queue-switchclaude) | `f23e536edfdc` | MIT | *aiguiller* |
| [olivieropinotti/orchestrator-skill](https://github.com/olivieropinotti/orchestrator-skill) | `a897bbfc06be` | MIT | *aiguiller* |
| [butterpurse-dot/fleet-ledger](https://github.com/butterpurse-dot/fleet-ledger) | `2a91dfd522e2` | MIT | *aiguiller* |
| [steveyegge/gastown](https://github.com/steveyegge/gastown) | `c781c1204077` | MIT | *aiguiller* |
| [xurxodev/skills](https://github.com/xurxodev/skills) | `bba67d0380e2` | MIT | *aiguiller* |
| [JeffersonMFti/saas-multitenant-do-zero](https://github.com/JeffersonMFti/saas-multitenant-do-zero) | `854d40a6ba6f` | MIT | *plusieurs-entreprises* |
| [TowerTKL/multi-tenant-rls](https://github.com/TowerTKL/multi-tenant-rls) | `83688d8e519a` | MIT | *plusieurs-entreprises* |
| [tashen247/field-inspections-mobile](https://github.com/tashen247/field-inspections-mobile) | `5f072353b614` | MIT | *travailler-sans-reseau* |
| [abiekaputra/tapak](https://github.com/abiekaputra/tapak) | `2f5e841a7d47` | MIT | *travailler-sans-reseau* |
| [brelnosse/low-bandwidth-app-dev](https://github.com/brelnosse/low-bandwidth-app-dev) | `50afdb558e76` | MIT | *travailler-sans-reseau* |
| [Sec-ant/barcode-detector](https://github.com/Sec-ant/barcode-detector) | `7b84ddfd6853` | MIT | *lire-des-codes* |
| [NielsLeenheer/KeyboardBarcodeScanner](https://github.com/NielsLeenheer/KeyboardBarcodeScanner) | `6eb538385f6f` | MIT | *lire-des-codes* |
| [metafloor/bwip-js](https://github.com/metafloor/bwip-js) | `4dcf6129ba4b` | MIT | *lire-des-codes* |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `98b3a9d307d5` | Apache-2.0 | *questions-reponses*, *styles-a-comparer* |
| [pdrakeweb/app-development-skill](https://github.com/pdrakeweb/app-development-skill) | `de48e48ccb69` | Apache-2.0 | *aiguiller* |
| [supabase/supabase](https://github.com/supabase/supabase) | `e8ff22121786` | Apache-2.0 | *plusieurs-entreprises* |

Des **66 compétences de l'inventaire d'origine**, 49 viennent d'un original public du même nom. Pour les 17 autres, aucun original public réutilisable n'a été trouvé, et la méthode a été écrite pour Fondateur (un projet public porte le nom ux-accessibility-auditor, mais sans licence : rien n'en est repris, partie 6) : chantier, conseil, apprendre, scanner-skills, apple-visual-craft, telephone-terrain, ux-accessibility-auditor, revue-affichage, performance-budget-monitor, diagnostic-avant-hypothese, ecrire-des-tests-qui-tranchent, comme-codex, controle, verifier-le-livrable, publication, aides-publiques-entreprise, levee-de-fonds. La différence de portée avec chaque original est écrite dans le rapport de recette.

**Neuf compétences s'y ajoutent dans la 1.1.0**, toutes pour les projets de code et toutes d'après des sources publiques : carte-du-projet, demarrer-un-projet, git-et-github, integration-continue, base-de-donnees, ecritures-simultanees, nettoyer-le-code, expliquer-le-code, application-ia. Leurs commandes, leurs extraits et leurs mesures ont été rejoués avant d'être écrits.

**Sept autres dans la 1.2.0** : questions-reponses, styles-a-comparer et aiguiller pour préparer et suivre un travail ; fenetre-de-retouche, écrite sans reprendre de code (outils comparés en partie 5) ; plusieurs-entreprises, travailler-sans-reseau et lire-des-codes pour les applications de terrain. Le code de ces trois dernières est écrit pour Fondateur et joué tel quel par `recette/terrain/essais.mjs`, dans le dépôt.

`upgrade-stripe` a été retiré du dépôt officiel le 19 novembre 2026 : la copie lue est la dernière avant ce retrait.

## 2. Repris dans les références, les agents et les scripts

Le détail des passages est dans `THIRD_PARTY_NOTICES.md`.

| Source | Commit | Licence | Dans |
|---|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | `522986dabe61` | MIT | `logiciel.md`, `transverse.md` |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `702dac3bb228` | MIT | `api-automatisation.md`, `securite.md` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `52e78c716af7` | MIT | `prospection.md` |
| [ferr079/humanizer-fr](https://github.com/ferr079/humanizer-fr) | `c5d0e8b5f4f3` | MIT | `recherche-redaction.md` |
| [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) | `9e92d677c1c4` | MIT, sauf les logos de marques de sa banque | `visuel.md` |
| [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) | `fd9385b0cfe1` | MIT | `projet-entreprise.md` |
| [anthropics/skills](https://github.com/anthropics/skills) | `719bc4d77075` | Apache-2.0 (dossier `frontend-design`) | `web.md`, `agents/designer.md` |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | `cda82fc85302` | Apache-2.0 | `donnees.md`, `comptabilite.md`, `relais.md`, `scripts/compta.py` |
| [anthropics/financial-services](https://github.com/anthropics/financial-services) | `18162e3e891f` | Apache-2.0 | `relais.md`, `comptabilite.md`, `donnees.md` |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | `c9308d8f85c0` | Apache-2.0 | `agents/casseur.md` |
| [android/skills](https://github.com/android/skills) | `c3391a1fd074` | Apache-2.0 | `distribution.md` |
| [timescale/pg-aiguide](https://github.com/timescale/pg-aiguide) | `973ba41773a6` | Apache-2.0 | `modules/deprecation-and-migration.md` |
| [revfactory/harness](https://github.com/revfactory/harness) | `3d02ed34bc0b` | Apache-2.0 | `relais.md` |
| [dextsamu/gdpr-sentinel](https://github.com/dextsamu/gdpr-sentinel) | `6b27fe285786` | Apache-2.0 | `juridique.md` |
| [truongduy2611/app-store-preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | `cfd9c7357730` | MIT | `distribution.md` |
| [furkancingoz/app-store-review-skill](https://github.com/furkancingoz/app-store-review-skill) | `c388ce818f4b` | MIT | `distribution.md` |
| [aminem2001/en-regle](https://github.com/aminem2001/en-regle) | `5078fdd1b924` | MIT | `juridique.md` |
| [kayzen-lyon/eu-web-compliance](https://github.com/kayzen-lyon/eu-web-compliance) | `cd797a8cf025` | MIT | `juridique.md` |
| [petehottelet/spreadsheet-auditor](https://github.com/petehottelet/spreadsheet-auditor) | `1db24bc0b363` | MIT | `donnees.md` |
| [testland/qa](https://github.com/testland/qa) | `cfa6817f796f` | MIT | `relais.md`, `scripts/relais.py` |
| [iamtouchskyer/opc](https://github.com/iamtouchskyer/opc) | `3308bf96cadf` | MIT | `relais.md` |
| [cbrock84/headcount](https://github.com/cbrock84/headcount) | `9111bbded5f4` | MIT | `relais.md` |
| [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | `8dc687df5fe2` | MIT | `agents/testeur.md` |
| [izynu/chromary](https://github.com/izynu/chromary) | `aa06bb7c227f` | MIT | `web.md` |
| [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) | `434b7f913646` | MIT | `web.md`, `modules/ux-accessibility-auditor.md`, `modules/click-path-audit.md` |
| [romainsimon/paperasse](https://github.com/romainsimon/paperasse) | `ae70cb546096` | MIT | `scripts/compta.py` |
| [etalab-ia/skills](https://github.com/etalab-ia/skills) | `bf9bbc7362f6` | MIT | `modules/ux-accessibility-auditor.md` |
| [saizul/hr-recruiting-skills](https://github.com/saizul/hr-recruiting-skills) | `234671662cac` | MIT | `autres-metiers.md` |
| [chuonglife/curriculum-designer-skill](https://github.com/chuonglife/curriculum-designer-skill) | `f8f1e27970f4` | MIT | `autres-metiers.md` |
| [Denkos-DS/event-prep](https://github.com/Denkos-DS/event-prep) | `d8f74f5841e3` | MIT | `autres-metiers.md` |
| [skywain/trip-planner-skill](https://github.com/skywain/trip-planner-skill) | `0d2a809b40f4` | MIT | `autres-metiers.md` |
| [dmitribogatenkov/briefproof](https://github.com/dmitribogatenkov/briefproof) | `ba34535a1139` | MIT | `agents/verificateur.md`, `relais.md` |
| [phuryn/product-engineering](https://github.com/phuryn/product-engineering) | `4ab262f89183` | MIT | `agents/client-mystere.md` |
| [qianshuixia/ship-audit-skill](https://github.com/qianshuixia/ship-audit-skill) | `47af4d999ebc` | MIT | `modules/stripe-best-practices.md` |

Aucun fichier tiers n'est copié tel quel, hormis le texte des licences.

## 3. Reconnus, jamais embarqués

### Skills

| Source | Chemin | Commit | Licence lue | Dépendances | Usage | Vérification |
|---|---|---|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | `skills/frontend-design/` (`SKILL.md`) | `719bc4d77075` | Apache-2.0 (`LICENSE.txt` du dossier) | aucune | direction visuelle | lu en entier, essayé avec Fondateur |
| idem | `skills/webapp-testing/` | `719bc4d77075` | Apache-2.0 (dossier) | Python, Playwright | parcours web | lu |
| idem | `skills/docx`, `pdf`, `pptx`, `xlsx` | `719bc4d77075` | Apache-2.0 (dossier) à ce commit ; vérifier pour une autre révision | Python, outils bureautiques selon le format | fichiers bureautiques | licence lue |
| idem | `skills/mcp-builder/`, `skills/canvas-design/` | `719bc4d77075` | Apache-2.0 (dossier) ; polices de canvas-design à vérifier une à une | selon le projet | MCP, visuels | licence lue |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | `data/skills/validate-data/` (`SKILL.md`) | `cda82fc85302` | Apache-2.0 | aucune | relecture d'analyse | lu, essayé avec Fondateur |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | `skills/web-design-guidelines/`, `skills/react-best-practices/` | `18e8440f8e9e` | MIT déclarée dans le README ; pas de fichier de licence à la racine | aucune ; les règles web sont jointes à ce commit | revue UI, React | lu ; `web-design-guidelines` essayé avec Fondateur |
| [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) | `skills/playwright-cli/` | `e21cc1fbaaff` | Apache-2.0 | Node, Playwright, navigateur | navigateur piloté | lu |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | dépôt | `1c98b42f8df6` | Apache-2.0 | Node, Playwright | navigateur piloté | licence lue |
| [dequelabs/axe-core](https://github.com/dequelabs/axe-core) | paquet npm `axe-core` | `a2d21d2becd4` | MPL-2.0 | navigateur | accessibilité | essayé avec `controle_web.mjs` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/prospecting/`, `skills/cold-email/`, `skills/copywriting/`, `skills/seo-audit/` (`cro`, `analytics` et `ab-testing` sont présents à ce commit, non retenus) | `52e78c716af7` | MIT | services de données facultatifs | prospection, marketing | `prospecting/SKILL.md` lu, essayé avec Fondateur ; les autres : présence vérifiée |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/api-and-interface-design/`, `agents/security-auditor.md` | `702dac3bb228` | MIT | aucune | API, sécurité | lu |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer) | `plugins/technical-writer/skills/` | `d6c17be81ada` | MIT | aucune à l'usage (textes) ; outils npm pour ses propres publications | documentation | skill principal lu ; il propose d'écrire une ligne dans `CLAUDE.md`, à refuser si ce n'est pas voulu |
| [supabase/agent-skills](https://github.com/supabase/agent-skills) | `skills/supabase`, `skills/supabase-postgres-best-practices` | `c9be0e931b79` | MIT | service Supabase | PostgreSQL | licence lue |
| [cloudflare/skills](https://github.com/cloudflare/skills) | `skills/cloudflare`, `skills/wrangler` | `632f781b4a1f` | Apache-2.0 | service Cloudflare | cloud | licence lue |
| [aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws) | `plugins/aws-core` | `3d43cac897fa` | Apache-2.0, `NOTICE` présent | service AWS | cloud | licence lue |
| [flutter/agent-plugins](https://github.com/flutter/agent-plugins) | `skills/flutter-add-widget-test`, `flutter-add-integration-test`, `flutter-build-responsive-layout` | `4525385100af` | BSD-3-Clause | SDK Flutter | mobile | licence lue |
| [expo/skills](https://github.com/expo/skills) | `plugins/expo/skills/` | `759923e0f388` | MIT | Expo, EAS | mobile | licence lue |
| [Dimillian/Skills](https://github.com/Dimillian/Skills) | `swiftui-ui-patterns`, `swiftui-performance-audit`, `swiftui-liquid-glass` | `05ba982bfeb0` | MIT | Xcode, outils à adapter | Swift | licence lue |
| [alexex1993/mcu-skills](https://github.com/alexex1993/mcu-skills) | `skills/{avr,esp32,esp8266,nrf,rp2,stm32}/` | `816967f30a7d` | MIT | chaîne de la carte | firmware | structure lue |
| [ylongw/embedded-review](https://github.com/ylongw/embedded-review) | `SKILL.md` | `bb500aa00fc3` | MIT | un second modèle (Codex), appelé par défaut au-delà de 100 lignes | revue firmware | lu en partie |
| [ferr079/humanizer-fr](https://github.com/ferr079/humanizer-fr) | `SKILL.md` | `c5d0e8b5f4f3` | MIT | aucune | relecture d'un texte français | lu |
| [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) | `skills/logo-design/` | `9e92d677c1c4` | MIT ; 1 400 logos de marques joints « pour étude », hors licence | Python seul ; un moteur de rendu SVG facultatif | logo | `SKILL.md` et liste de contrôle lus |
| [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) | `skills/founder-cfo`, `founder-competitors`, `founder-pricing` ; huit autres non retenus | `fd9385b0cfe1` | MIT | Python seul, sans réseau | idée d'entreprise | sept `SKILL.md` lus sur onze |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | `skills/security-audit/` | `ff8913ca9000` | MIT | Node | audit complet d'un code | début du `SKILL.md` lu ; annonce de 50 à 150 agents pour un gros code |
| [ferdinandobons/brand-docs](https://github.com/ferdinandobons/brand-docs) | `skills/brand-docx`, `brand-pptx`, `brand-xlsx` | `97a6e384cb06` | MIT | python-docx, python-pptx, openpyxl, lxml, Pillow ; LibreOffice facultatif | documents au modèle de l'entreprise | README lu ; version alpha |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | `skills/ffmpeg-skill/` | `460e629b2ea5` | MIT | FFmpeg, programme de l'auteur installé par npm | montage vidéo et son | `SKILL.md` et `SECURITY.md` lus |
| [heydamir/unslop](https://github.com/heydamir/unslop) | `skills/unslop/` | `86c7e48a902b` | CC-BY-4.0 | aucune pour la méthode ; Node pour ses scripts | reprise d'une interface | première moitié du `SKILL.md` lue |
| [new-silvermoon/awesome-android-agent-skills](https://github.com/new-silvermoon/awesome-android-agent-skills) | `.github/skills/` | `82900eacc8db` | Apache-2.0 | Gradle, SDK Android | Android natif | structure lue |
| [conorluddy/ios-simulator-skill](https://github.com/conorluddy/ios-simulator-skill) | `ios-simulator-skill/skills/ios-simulator-skill/` | `56b48ba2dd44` | MIT | macOS, Xcode, Python | simulateur iOS | README lu |
| [agodianel/esp32-claude-workbench](https://github.com/agodianel/esp32-claude-workbench) | `skills/` | `5aed385c6be4` | MIT | Python seul ; ajoute un serveur MCP et un contrôle après chaque modification | ESP32 | README et manifeste lus |
| [etalab-ia/skills](https://github.com/etalab-ia/skills) | `skills/rgaa/` | `bf9bbc7362f6` | MIT | aucune | RGAA | lu |
| [hamen/material-3-skill](https://github.com/hamen/material-3-skill) | `skills/material-3/` | `14385f2bf380` | MIT | aucune | interface Android | lu en partie |
| [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) | `SKILL.md` | `5bf7c7704d56` | CC-BY-4.0 pour ses propres textes ; ses documents de tiers ne sont pas couverts | aucune | palette | lu |
| [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) | `skills/modern-web-guidance/` | `f86bda736bdb` | Apache-2.0 | Node 22 et réseau pour sa commande ; statistiques actives par défaut | fonctions récentes du web | lu en partie |
| [timescale/pg-aiguide](https://github.com/timescale/pg-aiguide) | `skills/design-postgres-tables/`, `postgres-database-migration/` | `973ba41773a6` | Apache-2.0 | aucune | PostgreSQL | lu |
| [capawesome-team/skills](https://github.com/capawesome-team/skills) | `skills/capacitor-expert/`, `capacitor-app-upgrades/` | `fff19c1a2644` | MIT | aucune pour le texte | Capacitor | lu |
| [android/skills](https://github.com/android/skills) | `play/play-policy-insights/` | `c3391a1fd074` | Apache-2.0 | scripts facultatifs | règles de Google Play | lu |
| [truongduy2611/app-store-preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | `SKILL.md`, `references/guidelines/` | `cfd9c7357730` | MIT | `asc` et `jq` facultatifs | refus d'Apple | lu |
| [furkancingoz/app-store-review-skill](https://github.com/furkancingoz/app-store-review-skill) | `SKILL.md` | `c388ce818f4b` | MIT | aucune | refus d'Apple | lu |
| [bilal-/listing-kit](https://github.com/bilal-/listing-kit) | `skills/listing-kit/` | `c0a9816500dd` | MIT | Python | fiches de magasin | lu |
| [kayzen-lyon/eu-web-compliance](https://github.com/kayzen-lyon/eu-web-compliance) | `SKILL.md`, `references/` | `cd797a8cf025` | MIT, reprises sous Licence Ouverte 2.0 | Python, Node 20 facultatif ; écrit un dossier | conformité web en Europe | lu |
| [aminem2001/en-regle](https://github.com/aminem2001/en-regle) | `skills/conformite-legale/` | `5078fdd1b924` | MIT | Python ; écrit un fichier | applications en France | lu en partie |
| [Tough-Respawn/legal-skills-france](https://github.com/Tough-Respawn/legal-skills-france) | `plugins/legal-france/skills/` | `b836db25830c` | MIT | aucune | droit français | lu en partie |
| [originlabs-app/originskill](https://github.com/originlabs-app/originskill) | `skills/` (114 skills) | `8b6ebc7d6ee8` | CC-BY-4.0, marque exclue | aucune ; connecteur payant facultatif | règles françaises | cinq skills lus |
| [petehottelet/spreadsheet-auditor](https://github.com/petehottelet/spreadsheet-auditor) | `SKILL.md` | `1db24bc0b363` | MIT | Python 3.11, openpyxl | classeurs | lu |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | `skills/paper-lookup/`, `citation-management/`, `statistical-analysis/` | `cf1d86a15103` | MIT | Python 3.11 ou 3.12, réseau | bibliographie, statistiques | lu en partie |
| [skywain/trip-planner-skill](https://github.com/skywain/trip-planner-skill) | `SKILL.md` | `0d2a809b40f4` | MIT | Python | itinéraires | lu en partie |
| [mikehasa/golive-skill](https://github.com/mikehasa/golive-skill) | `skills/golive/` | `8fd3d8e96844` | MIT | Node ; comptes de l'utilisateur chez chaque hébergeur | mise en ligne guidée | lu ; version alpha |
| [BretFisher/skills](https://github.com/BretFisher/skills) | `plugins/devops/skills/docker-pro/` | `1b46e4af8cfa` | MIT | Docker | conteneurs | lu |
| [Farenhytee/database-sentinel](https://github.com/Farenhytee/database-sentinel) | `SKILL.md`, `backends/` | `8ee8883591ce` | MIT ; son agent et son serveur : AGPL-3.0 | accès à la base, Python facultatif | droits d'une base ouverte à une application | lu en partie |
| [callstack/agent-device](https://github.com/callstack/agent-device) | `skills/agent-device/`, `skills/dogfood/` | `198b556730e1` | MIT | programme npm, SDK Android ou Xcode | application sur téléphone virtuel ou branché | lu |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | `skills/floorplan/` | `94f81b463b76` | MIT | Node | carte interactive d'un code | lu |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | `skills/diagram-design/` | `faa9d4fdd6a5` | MIT | aucune pour le dessin | schémas | lu |
| [tt-a1i/archify](https://github.com/tt-a1i/archify) | `archify/` | `4e9bcf344738` | Apache-2.0 ; anciennes versions sous MIT | Node | schémas à exporter | lu en partie |
| [Calibre-Labs/reforge-ai-evals](https://github.com/Calibre-Labs/reforge-ai-evals) | `skills/eval-rubric/`, `skills/eval-guide/` | `ad2640ee2a7e` | textes : CC BY 4.0 ; code : MIT | aucune pour les textes | évaluer une fonction d'IA | lu |
| [vitalets/playwright-presenter](https://github.com/vitalets/playwright-presenter) | dépôt | `0a81e654f4d7` | MIT | Playwright CLI 1.59 | film d'une application web | lu |
| [resend/resend-skills](https://github.com/resend/resend-skills) | `skills/email-best-practices/` | `f3a860e37735` | MIT | aucune pour le texte ; compte Resend pour envoyer | e-mails d'une application | lu |
| [maplibre/maplibre-agent-skills](https://github.com/maplibre/maplibre-agent-skills) | dépôt | `53afed36729c` | MIT, `NOTICE` présent | un fond de carte à choisir | cartes | lu |
| [powersync-ja/agent-skills](https://github.com/powersync-ja/agent-skills) | `skills/powersync/` | `70a7a4cd73fd` | MIT | service PowerSync, hébergé ou à tenir soi-même | synchronisation | lu |
| [jkeen/tracking_number_data](https://github.com/jkeen/tracking_number_data) | `couriers/` | `03af203a4eb3` | MIT | aucune | formats de numéros de suivi | liste et un fichier lus |
| [kenryu42/cc-safety-net](https://github.com/kenryu42/cc-safety-net) | dépôt | `13ad120bc542` | MIT | Node ; s'ajoute aux réglages de l'hôte | bloque les commandes qui détruisent | lu |

### Programmes

| Source | Commit | Licence lue | Usage |
|---|---|---|---|
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | `83021e2be457` | Apache-2.0 | spécification et validateur `skills-ref`, utilisé pour la recette |
| [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | `c41a67a6e4a1` | Apache-2.0 | analyse statique d'un skill avant installation ; passée sur notre paquet, voir le rapport de recette |
| [google-labs-code/design.md](https://github.com/google-labs-code/design.md) `docs/spec.md` | `326ec860e51f` | Apache-2.0 | référence de brief visuel ; notre format est original |
| [microsoft/playwright](https://github.com/microsoft/playwright) | `854ed017757d` | Apache-2.0 | moteur facultatif de `controle_web.mjs` |
| [duckdb/duckdb](https://github.com/duckdb/duckdb) | `5a5609993fd2` | MIT | SQL local facultatif |
| [jupyter/notebook](https://github.com/jupyter/notebook) | `03fb31e32ebb` | BSD-3-Clause | carnets d'analyse |
| [microsoft/markitdown](https://github.com/microsoft/markitdown) | `3ad018d01cdd` | MIT | conversion de documents |
| [mermaid-js/mermaid](https://github.com/mermaid-js/mermaid) | `ef22d26f0e00` | MIT | schémas |
| [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | `883742c37a18` | MIT | tests Python |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | `42c55c5e1be5` | MIT | composants web |
| [tauri-apps/tauri-docs](https://github.com/tauri-apps/tauri-docs) | `7df251dd68cc` | MIT | desktop |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | `aeb33c4a7f97` | transition MIT vers Apache-2.0, à lire par fichier | exemples MCP |
| [arduino/arduino-cli](https://github.com/arduino/arduino-cli) | `969ba18d7fe0` | GPL-3.0 | compilation, outil appelé et non embarqué |
| [zephyrproject-rtos/zephyr](https://github.com/zephyrproject-rtos/zephyr) | `475e36234317` | Apache-2.0 | firmware |
| [KiCad/kicad-source-mirror](https://github.com/KiCad/kicad-source-mirror) | `92146aa880b9` | GPL-3.0 | électronique |
| [remotion-dev/skills](https://github.com/remotion-dev/skills), [moteur](https://github.com/remotion-dev/remotion) | `2d814248b820`, `e8837bb7f265` | skill : aucune licence trouvée ; moteur : licence Remotion, conditions selon la taille de l'organisation | vidéo, lien externe seulement |
| [kubernetes/website](https://github.com/kubernetes/website) | `bb45c13ccf0c` | CC-BY-4.0 | infrastructure |
| [simonmichael/hledger](https://github.com/simonmichael/hledger) | `2d86ae6e4462` | GPL-3.0-or-later | contre-épreuve d'un journal comptable ; appelé, non embarqué |
| [jsvine/pdfplumber](https://github.com/jsvine/pdfplumber) | `af4c1b149d73` | MIT | PDF numériques |
| [ocrmypdf/OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) | `370c61eb5d48` | MPL-2.0 ; dépend de Ghostscript (AGPL) | pièces scannées |
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) | `a924623e6fde` | Apache-2.0 | pièces scannées |
| [docling-project/docling](https://github.com/docling-project/docling) | `157651713146` | MIT ; licences des modèles non lues | lots de documents |
| [akretion/factur-x](https://github.com/akretion/factur-x) | `d0c39409ec2d` | BSD | factures électroniques |
| [ZUGFeRD/mustangproject](https://github.com/ZUGFeRD/mustangproject) | `f4732d202924` | Apache-2.0 | factures électroniques |
| [iOfficeAI/OfficeCLI](https://github.com/iOfficeAI/OfficeCLI) | `0a437dd50df5` | Apache-2.0 | voir un document bureautique ; son installation dépose un skill dans tous les agents de la machine |
| [unionai-oss/pandera](https://github.com/unionai-oss/pandera) | `4f955173ef20` | MIT | règles d'un tableau |
| [schemathesis/schemathesis](https://github.com/schemathesis/schemathesis) | `f68cb8e7ae48` | MIT | API face à son contrat |
| [mobile-dev-inc/Maestro](https://github.com/mobile-dev-inc/Maestro) | `2d18c68ae960` | Apache-2.0 | parcours mobiles |
| [GoogleChrome/lighthouse](https://github.com/GoogleChrome/lighthouse) | `bd20b52dee6b` | Apache-2.0 | vitesse d'une page ; version 13.9.1 essayée sur une page locale |
| [google/bundletool](https://github.com/google/bundletool) | `586a43a45071` | Apache-2.0 | fichiers `.aab` |
| [fastlane/fastlane](https://github.com/fastlane/fastlane) | `4baaf35b17b1` | MIT | fiches de magasin |

### Outils du code

Appelés par leur nom, jamais embarqués. Version essayée le 31 décembre 2026 sur des projets fictifs à défauts plantés ; mode d'emploi et pièges dans `references/outils-code.md`.

| Outil | Version | Licence | Trouve ou fait |
|---|---|---|---|
| ripgrep | 14.1.0 | MIT ou Unlicense | recherche dans un code |
| ast-grep | 0.51.4 | MIT | remplacement d'un motif de code |
| Biome | 2.6.12 | MIT ou Apache-2.0 | style et mise en forme, JavaScript et TypeScript |
| oxlint | 1.100.0 | MIT | style, JavaScript et TypeScript |
| knip | 6.58.0 | ISC | fichiers, exports et paquets inutiles |
| fallow | 4.2.0 | MIT | code mort, copies, complexité |
| jscpd | 5.4.4 | MIT | code copié |
| dependency-cruiser | 18.9.1 | MIT | dépendances entre dossiers |
| npm-check-updates | 23.1.1 | Apache-2.0 | paquets en retard |
| uv | 0.14.0 | MIT ou Apache-2.0 | environnements Python |
| ruff | 0.17.8 | MIT | style et mise en forme, Python |
| ty | 1.5.0 | MIT | types, Python |
| vulture | 2.16 | MIT | code mort, Python |
| deptry | 0.25.1 | MIT | paquets manquants ou en trop, Python |
| lizard | 1.26.2 | MIT | complexité, tous langages |
| shellcheck | 0.12.0.1 (`shellcheck-py`) | GPL-3.0 | scripts shell |
| actionlint | 1.7.12.25 (`actionlint-py`) | MIT | erreurs dans GitHub Actions |
| zizmor | 1.33.1 | MIT | droits et fuites dans GitHub Actions |
| squawk | 2.77.0 (`squawk-cli`) | Apache-2.0 ou MIT | migrations PostgreSQL qui bloquent |
| gitleaks | 8.30.1 | MIT | secrets, historique compris |
| osv-scanner | 2.8.1 | Apache-2.0 | failles connues |
| git-cliff | 2.14.2 | MIT ou Apache-2.0 | journal des changements |
| lefthook | 2.3.3 | MIT | contrôles avant enregistrement |
| repomix | 1.20.0 | MIT | un projet en un seul fichier |
| lychee | 0.25.0 | Apache-2.0 ou MIT | liens morts |
| hyperfine | 2.0.0 | MIT ou Apache-2.0 | mesure de vitesse |
| typos | 1.53.0 | MIT ou Apache-2.0 | fautes de frappe en anglais |
| sqlfluff | 4.6.1 | MIT | mise en forme du SQL |
| markdownlint-cli2 | 0.25.0 | MIT | mise en forme du Markdown |

### Connecteurs et données publiques

Lus dans le registre MCP officiel (`registry.modelcontextprotocol.io`), jamais appelés.

- **Éditeurs, avec un compte** : `com.stripe/mcp`, `com.notion/mcp`, `com.atlassian/atlassian-mcp-server`, `com.canva.mcp/mcp`, `com.figma.mcp/mcp`, `com.airtable/mcp`, `com.supabase/mcp`, `com.monday/monday.com`, `com.vercel/vercel-mcp`, `com.paypal.mcp/mcp`, `io.github.github/github-mcp-server`. Le détail de leurs droits n'a pas été vérifié.
- **Sur la machine** : `io.github.microsoft/playwright-mcp`, `io.github.motherduckdb/mcp-server-motherduck` (DuckDB).
- **Données publiques françaises, sans compte** : [datagouv/datagouv-mcp](https://github.com/datagouv/datagouv-mcp) (`a9765ec94afd`, MIT), [annuaire-entreprises-data-gouv-fr/search-api](https://github.com/annuaire-entreprises-data-gouv-fr/search-api) (`61edc61ba787`, MIT), `geo.api.gouv.fr`, `calendrier.api.gouv.fr`.
- **Aucun connecteur officiel trouvé** : App Store Connect, Google Play, Légifrance.
- **Vus dans l'annuaire de Claude, jamais appelés** : Qonto (`https://mcp.qonto.com/mcp`), Pennylane (`https://mcp.pennylane.com/mcp`).

## 4. Règles officielles

Les exigences de `distribution.md`, `juridique.md` et `comptabilite.md` viennent des pages officielles, pas des skills lus.

| Domaine | Source | Lecture |
|---|---|---|
| App Store | `developer.apple.com` : App Review Guidelines (16/10/2026), exigences à venir, aide d'App Store Connect | pages ouvertes |
| Google Play | `developer.android.com` | pages ouvertes |
| Google Play | `support.google.com` (aide de la Play Console) | extraits de recherche : site fermé à la session |
| Expo, construction | `docs.expo.dev` | textes du dépôt officiel `expo/expo` |
| Fiches Service-Public | `entreprendre.service-public.gouv.fr` | données ouvertes de la DILA, paquet npm `@socialgouv/fiches-vdd` |
| Comptabilité, impôts, aides, vie privée | Légifrance, BOFiP, impots.gouv.fr, CNIL, EUR-Lex, Bpifrance, AMF | extraits de recherche : sites fermés à la session |

Une règle marquée `*` dans ces références n'a été vue qu'en extrait ou dans une source secondaire. Toutes sont à rouvrir avant de s'y fier.

## 5. Comparaison par domaine

| Domaine | Candidats comparés | Choix et raison |
|---|---|---|
| Design web | frontend-design ; ui-ux-pro-max (`336a501bafa5`, MIT) ; ux-ui-agent-skills (`615d3196cb8d`, MIT) | frontend-design en extension : court, sans script ni jeu de données. Quelques principes adaptés dans le socle, avec attribution. |
| Reprise d'une interface | unslop ; impeccable (pbakaus, `4216d6b1d942`, Apache-2.0) ; oil-ui (oil-oil, `5c8578209764`, MIT) ; taste-skill (Leonxlnx, `033b4aa63209`, MIT) ; dashboard-design (abdiraimov-otabek, `16253ae8fdb9`, MIT) | unslop en extension : une méthode par passes, sans hook. Les autres ajoutent des hooks, une mise à jour en ligne ou plus de 100 Mo, ou ne traitent que les tableaux de bord. |
| Retouche par la personne | html-deck (avis309, `79cd7b3a63c8`, MIT) ; live-edit (lucadebort, `1b416e9f28c0`, MIT) ; Glide (SrivarsanK, `81f486fb1361`, Apache-2.0) ; visual-editor-skill (Inbartul, `3ccfe27e3b7b`, MIT) ; human-review (petergyang, `23a9c6ce102a`, MIT) | une fenêtre originale, sans dépendance : les outils lus demandent un paquet à installer, une pile précise ou un aller-retour avec le modèle. Aucun code repris. |
| Logo | logo-design-skill ; canvas-design | contrôles adaptés du premier, qui reste une extension : le seul lu qui éprouve le logo en petit, en une couleur et en miroir. |
| Vidéo | ffmpeg-skill ; Remotion ; claude-motion-design (howseen-ai, `3d90d349ef3f`, MIT) | le premier pour monter l'existant, le deuxième pour programmer. Le troisième décrit les dossiers et habitudes de son auteur. |
| Vérification web | webapp-testing ; playwright-cli ; playwright-mcp | un script original, sans installation forcée ; les trois restent des extensions. |
| Accessibilité | axe-core ; community-access/accessibility-agents (`a538edc9edfb`, MIT) ; `accessibility-tester` de VoltAgent | axe-core facultatif. Le deuxième bloque les modifications par des hooks et ajoute un serveur, trop intrusif pour un socle. |
| Méthodes de code | superpowers ; agent-skills (Osmani) | trois méthodes de superpowers condensées ; le déclenchement systématique et les étapes lourdes ne sont pas repris. |
| Données | validate-data ; skill xlsx ; huashu-excel (alchaincyf, `99356b40eeb7`, MIT) ; petits skills CSV trouvés par recherche | script original ; erreurs fréquentes et contrôle avant partage adaptés en partie de validate-data, qui reste aussi une extension. huashu-excel, en chinois, fait doublon avec xlsx. |
| Recherche | arturseo-geo/grounded-research-skill (`3b7b018ebdbe`, MIT) ; AlterLab-Academic-Skills | méthode originale. Le premier demande une activation explicite, le second est spécialisé académique. |
| Écriture | humanizer-fr ; humanizer (`772ddef05eac`, MIT) ; work-humanizer (phuryn, `0a9065791d02`, MIT) | le premier : le seul des trois pensé pour le français. |
| Idée d'entreprise | founder-skill ; startup-founder-skills (shawnpang, `4ad31b43eef3`, MIT) | parcours adapté du premier, qui calcule avant de conclure. Le second couvre cinquante sujets, dont beaucoup font doublon avec nos parcours. |
| Prospection | prospecting et cold-email (Haines) ; draft-outreach (Anthropic, `cda82fc85302`) ; LaGrowthMachine/gtm-system (`acb9aae6d2be`, MIT) ; ai-sales-team (zubair-trabzada, `efef8b8a4ce8`, MIT) | méthode arrêtée au brouillon, garde-fous et échelle de confiance adaptés du premier. Les trois autres visent des envois, des mises à jour par connecteur ou des séquences de relance sur des personnes nommées. |
| Matériel | mcu-skills ; embedded-review ; esp32-workbench ; Seahan1/hardware-agency-agents (`1883924e40e0`, MIT) ; embeddedskills (zhinkgit, `1f3566d33654`, MIT) ; pcb-skill (daishuge, `f94a2e9453ae`, MIT) | méthode originale à quatre niveaux de preuve ; les trois premiers en extension. embeddedskills est en chinois. pcb-skill pilote un navigateur connecté jusqu'à la page de paiement, ce que nos règles sur les achats excluent. |
| Sécurité | agent security-auditor (Osmani) ; security-audit (Cloudflare) ; insecure-defaults (trailofbits/skills, `c8b882174a4a`, CC-BY-SA-4.0) ; security-review (getsentry/skills, `6bc9c0e69772`, Apache-2.0) | fiche en lecture seule, zones de revue adaptées du premier. Le deuxième en extension, pour un audit complet demandé. Les quatre modules tirés de Trail of Bits restent sous CC BY-SA 4.0, à part du reste. |
| Rôles | VoltAgent/awesome-claude-code-subagents (`bb1ae62123a2`, MIT) : `code-reviewer`, `accessibility-tester`, `architect-reviewer`, `debugger` ; wshobson/agents (`6bd882757248`, MIT) | fiches originales. Le `code-reviewer` lu a le droit d'écrire et suppose un « context manager » absent ici. |
| Relecture indépendante | elephant-goldfish-model (google, `b60338cdfbcc`, Apache-2.0) ; ponytail (DietrichGebert, `c01848810e99`, MIT) | même idée que notre vérificateur pour le premier : un relecteur sans le contexte de l'auteur. Déjà couvert. Le second ajoute des hooks. |
| Apprentissage | socratic-tutor (janestreet/agent_skills, `45a7e47ad18b`, MIT) | hors parcours : utile à installer à part pour se faire interroger sur un sujet. |
| Style Apple | emilkowalski/skills (`apple-design`, `mobile-native`, `break-ui`) ; naplesblue/apple-design-skill ; qiaoxun08/apple-ui-craft-skill ; dickwu/apple-design-skill ; Apple-Hig-Designer (axiaoge2, `ff17b91ff290`, MIT) ; platform-design-skills (ehmo, `571fd52e2d97`, MIT) ; HIGAgentSkills (justinwetch, `2206ff935b4a`, MIT) ; apple-craft (mirkomilmukhtorov, `861b94313ab7`, MIT) | le premier pour les gestes et le mouvement, les trois suivants pour la matière visuelle. Les autres répètent les règles d'Apple ou visent le code natif seul. L'identité produite reste originale : ni logo, ni photo, ni texte d'Apple. |
| Comptabilité | finance et financial-services (Anthropic) ; paperasse ; originskill ; hledger ; kledg (`5a5e5cc92572`, AGPL-3.0) | script original et contrôles calculés ; quelques règles des deux premiers. Les méthodes de rapprochement et d'export lues ailleurs contenaient des erreurs (partie 7). |
| Tableurs | spreadsheet-auditor ; audit-xls et xlsx-author (Anthropic) ; OfficeCLI | cinq défauts de formules et la feuille « Contrôles » repris ; les outils restent facultatifs. |
| Magasins d'applications | play-policy-insights (Google) ; app-store-preflight-skills ; app-store-review-skill ; listing-kit ; expo/skills ; goshipit (Capta1nRaj, `7cb0e9316e36`, Apache-2.0) | types de données et motifs de refus repris, exigences relues chez Apple et Google. goshipit : 210 contrôles, trop lourd pour un socle. |
| Droit | eu-web-compliance ; en-regle ; gdpr-sentinel ; legal-skills-france ; locale-fr (guia-matthieu, `cb51b1d6f843`, MIT) | registre court et daté, écrit d'après les sources officielles ; quelques règles des trois premiers. |
| Tests | testland/qa ; qa-skills ; schemathesis ; Maestro ; maestro-mobile-testing-skill (foreztgump, `9f53fe4954a0`, MIT) | résultat « bloqué » et compte des tests ignorés repris ; les outils restent facultatifs. |
| Équipes d'agents | gl-reconciler (Anthropic) ; headcount ; opc ; harness ; agency-agents (msitarzewski, `fd23acfd643d`, MIT) ; gstack (garrytan, `ed537af4cf2b`, MIT) | quatre détails repris. Aucun des orchestrateurs lus ne publie de trace où un défaut est trouvé par un agent, corrigé par un autre, puis rejoué. |
| Référencement et vente | marketingskills (Haines) ; skills-marketing-library (Profound) ; seo-audit-skill (seo-skills, `8d6d93e88801`, MIT) ; claude-seo (AgriciDaniel, `63e1a5905c70`, MIT) ; skills-marketing-fr (david-corroy, `b6c72154eb08`, MIT) ; pm-skills (phuryn, `9af7bfd0bc47`, MIT) | le premier porte les noms de l'inventaire d'origine et reste la base ; le deuxième complète les textes. |
| Autres métiers | hr-recruiting-skills ; curriculum-designer ; event-prep ; trip-planner ; verified-travel-planner (Tulip-557, `16d339a4d3e3`, MIT) | une seule référence courte, cinq règles communes et une fiche par métier. |
| Carte d'un code | floorplan ; repomix ; elephant-goldfish-model (google, `74cb79cc3eaf`, Apache-2.0) | relevé original en une commande, sans rien installer ; le premier reste une extension pour une carte à l'écran. repomix réunit tout en un fichier : utile pour une autre IA, trop long à lire pour s'orienter. |
| Départ d'un projet, git, contrôles automatiques | vibesubin ; github-actions-workflow-pro et gha-audit (Bret Fisher) ; simple-modern-uv ; joggernaut (usejog, `254d62082404`, MIT) ; golive | trois méthodes d'après les quatre premiers. joggernaut accélère des contrôles déjà lents, sujet plus étroit. golive agit chez les hébergeurs : extension. |
| Base de données | backendskills ; database-sentinel ; pg-aiguide ; supabase-postgres-best-practices | deux méthodes d'après le premier, qui publie ses essais ; mesures refaites ici. Le deuxième en extension, pour un audit complet. |
| Nettoyage et règles de code | vibesubin ; cyclomatic-complexity ; fallow ; knip (`72e5092d18b5`, ISC) ; agent-rules-books (ciembor, `893a88a6fce3`, MIT) | une méthode d'après les deux premiers, les outils à côté. Le dernier résume les classiques du métier : long à charger pour un gain non mesuré. |
| Apprendre et expliquer | antivibe ; vibe-wise ; socratic-tutor | une seule méthode : le premier explique, le deuxième fait écrire. |
| IA dans un produit | reforge-ai-evals ; skills des fournisseurs | la mesure d'abord ; la construction renvoie à la documentation du fournisseur, qui change trop vite pour être recopiée. |
| Schémas | diagram-design ; archify ; fireworks-tech-graph (yizhiyanhua-ai, `8a6972ba3695`, MIT) | extensions ; SVG et Mermaid suffisent au socle. |
| Recherche de failles | safe-anything (erkamyaman, `dc6a6a669858`, MIT) ; gitleaks ; osv-scanner ; zizmor | outils séparés, chacun pour un seul besoin. Le premier réunit tout mais n'a pas été essayé. |

## 6. Écartés

| Source | Raison |
|---|---|
| anthropics/skills, `skills/doc-coauthoring` | aucun fichier ni champ de licence dans le dossier au commit lu |
| dpearson2699/swift-ios-skills (`0f7263c13e86`) | PolyForm Perimeter 1.0.0, licence restrictive |
| Leyrecarr/ux-accessibility-auditor | aucune licence : le module du même nom est écrit pour Fondateur, sans rien en reprendre |
| Graphite, kicad-doc ; Jessmatth/invoice-auditor ; nithou/fr-work-laws-db ; zubair-trabzada/ai-legal-claude | licence absente ou non établie |
| mjmirza/app-store-compliance | licence non libre, blocage automatique des commandes |
| Oranamar9/mobile-cicd-skill | une étiquette git publie en production dans les deux magasins |
| ZestfulPulse/ios-app-store-submit | modifie les trousseaux du Mac et garde un mot de passe |
| digitalfactorysn/mcp-dolibarr | 291 outils, écriture comprise, non officiel |
| Nebutra/MinerU-Skill, Aidenwu0209/PaddleOCR-Skills | envoient les documents à un service distant |
| appeeky/aso-skills | compte obligatoire ; cite une règle d'Apple qui n'existe pas |
| K-Dense, `literature-review` | pousse vers des services payants |
| PyMuPDF | AGPL ou licence commerciale : pdfplumber suffit |
| headcount, opc, harness | bons repères, non retenus comme extensions : ils organisent eux aussi une équipe d'agents, ce qui ferait double emploi dans une même demande |
| EL4CTEO/fast-anything (`09f68256db18`) | cherche ce qui ralentit une commande et propose des changements sur une copie : sujet étroit, programme à installer, non essayé |
| html5-qrcode, @zxing/library ; expo-barcode-scanner | en maintenance pour les deux premiers, abandonné pour le troisième : `lire-des-codes` dit quoi prendre à la place |
| Karrio (`15f724fe5f19`) | dépôt archivé |
| Fleetbase (`d2f72dfd879b`) | AGPL-3.0 : un logiciel de livraison complet, à citer dans « Existe déjà » d'un plan, pas à copier |
| Documentation d'Odoo sur les codes-barres | CC BY-SA 4.0 : lue, rien n'en est repris |
| plhery/universal-parcel-scraper (`dad9632f3718`) | usage commercial interdit |
| Dicklesworthstone/mcp_agent_mail | sa licence exclut un usage par Anthropic |
| JuliusBrussee/caveman (`95227c7c981a`) | s'installe entre Claude et le réseau, envoie des statistiques par défaut |
| ZeeMaicee/project-blueprint (`4bf1d9929713`) | quatorze documents avant la première ligne de code |
| Trystan-SA/product-engineer-skills (`5e0534c97f29`) | mesure l'usage d'un produit : déjà couvert par nos méthodes de parcours et de mesure |

## 7. Erreurs trouvées dans les sources, non reprises

| Source | Erreur constatée |
|---|---|
| paperasse | rapprochement bancaire aux signes inversés ; export comptable écrit même quand une écriture est déséquilibrée ; code de réussite malgré des anomalies |
| Anthropic, `variance-analysis` | la décomposition d'un écart ne retombe pas sur le total : 400 au lieu de 360, recalculé sur un exemple |
| fastlane | sans option, vise la **production** de Google Play |
| pg-aiguide | range `now()` parmi les valeurs qui font réécrire toute la table ; la documentation de PostgreSQL ne vise que les fonctions volatiles, comme `clock_timestamp()` |
| chromary | présente l'algorithme APCA comme la méthode de WCAG 3, qui n'est pas adopté |
| app-store-preflight-skills | demande des captures pour un format d'iPhone qu'Apple réserve aux applications construites avec un SDK plus récent |
| churn-prevention (Haines) | une de ses références bloque la résiliation en ligne au-delà d'un montant : contraire à la règle française |

Répertoires de découverte : [VoltAgent/claude-code-skills](https://github.com/VoltAgent/claude-code-skills) (`0a51e4a4160c`), [github/awesome-copilot](https://github.com/github/awesome-copilot) (`72b50b3a8e37`), [openai/skills](https://github.com/openai/skills) (`49f948faa925`), recherche GitHub.

Les noms de produits et de marques appartiennent à leurs propriétaires. Fondateur n'est affilié à aucun d'eux.

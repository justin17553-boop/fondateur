# Index des modules

82 modules, un métier précis par fichier. Ouvre celui dont la situation correspond à la demande, un à trois en général. Les trois rôles : qui décide → qui exécute → qui contrôle. « PDG » : toi, la session principale.

## Organiser et suivre

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `chantier.md` | La demande touche plusieurs métiers ou dépasse une séance ; « par où on commence ? », « fais-moi le plan du projet » | coordinateur → coordinateur → verificateur |
| `writing-plans.md` | Quelqu'un d'autre fera le travail ou plusieurs morceaux doivent s'emboîter : « détaille le plan », « écris-moi les étapes » | coordinateur → coordinateur → relecteur |
| `executing-plans.md` | Un plan écrit existe et il faut l'avancer : « vas-y, suis le plan », « continue le plan », « on en était au lot 3 » | PDG → developpeur → verificateur |
| `dispatching-parallel-agents.md` | Plusieurs tâches semblent n'avoir aucun lien : « fais tout en même temps », « va plus vite », « occupe-toi des trois » | coordinateur → PDG → verificateur |
| `subagent-driven-development.md` | Un plan a des lots séparés dont une erreur coûterait cher : « mets quelqu'un sur chaque morceau », « fais relire au fur et à mesure » | PDG → developpeur → relecteur |
| `conseil.md` | Plusieurs façons de faire et il faut choisir : « tu ferais comment ? », deux maquettes, deux parcours | designer → designer → client-mystere |
| `handoff.md` | Le travail change de mains ou de session : « on reprend demain », « fais un point pour mon collègue », « note où on en est » | PDG → PDG → verificateur |
| `apprendre.md` | La personne demande de garder dans son projet la trace d'une erreur résolue : « note-le dans le projet », « que l'équipe ne refasse pas cette erreur » | PDG → PDG → verificateur |
| `find-skills.md` | La personne demande un skill ou une capacité de plus : « existe-t-il un skill pour… », « ajoute-toi la capacité de… » ; Fondateur cherche et présente, il n'installe rien | PDG → PDG → securite |
| `scanner-skills.md` | Installer un skill, un plug-in, un connecteur ou un script trouvé en ligne ; « je peux lui faire confiance ? » | securite → PDG → contre-verificateur |
| `questions-reponses.md` | Un produit est à créer et tout n'est pas dit : « je voudrais une application pour… », « pose-moi des questions », « aide-moi à préparer mon projet », « on commence par quoi ? » | chef-produit → chef-produit → PDG |
| `aiguiller.md` | Un message arrive pendant un travail (« j'ai oublié de dire », « et aussi », « en fait non »), plusieurs messages se sont accumulés, ou une demande contient plusieurs points | aiguilleur → PDG → verificateur |

## Design et interface

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `apple-design.md` | La demande dit « style Apple », « fluide » ou « comme sur iPhone », ou l'écran a un geste, une transition, une surface translucide | designer → developpeur → auditeur-telephone |
| `apple-visual-craft.md` | La demande dit « style Apple », « épuré », « haut de gamme » ou « trop générique », ou un écran manque de hiérarchie ou de finition | designer → developpeur → verificateur |
| `mobile-native.md` | Sur téléphone, « ça fait site web » : clavier, encoche, zoom des champs, barre du bas, survol collé, application web à installer | designer → developpeur → auditeur-telephone |
| `telephone-terrain.md` | Usage debout, dehors, d'une main, avec un mauvais réseau ; « sur téléphone c'est pénible » | auditeur-telephone → developpeur → client-mystere |
| `ux-accessibility-auditor.md` | Accessibilité, clavier, lecteur d'écran, malvoyants, ou site et application livrés au public | auditeur-telephone → developpeur → verificateur |
| `break-ui.md` | Un écran affiche des données et n'a été vu qu'avec de jolis exemples ; « est-ce que ça tient avec de vraies données ? » | casseur → developpeur → verificateur |
| `revue-affichage.md` | L'interface a changé d'aspect ou propose un thème sombre ; « vérifie que ça s'affiche bien partout » | testeur → developpeur → verificateur |
| `click-path-audit.md` | « le bouton ne fait rien », « ça affiche enregistré mais rien n'est enregistré », « il faut cliquer deux fois » | casseur → developpeur → verificateur |
| `writing-error-messages.md` | « les gens ne comprennent pas ce message », ou un écran, un formulaire, une connexion peut échouer devant quelqu'un | designer → developpeur → relecteur |
| `performance-budget-monitor.md` | « c'est lent », « ça rame », ou un poids ou un temps à ne pas dépasser, avant et après une modification | testeur → developpeur → verificateur |
| `signup.md` | La demande porte sur un formulaire d'inscription, une création de compte, la connexion avec Google ou des abandons | designer → developpeur → client-mystere |
| `onboarding.md` | Les inscrits ne reviennent pas, le premier écran est vide, ou il faut un accueil, une visite guidée ou un premier pas | designer → developpeur → client-mystere |
| `paywalls.md` | Il faut limiter une version gratuite, proposer de payer, gérer une fin d'essai ou ajouter un abonnement dans une application | designer → developpeur → client-mystere |
| `styles-a-comparer.md` | L'allure d'un produit neuf n'est pas décidée : « propose-moi des styles », « je veux voir à quoi ça ressemblerait », « rien ne me plaît là-dedans » | designer → designer → PDG |
| `fenetre-de-retouche.md` | Un site, une application ou une page vient d'être livré, ou la personne veut les retoucher elle-même : « je veux changer les textes moi-même », « mets mes photos », « une autre couleur », « ouvre la fenêtre » | developpeur → utilisateur → PDG |

## Code et API

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `api-and-interface-design.md` | Un contrat est à dessiner ou à changer : route d'API, webhook, fichier d'échange, composant partagé avec d'autres | developpeur → developpeur → gardien |
| `api-contract-validator.md` | On demande si une API est bien protégée et respecte son contrat, ou une API Express avec des comptes va être livrée | gardien → developpeur → verificateur |
| `change-impact.md` | On va changer ce que d'autres utilisent : fonction, champ, base, colonne de tableau, modèle de document, tarif | coordinateur → developpeur → testeur |
| `deprecation-and-migration.md` | L'ancien et le nouveau doivent vivre ensemble un moment : colonne renommée, version retirée, outil remplacé | coordinateur → developpeur → testeur |
| `diagnosing-bugs.md` | La cause d'un défaut n'est pas évidente : intermittent, lent, déjà corrigé sans succès, « ça marchait avant » | developpeur → developpeur → testeur |
| `diagnostic-avant-hypothese.md` | Quelque chose ne marche plus et plusieurs pièces se suivent, ou on s'apprête à corriger « au feeling » | developpeur → developpeur → testeur |
| `test-driven-development.md` | Une règle s'ajoute, ou un défaut se corrige pour de bon : « corrige-le une bonne fois », « ajoute cette règle » | developpeur → developpeur → testeur |
| `property-based-testing.md` | Un calcul, un tri, un import ou une conversion doit rester juste pour toutes les entrées, pas seulement pour deux exemples | testeur → testeur → casseur |
| `ecrire-des-tests-qui-tranchent.md` | Un test vient d'être écrit pour un défaut, ou « tous les tests passent » et le problème est toujours là | casseur → testeur → verificateur |
| `ai-regression-testing.md` | « ce bug est revenu », ou du code écrit ou corrigé par un agent part sans test écrit par quelqu'un d'autre | testeur → testeur → casseur |
| `comme-codex.md` | Une correction vient d'être faite ; « et ailleurs, on a le même problème ? » | casseur → developpeur → verificateur |
| `code-review-and-quality.md` | Un changement est à examiner : « relis ce code », « qu'est-ce qui a changé entre ces deux versions ? », « c'est propre ? » | relecteur → developpeur → verificateur |
| `requesting-code-review.md` | Un travail important se termine ou l'utilisateur dit « fais relire », « un deuxième avis », « c'est bon pour livrer ? » | PDG → relecteur → verificateur |
| `receiving-code-review.md` | Des remarques arrivent sur un travail : « voilà les retours », « corrige ce qu'ils ont signalé », « le client a des remarques » | developpeur → developpeur → relecteur |
| `observability-and-instrumentation.md` | « ça plante parfois et on ne sait pas pourquoi », ou un programme va tourner sans surveillance : service, tâche, envoi | developpeur → developpeur → gardien |
| `write-swift.md` | Du code Swift est à écrire, relire ou passer à Swift 6, l'écran se fige, ou le compilateur parle de Sendable ou de MainActor | developpeur → developpeur → relecteur |
| `stripe-best-practices.md` | **Seulement si l'utilisateur le demande.** Invocation manuelle : l'utilisateur nomme Stripe et demande cette aide ; un paiement dans le projet ne suffit pas | gardien → developpeur → verificateur |
| `upgrade-stripe.md` | **Seulement si l'utilisateur le demande.** Invocation manuelle : l'utilisateur nomme Stripe et demande d'étudier un changement de version ; étude seulement | gardien → developpeur → testeur |

## Projet de code

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `carte-du-projet.md` | On arrive dans un code inconnu ou oublié : « comment ça marche, tout ça ? », « où se trouve… ? », « je reprends l'application de quelqu'un », « fais-moi un schéma du projet » | developpeur → developpeur → relecteur |
| `demarrer-un-projet.md` | On part de zéro : « crée-moi un projet », « quelle technologie choisir ? », « prépare le dossier proprement » | developpeur → developpeur → testeur |
| `git-et-github.md` | On parle d'enregistrer, d'annuler ou de partager du code : « enregistre mon travail », « j'ai un conflit », « j'ai tout cassé, reviens en arrière », « prépare la demande de fusion », « sors une nouvelle version » | deployeur → developpeur → verificateur |
| `integration-continue.md` | Les vérifications doivent tourner sans y penser : « teste automatiquement à chaque modification », « mets en place GitHub Actions », « c'est rouge sur GitHub mais ça marche chez moi » | deployeur → developpeur → gardien |
| `base-de-donnees.md` | Des données doivent durer : « crée la base », « il me faut un nouveau champ », « la liste met dix secondes à s'ouvrir », « j'ai des doublons » | developpeur → developpeur → testeur |
| `ecritures-simultanees.md` | Un nombre limité se partage ou une action ne doit avoir lieu qu'une fois : stock, places, solde, paiement ; « deux clients ont eu la dernière place », « il a été débité deux fois » | developpeur → developpeur → casseur |
| `nettoyer-le-code.md` | Le code gêne ceux qui y travaillent : « c'est devenu un bazar », « enlève ce qui ne sert plus », « ce fichier fait 2 000 lignes », « simplifie sans rien casser » | developpeur → developpeur → testeur |
| `expliquer-le-code.md` | La personne veut comprendre du code ou progresser : « explique-moi ce que tu as fait », « c'est quoi cette fonction ? », « je débute », « apprends-moi » | redacteur → redacteur → relecteur |
| `application-ia.md` | Le produit doit comprendre ou écrire du texte à la place de quelqu'un : « ajoute un assistant à mon site », « un robot qui répond avec mes documents », « trie mes messages tout seul » | developpeur → developpeur → casseur |
| `plusieurs-entreprises.md` | Le même produit sert plusieurs clients séparés : « à vendre à des entreprises », « chaque client ne voit que ses données », « des références selon les entreprises » | developpeur → developpeur → gardien |
| `travailler-sans-reseau.md` | Le réseau manque là où l'on travaille : entrepôt, camion, chantier, sous-sol ; « ça a perdu ma saisie », « il faut que ça marche hors ligne » | developpeur → developpeur → casseur |
| `lire-des-codes.md` | Un produit lit ou imprime des codes : « scanner les colis », « code-barres », « QR », « douchette », « étiquette », inventaire, badge, billet | developpeur → developpeur → auditeur-telephone |

## Sécurité défensive

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `security-audit.md` | « fais un audit de sécurité », « qui a accès à quoi ? », avant d'ouvrir au public comptes, paiements ou données | securite → developpeur → contre-verificateur |
| `insecure-defaults.md` | « que se passe-t-il s'il manque un réglage ? », avant de mettre en service un projet avec clés, comptes ou options | securite → developpeur → contre-verificateur |
| `differential-review.md` | « cette modification casse-t-elle une protection ? », avant d'accepter un changement qui touche accès, argent ou données | securite → developpeur → contre-verificateur |
| `supply-chain-risk-auditor.md` | « mes dépendances sont-elles à jour et sûres ? », avant une livraison ou l'ajout d'un paquet, ou après une alerte | securite → developpeur → contre-verificateur |

## Vérifier et livrer

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `controle.md` | Un site ou une application est prêt et doit être parcouru « comme un vrai client » avant d'être montré | client-mystere → developpeur → verificateur |
| `verification-before-completion.md` | Le bilan va dire « c'est fait » ou « ça marche », ou l'utilisateur demande « tu es sûr ? », « tu as vraiment testé ? » | PDG → PDG → verificateur |
| `verifier-le-livrable.md` | Un travail est annoncé fini et va être remis, quel que soit son genre | verificateur → PDG → verificateur |
| `publication.md` | « on peut publier ? », « mets-le en ligne », « prépare la sortie », ou un livrable va devenir visible par d'autres | deployeur → deployeur → gardien |

## Clients, vente et visibilité

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `product-marketing.md` | La demande porte sur le public visé, la différence ou la présentation de l'offre, ou un premier texte commercial arrive | chef-produit → redacteur → relecteur |
| `customer-research.md` | La demande porte sur ce que veulent les clients, des avis à analyser, des entretiens à préparer ou un client type | analyste → analyste → verificateur |
| `pricing.md` | La demande porte sur un prix à fixer ou à changer, des formules, un abonnement, un essai gratuit ou une page de tarifs | analyste → redacteur → verificateur |
| `copywriting.md` | « écris le texte de mon site », « trouve-moi un titre », « présente mon activité », « ma page ne donne pas envie » | redacteur → redacteur → relecteur |
| `copy-editing.md` | « relis mon texte », « corrige les fautes », « est-ce que c'est clair ? », « c'est trop long », page à mettre à jour | relecteur → redacteur → verificateur |
| `seo-audit.md` | « mon site n'apparaît pas dans Google », « mes visites ont chuté », pages non indexées, site à contrôler avant sa sortie | analyste → developpeur → verificateur |
| `schema.md` | « mon prix ou mes horaires dans Google », données structurées, erreur de balisage signalée, site à mettre en ligne | redacteur → developpeur → verificateur |
| `programmatic-seo.md` | « une page par ville », « une page par métier », des centaines de pages à partir d'un tableau, une série qui stagne | redacteur → developpeur → verificateur |
| `directory-submissions.md` | « inscris-moi dans des annuaires », « remplis ma fiche Google », fiche d'application à écrire, offre d'annuaire payante reçue | redacteur → redacteur → relecteur |
| `lead-magnets.md` | « je veux récupérer des e-mails », « quoi offrir en échange d'une adresse ? », guide, liste ou quiz à télécharger | redacteur → developpeur → juriste |
| `sales-enablement.md` | « que répondre à "c'est trop cher" ? », « fais-moi un argumentaire », « compare-nous à ce concurrent », devis perdus | prospecteur → redacteur → relecteur |
| `prospecting.md` | « trouve-moi des clients », « qui démarcher en premier ? », « qualifie cette liste », recherche d'un signal d'achat | prospecteur → prospecteur → juriste |
| `cold-email.md` | Un premier message, une relance ou un objet à écrire ou à relire ; « pourquoi personne ne répond ? » | prospecteur → prospecteur → juriste |
| `churn-prevention.md` | La demande porte sur des résiliations, un bouton Résilier, une carte refusée, un impayé, une pause ou l'état d'un compte | analyste → redacteur → verificateur |
| `analytics.md` | La demande porte sur des statistiques, la provenance des clients, ce qu'il faut suivre ou un chiffre dont on doute | analyste → developpeur → verificateur |

## Financement

| Fichier | Ouvre-le quand | Équipe |
|---|---|---|
| `aides-publiques-entreprise.md` | « quelles aides pour mon projet ? », « on m'a parlé d'une subvention », prêt d'honneur, crédit d'impôt, aide à l'embauche | analyste → redacteur → comptable |
| `levee-de-fonds.md` | « je veux lever des fonds », « combien demander ? », « quelle part je cède ? », présentation pour des investisseurs, lettre d'intention reçue | analyste → redacteur → comptable |

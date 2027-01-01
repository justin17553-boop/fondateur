# questions-reponses : demander juste ce qu'il faut, montrer, puis construire sans revenir

**Ouvre ce module quand** on veut créer un produit sans en avoir dit assez : « je voudrais une application pour gérer des colis », « fais-moi un site », « pose-moi des questions », « on commence par quoi ? ».
**Entrées** : la demande, ce que contient le dossier. **Livrable** : `PLAN.md`, une page écrite pour la personne, puis une première version qu'elle essaie.
**Équipe** : le PDG questionne, la personne décide ; trois `designer` dessinent les styles, `chef-produit` écrit le plan ; puis l'équipe du travail.

**Deux rendez-vous, pas un de plus** : quelques questions la première minute, puis les styles, un seul choix qui vaut accord. Ensuite, rien avant d'avoir quelque chose à ouvrir.

## 1. Faut-il questionner ?

| La demande | Conduite |
|---|---|
| un produit à créer, dont le métier, les personnes ou le but manquent | les questions du §2, avant tout agent et toute autre lecture |
| un produit à créer, déjà bien décrit, ou un dossier qui répond | redis en une phrase ce que tu as compris, passe au §3, ligne « les designs » |
| une petite chose dont les choix se devinent : compteur, page seule, tableau, affiche, script, correction | aucune question : fais, puis dis ce que tu as choisi |
| « choisis tout », « fais au mieux », « fais simple », « vas-y », « vite », ou personne ne peut répondre (script, tâche planifiée, mission d'un autre agent) | aucune question, ni maintenant ni plus tard : annonce tes gros choix en une phrase et construis tout ce qui est demandé |

« Vas-y » ne vaut jamais accord pour payer, publier, envoyer, supprimer ni ouvrir des données. Pas d'outil de questions ne veut pas dire personne : dans le doute, demande.

## 2. La première minute : cinq questions au plus, en deux petites cartes

Regarde en une commande ce que contient le dossier, puis demande. **Une question ne se pose que si deux réponses donneraient deux produits différents**, et jamais si la demande, le dossier ou une recherche y répond.

**Carte 1, ce dont tout dépend :**

1. **De quoi on parle** : trois ou quatre situations qui donneraient des produits différents, avec les mots du métier. « Des colis qu'on garde », « qu'on livre », « qu'on expédie ». Dis « on » : l'activité n'est pas forcément la sienne.
2. **Pour qui** : son entreprise, à vendre à des entreprises, les deux. De là viennent les comptes et la séparation des données, très chers à ajouter après coup.

**Carte 2, aussitôt après, écrite avec ce qu'elle vient de répondre :**

3. **Ce qui coince** : « La dernière fois qu'un colis t'a fait perdre du temps, c'était quoi ? » Un moment vécu, pas un avis. Chaque choix dit le premier écran qu'il donnera.
4. **Ce qui est vrai chez elle**, plusieurs réponses possibles : les faits chers à découvrir tard. Plus de 50 par jour, on est plusieurs, le réseau coupe, un lecteur ou un logiciel déjà là. Elle vend sans avoir l'activité : « Tu connais une entreprise qui l'essaierait ? »
5. **Par quoi commencer** : les designs (trois styles à essayer), le code (une version simple qui marche), juste le plan.

Le métier est déjà dit : une seule carte, avec ce qui manque. Pour un site : ce que le visiteur doit faire, et ce qui existe déjà (textes, photos, logo, prix).

Ne demande ni technologie, ni appareil, ni budget, ni date, ni couleurs : tu choisis, ou tu montres.

**La forme**

- **Avec l'outil de questions de la session** (`AskUserQuestion` ou équivalent) : une ligne au-dessus de la première carte, « Quelques questions en deux fois, et l'équipe s'y met. Écris « vas-y » et je choisis tout. » Deux à quatre choix, de 34 signes au plus ; titres de 12 au plus (« Ça coince »). Il ajoute la réponse libre.
- **Sans lui** : les mêmes questions, numérotées, choix en lettres, puis « Réponds « 1A 2C », avec tes mots, ou « vas-y » et je choisis. » Une carte par message, et arrête-toi là : la question termine ton tour.
- Une seule chose par question. Chaque choix se comprend seul et dit ce qu'il change pour elle, sans mot technique.
- **Un conseil sur une décision, jamais sur un fait.** « Les designs (conseillé) », oui ; « pour mon entreprise (conseillé) », non : on suit un conseil même quand il est faux.
- **Carte fermée ou réponse vide : ni un choix, ni un oui.** Dis que rien n'est lancé, et comment reprendre : « avec tes mots, ou « vas-y » ».

## 3. Répondre, noter, lancer en parallèle

**Dès sa dernière réponse, ta première phrase s'écrit au-dessus de ton premier appel d'outil, avant tout fichier et tout agent** : elle regarde l'écran. « Compris : des colis gardés à trois, du temps perdu à retrouver le bon ; le premier écran dira où il est. »

Puis écris `PLAN.md`, avec ses réponses dans ses mots. Une réponse manque, ou elle dit « choisis pour moi » : prends ton choix, note-le « par moi », sans redemander ; styles et plan se montrent quand même. Un `PLAN.md` ou un `plan.md` existe déjà : complète-le, ne l'écrase pas. Lance ensuite, en arrière-plan et ensemble :

| Elle commence par | Ce qui part |
|---|---|
| les designs, ou te laisse choisir l'ordre | trois `designer` avec `modules/styles-a-comparer.md`, et `chef-produit` sur le plan. Missions courtes : ils lisent les fichiers |
| le code | `chef-produit` sur le plan ; dès qu'il est là, montre-le et lance la première version sans attendre ni rien télécharger, dans le style naturel du métier. Les styles viennent quand elle marche |
| juste le plan | `chef-produit` seul, puis relis-le contre ses réponses et livre |

Sans agents, fais-le toi-même, le plan d'abord.

**Pendant l'attente, un seul message : le plan, dès qu'il est écrit**, en six lignes et **120 mots au plus** : la première version, la suite, coût et téléchargements (« rien » se dit aussi), ce qui existe déjà, ce que tu supposes de cher à changer, « rien à décider maintenant ». Un agent qui rend, sauf l'aiguilleur, ne s'annonce pas : contrôle son travail, puis une courte ligne, « 2 styles prêts sur 3. » ou « J'en retouche un. »

## 4. `PLAN.md` : une page qu'elle comprend, 4 500 signes au plus

```markdown
# <le produit, avec ses mots>
En une phrase : pour qui, quel problème, quel geste.
**Où on en est** (<date, heure>) : … **J'attends de toi** : …
## Décidé
- Par toi : …
- Par moi, à changer si tu veux : … (pourquoi)
## La première version
Ce qu'on pourra y faire, du début à la fin, en trois à six lignes.
C'est la bonne si : <une mesure qu'elle joue seule en cinq minutes, exemples déjà chargés : dix colis retrouvés en deux minutes>.
## Plus tard
- … (pourquoi pas maintenant)
## Existe déjà
- <service ou logiciel proche> : ce qu'il fait, et pourquoi construire quand même.
## Les étapes
1. **Les écrans** : tu choisis un style. En cours.
2. **…** : ce que tu pourras ouvrir. Pour vérifier : le geste à faire. À faire.
## Vrai, simulé, absent
- Vrai : … Simulé : … Absent : …
## Ce que ça coûtera
- <compte, hébergement, service payant> : prix lu le <date>, <lien>.
## Ce qui sera téléchargé
- <paquet ou outil, version> : à quoi ça sert, d'où ça vient.
## Il me manque
- <quoi> : où le trouver, ce que ça bloque, ce que j'utilise en attendant.
```

**La première version est petite et vraie** : un seul parcours, entier, celui de « ce qui coince », **où elle saisit ses vraies données** (un bouton charge des exemples, puis les retire), sur un seul appareil, sans compte ni serveur quand il s'en passe. Elle s'ouvre d'un geste. Comptes, partage, vente et mise en ligne viennent après.

« Existe déjà » : un ou deux noms, leur source, ou « rien trouvé ». L'un suffit : dis-le avant de construire. Trois à six étapes, chacune avec quelque chose à ouvrir. Ni date promise, ni mot de développeur, ni mot de passe. Relis le plan contre chaque réponse : ce qu'elle n'a pas dit est « par moi ».

## 5. Le choix : une seule question

**Les images d'abord, puis une carte qui se suffit** : où essayer les styles, ce que chacun montre et fait perdre, ton conseil (`modules/styles-a-comparer.md` §5). Au-dessus, une phrase courte : ton conseil et sa raison.

La question : **« Lequel on construit ? »**, A, B, C, « Pas encore ». Rien d'autre, sauf un choix coûteux révélé par le plan et que rien ne tranche. Une lettre, un mélange ou « oui, mais… » vaut accord pour cette première version et les téléchargements nommés, pas pour payer. Redis son choix en une phrase, note-le et pars, même contre ton avis.

## 6. Construire sans redemander

- Tire `.fondateur/00-cadrage.md` du plan, critères compris.
- **Première version** : `developpeur`, avec `modules/mobile-native.md`, puis `verificateur` et `auditeur-telephone` ensemble. Les autres rôles entrent plus tard. Prépare la suite sans la construire : chaque ligne porte son entreprise si c'est à vendre.
- **Elle l'essaie dès que la première version s'ouvre**, construite par le développeur ou par toi. Regarde une capture, puis, dans un même message, lance les contrôleurs et dis-lui quoi ouvrir (envoie la page si un outil le permet), quels gestes faire et la mesure du plan.
- **Une seule passe de correction.** Les contrôleurs te rendent leurs constats, sans écrire au développeur. Il corrige en une fois ce qui est grave, se voit ou gêne les gestes ; on ne rejoue que cela. Une saisie perdue se dit aussitôt. Le reste attend l'étape suivante : une `decision`, une ligne du plan.
- `PLAN.md` est à jour avant chaque message. Un message arrive en route : `modules/aiguiller.md`.
- **À la livraison** : ouvre la fenêtre de retouche (`fenetre-de-retouche.md`), puis dis ce qui marche pour de vrai, ce qui n'y est pas encore, ce qui n'a pas été essayé, ce que tu as choisi à sa place. Puis la suite, en lettres, avec ton conseil. « Fais tout » : enchaîne.
- Tu ne t'arrêtes que pour payer, publier, envoyer, supprimer, télécharger hors plan, toucher à de vraies données, ou si le plan est faux.
- « Reprends » : relis `PLAN.md`, remontre ce qui attendait sa réponse, mêmes choix, sans refaire ce qui existe.

## Contrôle

- Deux rendez-vous au plus, aucun après « vas-y » ; rien demandé qui était déjà écrit.
- Une phrase a suivi ses réponses ; la carte des styles se suffisait.
- Chaque réponse se retrouve dans `PLAN.md`, sans être adoucie : nombres, refus et « jamais » compris.
- Rien de construit qu'elle n'ait vu avant, sauf si elle t'a laissé choisir.

*Écrit pour Fondateur. Règles reformulées de superpowers, spec-kit, get-shit-done, gstack, skills (Matt Pocock), proto-kit, human-in-the-loop (MIT) et impeccable (Apache-2.0), voir `THIRD_PARTY_NOTICES.md`.*

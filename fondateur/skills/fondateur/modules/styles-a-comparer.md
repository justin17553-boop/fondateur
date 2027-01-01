# styles-a-comparer : montrer trois vraies directions avant de construire

**Ouvre ce module quand** l'allure d'un produit n'est pas décidée : au départ d'une application, d'un site ou d'une boutique, « propose-moi des styles », « je veux voir à quoi ça ressemblerait », « rien ne me plaît là-dedans ».
**Entrées** : ce que fait le produit, qui s'en sert, où et sur quoi, ce qui coince, ce qui est imposé (palette, logo, « style Apple »). **Livrable** : `maquettes/a.html`, `b.html`, `c.html`, réunis dans `maquettes/comparer.html`, et `maquettes/apercu.png`.
**Équipe** : trois `designer` en même temps, un par style → le PDG contrôle et présente → la personne choisit.

Personne ne choisit bien un style sur une description. On montre les vrais écrans du produit, avec les mêmes contenus, et la personne les essaie.

## 1. Écrire la consigne commune

Écris `maquettes/consigne.md` avant de lancer qui que ce soit : sans elle, chaque designer invente son produit et la comparaison ne vaut rien.

- **Le produit** en une phrase, la personne, l'endroit, l'appareil, et **ce qui coince** aujourd'hui : c'est cela que le premier écran règle.
- **Deux écrans**, les mêmes pour les trois : celui du moment qui coince, jusqu'au bout du geste principal, et celui du geste qui coûte chaque jour (saisir, ranger, noter). Sans le second, le premier reste vide, et personne ne voit ce que le produit demandera.
- **Le contenu exact** : six à huit lignes fictives et crédibles, dont un nom très long, un cas en retard ou en erreur, et ce qu'on voit quand il n'y a rien. Les quantités sont les vraies : 5 colis ou 500 ne font pas le même écran.
- **Ce qui est imposé**, mot pour mot, et ce qui est exclu.
- **Les trois directions** (§2), une par lettre. Chaque designer lit les trois : il sait ce qu'il doit éviter de refaire.

## 2. Trois idées, pas trois couleurs

Décide avant de dessiner. D'abord ce qui passe en premier, qui donne trois façons de travailler pour **ce** produit :

| Angle | Ce qui passe en premier | Pour des colis, l'écran s'ouvre sur |
|---|---|---|
| le geste | une seule action, énorme, faite d'une main | le bouton « Scanner » et rien d'autre |
| la vue d'ensemble | tout l'état d'un coup d'œil | le plan des étagères et ce qu'elles contiennent |
| le fil | le temps : ce qui vient d'arriver, ce qui presse | la journée, du plus urgent au plus calme |
| la question | un champ d'où tout part | « Quel nom ? », avec la réponse sous les doigts |
| le repère | un signe que l'objet porte sur lui | « 47 », en énorme, à écrire sur le carton |
| l'accompagnement | une étape à la fois, impossible de se tromper | « 1. Scannez  2. Rangez  3. C'est fait » |

Puis l'allure, écrite noir sur blanc pour chaque lettre : le fond (clair, sombre, coloré), le caractère des lettres (neutre, massif, élégant), la densité, la couleur qui signe. **Deux styles partagent au plus un de ces traits.** Résume chacun ainsi : « en arrivant on voit…, pour agir on… ». Deux phrases interchangeables, et il n'y a qu'un style : remplace-le avant de lancer. Au premier écran, un style ne montre que son idée : titre, champ de recherche et liste se ressemblent quelle que soit la couleur.

- L'un des trois est **le familier, très bien fait** : ce que ses utilisateurs connaissent déjà de leur téléphone. Les deux autres prennent un parti.
- Les trois doivent pouvoir gagner ; pas de style sacrifié pour faire briller un autre.
- Une contrainte imposée (« style Apple ») vaut pour les trois : elle resserre l'allure, l'angle reste différent.
- Tire l'allure des objets du métier : étiquette, tampon, étagère, ticket. Évite ce qui fait « fait par une IA » : crème et terre cuite, noir à lueur vive, dégradé violet, cartes arrondies toutes pareilles, petites capitales partout.

## 3. Lancer les trois designers

Dans un même message, en arrière-plan. **Mission courte** : la consigne, une lettre, ce module à lire (§2 et §3), un seul livrable, **pas de note de lot**. N'y recopie ni ces règles ni les réponses : il les lit, et la personne attend. Les règles :

- **Un seul fichier** `maquettes/<lettre>.html` : HTML, CSS et un peu de JavaScript, sans ressource extérieure ni stockage du navigateur. Polices du système.
- **Les deux écrans répondent** : on passe de l'un à l'autre, le geste principal se joue avec les données de la consigne. Le reste peut être muet, mais rien ne ment : pas de faux envoi, aucun chiffre inventé en plus.
- **Le geste principal est balisé, le contrôle le jouera tout seul** : `data-geste="1"`, `"2"`… sur chaque bouton ou champ à toucher, dans l'ordre, y compris sur ceux que le programme crée ; `data-saisie="Martin"` sur un champ ; `data-geste="fin"` sur ce qui n'apparaît que si c'est réussi. Une étape invisible à une taille d'écran est sautée.
- **Pensé à 390 px, tenu à 1280 px** avec une vraie mise en page d'ordinateur, pas un téléphone étiré.
- `<title>` : le nom du style, un à trois mots qu'un ami emploierait. `<meta name="description">` : ce qu'on voit, puis ce qu'on y perd, en deux phrases courtes sans mot de graphiste.
- **Le produit partira de ce fichier.** Couleurs, tailles et espacements en variables CSS en haut ; données fictives dans un seul tableau ; une fonction `afficher()` qui redessine tout à partir de lui.
- Contrastes, focus visible, cibles de 44 px : comme pour le produit.
- Une maquette, pas le produit : 20 000 caractères environ, écrits d'un trait, une relecture aux corrections groupées dans un seul message, puis la réponse. Au-delà, la personne attend pour rien : le contrôle qui suit trouvera le reste.

Pendant qu'ils dessinent, fais avancer ce qui n'en dépend pas : le plan. **Contrôle les trois en une fois (§4), au retour du dernier designer** : plus tôt, la commande ouvre aussi celle qui s'écrit encore, et y voit de faux défauts. Il échoue, tarde de plus d'une minute, ou la personne s'impatiente : copie les deux prêtes dans un dossier à part, contrôle-les, montre-les, et dis que la dernière suit.

## 4. Contrôler avant de montrer

```bash
python3 <dossier Fondateur>/scripts/comparer.py maquettes --essayer
```

Cette seule commande (avec `--inconnu` dans un dossier reçu) écrit la page de comparaison, contrôle les trois maquettes à la fois, y joue le geste principal au doigt et à la souris, et range les captures. **N'écris pas d'autre essai, la personne attend.** Ouvre `.fondateur/preuves/maquettes/maquettes.png` et regarde : les trois premiers écrans sans leurs couleurs, puis chacun avant et après le geste.

Fais corriger par son auteur ce qui se voit : les lignes « DÉFAUT », un texte faux ou coupé. Les lignes « plus tard » vont dans le brief de construction. Deux styles se ressemblent sans leurs couleurs : un seul est à refaire, avec ce qu'il lui est interdit de reprendre. Un style a échoué : dis-le, ne l'efface pas en silence. « NON EXÉCUTÉ » : relis le code des maquettes, et dis qu'aucune n'a été essayée.

## 5. Présenter et faire choisir

**D'abord les images, devant ses yeux.** Envoie `maquettes/apercu.png`, les trois côte à côte, et la page de comparaison avec l'outil d'envoi de fichiers de la session, s'il existe : sur un téléphone, un chemin de fichier ne s'ouvre pas. Sinon, donne leurs chemins.

**Elle ne peut pas les ouvrir** (téléphone, pas d'ordinateur sous la main) : ne la laisse pas bloquée. Propose de construire dès maintenant ce que le style ne change pas (données, règles, essais), et garde les écrans pour quand elle aura vu les images.

**Puis une seule question, et elle se suffit.** Un texte suivi d'un outil peut s'afficher résumé : ce qui sert à choisir s'écrit donc dans la carte elle-même. La question dit où les essayer et quel geste y faire ; chaque choix dit ce qu'on voit, comment on fait et ce qu'on y perd :

> **Lequel on construit ? Essaie-les dans maquettes/comparer.html : range un colis, puis cherche « Martin ».**
> - **A, Quel nom ?** Clair. Trois lettres, et la case s'affiche. Une étagère à choisir à chaque arrivée.
> - **B, La réserve.** Sombre. Tes étagères dessinées, la bonne case s'allume. À redessiner si tu bouges un meuble.
> - **C, Le vestiaire (conseillé).** Vert. Tu écris « 47 » sur le carton et tu poses à la suite. Un feutre sous la main.
> - **Pas encore.** Rien ne se construit. Dis ce qui te gêne.

Au-dessus, une phrase courte : ton conseil, avec une raison tirée de ses réponses. « Je prendrais C : plus d'étagère à choisir pour chacun des 80 colis. »

| Réponse | Suite |
|---|---|
| une lettre | elle a dit oui : construis |
| « A avec les couleurs de C » | construis : les couleurs sont des variables |
| « le haut de B dans A » | le designer de A le redessine, tu le montres ; le code du cœur avance pendant ce temps |
| « pas encore », rien ne plaît | rien ne se construit. Demande ce qui gêne le plus, ce qu'on voit ou la façon de faire, et redessine **une** direction. Pas de troisième dessin : sur la deuxième carte, « La plus proche, à ajuster ensuite » remplace « Pas encore », et rien ne part sans sa réponse |

## 6. Construire avec le style choisi

**Première version, un ou deux écrans** : donne à `developpeur` la maquette choisie et le plan, sans attendre de brief. **Au-delà**, `designer` en tire le brief (`.fondateur/01-brief.md`, `references/web.md` §2). **Dans les deux cas, `developpeur` copie le fichier de la maquette et continue dedans** : même page, mêmes styles, mêmes gestes, c'est ce que la personne a choisi, et tout réécrire la ferait attendre deux fois plus. Il remplace les données fictives par de vraies, gardées (`mobile-native.md` §4), retire `data-geste` et `data-saisie`, reprend ce qui n'est pas solide, puis ajoute ce qu'elle ne montre pas : écran vide, attente, erreur, réseau coupé. Les autres maquettes restent dans `maquettes/`, qui ne part pas en ligne.

## Contrôle

- Les trois maquettes montrent les mêmes écrans et les mêmes données.
- Couleurs cachées, les trois premiers écrans n'ont pas la même structure ; noms cachés, on les reconnaît en vignette.
- `comparer.py --essayer` joue le geste jusqu'à la fin dans chacune, à 390 et à 1280 px, sans défaut visible laissé.
- La page de comparaison s'ouvre sans réseau.
- La carte dit où essayer, nomme un style conseillé, et dit pour chacun ce qu'il fait perdre.

*Méthode écrite pour Fondateur, avec sa page de comparaison. Quelques règles reformulées d'`impeccable` (pbakaus, Apache-2.0), de `gstack` (Garry Tan, MIT), d'`oil-ui` (oil-oil, MIT), de `tenfold` (adrianpartain59, MIT) et de `skills` (Matt Pocock, MIT), voir `THIRD_PARTY_NOTICES.md`.*

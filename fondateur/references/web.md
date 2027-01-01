# Sites et interfaces

Chaîne : direction visuelle → brief → développement → contrôle → vérification indépendante. Site ou application à créer : `modules/questions-reponses.md` d'abord, puis trois maquettes au choix de la personne (`modules/styles-a-comparer.md`) ; le brief part de celle qu'elle retient.

**Avant de continuer :** relis la liste des skills de la session. Si `frontend-design` y figure, même sous un préfixe (`frontend-design:frontend-design`), charge-le maintenant avec l'outil Skill. Fais de même avant le contrôle pour `web-design-guidelines` ou `webapp-testing`. En équipe, donne leur chemin au rôle qui s'en sert (`relais.md`). Les règles de cette page priment.

## 1. Direction visuelle

Pars du sujet : à qui s'adresse la page, quelle action elle doit provoquer, quel objet, geste ou matière appartient à ce monde. Le sujet n'est pas donné, et la personne t'a laissé choisir ou ne peut pas répondre : prends-en un plausible et fictif, signale-le, et rends-le facile à remplacer.

**« Style Apple », « style X » : une inspiration, pas une copie.** Traduis la référence en principes, puis construis une identité propre.

| Principe à reprendre | Traduction concrète |
|---|---|
| Sobriété | Une idée par écran, peu de couleurs, beaucoup d'espace |
| Hiérarchie | Un titre très grand et court, un texte secondaire nettement plus calme |
| Produit au centre | Un visuel principal soigné, dessiné ou photographié pour ce sujet, visible dès le premier écran |
| Soin des interactions | États visibles, transitions courtes qui expliquent un changement |

Ne reprends pas : logo, nom, slogans, photos, icônes, mise en page reconnaissable, polices réservées à une marque. San Francisco n'est pas une police web libre : utilise une pile système ou une police dont la licence est vérifiée.

**Test d'originalité**, avant de montrer un style ; choisi par la personne, il ne change plus sans elle. Relis ton plan : conviendrait-il tel quel à n'importe quel autre produit, ou a-t-il l'allure que les IA donnent à tout (crème, empattements et terre cuite ; noir à lueur vive ; dégradé violet) ? Si oui, change au moins le visuel principal et un choix de couleur ou de typographie, en les tirant du sujet. Mets l'audace à un seul endroit et garde le reste calme.

**Visuel principal.** Par défaut, dessine-le en SVG ou en CSS : net, léger, original, prêt en une passe. Pas de rendu 3D calculé, de vidéo ni de série d'images générées sans demande explicite.

## 2. Brief transmissible

Pour un nouveau site, écris-le dans `.fondateur/01-brief.md` avant de coder, sauf pour une première version d'un ou deux écrans (`modules/styles-a-comparer.md` §6) ; si la personne a voulu le code d'abord, réduis-le à la structure, aux composants et aux états, couleurs et tailles en variables. Un style a été choisi parmi des maquettes (`modules/styles-a-comparer.md`) : le brief en part, ne réinvente pas l'allure, et dit au développeur de copier son fichier et de continuer dedans. Une page suffit si tu réalises toi-même. Le développeur doit pouvoir construire sans te reposer de question.

- **Sujet, public, action principale.**
- **Idée visuelle** en deux phrases, tirée des objets du métier, et ce qui a été écarté : styles refusés par la personne, et allures toutes faites.
- **Jetons** : 4 à 6 couleurs avec leur rôle et leurs contrastes, échelle typographique, espacements, rayons.
- **Structure** : sections dans l'ordre, rôle de chacune, comportement à 390 px et à 1440 px.
- **Composants et états** : repos, survol, focus, actif, erreur, vide.
- **Mouvement** : quoi, pourquoi, durée, version `prefers-reduced-motion`.
- **Textes réels**, avec la typographie de la langue (en français : apostrophes courbes, espaces insécables), pas de faux latin. Une espace insécable interdit le retour à la ligne : après en avoir ajouté, remesure à 195 et 320 px. Aucun faux témoignage ni chiffre inventé présenté comme vrai.
- **Critères** constatables, numérotés `C1`, `C2`… à la suite du cadrage.

## 3. Développement

- Prends la pile du projet. Sans projet existant et pour une page simple : HTML, CSS et un peu de JavaScript, sans dépendance.
- Écris le HTML sémantique d'abord, puis le CSS à partir du petit écran, puis le JavaScript. Le contenu reste lisible sans JavaScript.
- Reporte les jetons du brief en variables CSS.
- Dimensionne les images, évite les ressources tierces inutiles, n'ajoute ni traceur ni police distante sans raison.
- Un formulaire sans serveur le dit. Il ne simule pas un envoi réussi.
- Une page qui garde des données sans serveur : IndexedDB, pas `localStorage` (`modules/mobile-native.md` §4, code à coller).
- Ce qui emmène ailleurs est un lien (`<a href>`), ce qui agit est un bouton. Un changement d'écran sans rechargement déplace le focus sur le nouveau titre.
- Tout effacement demande confirmation ou s'annule. La fenêtre de confirmation porte un nom.
- Dates, montants et numéros ne se coupent pas : `white-space: nowrap` sur la date ou le montant seul, pas sur toute la ligne, qui déborderait en texte agrandi. Jamais `overflow-wrap: anywhere` sur toute la page : il les coupe dans les tableaux.
- Textes d'un seul tenant dans le HTML, couleurs en variables, images en fichiers : la personne pourra tout changer elle-même (`modules/fenetre-de-retouche.md` §6).
- **Finitions, à relire avant de livrer** : lien « Aller au contenu » si l'en-tête a plusieurs liens ; `name` et `autocomplete` sur les champs, `spellcheck="false"` sur un nom, un code ou un courriel ; un état au survol ; `text-wrap: balance` sur les titres ; `theme-color` accordé au fond ; `translate="no"` sur le nom de la marque ; largeur et hauteur écrites sur les images ; au-delà d'une cinquantaine de lignes, un filtre ou des pages.

## 4. Accessibilité

Vise WCAG 2.2 AA. À vérifier à chaque fois : langue de la page, titre, un `h1` et une hiérarchie sans saut, textes alternatifs, noms des contrôles, contraste 4,5:1 (3:1 pour les grands textes et les contours utiles), navigation clavier complète avec focus visible, cible d'au moins 24 px, pas de perte à 320 px de large ni avec un zoom à 200 %, texte courant lisible sans zoomer, mouvement réductible, erreurs décrites en texte.

**Contraste trop faible** : garde la teinte de la marque et change seulement sa clarté (la valeur L en OKLCH), jusqu'au seuil plus une petite marge. Recalcule, note avant et après. Une ombre sous le texte n'est pas une correction, et une information portée par la seule couleur a besoin d'un mot ou d'un signe.

Un outil automatique ne détecte qu'une partie des défauts. Complète au clavier et à l'œil.

## 5. Contrôle

Avec Node et Playwright :

```bash
node <dossier Fondateur>/scripts/controle_web.mjs <page.html ou URL locale> --sortie <dossier de preuves>
```

Le script contrôle quatre largeurs, le zoom à 200 %, le débordement, les mots, dates et montants coupés, les erreurs console, la structure, les noms accessibles (fenêtres comprises), les contrastes (thème sombre compris), le focus clavier et le mouvement réduit. Il prend une capture par largeur et ajoute axe-core s'il est installé. Codes de retour : `0` sans défaut, `1` défauts trouvés, `3` contrôle **non exécuté**.

**Lis ses lignes `info`** : elles nomment ce qu'il n'a pas pu contrôler, par exemple un menu ou un dialogue fermé, un contenu arrivé tard, un texte dans un SVG. Ouvre ces éléments et juge-les. Peuvent aussi lui échapper : un contenu qui apparaît plus de deux secondes après le chargement, une animation calculée image par image par un script, une parallaxe, l'intérieur d'un composant à *shadow DOM*. La touche Tab n'est essayée qu'à la dernière largeur ; ailleurs, seuls les contrôles propres à cette largeur reçoivent le focus.

Ensuite **regarde les captures** : le script ne juge ni la hiérarchie, ni l'équilibre, ni un visuel raté. Joue aussi le parcours principal : menu, formulaire, bouton d'action.

Sans Playwright : utilise le navigateur de l'hôte s'il existe. Sinon, relis le code contre la liste ci-dessus et écris « rendu navigateur non vérifié ».

## 6. Vérification indépendante

Pour un nouveau site ou une refonte, lance le vérificateur sur la version finale, avec les critères du brief, l'empreinte (`relais.md`) et `modules/ux-accessibility-auditor.md` : il ouvre les fenêtres, joue le parcours au clavier et provoque les erreurs. Une application pour le public a son `auditeur-telephone`. Enregistre son rapport dans `.fondateur/03-verification.md`. Corrige ce qui gêne l'usage et ce qui se voit en ouvrant la page, relance-le, puis livre en listant les défauts mineurs restants. Sans agent disponible : auto-contrôle, nommé ainsi.

## Livraison

**Ouvre la fenêtre de retouche** si la personne est là, donc jamais dans une session automatique (`modules/fenetre-de-retouche.md`) : elle y change elle-même textes, photos et couleurs. Puis : fichier ou commande pour ouvrir le site, largeurs réellement contrôlées, défauts corrigés, ce qui est fictif et reste à remplacer. Pour une mise en ligne, exclus `.fondateur/`, `maquettes/` et `PLAN.md`.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `styles-a-comparer.md` | l'allure n'est pas décidée : trois maquettes à essayer |
| `fenetre-de-retouche.md` | un écran est livré, ou « je veux changer les textes, les photos, les couleurs moi-même » |
| `apple-design.md` | « style Apple », gestes, transitions, surfaces translucides, « comme sur iPhone » |
| `apple-visual-craft.md` | « style Apple », « épuré », « haut de gamme », « trop générique » : hiérarchie et finition |
| `mobile-native.md` | sur téléphone, « ça fait site web » : clavier, encoche, barre du bas, installation |
| `break-ui.md` | l'écran affiche des données variables : noms longs, listes vides, gros nombres |
| `ux-accessibility-auditor.md` | accessibilité, clavier, lecteur d'écran, site public |
| `telephone-terrain.md` | usage dehors, debout, d'une main, réseau faible |
| `revue-affichage.md` | l'aspect a changé, thèmes clair et sombre |
| `performance-budget-monitor.md` | « c'est lent », poids ou temps à ne pas dépasser |
| `click-path-audit.md` | un bouton ne fait rien, un état se perd |
| `writing-error-messages.md` | messages d'erreur, états vides, confirmations |
| `conseil.md` | deux maquettes ou deux parcours d'un produit existant à départager |
| `controle.md` | parcours comme un vrai client, avant de montrer |

*Certains principes des sections 1 et 2 sont adaptés de frontend-design (Anthropic, Apache-2.0), les finitions de la section 3 de web-interface-guidelines (Vercel, MIT), voir `THIRD_PARTY_NOTICES.md`.*

# apple-design : gestes, transitions et matériaux

**Ouvre ce module quand** la demande dit « style Apple », « fluide » ou « comme sur iPhone », ou quand l'écran contient un geste (glisser, balayer, tiroir), une transition ou une surface translucide.
**Entrées** : le sujet, le brief ou l'écran existant. **Livrable** : la rubrique « Mouvement et matériaux » du brief, avec des valeurs exactes, puis son code.
**Équipe** : `designer` décide, `developpeur` construit, `auditeur-telephone` éprouve.

Une interface paraît vivante quand le mouvement part de ce qui est affiché, garde la vitesse du doigt et peut être repris à tout instant. C'est ce comportement qu'on reprend d'Apple, jamais son logo, ses polices ni ses écrans. La mise en forme (hiérarchie, formes, ombres) est dans `modules/apple-visual-craft.md`.

## 1. Décider s'il faut animer

| Fréquence du geste | Décision |
|---|---|
| Cent fois par jour, ou au clavier | Aucune animation |
| Plusieurs fois par jour (survol, liste) | Presque imperceptible |
| De temps en temps (dialogue, tiroir, message) | Courte et nette |
| Rare (première visite, réussite) | Un moment soigné, un seul par page |

Nomme le but de chaque mouvement : accuser réception, montrer d'où vient un élément, signaler un changement d'état, expliquer. Pas de but, pas d'animation. Un texte ou une liste s'affichent tout de suite, sans fondu d'entrée.

## 2. Répondre tout de suite

- Le retour visuel vient **à l'appui**, pas au relâchement : `button:active { transform: scale(.97); transition: transform 100ms ease-out }`. Jamais `:active` seul : toute la page se réduirait avec le bouton.
- Pendant un glissement, l'élément suit le doigt au pixel près, depuis le point où il a été saisi (`setPointerCapture`, sans transition ni ressort). Garde les dernières positions pour connaître la vitesse au lâcher.
- L'action, elle, part au relâchement : sortir du bouton l'annule, y revenir la rétablit. Pour un glissement, attends une dizaine de pixels avant de choisir une direction ; revenir sur ses pas l'annule.
- Une transition ne bloque jamais la saisie. Chasse les délais artificiels.

## 3. Régler le mouvement

| Situation | Réglage |
|---|---|
| Appui sur un bouton | 100 à 160 ms |
| Infobulle, menu, liste déroulante | 125 à 250 ms, courbe `cubic-bezier(.23, 1, .32, 1)` |
| Dialogue, tiroir, panneau ouverts d'un clic | 200 à 500 ms, courbe `cubic-bezier(.32, .72, 0, 1)` ; ressort : amortissement 1,0, réponse 0,3 à 0,4 s, **sans rebond** |
| Élément lancé par un geste | ressort : amortissement 0,8, réponse 0,3 s ; le léger rebond se mérite par l'élan du geste |
| Sortie | par le même chemin que l'entrée, un peu plus vite |

**Traduis amortissement et réponse pour ta bibliothèque.** Motion : `{ type: 'spring', bounce: 0, duration: 0.4 }`, et `bounce: 0.2` après un geste ; son option `damping` est autre chose, `0.8` y ferait osciller l'écran plusieurs secondes. Sans bibliothèque, pour une masse de 1 : raideur = (2π ÷ réponse)², frottement = 4π × amortissement ÷ réponse.

- Anime `transform` et `opacity`, en les nommant. Jamais `transition: all`, jamais de départ à `scale(0)`, jamais `ease-in` : il retarde l'instant que l'œil attend.
- Un menu ou une bulle naît de l'élément qui l'ouvre (`transform-origin`). Un dialogue reste centré.
- Ce qui peut être relancé en cours de route utilise une transition CSS ou un ressort, pas des `@keyframes` : le mouvement repart de la position affichée, sans saut.
- Au lâcher, vise la butée la plus proche du point où l'élan mènerait, et transmets la vitesse au ressort :

```js
const elan = (v, d = 0.998) => (v / 1000) * d / (1 - d);           // v en px/s
const cible = plusProche(butees, position + elan(vitesse));
const elastique = (x, taille, c = 0.55) => x * taille * c / (taille + c * Math.abs(x)); // au-delà du bord : résiste, ne bloque pas
```

Un tiroir complet (focus, Échap, vitesse, butées) est long à réussir : prends le composant du projet, ou `<dialog>`, avant d'en écrire un.

## 4. Matériaux et profondeur

- La translucidité est réservée à ce qui **flotte au-dessus du contenu** : barre de navigation, panneau, feuille. Le contenu reste sur un fond uni. Jamais de verre sur du verre.
- Plus la surface est grande, plus le flou et l'ombre sont marqués. Une tâche bloquante assombrit le fond ; un panneau parallèle, non.
- Le filet sous une barre collante n'apparaît que lorsque du contenu passe dessous.
- Mesure le contraste du texte sur le pire fond possible, et prévois la version opaque :

```css
.barre { background: rgb(255 255 255 / .78); color: #111; backdrop-filter: blur(20px) saturate(180%); } /* clair ; le sombre demande sa propre paire */
@supports not (backdrop-filter: blur(1px)) { .barre { background: #fff; } }
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) { .barre { background: Canvas; color: CanvasText; backdrop-filter: none; border-bottom: 1px solid; } }
```

Safari, sur iPhone comme sur Mac, ne connaît pas `prefers-reduced-transparency` (données MDN, décembre 2026) : là, seul « Augmenter le contraste » donne la version opaque. Le texte doit donc rester lisible **avec** la translucidité, sur le pire fond.

## 5. Typographie

Pile système par défaut : `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`. Elle prend San Francisco sur un appareil Apple sans en distribuer le fichier. L'interlettrage dépend de la taille : `-0.02em` sur un très grand titre, `0` sur le texte, un peu positif sous 13 px. L'interligne fait l'inverse : 1,05 à 1,15 sur un titre, 1,5 sur le texte. Mesure en `rem`, pour suivre le réglage de l'utilisateur.

## 6. Préférences de l'utilisateur

- **Mouvement réduit** : remplace déplacements, ressorts et parallaxe par un fondu de 200 ms ou rien. Garde le retour d'état.
- **Survol** : seulement sous `@media (hover: hover) and (pointer: fine)`, sinon il reste collé après un toucher.
- **Vibration, son** : au même instant que l'image, pour un moment qui compte, jamais seuls porteurs du sens.

## Application iOS ou macOS

Prends les composants du système : ils apportent gestes, tailles de texte, clair et sombre. Sur iPhone et iPad : cibles de 44 × 44 pt, 17 pt pour le texte courant, jamais sous 11 pt. Sur Mac : 28 × 28 pt, 13 pt, jamais sous 10 pt. Couleurs sémantiques, retour par balayage conservé. Les règles d'Apple changent : pour un point précis, ouvre sa page officielle et cite-la, sinon écris « à confirmer ».

## Contrôle

- Chaque commande réagit dès l'appui, à la souris comme au doigt.
- Un panneau rouvert pendant sa fermeture repart de sa position, sans saut ni attente.
- Avec le mouvement réduit, plus rien ne se déplace et chaque état reste lisible.
- Le texte posé sur une surface translucide garde 4,5:1 sur le fond le plus défavorable.
- Aucun logo, nom, fichier de police ni écran reconnaissable d'Apple. Les icônes SF Symbols restent dans une application pour appareil Apple : jamais sur le web, ni dans une icône d'application ou un logo.
- Les gestes n'ont été essayés qu'en émulation : dis-le, le ressenti se juge sur un vrai téléphone.

*Adapté de `apple-design` et `emil-design-eng` (Emil Kowalski, MIT), voir `THIRD_PARTY_NOTICES.md`.*

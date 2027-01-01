# mobile-native : une application web qui se comporte comme une vraie application de téléphone

**Ouvre ce module quand** une page ou une application web « fait site web » sur téléphone : clavier qui cache un champ, bouton sous la barre du bas, zoom qui part tout seul, écran coupé par l'encoche, survol qui reste collé.
**Entrées** : l'interface existante ou le brief, les écrans qui ont des champs, des barres fixes ou des gestes. **Livrable** : les corrections dans le code, et la liste de ce qui demande un vrai téléphone.
**Équipe** : `designer` décide, `developpeur` corrige, `auditeur-telephone` éprouve.

## 1. Le socle, à poser avant le premier composant

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, interactive-widget=resizes-content">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0a0a0a">
```

```css
html { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
input, textarea, select { font-size: max(16px, 1rem); }
button, a, [role="button"] { touch-action: manipulation; }
button, [role="button"] { -webkit-user-select: none; user-select: none; }
@media (hover: hover) and (pointer: fine) { /* tous les :hover ici */ }
```

`interactive-widget=resizes-content` réduit la page quand le clavier s'ouvre sur Chrome Android. Safari ne l'applique que depuis la version 27.3 (décembre 2026) : sur un iPhone plus ancien, une barre collée en bas se place avec `visualViewport`.

## 2. Du symptôme à la correction

| Ce que voit l'utilisateur | Correction |
|---|---|
| Le survol reste après un toucher | `:hover` seulement sous `@media (hover: hover) and (pointer: fine)` |
| Un éclair gris au toucher | `-webkit-tap-highlight-color: transparent`, **et** un état `:active` à la place |
| La page zoome quand on touche un champ | texte du champ à 16 px au moins ; jamais `maximum-scale=1` ni `user-scalable=no` |
| Le bouton du bas est caché ou coupé | `100dvh` pour la coque d'une application, `100svh` pour le premier écran d'un site, `100vh` nulle part |
| Le contenu passe sous l'encoche ou la barre d'accueil | `viewport-fit=cover`, puis `padding` avec `env(safe-area-inset-top, 0px)` sur l'en-tête, `env(safe-area-inset-bottom, 0px)` sur les barres du bas, les feuilles et les messages |
| Le toucher paraît lent | retour visuel dès l'appui (`:active`, `pointerdown`), 100 à 160 ms ; l'action reste sur `click` |
| Tirer vers le bas recharge la page | `overscroll-behavior: none` sur la page d'une application, `contain` sur chaque zone qui défile dedans |
| Un appui long sélectionne le texte d'un bouton | `user-select: none` sur les commandes seulement ; adresses, numéros et messages restent copiables |
| Le carrousel fait défiler la page | `touch-action: pan-y` sur la zone, ou `scroll-snap` natif, plus simple |
| Le bouton ou le geste « retour » quitte l'application au lieu de fermer la fiche | `history.pushState` à l'ouverture d'une fiche ou d'un écran, fermeture sur `popstate` |
| Au clavier, la ligne choisie se cache sous la barre du bas | `html { scroll-padding-bottom: calc(hauteur de la barre + 16px) }`, et `scroll-padding-top` sous un en-tête fixe |
| La taille de texte réglée dans l'appareil ne change rien | tailles de texte en `rem`, jamais en `px` |
| Une touche Entrée fait deux gestes d'un coup | `preventDefault()` quand cette touche déplace le focus : sinon elle actionne aussi le bouton d'arrivée |
| Une fiche fermée, plus rien n'est choisi ni annoncé | le focus revient à ce qui l'a ouverte, ou au champ de recherche si cela n'existe plus ; « Aucun résultat » s'écrit dans une zone `role="status"` |
| La barre d'état n'a pas la bonne couleur | un `theme-color` par thème, égal à la couleur du haut de la page ; depuis Safari 26, il ne sert qu'à l'application installée : donne aussi cette couleur au fond de `html` et `body` |

Sans le `meta` qui contient `viewport-fit=cover`, toutes les valeurs `env()` valent zéro. Ne compte pas la marge deux fois : mets la hauteur de la barre sur son contenu, la marge de sécurité autour, et réserve le même total en bas de page.

## 3. Le bon clavier pour chaque champ

| Champ | Attributs |
|---|---|
| Prénom, nom | `autocomplete="given-name"`, `"family-name"`, `spellcheck="false"` |
| Courriel | `type="email" autocomplete="email" autocapitalize="none"` |
| Téléphone | `type="tel" autocomplete="tel"` |
| Code reçu | `inputmode="numeric" autocomplete="one-time-code"` |
| Montant | `inputmode="decimal"`, virgule et point acceptés |
| Recherche | `type="search" enterkeyhint="search"` |
| Mot de passe | `autocomplete="new-password"` ou `"current-password"` ; collage permis |

La touche d'action du clavier dit ce qu'elle fait (`enterkeyhint`). Le champ actif et son message d'erreur restent visibles, clavier ouvert.

## 4. Garder les données sans serveur

Page ouverte d'un double-clic : **jamais `localStorage` pour ce qui compte**. Dans Chromium, une relecture sur dix environ revient vide après un rechargement ; on cherche longtemps un défaut qui n'est pas dans le code. IndexedDB ne l'a pas fait une fois. À coller :

```js donnees
const base = new Promise((ok, ko) => { const r = indexedDB.open("colis", 1); r.onupgradeneeded = () => r.result.createObjectStore("lignes", { keyPath: "id" }); r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error); });
const agir = async (geste, mode = "readwrite") => { const t = (await base).transaction("lignes", mode), r = geste(t.objectStore("lignes"));
  return new Promise((ok, ko) => { t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => ko(t.error); }); };
const voisins = new BroadcastChannel("colis"), dire = () => voisins.postMessage("change");
const cle = () => Array.from(crypto.getRandomValues(new Uint8Array(12)), (x) => x.toString(36).padStart(2, "0")).join("");
const lire = () => agir((s) => s.getAll(), "readonly"), garder = (x) => agir((s) => s.put(x)).then(dire), oublier = (id) => agir((s) => s.delete(id)).then(dire);
voisins.onmessage = () => afficher(); addEventListener("focus", () => afficher());
```

`afficher` relit et redessine. Une ligne par objet, `id: cle()` ; « Enregistré » ne s'écrit qu'après `await garder(…)`. Une écriture refusée se dit et garde la saisie. Chaque appareil a sa liste, effacée avec les données du navigateur, et par Safari sur iPhone après sept jours sans visite : dis-le, et offre une copie en fichier avant tout usage réel.

**Ouverte par le Wi-Fi (`http://192.168…`), la même page perd** `crypto.randomUUID`, la caméra, `navigator.locks`, le presse-papiers et l'installation : ce qui marchait sur l'ordinateur ne fait plus rien sur le téléphone. Ces fonctions s'essaient en `https://`, ou en `localhost` par le câble (Chrome, `chrome://inspect`).

## 5. Installation et coupures

Pour une application web installable : manifeste (nom court, icônes 192 et 512 px dont une « maskable », `display: standalone`, couleurs égales à `theme-color`), écran utile sans réseau, retour possible sans le bouton du navigateur, état conservé quand l'application revient au premier plan. Un service worker qui garde une vieille version est pire que rien : celui de `modules/travailler-sans-reseau.md` §2 bis demande d'abord au réseau.

**Application Expo ou React Native** (constaté avec React Native 0.88 et React Native Web 0.21) :

- Sur Android, une vue à coins arrondis dont le fond n'apparaît qu'ensuite (onglet actif, choix sélectionné) peut perdre ses coins : donne-lui un fond dès le départ, égal à celui de la barre. Un navigateur ne montre pas ce défaut.
- Sur le web, donner le focus à un élément l'amène à l'écran. Sur téléphone, seul un champ de texte le fait : après un envoi refusé, fais défiler jusqu'à la première erreur (`scrollTo`, à la position lue par `onLayout`). Sinon l'appui semble sans effet.
- Un texte réservé au lecteur d'écran va dans `aria-label` ou `accessibilityLabel`. Caché par une taille de 1 ou une couleur transparente, il reste visible sur Android : un petit trait gris.
- Sur le web, un `Pressable` qui change d'écran n'est pas un lien. Donne-lui `href` : il devient un vrai `<a>`, qui s'ouvre aussi dans un autre onglet. Dans `onPress`, `preventDefault()` garde la navigation interne pour un appui simple. La barre porte `role="navigation"`.
- La version web garde les finitions d'un site. Un appui sur l'étiquette met le curseur dans son champ : `onPress` lui donne le focus. Un `Pressable` change au survol et à l'appui : `style={({ hovered, pressed }) => …}`. Le reste tient dans une balise `<style>` de la page (`public/index.html`, ou `+html.tsx` pour un export statique) : `h1,h2,h3{text-wrap:balance}` et `@media (hover:hover){a:hover{…}}` pour les liens.

## 6. Essayer

L'émulation du navigateur vérifie les largeurs, les attributs, les débordements et les zones tactiles. Elle ne reproduit **ni** le clavier logiciel, **ni** l'encoche réelle, **ni** l'élan du défilement, **ni** le zoom de champ de Safari. Pour ceux-là : téléphone branché, ou page ouverte sur le réseau local, clavier ouvert, une fois en paysage, une fois installée. `modules/telephone-terrain.md` donne la fiche d'essai.

## Contrôle

- Aucun `100vh`, `user-scalable=no`, `maximum-scale=1` ni `:hover` hors de la condition de pointeur : une recherche dans le code le montre.
- Chaque champ a le type, le clavier et le remplissage automatique du tableau.
- À 320 et 390 px, la barre du bas ne recouvre aucun contenu une fois la page défilée jusqu'en bas.
- Chaque commande a un état `:active` et mesure au moins 44 × 44 px avec sa zone tactile.
- Une donnée enregistrée est encore là après un rechargement, dans un second onglet, puis navigateur fermé et rouvert.
- Les points qui demandent un vrai téléphone sont listés à part, marqués « non essayé sur appareil ».

*Adapté de `mobile-native` (Emil Kowalski, MIT), voir `THIRD_PARTY_NOTICES.md`. Section 4 écrite pour Fondateur et mesurée dans Chromium.*

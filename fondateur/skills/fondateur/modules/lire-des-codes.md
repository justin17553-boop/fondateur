# lire-des-codes : lire un code-barres ou un QR du premier coup, et ne jamais rester coincé

**Ouvre ce module quand** un produit doit lire ou imprimer des codes : « scanner les colis », « code-barres », « QR », « douchette », « étiquette », inventaire, badge, billet, carte de membre.
**Entrées** : une photo des vraies étiquettes, l'appareil qui lira, le nombre de lectures par heure. **Livrable** : la lecture, la saisie de secours, un jeu d'étiquettes d'essai et son résultat.
**Équipe** : `developpeur` réalise → `auditeur-telephone` essaie d'une main → `verificateur` rejoue le jeu d'étiquettes ; `materiel` pour choisir un lecteur.

Demande **une photo d'étiquette** (produit à créer : avec le plan, sans l'attendre pour construire), pas « quels formats ? » : la personne ne le sait pas, et l'image le dit. Une étiquette de transporteur porte souvent deux ou trois codes, et un seul est le bon.

## 1. Choisir la voie

| On lit avec | Voie |
|---|---|
| une page web | `barcode-detector/ponyfill`. Le lecteur du navigateur n'existe ni sur Windows, ni sur iPhone, ni dans Firefox |
| une application Expo | `expo-camera`, 58.0.13 ou plus : avant, la lecture tombait en panne dans la version finale réduite. Sur Android, un seul code rendu par image |
| une application, plusieurs codes par étiquette ou une rafale | `react-native-vision-camera` et son lecteur de codes |
| un poste fixe, un gros volume | un lecteur USB ou Bluetooth, qui tape le code comme un clavier (§3) |

**Le moteur de la version web se télécharge ailleurs par défaut** : hors réseau, plus rien ne se lit. Copie `node_modules/zxing-wasm/dist/reader/zxing_reader.wasm` dans tes fichiers publics, puis :

```js lecteur
import { BarcodeDetector, prepareZXingModule, purgeZXingModule } from "barcode-detector/ponyfill";
const overrides = { locateFile: (f, d) => f.endsWith(".wasm") ? `/moteurs/${f}` : d + f };

export const normaliser = (brut, type = "") => { const c = brut.trim(); return !/^upc[-_]?e$/.test(type) && /^(\d{8}|\d{12,14})$/.test(c) ? c.padStart(14, "0") : c; };   // d'après le contenu : un lecteur au clavier ne dit pas le type

export let arreter = () => {};                                              // marche aussi pendant que la caméra démarre
export async function lire(video, trouve, formats = ["code_128", "code_39", "ean_13", "ean_8", "qr_code", "data_matrix"]) {
  arreter(); let actif = true, flux; const fin = arreter = () => { actif = false; flux?.getTracks().forEach((p) => p.stop()); };   // une seule caméra à la fois
  try {
    await prepareZXingModule({ overrides, fireImmediately: true }).catch((e) => { purgeZXingModule(); throw e; });   // moteur introuvable : l'écran le dit
    flux = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1280 } } });
    if (!actif) { fin(); return fin; }
    video.srcObject = flux; video.playsInline = video.muted = true; await video.play();   // sans playsInline, l'iPhone passe en plein écran
  } catch (e) { fin(); throw e; }
  const lecteur = new BarcodeDetector({ formats }), vus = new Map();
  (async () => { while (actif) {
    for (const { rawValue: brut, format: type } of await lecteur.detect(video).catch(() => [])) {
      const t = performance.now(), deja = t - (vus.get(brut) ?? -Infinity) < 1500; vus.set(brut, t);
      if (!deja && actif) trouve({ brut, type, normalise: normaliser(brut, type) });
    }
    await new Promise((r) => setTimeout(r, 80));
  } })();
  return fin;
}
```

La caméra d'une page demande `https`, ou `localhost`. Demande l'autorisation au premier scan, pas à l'ouverture, et arrête la caméra dès que l'écran n'est plus visible.

## 2. Ce qu'on enregistre

- **Du texte, jamais un nombre** : un zéro de tête perdu, et l'article devient introuvable.
- **Trois champs** : le brut tel que lu, le type, la valeur normalisée qui sert à chercher. Le même article se lit `012345678905` ou `0012345678905` selon l'appareil : complète EAN et UPC à 14 chiffres des deux côtés, à l'enregistrement et à la recherche. Un `upc_e` (petits articles américains) ne se complète pas : il se développe d'abord en UPC-A. Au clavier, règle le lecteur pour qu'il le développe : 8 chiffres sans type passent pour un EAN-8.
- **Un code GS1 contient plusieurs informations** (article, lot, date, colis SSCC) séparées par un caractère invisible, `\u001d`. Ne le découpe pas à la main : `gs1encoder`, le moteur officiel. Il attend `]C1` devant le brut (`scanData`), ou `^` à la place de `\u001d` (`dataStr`).
- **Un code de transporteur n'est pas le numéro de suivi** : il le contient, avec un code postal ou un service. Garde le brut, et range la règle d'extraction dans une table, une ligne par transporteur ou par entreprise (`modules/plusieurs-entreprises.md` §3). `tracking_number_data` (Jeff Keen, MIT) en décrit plusieurs, dont DPD, DHL et UPS, avec clé de contrôle et exemples justes et faux. Colissimo, Chronopost, Mondial Relay et GLS n'y sont pas : écris leur règle d'après de vraies étiquettes.
- **Le même code peut revenir** : retour, bac réutilisé. Il ne rend pas une ligne unique à lui seul.

## 3. Un lecteur qui tape comme un clavier

```js clavier
let texte = "", touches = "", dernier = 0;                                  // le caractère reçu, et la touche physique
addEventListener("keydown", (e) => {
  if (e.target.matches("input, textarea, select, [contenteditable]")) return;
  if (e.timeStamp - dernier > 120) texte = touches = ""; dernier = e.timeStamp;   // l'heure de la frappe, même si la page était occupée
  if (e.key === "Enter") { const brut = /^\d+$/.test(touches) && !/\d/.test(texte) ? touches : texte;
    if (brut.length >= 4) { e.preventDefault(); trouve({ brut, type: "", normalise: normaliser(brut) }); } texte = touches = ""; return; }
  const c = e.key.length === 1 ? e.key : ""; texte += c; touches += /^(?:Digit|Numpad)(\d)$/.exec(e.code)?.[1] ?? c;
});
```

`e.code` désigne la touche physique : un lecteur réglé en américain sur un clavier français enverrait sinon `"é_ç` au lieu de chiffres. Elle ne sert que si aucun chiffre n'est arrivé : sur un clavier français, le tiret est la touche 6. L'écart de 120 ms accepte les lecteurs lents (jusqu'à 100 ms entre deux touches) et rejette une frappe humaine. `preventDefault` évite que l'Entrée du lecteur appuie sur le bouton en surbrillance. Codes avec des lettres : règle le lecteur sur la langue du poste.

## 4. Le geste

- **Une lecture, une réponse en moins d'une seconde** : son, vibration, couleur, et le nom de ce qui a été lu, lisible à bout de bras. La couleur seule ne suffit pas.
- **La saisie à la main est toujours visible.** Une étiquette floue ou déchirée ne se lit pas, et la caméra peut être refusée.
- **Code inconnu, jamais une impasse** : créer, rattacher à une fiche, ou ignorer.
- **Mauvais code de l'étiquette** : reconnais-le par son format et dis lequel viser.
- Colis après colis : la caméra reste ouverte, un compteur avance, la dernière lecture s'annule d'un geste. Des articles identiques passés à la suite ne comptent qu'une fois : demande la quantité.
- `microphonePermission: false` et `recordAudioAndroid: false` dans la configuration d'`expo-camera` si on ne filme pas : le micro est demandé d'office sur Android.

## 5. Imprimer des étiquettes

`bwip-js` dessine Code 128, EAN, QR, DataMatrix et GS1, en SVG. Le numéro figure aussi en clair sous le code, et une réimpression garde le même numéro.

```css
@page { size: 100mm 50mm; margin: 3mm }   /* des millimètres : Safari ignore « landscape » */
.etiquette { height: 43mm; overflow: hidden; break-after: page }
body { margin: 0 }   /* sinon 8 px de plus, et la première étiquette en prend deux */
```

En PDF depuis Chromium, `page.pdf({ preferCSSPageSize: true })` : sans lui, l'étiquette sort sur une page Letter. Imprime à 100 %. Un nom et une adresse ne partent pas vers un service d'aperçu en ligne.

## 6. Essayer sans téléphone

Fabrique les étiquettes (chaque type utile, un EAN qui commence par 0, deux codes ensemble, un code inconnu, une image floue), puis donne-les à la page comme si la caméra les voyait :

```js camera
await page.addInitScript((image) => { navigator.mediaDevices.getUserMedia = async () => {
  const i = new Image(); i.src = image; await i.decode();
  const c = Object.assign(document.createElement("canvas"), { width: 1280, height: 720 }), x = c.getContext("2d");
  const e = Math.min(1000 / i.width, 560 / i.height); x.imageSmoothingEnabled = false;
  setInterval(() => { x.fillStyle = "#888"; x.fillRect(0, 0, 1280, 720); x.drawImage(i, 640 - i.width * e / 2, 360 - i.height * e / 2, i.width * e, i.height * e); }, 100);
  return c.captureStream(10); }; }, "data:image/png;base64," + fs.readFileSync(etiquette, "base64"));
```

Pour un lecteur : `page.keyboard.type(code, { delay: 10 })`, puis 80, puis `press("Enter")`. Cela prouve la page, pas l'appareil : lumière, reflets, distance et mise au point s'essaient avec un vrai téléphone et de vraies étiquettes, sur la version finale. Écris « lu dans un navigateur », jamais « testé sur téléphone ».

## Contrôle

- Chaque étiquette du jeu donne la bonne fiche ; la floue mène à la saisie à la main, le code inconnu à trois sorties.
- Une étiquette tenue cinq secondes devant la caméra compte une fois ; deux codes ensemble comptent deux fois, pas dix.
- Réseau coupé, la lecture marche encore. Écran quitté, la caméra s'éteint.
- Le même article lu en UPC et en EAN mène à la même fiche.

*Méthode écrite pour Fondateur et essayée dans Chromium. Faits lus dans le code et la documentation d'Expo, de `barcode-detector`, de `KeyboardBarcodeScanner` et de `bwip-js` (MIT), voir `SOURCES.md`.*

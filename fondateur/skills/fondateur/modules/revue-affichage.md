# revue-affichage : comparer le jour, la nuit et les largeurs réelles

**Ouvre ce module quand** une interface a changé d'aspect, propose un thème sombre, ou quand on dit « vérifie que ça s'affiche bien partout ».
**Entrées** : l'adresse locale, les écrans et états à voir, les captures de référence s'il y en a. **Livrable** : une planche de captures nommées, et le tableau des écarts.
**Équipe** : `testeur` capture et compare, `developpeur` corrige, `verificateur` regarde la planche.

Un test automatique dit que la page fonctionne. Il ne dit pas qu'elle est laide, vide, ou illisible la nuit. Ici, on **regarde**.

## 1. Choisir la grille

| Axe | Valeurs |
|---|---|
| Largeurs | 320, 390, 768, 1 024, 1 440 px, plus celle du composant s'il vit dans une colonne |
| Thème | clair, sombre |
| États | normal, vide, chargement, erreur, liste longue, menu ou dialogue ouvert |

Tout croiser donne trop d'images. Prends les deux thèmes à 390 et 1 440 px pour chaque état, puis les autres largeurs en clair seulement.

## 2. Capturer pareil à chaque fois

Mêmes données, même heure affichée, animations coupées (`reducedMotion: 'reduce'`), polices chargées, page entière. Nom : `<écran>-<état>-<largeur>-<thème>.png`, dans `.fondateur/preuves/`.

```js
for (const theme of ['light', 'dark']) for (const w of [390, 1440]) {
  const p = await nav.newPage({ viewport: { width: w, height: 900 }, colorScheme: theme, reducedMotion: 'reduce' });
  await p.goto(url); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: `${dossier}/accueil-normal-${w}-${theme}.png`, fullPage: true });
}
```

`node <dossier Fondateur>/scripts/controle_web.mjs <page ou URL locale> --sortie <dossier de preuves>` fait déjà les largeurs, les débordements, les contrastes des deux thèmes et deux captures en sombre (390 et 1 440 px) : lance-le d'abord, il réserve l'œil au reste. Son code est lisible dans `scripts/`, et le README dit ce qu'il lit et écrit.

## 3. Regarder, dans cet ordre

1. **De loin** (image réduite au quart) : une seule chose ressort-elle, et est-ce la bonne ?
2. **Sombre** : logo ou image à fond blanc, texte gris devenu illisible, ombre invisible, bordure trop vive, graphique aux couleurs confondues, champ de saisie blanc.
3. **Étroit** : mot coupé, bouton sur trois lignes, tableau qui déborde, titre qui mange l'écran.
4. **Large** : lignes de plus de 80 caractères, contenu collé à gauche, vide sans intention.
5. **États** : l'écran vide explique-t-il quoi faire ? l'erreur est-elle à côté de sa cause ?

## 4. Comparer à la référence

Référence présente : une différence est **voulue** (dis quelle demande la justifie), **gênante** ou **bruit** (lissage, date). Une comparaison au pixel aide à repérer, pas à juger. Pas de référence : la maquette retenue par la personne en tient lieu ; sinon, la planche validée devient la référence.

## 5. Rendre

| Capture | Écart | Gravité (`grave` ou `mineur`) | Cause probable, `fichier:ligne` | Correction proposée |
|---|---|---|---|---|

Ajoute la liste de ce qui va bien et de ce qui n'a pas été capturé.

## Contrôle

- Chaque case prévue de la grille a une capture **ouverte et regardée**, ou la raison de son absence.
- Les deux thèmes ont été capturés avec les mêmes données.
- Chaque écart renvoie à une capture précise.
- Après correction, les captures concernées sont refaites et comparées.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé.*

# performance-budget-monitor : mesurer si c'est devenu plus lent ou plus lourd

**Ouvre ce module quand** on dit « c'est lent », « ça rame », avant et après une grosse modification, ou quand un projet doit rester sous un poids ou un temps donné.
**Entrées** : un parcours reproductible, la version de référence et la nouvelle, le budget s'il existe. **Livrable** : un tableau avant/après avec la variation, la dispersion et le verdict par budget.
**Équipe** : `testeur` mesure, `developpeur` allège, `verificateur` rejoue la mesure.

**Règle d'honnêteté** : lire du code ne mesure rien. Sans mesure, écris « effet possible » et laisse la case « non mesuré ».

## 1. Fixer le parcours

Une phrase et une commande : « ouvrir l'accueil, filtrer par ville, ouvrir la première fiche ». Même machine, même navigateur, mêmes données, cache vidé ou rempli **mais toujours pareil**, réseau et processeur bridés de la même façon.

## 2. Choisir les budgets

Pas de budget donné : prends ceux-ci, ajuste-les au projet, et écris d'où ils viennent.

| Mesure | Budget de départ | Origine |
|---|---|---|
| Affichage du plus grand élément (LCP) | 2,5 s au plus | seuil « bon » des Core Web Vitals |
| Décalages de mise en page (CLS) | 0,1 au plus | idem |
| Réaction au geste (INP) | 200 ms au plus | idem, mesurable seulement avec de vraies interactions |
| JavaScript de départ, compressé | 200 Ko au plus | repère usuel |
| Poids total de la première page | 1 Mo au plus | repère usuel |
| Appel d'API courant, le plus lent de cinq passages (un vrai 95e centile demande une centaine de mesures) | 300 ms au plus en local | repère usuel |
| Traitement d'un fichier | durée et mémoire de la version de référence, + 10 % | comparaison |

## 3. Mesurer, plusieurs fois

- Au moins **cinq** passages par version, en alternant l'ancienne et la nouvelle : la machine chauffe, le premier passage est à part.
- Garde la **médiane** et l'écart entre le plus rapide et le plus lent.
- Une variation plus petite que cet écart est du **bruit** : écris « pas de différence mesurable ».
- Poids : somme des fichiers réellement transférés, pas la taille du dossier.

```js
// Playwright. Le compteur se pose avant page.goto : page, fichiers et autres domaines compris
let octets = 0;
page.on('requestfinished', async r => { const s = await r.sizes(); octets += s.responseHeadersSize + s.responseBodySize; });
await page.goto(url, { waitUntil: 'networkidle' });
const lcp = await page.evaluate(() => new Promise(r => {
  new PerformanceObserver(l => r(l.getEntries().at(-1).startTime)).observe({ type: 'largest-contentful-paint', buffered: true });
  setTimeout(() => r(null), 3000); // rien d'affiché : null, au lieu d'attendre sans fin
}));
```

Lighthouse, de Google, donne LCP, CLS, temps de blocage et poids en une commande. Il simule un téléphone moyen et ne mesure pas l'INP. Même règle : cinq passages, la médiane. La commande qui suit l'utilise s'il est déjà installé (essayé en 13.9.1) et ne télécharge rien. S'il manque, demande à la personne si elle veut l'installer ; sinon, garde la mesure Playwright ci-dessus et écris « non mesuré » pour le reste.

```bash
npx --no-install lighthouse "$URL" --quiet --no-enable-error-reporting --only-categories=performance --output=json --output-path=./mesure.json --chrome-flags="--headless"
```

Une mesure faite ici est un **essai en laboratoire**. Les visiteurs réels ont d'autres appareils : ne mélange pas les deux chiffres.

## 4. Lire et expliquer

| Mesure | Budget | Avant (médiane, écart) | Après (médiane, écart) | Variation | Verdict |
|---|---|---|---|---|---|

Dépassement : cherche d'abord le plus gros morceau (image non dimensionnée ou trop lourde, police, script tiers, appels à la suite au lieu d'ensemble, liste entière chargée, requête sans index). Une correction à la fois, puis nouvelle mesure. Une correction sans gain mesurable est retirée.

## 5. Garder la surveillance

Range le script de mesure et le budget dans le projet, avec la commande et ce qu'elle demande d'installé. Il échoue (code de retour différent de zéro) au-dessus du budget. Ne branche rien à un service externe sans accord.

## Contrôle

- Le tableau donne le nombre de passages, la médiane et l'écart pour les deux versions.
- La commande de mesure se relance et rend un résultat du même ordre.
- Aucun chiffre sans mesure ; les cases vides disent « non mesuré ».
- Chaque dépassement a une cause désignée par une mesure, pas par une habitude.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Seuils et règle d'honnêteté adaptés de `web-performance-auditor` (Addy Osmani, MIT) ; idée de budget reprise de `validating-performance-budgets` (Jeremy Longshore, MIT), voir `THIRD_PARTY_NOTICES.md`.*

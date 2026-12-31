# click-path-audit : suivre le geste jusqu'à son effet réel

**Ouvre ce module quand** on dit « le bouton ne fait rien », « ça affiche enregistré mais rien n'est enregistré », « il faut cliquer deux fois », après une refonte qui touche un état partagé, ou avant de livrer un écran qui agit : enregistrer, envoyer, supprimer, payer.
**Entrées** : l'écran, son code, une version locale qui tourne avec des données fictives. **Livrable** : la liste des commandes avec leur chaîne et leur verdict, les constats, puis le geste rejoué après correction.
**Équipe** : `casseur` suit chaque geste et cherche la rupture, `developpeur` corrige, `verificateur` rejoue le même geste.

Chaque fonction peut marcher seule et le bouton ne rien faire : la deuxième défait ce que la première vient de faire. On ne juge donc pas les fonctions, on juge l'effet final face à ce que le bouton promet.

## 1. Écrire la promesse de chaque commande

Liste tout ce qui réagit : boutons, liens, cases, menus, formulaires, raccourcis clavier, glisser-déposer, retour du navigateur.

```bash
git grep --untracked -nE "onClick|onSubmit|onChange|onKeyDown|addEventListener|@click|v-on:|\(click\)|<form" -- ':!*.test.*'
```

Pour chacun, une ligne : « après le geste, <ceci> est vrai ; après rechargement de la page, <cela> l'est encore ». Un libellé qui ne permet pas d'écrire cette ligne est déjà un défaut.

## 2. Dresser la carte des états partagés

Avant de suivre un seul bouton, lis chaque action du magasin d'état (l'objet commun que plusieurs composants lisent et modifient) : ce qu'elle écrit, et ce qu'elle **remet à zéro** en passant.

```
messagerie
  ouvrirRedaction()     écrit : redaction = vrai
  choisirFil(fil)       écrit : fil, messages    REMET À ZÉRO : redaction, brouillon   <- ne lui appartiennent pas
  vider()               remet tout à zéro
```

Toute remise à zéro d'un champ que l'action ne possède pas est suspecte. Une fois cette carte faite, chaque écran peut être suivi par un agent différent, en lecture.

## 3. Suivre la chaîne, maillon par maillon

| Maillon | Ce que tu constates | Rupture fréquente |
|---|---|---|
| Geste | clic, toucher et touche Entrée atteignent la commande | élément invisible posé dessus, bouton inactif sans raison affichée |
| Écouteur | la fonction part **une** fois | abonnement en double, page rechargée faute de `preventDefault` |
| État | l'état **final** tient la promesse | une action suivante l'annule |
| Demande réseau | une seule, bon verbe, bon contenu | aucune, ou deux au double clic |
| Serveur | statut, et effet réel | réponse 200 qui contient une erreur |
| Stockage | la donnée est là, avec la bonne valeur | gardée en mémoire seulement |
| Écran | l'affichage après rechargement | « Enregistré » affiché avant la réponse |

## 4. Reconnaître la rupture

| Motif | Signe dans le code | Comment le prouver |
|---|---|---|
| Annulation en chaîne | `ouvrirRedaction()` puis `choisirFil(null)` | lire l'état après le geste |
| Course | deux réponses écrivent le même champ | retarder la première : le résultat change |
| Valeur périmée | `set(n + 1)` deux fois ajoute 1 | écrire `set(n => n + 1)` ajoute 2 |
| Étape manquante | « Enregistrer » valide, mais n'envoie rien | aucune demande réseau |
| Branche morte | condition toujours fausse à cet instant | le point d'arrêt n'est jamais atteint |
| Effet qui défait | un observateur remet la valeur | elle passe à vrai, puis à faux |
| Réussite trop tôt | le message part avant la réponse | serveur coupé, le message s'affiche quand même |
| Double envoi | rien ne bloque pendant l'attente | double clic : deux lignes créées |
| Effacement sans retour | le geste efface aussitôt | un appui par erreur, et rien ne permet de revenir |

## 5. Rejouer le geste pour de vrai

Lire le code donne des soupçons ; le geste donne la preuve. Avec Playwright (pilote de navigateur), sur la copie locale :

```js
// page : l'écran à contrôler, ouvert sur la copie locale
const ecritures = [];
page.on('request', r => r.method() !== 'GET' && ecritures.push(`${r.method()} ${new URL(r.url()).pathname}`));
const geste = async () => {
  await page.getByLabel('Titre').fill('Devis fictif 7');
  await page.getByRole('button', { name: 'Enregistrer' }).dblclick();
};
// 1. Serveur en panne : pas de réussite affichée, saisie conservée
await page.route('**/api/**', r => r.request().method() === 'GET' ? r.continue() : r.fulfill({ status: 500, body: '{}' }));
await geste();
await page.waitForTimeout(500);
console.log('réussite affichée :', await page.getByText('Enregistré', { exact: true }).isVisible()); // attendu : false
console.log('saisie :', await page.getByLabel('Titre').inputValue());                 // attendu : Devis fictif 7
await page.unroute('**/api/**');
// 2. Serveur normal : une seule écriture, toujours là après rechargement
ecritures.length = 0;
await geste();
await page.getByText('Enregistré', { exact: true }).waitFor();
console.log('écritures :', ecritures);                                                // attendu : une seule
await page.reload({ waitUntil: 'networkidle' });                                      // liste chargée
console.log('après rechargement :', await page.getByText('Devis fictif 7').count());  // attendu : 1
```

Rejoue aussi au clavier seul, avec une réponse lente, puis retour arrière du navigateur. Pour un e-mail, un fichier ou un paiement, l'effet se constate dans le faux service local, pas à l'écran. Sans Playwright : fais-le à la main, onglet Réseau ouvert, et note-le. Sans navigateur : « suivi dans le code seulement, geste non vérifié ».

## 6. Écrire le constat

```
CP-01 | haute | Bouton « Nouveau message », ListeFils.tsx:48 | annulation en chaîne
Suite    : 1. ouvrirRedaction() : redaction = vrai   2. choisirFil(null) : redaction = FAUX
Attendu  : l'éditeur s'ouvre.   Observé : rien ne change à l'écran.
Correction proposée : choisirFil ne touche plus à redaction ; vérifier ses 3 autres appelants.
Preuve   : .fondateur/preuves/cp-01.txt
```

Une perte de donnée ou un paiement en double est **critique**. Dans le suivi (`references/relais.md` §6), critique et haute s'écrivent `grave`, le reste `mineur`. Le constat part au `developpeur`, qui corrige la cause : inverser les deux appels masque le défaut chez les autres appelants. Le `testeur` en tire un test de non-régression (`modules/ai-regression-testing.md`).

**Étendue** : un écran après l'avoir construit ; tous les appelants d'une action après l'avoir modifiée ; l'application entière seulement avant une sortie, un agent par écran. Pour une réponse d'API fausse, `modules/api-contract-validator.md` ; pour un défaut d'affichage, `modules/revue-affichage.md`.

## Contrôle

- Chaque commande de l'écran a une promesse et un verdict ; celles non essayées sont nommées.
- Un verdict « conforme » s'appuie sur l'effet après rechargement, pas sur le message affiché.
- Un double clic a créé une seule ligne : le nombre est compté dans le stockage.
- Tout effacement demande confirmation ou s'annule pendant quelques secondes, même s'il « ne reste rien d'important ».
- Serveur coupé, aucune réussite n'est annoncée et la saisie est conservée.
- Chaque défaut corrigé a été rejoué avec le même geste, et les autres appelants de l'action modifiée aussi.

*Adapté de `click-path-audit` (Affaan Mustafa, MIT), voir `THIRD_PARTY_NOTICES.md`.*

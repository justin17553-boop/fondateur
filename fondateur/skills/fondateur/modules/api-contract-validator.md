# api-contract-validator : le contrat et chaque route, refus compris

**Ouvre ce module quand** on demande « est-ce que l'API est bien protégée ? », « vérifie que l'API respecte son contrat », « qui peut lire quoi ? », ou avant de livrer une API Express (serveur Node.js) ou équivalente avec des comptes.
**Entrées** : le code, le contrat OpenAPI s'il existe, deux comptes d'essai ordinaires et un compte à droits élevés, tous fictifs. **Livrable** : le contrat complété, la matrice route par route avec attendu et reçu, les constats corrigés et rejoués.
**Équipe** : `gardien` établit la matrice et juge, `developpeur` écrit le contrat manquant et corrige, `verificateur` rejoue la matrice entière.

**Copie locale seulement.** Base de données fictives, port libre donné par le système, services extérieurs remplacés par des faux. Aucune requête vers un site en ligne, même le tien : la matrice crée et supprime.

## 1. Le contrat OpenAPI

OpenAPI est un fichier qui décrit chaque route, ses entrées et ses réponses. S'il manque, écris-le depuis le code, une route à la fois :

```yaml
/api/devis:            # sous paths
  post:
    security: [{ jeton: [] }]
    requestBody:
      required: true
      content: { application/json: { schema: { $ref: '#/components/schemas/CreerDevis' } } }
    responses: { '201': { $ref: '#/components/responses/Devis' }, '401': {…}, '422': {…} }
CreerDevis:            # sous components/schemas
  type: object
  additionalProperties: false # un champ en trop est refusé
  required: [titre, montant]
  properties:
    titre: { type: string, minLength: 1, maxLength: 200 }
    montant: { type: integer, minimum: 0, maximum: 100000000 }
```

- Sépare toujours ce que le client envoie de ce que le serveur renvoie. Aucun mot de passe, même haché, ni champ interne dans une réponse.
- **Rapproche le code et le contrat.** `git grep --untracked -nE "\.(get|post|put|patch|delete|all|use|route)\(" -- '*.js' '*.ts'` donne les routes et l'ordre des contrôles. Trois listes : dans les deux, dans le code seul (route oubliée, souvent sans protection), dans le contrat seul (promesse non tenue).
- **Rapproche le client.** Pour chaque appel de l'application (`fetch(`, `axios`), l'adresse, le verbe, les champs envoyés et les champs lus sont dans le contrat : même nom, même type.
- **Compare à la version précédente** avec le tableau « ce qui casse » de `modules/api-and-interface-design.md`. Le plus oublié : ajouter une valeur à une liste fermée **en réponse** casse un client strict.
- **Outils** : ceux du projet, sinon ceux déjà installés : `redocly lint <contrat>` (Redocly CLI, paquet npm `@redocly/cli`) pour valider, `oasdiff breaking <ancien> <nouveau>` (github.com/oasdiff/oasdiff) pour comparer. Aucun des deux n'a été essayé. S'il en manque un, dis à la personne son nom, son origine et ce qu'il apporte, puis demande-lui si elle veut l'installer ; sinon, fais la comparaison ci-dessus à la main et écris que le contrat n'a pas été validé par un outil. Dis-lui que le paquet npm nommé `oasdiff` est une coquille vide (constaté fin 2026) : le vrai outil est sur son dépôt officiel. Schemathesis, s'il est installé, éprouve le serveur depuis le contrat : service **local** seulement, car il envoie beaucoup de demandes et peut écrire.

## 2. La matrice

Pour **chaque route**, joue les cas qui s'appliquent. Attendu : le statut écrit dans le contrat, à défaut celui-ci.

| Cas | Requête | Attendu | Défaut fréquent sous Express |
|---|---|---|---|
| **Témoin** | la bonne personne, données valides | 200, 201, 204 | sans lui, un refus ne prouve rien |
| Sans jeton, puis jeton inventé | en-tête absent, valeur fausse | 401 | route déclarée **avant** `app.use(controleAcces)` |
| Mauvais rôle | compte ordinaire sur une action réservée | 403 | droit vérifié dans l'écran seulement |
| Ressource d'un autre | B demande l'objet de A | 404 ou 403, le même partout | recherche par `id` sans filtrer le propriétaire |
| Entrée absente | corps `{}`, puis aucun corps | 422 | sans type JSON, `req.body` vaut `undefined` (Express 5) : panne 500 |
| Mauvais type | texte pour un nombre, `?id=1&id=2` | 422 | paramètre répété : Express donne un tableau |
| Trop long | limite + 1, puis corps énorme | 422, 413 | aucune limite par champ |
| Champ en trop | `proprietaire`, `role`, `statut` | 422, ou ignoré **sans effet** | `{ ...req.body }` enregistré tel quel |
| Méthode refusée | verbe non prévu | 405 avec `Allow` | Express rend 404 par défaut |
| Forme de l'erreur | tous les refus, JSON illisible (400), panne provoquée (500) | JSON `{error: {code, message}}` | page HTML, avec la pile d'appels si `NODE_ENV` n'est pas `production` |

Après chaque refus, **rien n'a été écrit** : sans `return` après `res.status(401)`, le code continue et enregistre.

## 3. La jouer

Adapte `permis` et `cas` au contrat : une ligne par route et par cas. Les trois jetons se donnent à la suite de l'adresse : ils sont fictifs, créés pour la copie locale, jamais ceux d'un vrai compte.

```js
// node matrice.mjs http://127.0.0.1:<port> <jeton fictif A> <jeton fictif B> <jeton fictif administrateur>
const base = new URL(process.argv[2]);
if (!['127.0.0.1', 'localhost'].includes(base.hostname)) throw new Error('copie locale seulement');
const [A, B, X] = process.argv.slice(3); // jetons fictifs de la copie locale : compte A, compte B, compte à droits élevés
const bon = { titre: 'Devis fictif', montant: 12050 }, url = '/api/devis', un = '/api/devis/1';
const permis = ['id', 'titre', 'montant']; // champs de la réponse, d'après le contrat
const appel = (methode, chemin, jeton, corps) => fetch(new URL(chemin, base), {
  method: methode, redirect: 'manual', signal: AbortSignal.timeout(5000),
  headers: { 'content-type': 'application/json', ...(jeton && { authorization: `Bearer ${jeton}` }) },
  body: typeof corps === 'string' ? corps : JSON.stringify(corps) });
const nombre = async () => (await (await appel('GET', url, X)).json()).total; // X voit tout ; sinon, compte en base
const cas = [ // nom, méthode, chemin, jeton, statut attendu, corps
  ['témoin création', 'POST', url, A, 201, bon], ['témoin lecture', 'GET', un, A, 200],
  ['sans jeton', 'POST', url, null, 401, bon], ['jeton inventé', 'POST', url, 'faux', 401, bon],
  ['mauvais rôle', 'DELETE', un, A, 403], ["ressource d'un autre", 'GET', un, B, 404],
  ['entrée absente', 'POST', url, A, 422, {}], ['mauvais type', 'POST', url, A, 422, { ...bon, montant: 'abc' }],
  ['trop long', 'POST', url, A, 422, { ...bon, titre: 'x'.repeat(201) }],
  ['champ en trop', 'POST', url, A, 422, { ...bon, proprietaire: 'b' }],
  ['corps illisible', 'POST', url, A, 400, '{"titre":'], ['méthode refusée', 'PUT', url, A, 405, bon],
  ['témoin action réservée', 'DELETE', un, X, 204]]; // en dernier
let echecs = 0;
for (const [nom, methode, chemin, jeton, attendu, corps] of cas) {
  const avant = await nombre(), r = await appel(methode, chemin, jeton, corps), texte = await r.text();
  let recu = {}; try { recu = JSON.parse(texte) ?? {}; } catch {}
  const e = recu.error, trop = Object.keys(recu).filter(k => !permis.includes(k)), defauts = [];
  if (r.status !== attendu) defauts.push(`reçu ${r.status}`);
  if (attendu < 300 && trop.length) defauts.push(`hors contrat : ${trop}`);
  if (attendu === 405 && !r.headers.get('allow')) defauts.push('sans Allow');
  if (attendu >= 400 && (!e?.code || !e?.message || / at .+:\d+|node_modules/.test(texte))) defauts.push("forme de l'erreur");
  if (attendu >= 400 && await nombre() !== avant) defauts.push('a écrit malgré le refus');
  if (defauts.length) echecs++;
  console.log(`${defauts.length ? 'ÉCHEC ' : 'réussi'} | ${methode} ${chemin} | ${nom} | attendu ${attendu} | ${defauts.join(', ')}`);
}
process.exitCode = echecs ? 1 : 0;
```

## 4. Corriger dans le bon ordre

Contrôle d'accès, puis lecture du corps, puis routes, puis `.all()` qui rend 405, puis 404 en JSON, et enfin **un** gestionnaire d'erreur à quatre paramètres `(err, req, res, next)`. `cors()` passe avant tout, car `.all()` répond aussi à `OPTIONS`. Sous Express 4, une erreur dans une route `async` n'arrive pas toute seule à ce gestionnaire : passe-la à `next`.

Chaque constat part au `developpeur` avec la ligne de matrice, `fichier:ligne`, la gravité et la correction proposée. Une ressource lue par un autre compte est **critique**. Après correction, la matrice **entière** est rejouée.

## Contrôle

- Aucune route du code n'est absente du contrat ni de la matrice ; le compte est donné : routes, cas joués, cas sans objet et pourquoi.
- Chaque refus a un témoin réussi sur la même adresse.
- Le script finit avec le code 0 et sa sortie est gardée.
- Un contrôle d'accès retiré exprès sur une copie fait passer au moins une ligne en ÉCHEC. **Cinq retraits au plus**, les plus graves, chacun avec ses seuls tests : les essayer tous en relançant toute la suite a pris cinquante minutes, pour deux tests un peu faibles. N'en fais donc pas un critère « pour chaque protection ».
- Aucune réponse d'erreur n'est en HTML, ni ne montre pile, requête SQL ou chemin de fichier, `NODE_ENV` réglé ou non.
- Toutes les requêtes visaient 127.0.0.1 ; ce qui n'a pas été joué est « non vérifié ».

*Adapté de `api-contract-validator` (j0kz, MIT), voir `THIRD_PARTY_NOTICES.md`.*

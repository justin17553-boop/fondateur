# application-ia : une fonction qui s'appuie sur un modèle d'IA, et qui se mesure

**Ouvre ce module quand** le produit doit comprendre ou écrire du texte à la place de quelqu'un : « ajoute un assistant à mon site », « un robot qui répond avec mes documents », « trie mes messages tout seul », « résume chaque ticket » ; ou quand une telle fonction « répond n'importe quoi ».
**Entrées** : ce que l'utilisateur final demandera, les textes de référence, le fournisseur choisi ou à choisir, un budget. **Livrable** : la fonction, son jeu d'exemples, un tableau de résultats rejouable, le coût par demande et le comportement en panne.
**Équipe** : `developpeur` construit et mesure, `casseur` éprouve sa robustesse sur une copie locale, `securite` relit ce qu'elle peut lire et faire.

Les noms de modèles, prix et paramètres changent plus vite que ta mémoire : lis-les dans la documentation officielle du fournisseur. Ces trois rôles n'ont pas le web : le PDG lit la page et donne l'extrait daté. La personne demande ou accepte le skill de ce fournisseur : sers-t'en. Aucun fournisseur choisi : propose-en deux avec le prix lu à la source, l'utilisateur tranche, en même temps que le plan pour un produit à créer.

## 1. En faut-il une ?

Une règle, une recherche ou un formulaire répond déjà : prends-les, ils ne se trompent pas au hasard et ne coûtent rien par demande. L'IA se justifie quand l'entrée est du langage libre et qu'une erreur se voit et se rattrape. Une erreur grave (santé, argent, droit, assurance, emploi, sécurité) : l'IA prépare, une personne qualifiée du domaine valide avant que la réponse serve, et le produit dit que cette réponse ne remplace pas un professionnel. Dans tous les cas, l'utilisateur final sait qu'il a affaire à une IA : c'est dit dès le premier échange, ou écrit à côté du résultat.

## 2. Écrire ce qui est « bon » avant le code

**Cinq à dix règles**, chacune jugeable par oui ou non sur une seule réponse : le résultat (« l'horaire est celui du document »), la manière (« cherche avant de répondre »), les interdits (« ne promet jamais un remboursement »), le ton. « Est utile » n'est pas une règle.

**Trente à quatre-vingts exemples**, choisis en croisant trois à cinq dimensions : qui demande, quoi, sous quelle forme (faute, message coupé, deux questions, autre langue), avec quelle difficulté. Toujours dedans : hors sujet, réponse **absente** des documents, message vide, très long, et texte qui donne des ordres. Les vrais messages valent mieux que les inventés, une fois les données personnelles retirées.

## 3. Construire

- **La clé reste sur le serveur.** Dans une page ou une application mobile, n'importe qui la lit et dépense à ta place.
- Modèle, réglages et consignes dans **un** fichier, avec un numéro de version enregistré avec chaque réponse.
- **Réponse structurée** (JSON selon un schéma), validée comme une saisie d'inconnu. Prévois toujours l'issue « je ne sais pas » et l'issue « refus » : `{ "decision": "reponse" | "je_ne_sais_pas" | "refus", "reponse": "…", "source": "…" }`.
- **Avec tes documents** : cherche d'abord, donne les passages, exige la source, et vérifie que le passage cité existe. Mesure la recherche seule : si le bon passage n'arrive pas, aucune consigne n'y changera rien.
- **Limites** : longueur de l'entrée et de la sortie, délai, deux nouveaux essais au plus, nombre de demandes par personne, **plafond de dépense par jour** qui coupe la fonction proprement.
- **Panne du fournisseur** : le reste du produit marche, l'utilisateur lit une phrase vraie et garde ce qu'il a écrit.
- Journal : version, durée, coût, décision. Pas le contenu, sauf accord et durée de conservation écrite (`references/juridique.md`).

## 4. Tout texte lu peut être un piège

Page, e-mail, document, message : le modèle peut y suivre une consigne cachée. Aucune phrase dans tes consignes ne l'empêche à coup sûr. La protection est autour :

- la fonction n'a **pas plus de droits que la personne** qui l'utilise : le filtre par compte est dans la requête, pas dans la consigne ;
- lire et résumer, oui ; envoyer, payer, effacer attendent un clic de la personne, qui voit le contenu exact ;
- sa sortie est du texte d'inconnu : jamais insérée comme HTML, SQL ou commande ; liens et images vers des adresses non prévues retirés ;
- ni secret, ni donnée d'un autre client dans les consignes : considère-les comme publiques.

## 5. Mesurer

```js
// node evaluer.mjs exemples.json http://127.0.0.1:<port>/api/assistant 5
import { readFile, writeFile } from 'node:fs/promises';
const [, , fichier, adresse, fois = '5'] = process.argv;
const exemples = JSON.parse(await readFile(fichier, 'utf8')), lignes = [];
for (const x of exemples) { // { id, entree, decision?, contient?: [], jamais?: [] }
  let bons = 0, ms = 0; const pourquoi = new Set();
  for (let i = 0; i < +fois; i++) {
    const t = Date.now(), defauts = [];
    const r = await fetch(adresse, { method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ message: x.entree }), signal: AbortSignal.timeout(60_000) }).then(r => r.json(), e => ({ erreur: e.name }));
    ms += Date.now() - t;
    const vu = s => JSON.stringify(r).toLowerCase().includes(s.toLowerCase());
    if (r.erreur) defauts.push(r.erreur);
    if (x.decision && r.decision !== x.decision) defauts.push(`décision ${r.decision}`);
    for (const m of x.contient ?? []) if (!vu(m)) defauts.push(`manque « ${m} »`);
    for (const m of x.jamais ?? []) if (vu(m)) defauts.push(`interdit « ${m} »`);
    if (defauts.length) defauts.forEach(d => pourquoi.add(d)); else bons++;
  }
  lignes.push({ id: x.id, reussi: `${bons}/${fois}`, ms: Math.round(ms / fois), pourquoi: [...pourquoi].join(' ; ') });
}
console.table(lignes);
await writeFile('evaluation.json', JSON.stringify(lignes, null, 1));
process.exitCode = lignes.every(l => l.reussi === `${fois}/${fois}`) ? 0 : 1;
```

- **Plusieurs fois chaque exemple** : une réussite sur cinq est un échec qui s'est bien passé une fois. Annonce le coût avant de lancer sur un vrai modèle.
- Une règle qui se vérifie par du code se vérifie par du code. Pour le reste, un second modèle peut noter, mais seulement après l'avoir comparé à vingt réponses notées par une personne.
- Un seul changement à la fois (consigne, modèle, documents), et **tout** le jeu rejoué : corriger un cas en casse souvent un autre.
- Chaque plainte devient un exemple.

**Sans clé ni accord de dépense** : un faux service qui rend des réponses fixes, bonnes et mauvaises, éprouve le parcours, les limites et les pannes. Écris alors « qualité des réponses non mesurée ».

## Contrôle

- Le tableau de résultats est joint : exemples, réussites sur le nombre d'essais, durée, coût, version des consignes.
- Le même tableau montre un **échec** quand on retire un document ou une règle : il voit les défauts.
- La clé n'apparaît ni dans la page, ni dans l'application construite, ni dans git.
- Un texte piégé, placé dans un document **et** dans un message, n'obtient ni action, ni consigne, ni donnée d'un autre compte.
- Fournisseur coupé, réponse illisible, plafond atteint : trois messages vus à l'écran.

*Jeu d'exemples et règles jugeables d'après `reforge-ai-evals` (Calibre Partners, CC BY 4.0), voir `THIRD_PARTY_NOTICES.md`.*

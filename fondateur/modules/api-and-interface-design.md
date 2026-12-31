# api-and-interface-design : un contrat que les clients existants supportent

**Ouvre ce module quand** on dit « ajoute un champ à l'API », « notre application doit parler à leur logiciel », « ouvre ces données à un partenaire », ou avant de changer une route, un webhook (appel envoyé par un autre service), un fichier d'échange ou un composant partagé.
**Entrées** : le besoin, le contrat actuel, la liste des clients avec ce que chacun envoie et lit. **Livrable** : le contrat écrit avant le code, un exemple par réponse et par erreur, et le tableau « ce changement casse-t-il un client ? » rempli.
**Équipe** : `developpeur` conçoit et réalise, `gardien` contrôle le contrat face aux clients existants et aux refus attendus.

La forme d'une erreur, les statuts et la validation à l'entrée sont fixés dans `references/api-automatisation.md`. Ici, on s'occupe de ce qui dure : la compatibilité, les conventions et les demandes rejouées.

## 1. Partir des clients

- Un client par ligne : qui, quelle version, quels champs il envoie, quels champs il lit, peux-tu le mettre à jour ? Une application déjà installée ou un partenaire : non.
- Enregistre de vraies réponses d'aujourd'hui, sur une copie locale aux données fictives. Ce sont les témoins de la comparaison finale.
- **Tout ce qui s'observe finit par servir à quelqu'un** : l'ordre d'une liste, le texte d'une erreur, un champ absent plutôt que vide. N'expose que ce que tu acceptes de tenir.

## 2. Ce qui casse, ce qui ne casse pas

Le sens compte : le même changement peut être sans danger à l'aller et casser au retour.

| Changement | Dans ce que le client envoie | Dans ce que le client reçoit |
|---|---|---|
| Ajouter un champ facultatif | sûr, avec une valeur par défaut écrite | sûr si le client ignore l'inconnu : vérifie-le |
| Ajouter un champ obligatoire, ou rendre obligatoire un champ existant | **casse** | sûr |
| Rendre un champ facultatif, ou autoriser `null` | sûr | **casse** |
| Retirer ou renommer | casse si l'inconnu est refusé, sinon perd la donnée sans le dire | **casse** |
| Changer type, unité, format de date | **casse** | **casse** |
| Ajouter une valeur à une liste fermée | sûr | **casse** un client strict (application mobile, `switch` sans cas par défaut) |
| Resserrer une limite | **casse** | sûr |
| Élargir une limite | sûr | peut casser (colonne trop courte, affichage coupé) |
| Changer tri, taille de page, statut ou code d'erreur | ne concerne pas l'envoi | casse souvent, sans bruit |

**Règle : ajoute, ne remplace pas.** Un sens nouveau prend un nom nouveau. Une seconde version complète (`/v2`) double l'entretien : ne l'ouvre que si l'ajout est impossible, et écris tout de suite la fin de la première (`modules/deprecation-and-migration.md`).

## 3. Écrire le contrat

Pour chaque opération : qui a le droit de l'appeler, entrée avec limites, réponse, chaque erreur, rejouable ou non. L'entrée et la sortie sont **deux types** : le client n'envoie jamais ce que le serveur décide.

```ts
type CreerDevis = { titre: string; montantCentimes: number; echeance?: string };  // 1 à 200 car. ; entier >= 0 ; AAAA-MM-JJ
type Devis = CreerDevis & { id: string; creeLe: string } & (                      // date et heure UTC, ISO 8601
  | { statut: 'brouillon' }
  | { statut: 'envoye'; envoyeLe: string }
  | { statut: 'refuse'; motif: string });                                         // impossible : refusé sans motif
type Page<T> = { data: T[]; page: number; taille: number; total: number };
```

| Point | Convention, sauf si le projet en a déjà une |
|---|---|
| Route | noms au pluriel, sans verbe : `GET /devis`, `POST /devis`, `GET /devis/:id/lignes` |
| Champs | une seule casse partout ; `est…`, `a…` pour un vrai ou faux |
| Argent | entier dans la plus petite unité (centimes pour l'euro), plus la devise |
| Identifiant | texte, jamais un nombre que le client pourrait calculer |
| Vide | choisis entre absent, `null` et `""`, et écris-le |
| `PATCH` | seul ce qui est fourni change ; absent veut dire « ne touche pas » |
| `DELETE` | réussit aussi si c'est déjà supprimé |
| Liste | taille maximale imposée par le serveur, tri **stable** (ajoute l'identifiant en dernier critère), sinon des lignes sautent d'une page à l'autre |

La réponse d'un service tiers est une donnée non fiable : vérifie sa forme avant de t'en servir.

Hors du web, même méthode. Un CSV déposé chaque nuit est une interface : en-têtes, séparateur, encodage, format des nombres. Une fonction ou un composant partagé aussi.

## 4. Supporter les demandes rejouées

Après un délai dépassé, le client renvoie. Pour un paiement, une commande, un e-mail ou toute création, il joint une **clé d'idempotence** : la même clé donne une seule exécution. (L'en-tête `Idempotency-Key` est d'usage courant. Fin 2026, c'est encore un projet de norme : à vérifier sur datatracker.ietf.org, site de l'IETF.)

- La clé naît **une fois par intention**, chez le client, et resservira à chaque essai. Pas de nouvelle clé à chaque essai, pas d'heure dedans, pas « compte + montant » : deux achats identiques et voulus fusionneraient.
- Elle est unique **par compte** : sinon un compte pourrait recevoir la réponse d'un autre.
- On la réserve d'un seul geste, par une contrainte d'unicité. « Je regarde, puis j'écris » laisse passer deux demandes simultanées.

```js
// cles (compte, cle, empreinte, etat, statut, reponse), UNIQUE (compte, cle). empreinte : SHA-256 du corps reçu
function reserver(db, compte, cle, empreinte) {
  try {
    db.prepare("INSERT INTO cles (compte, cle, empreinte, etat) VALUES (?, ?, ?, 'en_cours')").run(compte, cle, empreinte);
    return { premier: true };
  } catch (e) { if (!/UNIQUE/.test(e.message)) throw e; }
  const vu = db.prepare('SELECT * FROM cles WHERE compte = ? AND cle = ?').get(compte, cle);
  if (vu.empreinte !== empreinte) return { statut: 422, code: 'CLE_REUTILISEE' };  // même clé, autre contenu
  if (vu.etat === 'en_cours') return { statut: 409, code: 'DEJA_EN_COURS' };
  return { statut: vu.statut, corps: vu.reponse };                                 // même réponse que la première fois
}
```

- `premier` : fais le travail. L'appel extérieur a **trois** issues. Réussi ou refusé : enregistre l'état et la réponse, que les essais suivants recevront. **Inconnu** (délai dépassé) : laisse `en_cours` et interroge le service, ne relance jamais à l'aveugle.
- Garde les clés plus longtemps que la plus longue chaîne de reprises. Une file qui rejoue pendant sept jours demande plus de sept jours.
- Une opération sans clé porte « ne pas relancer » dans le contrat.

## Contrôle

- Les demandes enregistrées des clients actuels, rejouées sans modification sur la nouvelle version, rendent les mêmes statuts et les mêmes champs.
- Chaque ligne de différence entre l'ancien et le nouveau contrat est classée « sûr » ou « casse » ; chaque « casse » renvoie à un plan de transition.
- Chaque opération a un exemple de réussite et un par erreur, obtenus d'un vrai appel local.
- Deux demandes simultanées avec la même clé créent une seule ligne ; la même clé avec un autre contenu rend 422 ; la même clé d'un autre compte ne rend pas la réponse du premier.
- La page 2 ne répète aucune ligne de la page 1 ; une taille au-dessus du maximum est ramenée ou refusée, comme écrit.
- Ce que le serveur décide (`id`, dates, propriétaire, statut) ne change pas quand le client l'envoie.

*Adapté de `api-and-interface-design` (Addy Osmani, MIT), voir `THIRD_PARTY_NOTICES.md`.*

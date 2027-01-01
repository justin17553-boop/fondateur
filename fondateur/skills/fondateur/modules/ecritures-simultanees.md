# ecritures-simultanees : deux personnes, la même seconde, une seule place

**Ouvre ce module quand** un nombre limité se partage ou qu'une action ne doit avoir lieu qu'une fois : stock, places, solde, réservation, paiement ; « deux clients ont eu la dernière place », « il a été débité deux fois », « la commande est en double », événement (webhook) reçu deux fois.
**Entrées** : les écritures concernées, la règle qui ne doit jamais être violée, le moteur de base, le nombre de serveurs. **Livrable** : les écritures corrigées, la règle aussi dans la base, et une rafale rejouable qui échouait avant et passe après.
**Équipe** : `developpeur` écrit et corrige, `casseur` lance la rafale et compte dans la base.

Sur une copie locale, avec des données fictives et un faux service de paiement.

## 1. Voir le défaut

Lire, décider dans le programme, puis écrire : entre les deux, un autre a lu la même valeur.

```js
const { places } = await lire(seance);              // 20 personnes lisent « 5 »
if (places >= 1) await ecrire(seance, places - 1);  // 20 personnes écrivent « 4 »
```

**Mesuré : 20 demandes ensemble pour 5 places, 20 acceptées**, avec PostgreSQL comme avec SQLite. Les tests ordinaires, joués l'un après l'autre, passent tous. Un verrou en mémoire n'aide pas : il disparaît au second serveur, au redémarrage, à la fonction hébergée.

## 2. Mettre la condition dans l'écriture

| Situation | Écriture | Puis |
|---|---|---|
| place, stock, solde | `update seances set places = places - $1 where id = $2 and places >= $1` | 0 ligne touchée → 409, « complet » |
| une seule fois | clé unique, `insert … on conflict (cle) do nothing` | 0 ligne → rendre le résultat déjà enregistré |
| changement d'état | `update commandes set statut = 'payee' where id = $1 and statut = 'en_attente'` | 0 ligne → déjà traitée, ou état inattendu : le lire et le dire |
| deux personnes modifient une fiche | `… where id = $1 and version = $2`, avec `version = version + 1` | 0 ligne → « modifiée entre-temps », montrer les deux |
| plusieurs lignes ensemble (virement) | transaction, `select … where id in (…) order by id for update` | **toujours le même ordre**, sinon les deux s'attendent et la base en tue une |
| créneaux qui ne se chevauchent pas | contrainte `exclude using gist (salle with =, periode with &&)` (PostgreSQL, extension `btree_gist`) | erreur de contrainte → 409 |

Regarde **toujours** le nombre de lignes touchées : une mise à jour qui ne trouve rien n'est pas une erreur pour la base. Et mets la règle derrière, dans la table : `check (places >= 0)`, `unique (…)`. Le jour où quelqu'un écrira une autre route, elle tiendra.

**SQLite** n'a qu'un écrivain à la fois : `pragma journal_mode = wal`, `pragma busy_timeout = 5000`, et `begin immediate` pour lire puis écrire. Avec un simple `begin`, l'attente ne sert à rien : « database is locked » pour 16 demandes sur 20. **MySQL** : `on duplicate key update id = id`, pas `insert ignore`, qui cache d'autres erreurs.

## 3. Un service extérieur au milieu

Paiement, e-mail, transporteur : ils ne s'annulent pas avec la transaction, et leur réponse peut se perdre alors que l'action a eu lieu.

1. **Enregistre l'intention** : la ligne « en_attente », et valide-la.
2. **Appelle hors de toute transaction**, avec une clé d'idempotence tirée de **ton** identifiant (`commande-42`), la même à chaque nouvel essai. Jamais une clé tirée au hasard à chaque appel.
3. **Enregistre le résultat**, avec la condition d'état. Une panne d'enregistrement ne doit pas passer pour un paiement refusé.
4. Un rattrapage reprend les « en_attente » de plus de dix minutes : il **demande** l'état au service avant de recommencer.

**Événements reçus.** Ils arrivent deux fois, et dans le désordre. Vérifie la signature sur le corps brut, enregistre l'identifiant de l'événement avec `unique` **dans la même transaction** que son effet, puis réponds 200. Un « payé » reçu après un « remboursé » ne rouvre rien : la condition d'état s'en charge.

**Suivre un état** (colis, réparation, dossier, prêt). L'écran envoie un événement, avec une clé créée sur l'appareil, son heure et son auteur ; le serveur vérifie la transition et calcule l'état. Événement et état s'écrivent dans la même transaction. On n'efface pas : une erreur se corrige par un nouvel événement. Une preuve de remise (nom, signature, photo) ne garde que ce qui sert, réduite, sans position cachée dans le fichier, avec une durée de conservation que `juriste` propose et que la personne fait valider par un professionnel du droit.

**Côté écran**, un bouton désactivé après l'appui évite des doublons, mais ne protège rien : retour arrière, second onglet et réseau qui coupe passent à côté. Le navigateur envoie une clé créée à l'ouverture du formulaire.

## 4. La rafale

```js
// node rafale.mjs http://127.0.0.1:<port>/api/reservations 20 '{"seance":1,"places":1}' [jeton d'un compte fictif]
const [, , adresse, combien = '20', corps = '{}', jeton = ''] = process.argv;
if (!['127.0.0.1', 'localhost'].includes(new URL(adresse).hostname)) throw new Error('copie locale seulement');
const envoi = () => fetch(adresse, { method: 'POST', body: corps, signal: AbortSignal.timeout(10_000),
  headers: { 'content-type': 'application/json', ...(jeton && { authorization: `Bearer ${jeton}` }) } })
  .then(r => r.status, e => e.name);
const bilan = {};
for (const s of await Promise.all(Array.from({ length: +combien }, envoi))) bilan[s] = (bilan[s] ?? 0) + 1;
console.log(bilan);
```

Attendu pour 5 places : `{ '201': 5, '409': 15 }`, **et** cinq réservations, zéro place restante dans la base. Compte dans la base : les réponses peuvent être justes et les données fausses. Joue-la d'abord sur le code d'origine : si elle passe déjà, elle ne prouve rien, ajoute une pause de quelques millisecondes entre la lecture et l'écriture, sur une copie. Un serveur qui tournera en deux exemplaires s'essaie avec deux.

## Contrôle

- La rafale **échouait** sur le code d'origine et passe cinq fois de suite sur le code corrigé ; les deux sorties sont gardées.
- Le compte en base correspond : lignes créées, reste, somme des mouvements.
- Même clé envoyée dix fois : une seule ligne, la même réponse.
- Service extérieur coupé après l'action : au nouvel essai, un seul effet.
- La contrainte dans la table refuse aussi une écriture directe.
- Toutes les routes qui touchent ce nombre sont passées en revue : `git grep` sur la table et la colonne.

*Adapté de `data-integrity` (globalmpc/backendskills, MIT), voir `THIRD_PARTY_NOTICES.md` ; mesures faites pour Fondateur.*

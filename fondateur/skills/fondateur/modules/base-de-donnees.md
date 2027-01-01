# base-de-donnees : des tables justes, des changements qui reviennent en arrière

**Ouvre ce module quand** des données doivent durer : « crée la base », « ajoute une table », « il me faut un nouveau champ », « la liste met dix secondes à s'ouvrir », « j'ai des doublons », « on a perdu des lignes ».
**Entrées** : ce qu'on garde et qui a le droit de le voir, le moteur (PostgreSQL, MySQL, SQLite), le nombre de lignes attendu, les migrations existantes. **Livrable** : le schéma avec ses règles, une migration et son retour joués sur une copie, les requêtes principales mesurées.
**Équipe** : `developpeur` dessine et écrit, `testeur` joue l'aller, le retour et l'aller sur une copie remplie.

Copie remplie de données **fictives**. Une vraie base ne se copie, ne se modifie ni ne se vide sans accord, sauvegarde essayée d'abord. Renommer ou retirer une colonne d'un service en marche : `modules/deprecation-and-migration.md` §3. Places, stocks, soldes : `modules/ecritures-simultanees.md`.

## 1. Mettre les règles dans la base

Le programme change, plusieurs programmes écrivent, un import passe à côté : seule la base voit tout.

```sql
create table factures (
  id             bigint generated always as identity primary key,
  client_id      bigint not null references clients(id),
  numero         text not null,
  total_centimes integer not null check (total_centimes >= 0),
  statut         text not null default 'brouillon' check (statut in ('brouillon', 'envoyee', 'payee')),
  cree_le        timestamptz not null default now(),
  unique (client_id, numero)   -- la règle qui empêche le doublon
);
create index on factures (client_id);
```

- **Argent en centimes entiers**, jamais en décimal flottant. **Dates avec fuseau**, enregistrées en UTC.
- `not null` par défaut. Un vide autorisé veut dire quelque chose de précis : écris quoi.
- **PostgreSQL n'indexe pas une clé étrangère tout seul** : sans l'index, supprimer 100 clients relit toutes les factures 100 fois (1,5 s contre 1 ms, sur 300 000 lignes).
- Un total qui se recalcule ne s'enregistre pas, sauf pièce figée (facture émise).
- Un journal ne se corrige pas, il s'ajoute. Un déclencheur `before update or delete or truncate … for each statement` qui lève une erreur le garantit.
- **SQLite** laisse passer beaucoup : `create table … strict`, sinon `'abc'` entre dans une colonne de nombres ; et `pragma foreign_keys = on` **à chaque ouverture**, car Python et la ligne de commande l'ouvrent éteint (`node:sqlite` l'ouvre allumé).

## 2. Une migration, un fichier, un retour

Garde l'outil du projet (Prisma, Drizzle, Alembic, Django…) et relis le SQL qu'il fabrique. Sans outil : `007_echeance.aller.sql`, `007_echeance.retour.sql`, joués dans l'ordre des numéros. Une migration déjà partagée ne se modifie plus : on en ajoute une.

**Aller, retour, aller**, sur une copie, avec PostgreSQL :

```bash
# bash aller-retour.sh <base de développement> <aller.sql> <retour.sql> <base vide créée pour l'essai>
set -eu; source=$1 aller=$2 retour=$3 copie=$4; T=$(mktemp -d); trap 'rm -r "$T"' EXIT   # la copie temporaire est effacée à la fin
jouer() { psql -q -v ON_ERROR_STOP=1 "$copie" -f "$1" >/dev/null; }
forme() { pg_dump --schema-only --no-owner --restrict-key=essai "$copie"; }
pg_dump --no-owner "$source" > "$T/copie.sql"; jouer "$T/copie.sql"; forme > "$T/avant"
jouer "$aller"; forme > "$T/apres"
jouer "$retour"; forme | diff "$T/avant" - || { echo "RETOUR INCOMPLET"; exit 1; }
jouer "$aller"; forme | diff "$T/apres" - || { echo "SECOND ALLER DIFFÉRENT"; exit 1; }
echo "aller, retour, aller : identiques"
```

Sans `--restrict-key`, deux copies de la même base diffèrent toujours d'une ligne tirée au hasard (versions récentes de `pg_dump`). Le retour rend la **forme**, pas le contenu effacé : compte les lignes avant et après.

## 3. Ce qui bloque une base PostgreSQL en marche

Mesuré ici sur 400 000 lignes ; sur une grosse table, les secondes deviennent des minutes, et tout attend derrière.

| Geste | Effet | À la place |
|---|---|---|
| colonne avec valeur fixe par défaut | 1 ms | rien à changer |
| colonne avec valeur **calculée** (`gen_random_uuid()`) | table réécrite, 700 fois plus long | colonne vide, remplissage par lots, puis valeur par défaut |
| `create index` | écritures bloquées pendant la construction | `create index concurrently`, **seul dans son fichier et hors transaction** |
| contrainte ou clé étrangère | toute la table relue, bloquée | `not valid`, puis `validate constraint` à part |
| `set not null` | table relue, bloquée | `check (x is not null) not valid`, `validate`, puis `set not null` : immédiat |
| n'importe lequel, derrière une longue lecture | **tout le monde attend** | `set lock_timeout = '5s'`, et on recommence |

- Un index `concurrently` interrompu reste là, **invalide** et inutilisé. `if not exists` le croit bon et passe. Cherche-les : `select indexrelid::regclass from pg_index where not indisvalid;`, puis `drop index concurrently`.
- `set local` hors transaction ne fait rien, à part un avertissement.
- Relecture automatique, si squawk est déjà installé : `npx --no-install squawk <fichiers.sql>` dans le projet, ou `squawk <fichiers.sql>` sur la machine (paquet `squawk-cli`, essayé en version 2.77.0). Absent : relis chaque geste avec le tableau ci-dessus, écris « non relu par squawk », et demande à la personne si elle veut l'installer.

## 4. Requête lente

Mesure sur un volume réaliste : cent lignes ne montrent rien. `explain (analyze, buffers) <requête>` **exécute vraiment** la requête : pour un `update` ou un `delete`, entoure de `begin; … rollback;`. Causes habituelles :

- une requête par ligne affichée (compte-les : 1 + N) → une jointure, ou `where id = any($1)` ;
- `Seq Scan` sur une grande table filtrée → index sur les colonnes du filtre, la plus sélective d'abord ;
- page 500 par `offset` → reprendre après la dernière clé vue : `where id > $1 order by id limit 50` ;
- `like '%mot%'` → index `pg_trgm`, ou recherche plein texte.

Un index de plus ralentit chaque écriture : garde-le si la mesure s'améliore.

## 5. Qui lit quoi

Le compte du programme n'est pas propriétaire des tables. Quand le navigateur parle directement à la base (Supabase, Firebase), **les règles d'accès sont la seule porte** : une table sans elles est publique. `alter table … enable row level security`, puis une politique par usage ; essaie avec un compte ordinaire, car le propriétaire passe au travers. **Une vue aussi** : `with (security_invoker = true)`. La clé de service ne quitte jamais le serveur. Plusieurs clients dans la même base : `modules/plusieurs-entreprises.md`. Tables oubliées :

```sql
select relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public' and c.relkind = 'r' and not c.relrowsecurity;
```

## Contrôle

- Aller, retour, aller : identiques, sur une copie **remplie**. Nombre de lignes inchangé.
- Chaque règle refuse une mauvaise ligne : une insertion fausse par contrainte, message relevé.
- Une seconde exécution de la migration ne casse rien, ou s'arrête avec une phrase claire.
- Temps de la requête principale avant et après, sur un nombre de lignes écrit.
- La sauvegarde a été **restaurée** dans une base vide, lignes comptées : une sauvegarde jamais relue n'en est pas une.

*Adapté de `db-migration` et `data-integrity` (globalmpc/backendskills, MIT) ; accès direct à la base d'après `database-sentinel` (Farenhytee, MIT). Voir `THIRD_PARTY_NOTICES.md`.*

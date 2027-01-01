# plusieurs-entreprises : un seul produit, chaque client chez lui

**Ouvre ce module quand** le même produit sert à plusieurs clients séparés : « à vendre à des entreprises », « chaque client ne voit que ses données », « des références selon les entreprises », agences, associations, écoles, cabinets.
**Entrées** : ce qui appartient à une entreprise, qui en fait partie, ce qui diffère de l'une à l'autre. **Livrable** : la première migration, les réglages propres à chacune, l'essai entreprise contre entreprise.
**Équipe** : `developpeur` réalise → `gardien` essaie de passer d'une entreprise à l'autre → `verificateur` retire un verrou et voit l'essai échouer.

**À faire avec la première table**, donc dès le premier lot de code ; les écrans passent avant si la personne l'a choisi. Ajoutée après coup, la séparation touche chaque table, chaque écran et chaque requête.

## 1. Quatre verrous, dès la première table

Avec PostgreSQL. `prive.moi()` rend la personne connectée : `auth.uid()` sur Supabase, sinon une variable que le serveur pose au début de chaque transaction, avec `select set_config('app.personne', $1, true)`. Ce `true` l'efface à la fin ; avec `set`, elle resterait sur la connexion, pour la demande suivante.

```sql verrous
create schema prive;
create table entreprises (id uuid primary key default gen_random_uuid(), nom text not null);
create table membres (entreprise_id uuid not null references entreprises, personne_id uuid not null,
  role text not null default 'membre', primary key (entreprise_id, personne_id));
create function prive.moi() returns uuid language sql stable
  as $$ select nullif(current_setting('app.personne', true), '')::uuid $$;
create function prive.mes_entreprises() returns setof uuid language sql stable security definer set search_path = ''
  as $$ select entreprise_id from public.membres where personne_id = prive.moi() $$;
create function prive.entreprise_fixe() returns trigger language plpgsql
  as $$ begin if new.entreprise_id is distinct from old.entreprise_id then raise exception 'une ligne ne change pas d''entreprise'; end if; return new; end $$;

create table colis (id uuid primary key default gen_random_uuid(), entreprise_id uuid not null references entreprises,
  code text not null, etat text not null default 'attendu',
  unique (entreprise_id, id), unique (entreprise_id, code));                                   -- 1. l'entreprise dans chaque unicité
create table evenements (id uuid primary key default gen_random_uuid(), entreprise_id uuid not null, colis_id uuid not null,
  quoi text not null, foreign key (entreprise_id, colis_id) references colis (entreprise_id, id));  -- 2. et dans chaque lien

-- 3. et 4. pour chaque table : la règle par ligne, puis l'entreprise qui ne change pas
alter table colis enable row level security;
create policy chez_soi on colis to application
  using (entreprise_id in (select prive.mes_entreprises())) with check (entreprise_id in (select prive.mes_entreprises()));
create trigger fixe before update on colis for each row execute function prive.entreprise_fixe();
alter table evenements enable row level security;
create policy chez_soi on evenements to application
  using (entreprise_id in (select prive.mes_entreprises())) with check (entreprise_id in (select prive.mes_entreprises()));
create trigger fixe before update on evenements for each row execute function prive.entreprise_fixe();

alter table membres enable row level security;                                                  -- sans règle, donc fermée, même si un droit traîne
alter table entreprises enable row level security;
create policy la_sienne on entreprises for select to application using (id in (select prive.mes_entreprises()));

revoke all on all tables in schema public from public;
grant usage on schema prive to application;
grant select, insert, update, delete on colis, evenements to application;
grant select on entreprises to application;                                                     -- nom, logo, couleur de la sienne ; membres, jamais
```

`application` est le rôle du programme (`authenticated` sur Supabase, où l'on retire aussi les droits d'`anon`). Il ne possède pas les tables, et `select rolsuper, rolbypassrls from pg_roles where rolname = current_user` rend faux deux fois : sinon les règles ne jouent pas, et rien n'avertit. Le programme se connecte avec le compte qui a créé les tables, comme souvent hors de Supabase : crée un second rôle (`create role application login`, avant ce bloc) et connecte-le avec lui.

| Verrou oublié | Ce qui fuit |
|---|---|
| l'entreprise dans l'unicité | « ce code existe déjà » : on devine les colis d'un concurrent |
| l'entreprise dans le lien | on accroche un événement au colis d'un autre |
| la règle sur une seule table | tout ce qu'elle contient se lit |
| l'entreprise immuable | qui travaille pour deux entreprises déplace une ligne de l'une à l'autre |

**L'appartenance se lit dans la table `membres`, jamais dans ce que l'écran envoie.** Un rôle retiré prend effet tout de suite.

**Sans règles par ligne** (MySQL, SQLite, ou choix du projet) : une seule porte dans le code, qui ajoute `entreprise_id` à chaque requête, et les verrous 1 et 2 quand même.

## 2. Les portes qu'on oublie

- **Une vue** : `with (security_invoker = true)`, sinon elle montre tout.
- **Ce qui tourne avec la clé de service** : tâche de nuit, événement reçu, import. Aucune règle ne le retient : l'entreprise se vérifie dans le code.
- **Les fichiers** : rangés sous `<entreprise_id>/`, accès vérifié à chaque ouverture, lien de courte durée.
- **Recherche, export, statistiques, cache, moteur hors ligne** : ils lisent à côté. La clé de cache contient l'entreprise.
- **Modifier ou effacer chez un autre ne donne pas d'erreur**, cela touche zéro ligne : relis la ligne rendue, sinon l'écran dit « Enregistré » à tort. **Créer** lève l'erreur 42501 : réponds 403, pas 500.
- **« N'existe pas » et « n'est pas à toi »** donnent la même réponse, sinon on devine ce qu'a le voisin.
- **Une personne membre de deux entreprises** : les règles laissent passer les deux. L'écran dit laquelle est ouverte, et chaque requête filtre dessus (`where entreprise_id = $1 and code = $2`), export et file d'envoi compris.

## 3. Ce qui change d'une entreprise à l'autre est une donnée

Jamais une table, une colonne ni un `if` par client : le programme reste le même pour tous.

- **Références propres** : `references_article (entreprise_id, code, libelle, champs jsonb)`, avec `unique (entreprise_id, code)`. Plusieurs codes pour un article : une table `codes` à part.
- **Règles de lecture propres** : `regles_code (entreprise_id, ordre, type, motif, champ)`. On les essaie dans l'ordre, la première qui convient gagne, et l'écran dit laquelle.
- **Importer un fichier** : d'abord un aperçu (créées, changées, refusées avec la ligne et la raison), puis l'accord. Rejouer le même fichier ne change rien.
- **Nom, logo, couleur** : dans `entreprises`. Contrôle le contraste de la couleur choisie.

Un écran « Références » que l'entreprise remplit elle-même vaut mieux qu'une demande au développeur à chaque ajout.

## 4. L'essai qui prouve

Deux entreprises, Alpha et Bravo, et **au moins une ligne dans chaque table** : une table vide passe tous les essais.

1. Connecté chez Alpha, essaie de lire, créer, modifier, déplacer et effacer chez Bravo, table par table, puis par chaque adresse de l'API avec un identifiant de Bravo.
2. Vérifie que la ligne de Bravo est **intacte**, et que Bravo, lui, y arrive.
3. Ajoute une personne membre des deux, et le même code dans les deux : Alpha ouverte, elle ne lit, ne change et n'exporte rien de Bravo, et ne déplace aucune ligne.
4. **Retire un verrou sur une copie : l'essai doit échouer.** S'il passe encore, il ne prouvait rien : une adresse fausse refuse tout le monde.

PGlite (paquet npm `@electric-sql/pglite`, essayé en 0.6.4) fait tourner un vrai PostgreSQL dans Node, sans serveur de base à installer : assez pour les règles, pas pour la vitesse. Déjà dans le projet : sers-t'en. Absent : joue l'essai sur une base PostgreSQL locale et vide, ou demande à la personne si elle veut ajouter ce paquet.

## Contrôle

- Chaque table qui porte des données de client a `entreprise_id`, ses quatre verrous et son essai. La requête de `modules/base-de-donnees.md` §5 ne rend aucune table sans règle.
- L'essai du §4 a échoué au moins une fois, verrou retiré, et la sortie est dans la note.
- Aucun nom d'entreprise dans le code.
- Une entreprise ajoute une référence, l'autre ne la voit pas.

*Migration écrite pour Fondateur et essayée avec PGlite. Règles reformulées de `saas-multitenant-do-zero` (Jefferson Monteiro), de `multi-tenant-rls` (Kevyn Tintino), tous deux MIT, et de la documentation de Supabase (Apache-2.0), voir `THIRD_PARTY_NOTICES.md`.*

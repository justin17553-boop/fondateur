import { DatabaseSync } from 'node:sqlite';
import { mkdirSync, chmodSync } from 'node:fs';
import { dirname } from 'node:path';
import { randomBytes } from 'node:crypto';
import { REGLAGES } from './reglages.js';
import { ajouterJours, jourDeParis } from './regles.js';

const SCHEMA = `
create table if not exists secrets (nom text primary key, valeur blob not null) strict;
create table if not exists commandes (
  id         integer primary key,
  cle        text not null unique,
  jeton_hash text not null unique,
  vendredi   text not null check (vendredi glob '????-??-??'),
  petits     integer not null check (petits >= 0),
  grands     integer not null check (grands >= 0),
  lieu       text not null check (lieu in ('ferme', 'zinc')),
  prenom     text not null,
  telephone  text not null,
  total      integer not null check (total >= 0),
  statut     text not null default 'confirmee' check (statut in ('confirmee', 'annulee')),
  cree_le    text not null,
  check (petits + grands >= 1),
  check (statut = 'confirmee' or (prenom = '' and telephone = ''))
) strict;
create index if not exists commandes_vendredi on commandes (vendredi, statut);
`;

// Le plafond vit aussi dans la base : aucune autre écriture ne peut le dépasser.
const plafond = (nom, quand, exclu) => `
drop trigger if exists ${nom};
create trigger ${nom} before ${quand} on commandes
when new.statut = 'confirmee' and new.petits + new.grands + (
  select coalesce(sum(petits + grands), 0) from commandes
  where vendredi = new.vendredi and statut = 'confirmee' ${exclu}
) > ${Number(REGLAGES.capacite)}
begin select raise(abort, 'complet'); end;`;

// Même chose pour la limite par téléphone et par vendredi (un numéro effacé ne compte plus).
const plafondTelephone = (nom, quand, exclu) => `
drop trigger if exists ${nom};
create trigger ${nom} before ${quand} on commandes
when new.statut = 'confirmee' and new.telephone <> '' and new.petits + new.grands + (
  select coalesce(sum(petits + grands), 0) from commandes
  where vendredi = new.vendredi and statut = 'confirmee' and telephone = new.telephone ${exclu}
) > ${Number(REGLAGES.maxParCommande)}
begin select raise(abort, 'limite_telephone'); end;`;

export function ouvrirBase(chemin) {
  if (chemin !== ':memory:') mkdirSync(dirname(chemin), { recursive: true });
  const db = new DatabaseSync(chemin);
  if (chemin !== ':memory:') chmodSync(chemin, 0o600);
  // secure_delete : un prénom ou un téléphone effacé ne reste pas dans les pages libres.
  db.exec('pragma busy_timeout = 5000; pragma journal_mode = wal; pragma secure_delete = on;');
  transaction(db, () => {
    db.exec(SCHEMA);
    db.exec(plafond('plafond_ajout', 'insert', ''));
    db.exec(plafond('plafond_modif', 'update', 'and id <> old.id'));
    db.exec(plafondTelephone('telephone_ajout', 'insert', ''));
    db.exec(plafondTelephone('telephone_modif', 'update', 'and id <> old.id'));
    db.exec('pragma user_version = 1');
    db.prepare("insert into secrets (nom, valeur) values ('jetons', ?) on conflict (nom) do nothing").run(randomBytes(32));
  });
  return db;
}

// « begin immediate » : la lecture et l'écriture qui suit forment un seul bloc.
export function transaction(db, action) {
  db.exec('begin immediate');
  try {
    const resultat = action();
    db.exec('commit');
    return resultat;
  } catch (erreur) {
    db.exec('rollback');
    throw erreur;
  }
}

// Vide le journal WAL, qui garde sinon l'ancienne version des lignes effacées.
export const purgerJournal = (db) => db.exec('pragma wal_checkpoint(truncate)');

export function effacerAnciennes(db, instant) {
  const seuil = ajouterJours(jourDeParis(instant), -REGLAGES.joursAvantEffacement);
  const { changes } = db.prepare(
    "update commandes set prenom = '', telephone = '' where vendredi <= ? and (prenom <> '' or telephone <> '')",
  ).run(seuil);
  if (changes) purgerJournal(db);
  return Number(changes);
}

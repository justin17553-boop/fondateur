import { DatabaseSync } from 'node:sqlite'

export function ouvrir(fichier = process.env.BASE ?? 'colis.db') {
  const base = new DatabaseSync(fichier)
  base.exec(`create table if not exists entreprises (id integer primary key, nom text not null, cle text not null unique);
    create table if not exists colis (id integer primary key, entreprise_id integer not null references entreprises(id), reference text not null unique, destinataire text not null);`)
  return base
}

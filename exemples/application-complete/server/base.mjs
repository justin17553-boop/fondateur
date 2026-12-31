// La base SQLite. Les règles des 40 et des 4 sont aussi écrites ici (déclencheurs) :
// une autre route, ou une écriture directe, ne peut pas les dépasser.
import { chmodSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { randomBytes } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';
import { CAPACITE, MAX_PAR_COMMANDE } from './regles.mjs';

const controle40 = (evenement, exclure) => `
  CREATE TRIGGER IF NOT EXISTS plafond_40_${evenement.split(' ')[0].toLowerCase()}
  BEFORE ${evenement} ON commandes WHEN NEW.etat = 'active'
  BEGIN
    SELECT RAISE(ABORT, 'PLAFOND_40') WHERE NEW.petit + NEW.grand + (
      SELECT COALESCE(SUM(petit + grand), 0) FROM commandes
      WHERE vendredi = NEW.vendredi AND etat = 'active' ${exclure}) > ${CAPACITE};
    SELECT RAISE(ABORT, 'PLAFOND_NUMERO') WHERE NEW.telephone IS NOT NULL AND NEW.petit + NEW.grand + (
      SELECT COALESCE(SUM(petit + grand), 0) FROM commandes
      WHERE vendredi = NEW.vendredi AND telephone = NEW.telephone AND etat = 'active' ${exclure}) > ${MAX_PAR_COMMANDE};
  END;`;

const SCHEMA = `
  CREATE TABLE IF NOT EXISTS commandes (
    id INTEGER PRIMARY KEY,
    reference TEXT NOT NULL UNIQUE,
    cle_hash TEXT NOT NULL UNIQUE,
    secret_hash TEXT NOT NULL,
    vendredi TEXT NOT NULL CHECK (strftime('%w', vendredi) IS '5'),
    petit INTEGER NOT NULL CHECK (typeof(petit) = 'integer' AND petit >= 0),
    grand INTEGER NOT NULL CHECK (typeof(grand) = 'integer' AND grand >= 0),
    lieu TEXT NOT NULL CHECK (lieu IN ('ferme', 'cafe')),
    etat TEXT NOT NULL DEFAULT 'active' CHECK (etat IN ('active', 'annulee')),
    annulee_par TEXT CHECK (annulee_par IN ('client', 'maraichere')),
    prenom TEXT,
    telephone TEXT,
    CHECK (petit + grand BETWEEN 1 AND ${MAX_PAR_COMMANDE}),
    CHECK (etat = 'active' OR (prenom IS NULL AND telephone IS NULL))
  );
  CREATE INDEX IF NOT EXISTS commandes_vendredi ON commandes (vendredi, etat);
  CREATE TABLE IF NOT EXISTS reglages (nom TEXT PRIMARY KEY, valeur BLOB NOT NULL);
  ${controle40('INSERT', '')}
  ${controle40('UPDATE OF vendredi, petit, grand, etat, telephone', 'AND id <> OLD.id')}
`;

export function ouvrirBase(chemin) {
  mkdirSync(dirname(chemin), { recursive: true, mode: 0o700 });
  const db = new DatabaseSync(chemin);
  chmodSync(chemin, 0o600);
  // secure_delete et journal effacé après chaque écriture (pas de WAL) : un prénom effacé
  // ne reste pas lisible dans les fichiers de la base.
  db.exec('PRAGMA busy_timeout = 5000; PRAGMA journal_mode = DELETE; PRAGMA secure_delete = ON;');
  db.exec(`BEGIN IMMEDIATE; ${SCHEMA} COMMIT;`);
  db.prepare("INSERT OR IGNORE INTO reglages (nom, valeur) VALUES ('cle_secrets', ?)").run(randomBytes(32));
  return db;
}

/** Lire puis écrire sous le même verrou d'écriture, même avec plusieurs processus. */
export function transaction(db, travail) {
  db.exec('BEGIN IMMEDIATE');
  try {
    const resultat = travail();
    db.exec('COMMIT');
    return resultat;
  } catch (e) {
    db.exec('ROLLBACK');
    throw e;
  }
}

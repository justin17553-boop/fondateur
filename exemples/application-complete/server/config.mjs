// Réglages lus dans l'environnement. Une valeur fausse arrête le démarrage.
import { existsSync, realpathSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const RACINE_PROJET = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const LONGUEUR_MDP_MIN = 12;

function entier(env, nom, defaut, minimum) {
  if (env[nom] === undefined || env[nom] === '') return defaut;
  const n = Number(env[nom]);
  if (!Number.isInteger(n) || n < minimum) throw new Error(`${nom} doit être un entier supérieur ou égal à ${minimum}.`);
  return n;
}

// Chemin réel, même si la fin n'existe pas encore.
function reel(chemin) {
  return existsSync(chemin) ? realpathSync(chemin) : join(reel(dirname(chemin)), basename(chemin));
}

export function lireConfig(env, racine = RACINE_PROJET) {
  const donnees = env.XDG_DATA_HOME || join(homedir(), '.local', 'share');
  const base = resolve(env.DB_PATH || join(donnees, 'paniers-lysande', 'paniers.db'));
  if (reel(base).startsWith(reel(racine) + sep)) {
    throw new Error('DB_PATH doit désigner un fichier hors du dossier du projet.');
  }
  const motDePasse = env.MOT_DE_PASSE_GESTION || null;
  if (motDePasse && motDePasse.length < LONGUEUR_MDP_MIN) {
    throw new Error(`MOT_DE_PASSE_GESTION doit compter au moins ${LONGUEUR_MDP_MIN} caractères.`);
  }
  return {
    racine,
    base,
    motDePasse,
    hote: env.HOST || '127.0.0.1',
    port: entier(env, 'PORT', 8787, 0),
    limiteCommandes: entier(env, 'LIMITE_COMMANDES_PAR_HEURE', 20, 1),
    // Au moins 4, pour qu'une commande pleine reste possible.
    limitePaniers: entier(env, 'LIMITE_PANIERS_PAR_ADRESSE', 12, 4),
    limiteEchecs: entier(env, 'LIMITE_ECHECS_MDP', 5, 1),
    relais: entier(env, 'PROXY_DE_CONFIANCE', 0, 0),
    cookieSecure: env.COOKIE_SECURE === '1',
    corsOrigines: (env.CORS_ORIGINES || '').split(',').map((s) => s.trim()).filter(Boolean),
  };
}

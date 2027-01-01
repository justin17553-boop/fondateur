import { readFile, realpath, stat } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { extname, join, sep } from 'node:path';
import { csp } from './securite.js';

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.map': 'application/json; charset=utf-8',
  '.webmanifest': 'application/manifest+json', '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif',
  '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf',
};

// Découpe le chemin demandé ; null si quelque chose peut faire sortir du dossier
// ou désigne un fichier caché.
export function segments(chemin) {
  const sortie = [];
  for (const brut of chemin.split('/')) {
    if (!brut) continue;
    let s;
    try { s = decodeURIComponent(brut); } catch { return null; }
    if (s.startsWith('.') || /[/\\\0]/.test(s)) return null;
    sortie.push(s);
  }
  return sortie;
}

// Fichier ordinaire situé réellement (liens symboliques compris) sous la racine.
async function lire(racine, parties) {
  try {
    const base = await realpath(racine);
    const fichier = await realpath(join(base, ...parties));
    if (!fichier.startsWith(base + sep) || !(await stat(fichier)).isFile()) return null;
    return { fichier, contenu: await readFile(fichier) };
  } catch {
    return null;
  }
}

function empreintesScripts(html) {
  return [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)]
    .filter(([, attributs, corps]) => !/\bsrc\s*=/i.test(attributs) && corps)
    .map(([, , corps]) => `'sha256-${createHash('sha256').update(corps).digest('base64')}'`);
}

// Renvoie { statut, entetes, corps } ou null (introuvable).
export async function fichierPour(chemin, { site, application }) {
  const parties = segments(chemin);
  if (!parties) return null;
  const redirection = (vers) => ({ statut: 308, entetes: { location: vers }, corps: '' });
  let trouve;
  const dansApp = parties[0] === 'app';

  if (dansApp) {
    if (parties.length === 1 && !chemin.endsWith('/')) return redirection('/app/');
    const reste = parties.slice(1);
    if (reste.length) trouve = await lire(application, reste);
    // Repli sur index.html pour les écrans de l'application, jamais pour un fichier absent.
    if (!trouve && !extname(reste.at(-1) ?? '')) {
      trouve = (reste.length && await lire(application, [...reste.slice(0, -1), `${reste.at(-1)}.html`]))
        || await lire(application, ['index.html']);
    }
  } else {
    if (chemin === '/gestion/') return redirection('/gestion');
    if (!parties.length) trouve = await lire(site, ['index.html']);
    else {
      trouve = await lire(site, parties);
      if (!trouve && !extname(parties.at(-1))) {
        trouve = await lire(site, [...parties.slice(0, -1), `${parties.at(-1)}.html`])
          || await lire(site, [...parties, 'index.html']);
      }
    }
  }
  if (!trouve) return null;

  const ext = extname(trouve.fichier).toLowerCase();
  const entetes = {
    'content-type': TYPES[ext] ?? 'application/octet-stream',
    'cache-control': dansApp && parties[1] === '_expo' ? 'public, max-age=31536000, immutable' : 'no-cache',
  };
  if (ext === '.html') entetes['content-security-policy'] = csp(dansApp ? empreintesScripts(trouve.contenu.toString()) : []);
  if (parties[0] === 'gestion' || parties[0] === 'gestion.html') entetes['cache-control'] = 'no-store';
  return { statut: 200, entetes, corps: trouve.contenu };
}

// Fichiers statiques : site/ sur /, app/dist/ sur /app/, gestion/ sur /gestion/.
// Ces dossiers peuvent manquer : la réponse est alors 404.
import { createReadStream } from 'node:fs';
import { realpath, stat } from 'node:fs/promises';
import { extname, join, sep } from 'node:path';
import { pipeline } from 'node:stream';
import { CSP_APPLICATION } from './securite.mjs';

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif',
  '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.pdf': 'application/pdf',
};

/** Segments sûrs du chemin, ou null : ni « .. », ni fichier caché, ni barre inversée, ni octet nul. */
function segments(chemin) {
  let decode;
  try {
    decode = decodeURIComponent(chemin);
  } catch {
    return null;
  }
  if (/[\\\0]/.test(decode)) return null;
  const parts = decode.split('/').filter(Boolean);
  return parts.every((p) => !p.startsWith('.') || p === '.well-known') ? parts : null;
}

/** Le fichier, seulement s'il est réellement (liens symboliques compris) sous la racine. */
async function fichier(racine, parts) {
  try {
    const base = await realpath(racine);
    const reel = await realpath(join(base, ...parts));
    if (reel !== base && !reel.startsWith(base + sep)) return null;
    const infos = await stat(reel);
    return { chemin: reel, infos };
  } catch {
    return null;
  }
}

async function trouver(racine, parts, barreFinale, repli) {
  let f = await fichier(racine, parts);
  if (f?.infos.isDirectory()) {
    if (parts.length && !barreFinale) return { redirection: true };
    f = await fichier(racine, [...parts, 'index.html']);
  }
  if (f?.infos.isFile()) return f;
  const dernier = parts.at(-1);
  if (dernier && !extname(dernier)) {
    const page = await fichier(racine, [...parts.slice(0, -1), `${dernier}.html`]);
    if (page?.infos.isFile()) return page;
    if (repli) return trouver(racine, [], true, false);
  }
  return null;
}

function texte(reponse, statut, message) {
  reponse.writeHead(statut, { 'content-type': 'text/plain; charset=utf-8' });
  reponse.end(message);
}

export function servirStatique(racineProjet) {
  const montages = [
    { prefixe: '/app', racine: join(racineProjet, 'app', 'dist'), repli: true },
    { prefixe: '/gestion', racine: join(racineProjet, 'gestion'), repli: false },
  ];
  const site = { prefixe: '', racine: join(racineProjet, 'site'), repli: false };

  return async function (requete, reponse, chemin) {
    if (requete.method !== 'GET' && requete.method !== 'HEAD') {
      reponse.setHeader('allow', 'GET, HEAD');
      return texte(reponse, 405, 'Méthode non permise.');
    }
    const montage = montages.find((m) => chemin === m.prefixe || chemin.startsWith(`${m.prefixe}/`)) ?? site;
    if (montage.prefixe && chemin === montage.prefixe) {
      reponse.writeHead(308, { location: `${montage.prefixe}/` });
      return reponse.end();
    }
    if (montage.prefixe === '/app') reponse.setHeader('content-security-policy', CSP_APPLICATION);
    const reste = chemin.slice(montage.prefixe.length);
    const parts = segments(reste);
    const f = parts && await trouver(montage.racine, parts, reste.endsWith('/'), montage.repli);
    if (!f) return texte(reponse, 404, 'Page introuvable.');
    if (f.redirection) {
      // « //hote » serait lu comme une autre adresse : on n'en garde qu'une barre.
      reponse.writeHead(308, { location: `${chemin.replace(/^\/+/, '/')}/` });
      return reponse.end();
    }
    const etiquette = `"${f.infos.size.toString(16)}-${Math.floor(f.infos.mtimeMs).toString(16)}"`;
    const entetes = {
      'content-type': TYPES[extname(f.chemin).toLowerCase()] ?? 'application/octet-stream',
      // Les fichiers de l'export Expo portent une empreinte dans leur nom.
      'cache-control': chemin.startsWith('/app/_expo/static/') ? 'public, max-age=31536000, immutable' : 'no-cache',
      etag: etiquette,
    };
    if (requete.headers['if-none-match'] === etiquette) {
      reponse.writeHead(304, entetes);
      return reponse.end();
    }
    reponse.writeHead(200, { ...entetes, 'content-length': f.infos.size });
    if (requete.method === 'HEAD') return reponse.end();
    pipeline(createReadStream(f.chemin), reponse, () => {});
  };
}

// Rend les PNG d'icônes et de démarrage à partir de design/signe.svg, avec un Chrome déjà installé.
//   node outils/rendre-icones.mjs            (CHROME=/chemin/vers/chrome pour un autre navigateur)
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const app = join(dirname(fileURLToPath(import.meta.url)), '..');
const signe = readFileSync(join(app, '..', 'design', 'signe.svg'), 'utf8');
const dessin = signe.slice(signe.indexOf('>') + 1, signe.lastIndexOf('</svg>')).replace(/<!--[\s\S]*?-->/g, '');
// Silhouette de notification : les trois aplats en blanc, sans la bande.
const silhouette = dessin.replace(/<path fill="none"[^>]*\/>/, '').replace(/fill="#[0-9A-Fa-f]{6}"/g, 'fill="#FFFFFF"');
const FOND = '#F5F7EF';
const temporaire = mkdtempSync(join(tmpdir(), 'icones-'));

function rendre(nom, { taille = 1024, part, fond, contenu = dessin }) {
  const cote = Math.round(taille * part);
  const page = join(temporaire, `${nom}.html`);
  writeFileSync(page, `<!doctype html><style>html,body{margin:0;width:${taille}px;height:${taille}px;overflow:hidden;${fond ? `background:${fond}` : ''}}
svg{position:absolute;left:${(taille - cote) / 2}px;top:${(taille - cote) / 2}px}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="${cote}" height="${cote}">${contenu}</svg>`);
  execFileSync(process.env.CHROME ?? '/usr/bin/google-chrome', [
    '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
    `--user-data-dir=${join(temporaire, 'profil')}`, `--window-size=${taille},${taille}`,
    ...(fond ? [] : ['--default-background-color=00000000']),
    `--screenshot=${join(app, 'assets', `${nom}.png`)}`, `file://${page}`,
  ], { stdio: 'ignore', timeout: 60_000 });
}

rendre('icone', { part: 0.68, fond: FOND });
rendre('icone-adaptative', { part: 0.56 });
rendre('icone-notification', { part: 0.9, contenu: silhouette });
rendre('demarrage', { part: 0.8 });
rendre('signe', { taille: 512, part: 1 });
rmSync(temporaire, { recursive: true, force: true });

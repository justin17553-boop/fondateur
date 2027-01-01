// La fenêtre de retouche sur le même petit site écrit avec React, Vue, Svelte, Astro et Next, chacun lancé par son propre serveur de développement.
// Nom partout, titre et phrase à caractères pièges, bouton, produit venu d'une liste, couleur par variable, couleur propre au composant, photo. Le site est ensuite relu sans la fenêtre, puis tout est annulé.
// node projets.mjs <dossier fondateur> [--modules <dossier>] [react vue svelte astro next] ; code 0 si tout est juste.
// Chaque projet installe ses bibliothèques depuis le registre npm, dans un dossier temporaire. Avec --modules, <dossier>/<projet>/node_modules est repris tel quel.
import { createRequire } from 'node:module';
import { execFileSync, execSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
let playwright; try { playwright = createRequire(import.meta.url)('playwright'); } catch { playwright = createRequire(path.join(execSync('npm root -g', { encoding: 'utf8' }).trim(), 'x.js'))('playwright'); }
const args = process.argv.slice(2), ici = args.indexOf('--modules'), MODULES = ici < 0 ? null : path.resolve(args.splice(ici, 2)[1]);
const R = path.resolve(args.shift() || 'fondateur', 'scripts/retoucher.py'), PYTHON = process.env.PYTHON || 'python3', env = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', ASTRO_TELEMETRY_DISABLED: '1' };
delete env.CLAUDE_CODE_REMOTE;

const pause = ms => new Promise(r => setTimeout(r, ms)), aFermer = [];
let faux = 0;
const juge = (nom, vrai, detail = '') => { if (!vrai) faux++; console.log(`${vrai ? 'juste' : 'FAUX '} | ${nom}${vrai ? '' : ' | ' + (typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 600)}`); };
const bientot = async (nom, faire, attendu, delai = 15000) => { let vu; for (const fin = Date.now() + delai; Date.now() < fin; await pause(150)) { try { vu = await faire(); } catch (e) { vu = e.message.split('\n')[0]; } if (attendu(vu)) return juge(nom, true); } juge(nom, false, vu); };
const libre = () => new Promise(ok => { const s = net.createServer().listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); }); });

const CSS = ':root {\n  --miel: #c77700;\n  --fond: #fffaf0;\n}\nbody { margin: 0; font-family: system-ui, sans-serif; background: var(--fond); }\nh1 { color: var(--miel); font-size: 2rem; }\n.carte { padding: 16px; border-radius: 12px; }\n';
const LOCAL = '.accroche { color: #5b4a2f; }\n', MIELS = "const miels = [{ nom: 'Acacia', prix: 8 }, { nom: 'Châtaignier', prix: 9 }];\n";
const RUCHE = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAYAAACNMs+9AAAAFUlEQVR42mNk+M9Qz0AEYBxVSF+FAAhKDveksOjmAAAAAElFTkSuQmCC', 'base64');
const html = (id, script) => `<!doctype html>\n<html lang="fr">\n<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Les Ruchers de Mai</title></head>\n<body><div id="${id}"></div><script type="module" src="${script}"></script></body>\n</html>\n`;
const vite = (nom, paquet) => `import { defineConfig } from 'vite';\nimport ${nom} from '${paquet}';\nexport default defineConfig({ plugins: [${nom}()] });\n`;
const jsx = (classe, pots) => `    <main className="carte">\n      <h1>Les Ruchers de Mai</h1>\n      <p className={${classe}}>Du miel récolté à la main, près d'Angers.</p>\n      <img src="/ruche.png" alt="Une ruche" width={80} height={80} />\n      <ul>{miels.map(m => <li key={m.nom}>{m.nom} : {m.prix} €</li>)}</ul>\n      ${pots}\n    </main>\n`;
const POTS = "import { useState } from 'react';\nexport default function Pots() {\n  const [pots, setPots] = useState(3);\n  return (\n    <>\n      <p>Il reste {pots} pots.</p>\n      <button onClick={() => setPots(pots - 1)}>Réserver un pot</button>\n    </>\n  );\n}\n";
const corps = { debut: '<main class="carte">\n    <h1>Les Ruchers de Mai</h1>\n    <p class="accroche">Du miel récolté à la main, près d\'Angers.</p>\n    <img src="/ruche.png" alt="Une ruche" width="80" height="80">\n' };
const serveurVite = port => ['vite', '--port', port, '--strictPort', '--host', '127.0.0.1'];
// « où » : le fichier où chaque changement doit arriver.
const PROJETS = {
  react: {
    paquets: { react: '19.3.1', 'react-dom': '19.3.1', vite: '7.3.8', '@vitejs/plugin-react': '5.2.0' }, serveur: serveurVite,
    fichiers: { 'vite.config.js': vite('react', '@vitejs/plugin-react'), 'index.html': html('root', '/src/main.jsx'), 'src/style.css': CSS, 'src/App.module.css': LOCAL, 'src/Pots.jsx': POTS,
      'src/main.jsx': "import { createRoot } from 'react-dom/client';\nimport App from './App.jsx';\nimport './style.css';\ncreateRoot(document.getElementById('root')).render(<App />);\n",
      'src/App.jsx': `import Pots from './Pots.jsx';\nimport s from './App.module.css';\n\n${MIELS}\nexport default function App() {\n  return (\n${jsx('s.accroche', '<Pots />')}  );\n}\n` },
    ou: { texte: 'src/App.jsx', bouton: 'src/Pots.jsx', variable: 'src/style.css', couleur: 'src/App.module.css', titre: 'index.html' },
  },
  vue: {
    paquets: { vue: '3.5.48', vite: '6.4.6', '@vitejs/plugin-vue': '5.2.4' }, serveur: serveurVite,
    fichiers: { 'vite.config.js': vite('vue', '@vitejs/plugin-vue'), 'index.html': html('app', '/src/main.js'), 'src/style.css': CSS, 'src/main.js': "import { createApp } from 'vue';\nimport App from './App.vue';\nimport './style.css';\ncreateApp(App).mount('#app');\n",
      'src/App.vue': `<script setup>\nimport { ref } from 'vue';\nconst pots = ref(3);\n${MIELS}</script>\n\n<template>\n  ${corps.debut}    <ul><li v-for="m in miels" :key="m.nom">{{ m.nom }} : {{ m.prix }} €</li></ul>\n    <p>Il reste {{ pots }} pots.</p>\n    <button @click="pots--">Réserver un pot</button>\n  </main>\n</template>\n\n<style scoped>\n${LOCAL}</style>\n` },
    ou: { texte: 'src/App.vue', bouton: 'src/App.vue', variable: 'src/style.css', couleur: 'src/App.vue', titre: 'index.html' },
  },
  svelte: {
    paquets: { svelte: '5.64.0', vite: '6.4.6', '@sveltejs/vite-plugin-svelte': '5.1.1' }, serveur: serveurVite,
    fichiers: { 'vite.config.js': "import { defineConfig } from 'vite';\nimport { svelte } from '@sveltejs/vite-plugin-svelte';\nexport default defineConfig({ plugins: [svelte()] });\n", 'index.html': html('app', '/src/main.js'), 'src/style.css': CSS,
      'src/main.js': "import { mount } from 'svelte';\nimport App from './App.svelte';\nimport './style.css';\nexport default mount(App, { target: document.getElementById('app') });\n",
      'src/App.svelte': `<script>\n  let pots = $state(3);\n  ${MIELS}</script>\n\n${corps.debut}    <ul>{#each miels as m}<li>{m.nom} : {m.prix} €</li>{/each}</ul>\n    <p>Il reste {pots} pots.</p>\n    <button onclick={() => pots--}>Réserver un pot</button>\n</main>\n\n<style>\n  ${LOCAL}</style>\n` },
    ou: { texte: 'src/App.svelte', bouton: 'src/App.svelte', variable: 'src/style.css', couleur: 'src/App.svelte', titre: 'index.html' },
  },
  astro: {
    paquets: { astro: '5.18.2' }, serveur: port => ['astro', 'dev', '--port', port, '--host', '127.0.0.1'],
    fichiers: { 'src/styles/global.css': CSS,
      'src/layouts/Base.astro': '---\nimport \'../styles/global.css\';\nconst { titre } = Astro.props;\n---\n<!doctype html>\n<html lang="fr">\n<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{titre}</title></head>\n<body><slot /></body>\n</html>\n',
      'src/pages/index.astro': `---\nimport Base from '../layouts/Base.astro';\n${MIELS}---\n<Base titre="Les Ruchers de Mai">\n  ${corps.debut}    <ul>{miels.map(m => <li>{m.nom} : {m.prix} €</li>)}</ul>\n    <button>Réserver un pot</button>\n  </main>\n</Base>\n\n<style>\n  ${LOCAL}</style>\n` },
    ou: { texte: 'src/pages/index.astro', bouton: 'src/pages/index.astro', variable: 'src/styles/global.css', couleur: 'src/pages/index.astro', titre: 'src/pages/index.astro' },
  },
  next: {
    paquets: { next: '15.5.31', react: '19.3.1', 'react-dom': '19.3.1' }, serveur: port => ['next', 'dev', '-p', port, '-H', '127.0.0.1'], commun: true,
    fichiers: { 'app/globals.css': CSS, 'app/page.module.css': LOCAL, 'app/Pots.jsx': `'use client';\n${POTS}`,
      'app/layout.jsx': "import './globals.css';\nexport const metadata = { title: 'Les Ruchers de Mai', description: 'Miel de la région d’Angers' };\nexport default function Layout({ children }) {\n  return (\n    <html lang=\"fr\">\n      <body>{children}</body>\n    </html>\n  );\n}\n",
      'app/page.jsx': `import Pots from './Pots';\nimport s from './page.module.css';\n\n${MIELS}\nexport default function Accueil() {\n  return (\n${jsx('s.accroche', '<Pots />')}  );\n}\n` },
    ou: { texte: 'app/page.jsx', bouton: 'app/Pots.jsx', variable: 'app/globals.css', couleur: 'app/page.module.css', titre: 'app/layout.jsx' },
  },
};
const TITRE = "Les Ruchers {de} l'Été & Cie", ACCROCHE = 'Du miel d\'ici, "vrai", à 8 € <le pot>.', MIEL = 'Acacia doux', BOUTON = 'Je réserve', VERSIONS = [];

const nav = await playwright.chromium.launch(); aFermer.push(() => nav.close());
const ouvrir = async url => { const c = await nav.newContext({ viewport: { width: 1360, height: 860 }, locale: 'fr-FR' }), page = await c.newPage(), erreurs = []; page.on('pageerror', e => erreurs.push(e.message)); await page.goto(url, { timeout: 60000 }); return { c, page, erreurs }; };

async function jouer(nom) {
  const P = PROJETS[nom], d = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), `projet-${nom}-`))), fermer = [() => fs.rmSync(d, { recursive: true, force: true })];
  const arbre = (x = '') => fs.readdirSync(path.join(d, x), { withFileTypes: true }).flatMap(e => /^(node_modules|package(-lock)?\.json|\..*|next-env\.d\.ts)$/.test(e.name) ? [] : e.isDirectory() ? arbre(path.join(x, e.name)) : [path.join(x, e.name)]);
  const lire = f => fs.readFileSync(path.join(d, f)), photo = () => Object.fromEntries(arbre().map(f => [f, lire(f).toString('base64')]));
  try {
    for (const [f, t] of Object.entries({ ...P.fichiers, 'public/ruche.png': RUCHE, 'package.json': JSON.stringify({ name: `ruchers-${nom}`, private: true, ...(P.commun ? {} : { type: 'module' }), dependencies: P.paquets }, null, 2) + '\n' })) { fs.mkdirSync(path.dirname(path.join(d, f)), { recursive: true }); fs.writeFileSync(path.join(d, f), t); }
    if (MODULES) { const source = fs.realpathSync(path.join(MODULES, nom, 'node_modules')), la = path.join(d, 'node_modules'); try { execFileSync('cp', ['-al', source, la], { stdio: 'ignore' }); } catch { fs.rmSync(la, { recursive: true, force: true }); fs.cpSync(source, la, { recursive: true }); } } else execSync('npm install --no-audit --no-fund --loglevel=error', { cwd: d, stdio: 'inherit' });
    VERSIONS.push(`${nom} : ${Object.keys(P.paquets).map(x => `${x} ${JSON.parse(fs.readFileSync(path.join(d, 'node_modules', x, 'package.json'), 'utf8')).version}`).join(', ')}`);
    const port = String(await libre()), [outil, ...suite] = P.serveur(port), adresse = `http://127.0.0.1:${port}`, avant = photo();
    const serveur = spawn(path.join(d, 'node_modules/.bin', outil), suite, { cwd: d, env, detached: true, stdio: ['ignore', 'pipe', 'pipe'] }); let dit = ''; serveur.stdout.on('data', x => { dit += x; }); serveur.stderr.on('data', x => { dit += x; }); fermer.push(async () => { try { process.kill(-serveur.pid, 'SIGTERM'); } catch {} await pause(600); });
    await bientot('le serveur du projet répond', async () => (await fetch(adresse)).status, s => s === 200, 90000);
    const fenetre = await new Promise((ok, non) => { const p = spawn(PYTHON, ['-I', R, d, '--sans-ouvrir', '--adresse', adresse], { env }); fermer.push(() => p.kill('SIGTERM')); let s = '', e = ''; p.stderr.on('data', x => { e += x; }); p.stdout.on('data', x => { s += x; const m = /FENÊTRE (http\S+)/.exec(s); if (m) ok(m[1]); }); p.on('exit', c => non(new Error(`la fenêtre s'arrête, code ${c} : ${s}${e}`))); });
    const { c, page, erreurs } = await ouvrir(fenetre), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea, #contenu .trous input').first(), code = f => lire(f).toString('utf8'), de = f => Buffer.from(avant[f], 'base64').toString('utf8');
    const el = { titre: vue.locator('main h1'), accroche: vue.locator('main p').first(), image: vue.locator('main img'), miel: vue.locator('main li').first(), bouton: vue.locator('main button') };
    await bientot('le site s’affiche dans la fenêtre', () => el.titre.innerText(), t => t === 'Les Ruchers de Mai', 60000);

    await page.locator('[data-o=site]').click(); const champs = page.locator('#contenu input[type=text]');
    await bientot('elle propose le nom du site', () => champs.first().inputValue(), v => v === 'Les Ruchers de Mai'); await champs.nth(1).fill('Les Ruchers de Juin'); await page.getByRole('button', { name: 'Changer partout' }).click();
    await bientot('le nom change partout, titre de l’onglet compris', () => [...new Set([P.ou.texte, P.ou.titre])].map(f => code(f)).join(), t => !t.includes('Ruchers de Mai') && t.split('Les Ruchers de Juin').length === 3);
    await bientot('l’écran suit', () => el.titre.innerText(), t => t === 'Les Ruchers de Juin');

    const texte = async (quoi, l, lu, neuf, f) => { const d1 = code(f); await bientot(`${quoi} : le clic le choisit`, async () => { await l.click({ timeout: 3000 }); await pause(400); return zone.inputValue({ timeout: 1000 }); }, v => v === lu); await zone.fill(neuf); await bientot(`${quoi} : écrit dans ${f}`, () => code(f), t => t !== d1); await bientot(`${quoi} : l’écran le montre`, () => l.innerText(), t => t.includes(neuf)); };
    await texte('titre', el.titre, 'Les Ruchers de Juin', TITRE, P.ou.texte); await texte('phrase', el.accroche, "Du miel récolté à la main, près d'Angers.", ACCROCHE, P.ou.texte);
    await texte('bouton', el.bouton, 'Réserver un pot', BOUTON, P.ou.bouton); await texte('produit d’une liste', el.miel, 'Acacia', MIEL, P.ou.texte);

    const couleur = async (quoi, l, neuf, f) => { const d1 = code(f), ligne = page.locator('.couleur').filter({ hasText: /texte/i }).first(); await bientot(`${quoi} : proposée`, async () => { await l.click({ timeout: 3000 }); await pause(400); return ligne.count(); }, n => n === 1); await ligne.locator('input[type=text]').fill(neuf); await bientot(`${quoi} : écrite dans ${f}`, () => code(f), t => t !== d1 && t.includes(neuf)); };
    await couleur('couleur du titre, par sa variable', el.titre, '#0a5a8c', P.ou.variable); await couleur('couleur de la phrase, propre au composant', el.accroche, '#8c0a5a', P.ou.couleur);

    const cliche = Buffer.from((await page.evaluate(() => { const t = document.createElement('canvas'); t.width = 1500; t.height = 1000; const x = t.getContext('2d'); for (let i = 0; i < 60; i++) { x.fillStyle = `hsl(${i * 6} 70% 55%)`; x.fillRect(i * 25, 0, 25, 1000); } return t.toDataURL('image/jpeg', 0.9); })).split(',')[1], 'base64');
    await bientot('photo : le clic la choisit', async () => { await el.image.click({ timeout: 3000 }); await pause(400); return page.locator('#contenu input[type=file]').count(); }, n => n === 1);
    await page.locator('#contenu input[type=file]').setInputFiles({ name: 'mes ruches.jpg', mimeType: 'image/jpeg', buffer: cliche });
    await bientot(`photo : rangée dans le projet, et citée dans ${P.ou.texte}`, () => [arbre('public'), code(P.ou.texte)], ([l, t]) => l.length === 2 && !t.includes('/ruche.png') && t.includes('/' + path.basename(l.find(x => !x.endsWith('ruche.png')))));

    await page.locator('#souhait').click(); await pause(1200);
    const seul = await ouvrir(adresse), vu = async () => seul.page.evaluate(() => { const q = s => document.querySelector(s), c = e => getComputedStyle(e).color; return { onglet: document.title, titre: q('main h1').innerText, phrase: q('main p').innerText, bouton: q('main button').innerText, produit: q('main li').innerText, teintes: [c(q('main h1')), c(q('main p'))], photo: q('main img').naturalWidth > 400 }; });
    const attendu = { onglet: 'Les Ruchers de Juin', titre: TITRE, phrase: ACCROCHE, bouton: BOUTON, produit: `${MIEL} : 8 €`, teintes: ['rgb(10, 90, 140)', 'rgb(140, 10, 90)'], photo: true };
    await bientot('le site relu sans la fenêtre montre tout', vu, v => JSON.stringify(v) === JSON.stringify(attendu), 30000);
    if (nom !== 'astro') { const reste = seul.page.locator('main p').last(); await seul.page.locator('main button').click(); await bientot('et il marche encore', () => reste.innerText(), t => t === 'Il reste 2 pots.'); }
    juge('aucune erreur dans le site', !seul.erreurs.length, seul.erreurs); await seul.c.close();

    for (let i = 0; i < 20 && !await page.locator('#annuler').isDisabled(); i++) { await page.locator('#annuler').click(); await pause(900); }
    await bientot('« Annuler » remet chaque fichier comme avant, à l’octet près', photo, t => JSON.stringify(t) === JSON.stringify(avant)); await bientot('et l’écran aussi', () => el.titre.innerText(), t => t === 'Les Ruchers de Mai', 30000);
    juge('aucune erreur dans la fenêtre', !erreurs.length, erreurs); await c.close();
  } finally { for (const f of fermer.reverse()) await f(); }
}
for (const nom of args.length ? args : Object.keys(PROJETS)) { console.log(`— ${nom}`); try { await jouer(nom); } catch (e) { juge('jusqu’au bout', false, e.message); } }
for (const f of aFermer.reverse()) await f();
console.log(`\nVersions : ${VERSIONS.join(' ; ')}.`); console.log(faux ? `${faux} FAUX` : 'TOUT EST JUSTE');
process.exit(faux ? 1 : 0);

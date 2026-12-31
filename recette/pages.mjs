#!/usr/bin/env node
/* Passe la seule lecture de page du script livré (textes coupés, fenêtres sans nom) sur plusieurs pages, dans un même navigateur.
 *   node pages.mjs <controle_web.mjs> <page.html>…   Rend {page: [défauts]} en JSON.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const [script, ...pages] = process.argv.slice(2);
const source = fs.readFileSync(script, 'utf8'), debut = source.indexOf('function auditer()'), fin = source.indexOf('\n}\n', debut) + 2;
const { chromium } = createRequire(path.join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright');
const nav = await chromium.launch(), bilan = {};
await Promise.all([0, 1, 2].map(async () => {
  for (let p; (p = pages.shift());) {
    const ctx = await nav.newContext({ offline: true }), page = await ctx.newPage(), vus = new Set(); bilan[p] = [];
    // Une page faite pour être imprimée (règle @page) se juge comme elle s'imprime, sur une feuille A4 à l'endroit ou en largeur.
    const texte = fs.readFileSync(p, 'utf8'), feuille = texte.match(/@page\b[^{]*\{[^}]*\}/)?.[0]; if (feuille) await page.emulateMedia({ media: 'print' });
    for (const largeur of feuille ? [/landscape|297mm\s+210mm/.test(feuille) ? 1047 : 718] : [390, 1440]) {
      await page.setViewportSize({ width: largeur, height: 900 }); await page.goto(pathToFileURL(path.resolve(p)).href, { waitUntil: 'load', timeout: 10000 }).catch(() => {}); await page.waitForTimeout(200);
      const lu = await page.evaluate(`(${source.slice(debut, fin)})()`).catch((e) => ({ res: [['coupure', `page illisible : ${String(e.message).split('\n')[0]}`]] }));
      for (const [regle, detail] of lu.res) if ((regle === 'coupure' || detail.startsWith('fenêtre sans nom')) && !vus.has(detail)) { vus.add(detail); bilan[p].push(`${largeur} px : ${detail}`); }
    }
    await ctx.close();
  }
}));
await nav.close();
console.log(JSON.stringify(bilan));

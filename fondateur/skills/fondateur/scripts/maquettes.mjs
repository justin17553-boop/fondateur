#!/usr/bin/env node
/* Essaie toutes les maquettes d'un dossier à la fois : contrôle de page, geste principal, images à montrer.
 *
 *   node maquettes.mjs <dossier> [--sortie dossier de preuves] [--inconnu]
 *
 * Le geste principal est balisé par celui qui dessine : data-geste="1", "2"… sur chaque bouton ou champ, dans l'ordre, data-saisie="…" sur un
 * champ à remplir, data-geste="fin" sur ce qui apparaît quand c'est réussi. Il est joué au doigt à 390 px et à la souris à 1280 px, là où une
 * personne toucherait : si un autre élément recouvre le bouton, c'est lui qui reçoit le geste. Une étape inutile à une largeur est sautée.
 * Écrit <dossier>/apercu.png (les trois premiers écrans, à montrer) et <sortie>/maquettes.png (à regarder d'abord : les mêmes sans couleurs, puis
 * avant et après le geste).
 * Sépare ce que la personne verrait, « DÉFAUT », de ce qui peut attendre la construction, « plus tard » : titres, langue, noms, focus, alternatives.
 * N'ouvre que les fichiers a.html, b.html… du dossier. « --inconnu », pour un dossier reçu : ne lance pas le Playwright qu'il contient. Codes de retour : 0 rien à corriger avant de montrer, 1 défauts visibles, 2 mauvais usage,
 * 3 non exécuté.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execSync, spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const args = process.argv.slice(2), dossier = args[0], ici = path.dirname(fileURLToPath(import.meta.url));
const fichiers = dossier && !dossier.startsWith('--') && fs.existsSync(dossier) && fs.statSync(dossier).isDirectory() ? fs.readdirSync(dossier).filter((f) => /^[a-z]\.html$/.test(f) && !fs.lstatSync(path.join(dossier, f)).isSymbolicLink()).sort() : [];
if (!fichiers.length) { console.error('Usage : maquettes.mjs <dossier> [--sortie dossier]. Le dossier contient a.html, b.html…'); process.exit(2); }
const i = args.indexOf('--sortie'), sortie = path.resolve(i > 0 && args[i + 1] ? args[i + 1] : '.fondateur/preuves/maquettes');

const inconnu = args.includes('--inconnu'), depart = process.cwd(); if (inconnu) process.chdir(ici);  // dossier reçu : ne lance pas le Playwright qu'il contient
let pw;
for (const base of [() => path.join(process.cwd(), 'x.js'), () => path.join(ici, 'x.js'), () => path.join(execSync('npm root -g --no-update-notifier', { cwd: ici, stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(), 'x.js')]) {
  for (const nom of ['playwright', 'playwright-core', '@playwright/test']) { try { pw ??= createRequire(base())(path.basename(path.dirname(base())) === 'node_modules' ? path.join(path.dirname(base()), nom) : nom); } catch { /* essai suivant */ } }
  if (pw) break;
}
process.chdir(depart);
let nav; try { nav = await pw.chromium.launch(); } catch (e) { console.log(`NON EXÉCUTÉ : ${pw ? `le navigateur n'a pas démarré (${String(e.message).split('\n')[0]})` : 'Playwright est absent'}. Aucune maquette n'a été essayée dans un navigateur.`); process.exit(3); }
fs.mkdirSync(sortie, { recursive: true });

const VUES = [{ nom: 'téléphone', width: 390, height: 844, doigt: true }, { nom: 'ordinateur', width: 1280, height: 800, doigt: false }], ATTENTE = 2000;
const INVISIBLES = /^(titres|langue|structure|nom|focus|alternative)\b/;  // défauts réels du produit, sans effet sur le choix d'un style

// Le contrôle de page existant, pour chaque maquette, en parallèle.
const controler = (f) => new Promise((fini) => {
  const p = spawn(process.execPath, [path.join(ici, 'controle_web.mjs'), path.join(dossier, f), '--largeurs', '390,1280', '--sortie', path.join(sortie, f[0]), ...(inconnu ? ['--inconnu'] : [])], { timeout: 90000 }); let texte = '';
  p.stdout.on('data', (d) => { texte += d; });
  const rendre = (code) => { const lus = texte.split('\n').filter((l) => /^(DÉFAUT|NON EXÉCUTÉ)/.test(l)).map((l) => l.replace(/^DÉFAUT /, '')); fini(code === 0 || lus.length ? lus : ['NON EXÉCUTÉ : le contrôle de page s\'est arrêté sans résultat']); };
  p.on('error', rendre); p.on('close', rendre);
});

async function essayer(f, vue) {
  const defauts = [], page = await nav.newPage({ viewport: { width: vue.width, height: vue.height }, hasTouch: vue.doigt, isMobile: vue.doigt, reducedMotion: 'reduce' }); page.setDefaultTimeout(5000);
  page.on('pageerror', (e) => defauts.push(`erreur du programme : ${String(e.message).slice(0, 160)}`));
  const cible = (n) => page.locator(`[data-geste~="${n}"]`).filter({ visible: true }).first(), vu = (n) => cible(n).count().then((k) => k > 0).catch(() => false);
  const attendre = async (...noms) => { for (const t = Date.now(); Date.now() - t < ATTENTE; await page.waitForTimeout(50)) for (const n of noms) if (await vu(n)) return n; return null; };
  await page.goto(pathToFileURL(path.resolve(dossier, f)).href, { waitUntil: 'load' }); await page.waitForTimeout(250);
  const avant = await page.screenshot(), titre = (await page.title()).trim() || f; let joues = 0, apres = null;
  if (!(await page.locator('[data-geste]').count())) defauts.push('geste principal non balisé : ajouter data-geste="1", "2"… et data-geste="fin"');
  else if (await vu('fin')) defauts.push('data-geste="fin" est visible avant le geste : il ne prouve rien');
  else {
    for (let n = 1; n <= 20; n++) {
      const la = await attendre(n, 'fin', n + 1, n + 2); if (la === 'fin') break;
      if (la === null) { defauts.push(n === 1 ? 'geste : la première étape n\'est pas visible' : `geste arrêté après l'étape ${n - 1} : ni l'étape ${n} ni la fin n'apparaissent`); break; }
      n = la; const e = cible(n); await e.scrollIntoViewIfNeeded().catch(() => {});
      const { champ, liste, saisie } = await e.evaluate((x) => ({ champ: x.matches('textarea,[contenteditable],input:not([type=checkbox],[type=radio],[type=button],[type=submit],[type=range],[type=file])'), liste: x.localName === 'select', saisie: x.dataset.saisie ?? x.placeholder ?? '' }));
      const b = await e.boundingBox(); if (!b) { defauts.push(`geste : l'étape ${n} n'a pas de place à l'écran`); break; }
      const [x, y] = [b.x + b.width / 2, b.y + Math.min(b.height / 2, 200)];
      const dessus = await page.evaluate(([x, y, n]) => { const d = document.elementFromPoint(x, y), c = [...document.querySelectorAll(`[data-geste~="${n}"]`)].find((e) => e.checkVisibility?.() ?? true); return !d || !c || c.contains(d) || d.contains(c) || [...(c.labels ?? [])].some((l) => l.contains(d)) || c.closest('label')?.contains(d) || (d.id && c.htmlFor === d.id) ? '' : `<${d.localName}${d.id ? '#' + d.id : ''}> ${(d.textContent || '').trim().slice(0, 30)}`; }, [x, y, n]);
      if (dessus) defauts.push(`geste : l'étape ${n} est recouverte par ${dessus}`);
      if (liste) await e.selectOption(saisie || { index: 1 }).catch(() => defauts.push(`geste : la liste de l'étape ${n} n'a pas le choix attendu`));
      else { await (vue.doigt ? page.touchscreen.tap(x, y) : page.mouse.click(x, y)); if (champ) await e.fill(saisie || 'Essai').catch(() => defauts.push(`geste : le champ de l'étape ${n} ne se remplit pas`)); }
      joues++; await page.waitForTimeout(350);  // le temps d'une personne : un bouton protégé contre le double appui l'accepte
      if (n === 20) defauts.push('geste : plus de vingt étapes');
    }
    await page.waitForTimeout(250); apres = await page.screenshot();
    const casse = (await page.evaluate(() => document.body.innerText)).match(/.{0,30}(?:\bundefined\b|\bNaN\b|\[object \w+\]).{0,20}/); if (casse) defauts.push(`texte cassé après le geste : « ${casse[0].trim()} »`);
  }
  await page.close(); return { titre, avant, apres, joues, defauts: defauts.map((d) => `${vue.nom}, ${d}`) };
}

// Une maquette qui ne se charge pas, ou qui boucle, est nommée ; les autres gardent leur résultat.
const tenter = (f, v) => Promise.race([essayer(f, v), new Promise((_, non) => { setTimeout(non, 60000, new Error('la page ne répond plus après 60 s')).unref(); })]).catch((e) => ({ titre: f, joues: 0, defauts: [`${v.nom}, essai interrompu : ${String(e.message).split('\n')[0]}`] }));

let nombre = 0;
try {
  const resultats = await Promise.all(fichiers.map(async (f) => { const [page, ...vues] = await Promise.all([controler(f), ...VUES.map((v) => tenter(f, v))]); return { f, page, vues }; }));
  const img = (b) => (b ? `data:image/png;base64,${b.toString('base64')}` : ''), echapper = (t) => t.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
  const planche = async (corps, largeur, chemin) => { const p = await nav.newPage({ viewport: { width: largeur, height: 600 } }); await p.setContent(`<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;padding:24px;background:#e4e6ea;color:#14161a;font:600 24px/1.25 system-ui,sans-serif}img{display:block;border-radius:14px;box-shadow:0 1px 3px #0003,0 8px 24px #0002}.l{display:flex;gap:24px;align-items:flex-start;margin-bottom:24px}.c{flex:1;min-width:0}.c p{margin:0 0 14px;display:flex;gap:10px;align-items:center}b{flex:none;width:38px;height:38px;border-radius:50%;background:#14161a;color:#fff;display:grid;place-items:center}</style>${corps}`, { waitUntil: 'load' }); fs.rmSync(chemin, { force: true }); await p.screenshot({ path: chemin, fullPage: true }); await p.close(); };
  const nommer = (r) => `<p><b>${r.f[0].toUpperCase()}</b><span>${echapper(r.vues[0].titre)}</span></p>`;
  await planche(`<div class="l" style="margin:0">${resultats.map((r) => `<div class="c">${nommer(r)}<img style="width:100%" src="${img(r.vues[0].avant)}"></div>`).join('')}</div>`, 24 + resultats.length * 384, path.join(dossier, 'apercu.png'));
  const gris = `<p style="margin:0 0 10px">Sans les couleurs : une structure différente pour chacun ?</p><div class="l" style="filter:grayscale(1)">${resultats.map((r) => `<img style="height:460px" src="${img(r.vues[0].avant)}">`).join('')}</div>`;
  await planche(gris + resultats.map((r) => `${nommer(r).replace('<p>', '<p style="display:flex;gap:10px;align-items:center;margin:0 0 10px">')}<div class="l">${r.vues.flatMap((v) => [v.avant, v.apres]).filter(Boolean).map((b) => `<img style="height:500px" src="${img(b)}">`).join('')}</div>`).join(''), 2168, path.join(sortie, 'maquettes.png'));
  for (const r of resultats) {
    const tard = r.page.filter((d) => INVISIBLES.test(d)), tous = [...r.page.filter((d) => !INVISIBLES.test(d)), ...r.vues.flatMap((v) => v.defauts)]; nombre += tous.length;
    console.log(`${r.f[0].toUpperCase()} « ${r.vues[0].titre} » : geste joué en ${r.vues.map((v) => v.joues).join(' et ')} étape(s) au téléphone et à l'ordinateur, ${tous.length ? `${tous.length} défaut(s) à corriger avant de montrer` : 'rien à corriger avant de montrer'}`);
    for (const d of tous) console.log(`  DÉFAUT ${r.f} : ${d}`);
    for (const d of tard) console.log(`  plus tard, à la construction : ${d}`);
  }
  console.log(`À regarder d'abord : ${path.relative(process.cwd(), path.join(sortie, 'maquettes.png'))} (sans couleurs, puis avant et après le geste). À montrer : ${path.join(dossier, 'apercu.png')}`);
  process.exitCode = nombre ? 1 : 0;
} catch (e) { console.log(`NON EXÉCUTÉ : ${String(e.message).split('\n')[0]}`); process.exitCode = 3; } finally { await nav.close(); }

#!/usr/bin/env node
/* La personne devant la fenêtre de retouche. Le programme de la fenêtre l'ouvre par la variable BROWSER, comme un vrai navigateur.
   Elle joue les gestes de « gestes.json », posé à côté, puis ferme. Chaque geste laisse une ligne dans « journal.jsonl » : ce qu'elle a fait, ce que la fenêtre lui a répondu, ce que la page affiche.
   Rendre la main tout de suite est nécessaire : Python attend la fin de la commande qui ouvre le navigateur.
   « personne_fenetre.js seule <page à emporter> <gestes.json> <dossier> » : la même personne sur son téléphone. Elle joue ses gestes dans la page reçue, touche « Terminer », et le message à recopier s'affiche ici. */
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const SEULE = process.argv[2] === 'seule', D = SEULE ? path.resolve(process.argv[5]) : __dirname, url = SEULE ? require('url').pathToFileURL(path.resolve(process.argv[3])).href : process.argv[2];
if (!SEULE && process.argv[3] !== 'suite') { spawn(process.execPath, [__filename, url, 'suite'], { detached: true, stdio: 'ignore' }).unref(); process.exit(0); }

const pause = ms => new Promise(r => setTimeout(r, ms)), t0 = Date.now();
const note = (geste, plus = {}) => fs.appendFileSync(path.join(D, 'journal.jsonl'), JSON.stringify({ t: Math.round((Date.now() - t0) / 100) / 10, geste, ...plus }) + '\n');

(async () => {
  const deja = !SEULE && fs.existsSync(path.join(D, 'journal.jsonl')) && /"geste":"termine"/.test(fs.readFileSync(path.join(D, 'journal.jsonl'), 'utf8'));
  const gestes = deja ? [] : JSON.parse(fs.readFileSync(SEULE ? process.argv[4] : path.join(D, 'gestes.json'), 'utf8'));   // ouverte une seconde fois : elle regarde, et ferme
  const { chromium } = require('playwright'), b = await chromium.launch(), c = await b.newContext(SEULE ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2, locale: 'fr-FR' } : { viewport: { width: 1360, height: 860 }, deviceScaleFactor: 2, locale: 'fr-FR' }), page = await c.newPage(), vue = page.frameLocator('#vue');
  const erreurs = []; page.on('pageerror', e => erreurs.push(e.message.slice(0, 200)));
  await page.goto(url); note('ouvre', { deja });
  await page.waitForFunction(() => document.querySelector('#dit')?.textContent, null, { timeout: 15000 }).catch(() => {});
  await pause(1500);
  const dit = async () => (await page.locator('#dit').textContent()).trim();
  const toucher = async l => { await l.scrollIntoViewIfNeeded().catch(() => {}); await l.click({ timeout: 8000 }); await pause(900); };
  const photo = async nom => { const p = await c.newPage(); await p.setViewportSize({ width: 1600, height: 1067 }); await p.setContent('<body style="margin:0;height:100vh;background:linear-gradient(135deg,#6b8f71,#f2e3c6 60%,#b5651d)"><p style="font:700 90px sans-serif;color:#fff;padding:80px">Photo</p></body>'); const f = path.join(D, nom); await p.screenshot({ path: f, type: 'jpeg', quality: 88 }); await p.close(); return f; };
  const faire = {
    async texte([ou, neuf]) { const l = vue.locator(ou).first(); await toucher(l); await page.locator('#contenu textarea, #contenu .trous input').first().fill(neuf, { timeout: 8000 }); await pause(2500); return { affiche: await l.innerText() }; },
    async couleur([ou, quoi, neuf]) {
      const l = vue.locator(ou).first(); await toucher(l); const champs = page.locator('.couleur');
      for (let i = 0; i < await champs.count(); i++) if (new RegExp(quoi, 'i').test(await champs.nth(i).innerText())) { await champs.nth(i).locator('input[type=text]').fill(neuf); break; }
      await pause(2500); return { affiche: await l.evaluate(e => [getComputedStyle(e).color, getComputedStyle(e).backgroundColor]) };
    },
    async image([ou, nom]) { const l = vue.locator(ou).first(); await toucher(l); const choix = page.waitForEvent('filechooser', { timeout: 8000 }); await page.getByRole('button', { name: /Changer l’image/ }).click(); await (await choix).setFiles(await photo(nom)); await pause(3500); return { affiche: await l.evaluate(e => [e.getAttribute('src'), e.naturalWidth]) }; },
    async nom([neuf]) { await page.locator('[data-o=site]').click(); await pause(800); const ancien = await page.getByLabel(/Nom actuel/i).inputValue(); await page.getByLabel('Nouveau nom').fill(neuf); await pause(800); await page.getByRole('button', { name: 'Changer partout' }).click(); await pause(2500); return { ancien }; },
    /** Écrit à Claude dans la fenêtre, puis attend de la voir passer à « faite », comme une vraie personne. */
    async demande([texte, minutes = 12]) {
      await page.locator('#souhait').fill(texte); await page.locator('#demande button').click(); await pause(1500); note('demande envoyée', { dit: await dit() });
      if (SEULE) return {};
      const fin = Date.now() + minutes * 60000, faite = page.locator('#demandes li.faite', { hasText: texte.slice(0, 40) });
      while (Date.now() < fin && !await faite.count()) await pause(1000);
      await pause(4000); return { faite: await faite.count() > 0, liste: await page.locator('#demandes li').allTextContents() };
    },
  };
  for (const [quoi, ...arguments_] of gestes) {
    try { const r = await faire[quoi](arguments_); note(quoi, { arguments: arguments_, dit: await dit(), ...r }); }
    catch (e) { note(quoi, { arguments: arguments_, rate: e.message.split('\n')[0].slice(0, 300), panneau: (await page.locator('#contenu').innerText().catch(() => '')).replace(/\s+/g, ' ').slice(0, 400) }); }
    await page.screenshot({ path: path.join(D, `${String(gestes.findIndex(g => g[0] === quoi && g[1] === arguments_[0]) + 1).padStart(2, '0')}-${quoi}.png`) }).catch(() => {});
  }
  if (deja) await pause(5000);
  await page.locator('#terminer').click().catch(() => {}); await pause(SEULE ? 600 : 2500);
  if (SEULE) { process.stdout.write(await page.locator('#fin textarea').inputValue()); await page.screenshot({ path: path.join(D, 'message.png') }); }
  note('termine', { erreurs }); await b.close();
})().catch(e => { note('arrêt', { message: e.message.slice(0, 400) }); process.exit(1); });

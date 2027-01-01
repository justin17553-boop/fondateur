/* Une page ouverte d'un double-clic (file://) retrouve-t-elle toujours ce qu'elle a rangé ? memoire-navigateur.mjs [tours par onglet, 20 par défaut]
   Quatre onglets, un vrai profil sur disque. Chacun écrit un nombre, attend une seconde, recharge et relit. Playwright doit être trouvable (voir controle_web.mjs).
   Une relecture vide qui revient au rechargement suivant n'est pas une donnée perdue : c'est le navigateur qui a répondu trop tôt. */
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import fs from 'node:fs'; import http from 'node:http'; import os from 'node:os'; import path from 'node:path';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/x.js')('playwright'), N = +process.argv[2] || 20, d = fs.mkdtempSync(path.join(os.tmpdir(), 'memoire-'));
fs.writeFileSync(path.join(d, 'page.html'), `<!doctype html><meta charset="utf-8"><title>Mémoire</title><p id="n"></p><script>
document.querySelector('#n').textContent = localStorage.length; // une vraie page lit sa mémoire en s'ouvrant
const ouvrir = () => new Promise((ok, non) => { const r = indexedDB.open('essai', 1); r.onupgradeneeded = () => r.result.createObjectStore('t'); r.onsuccess = () => ok(r.result); r.onerror = () => non(r.error); });
const agir = async (mode, faire) => { const b = await ouvrir(), t = b.transaction('t', mode), r = faire(t.objectStore('t')); await new Promise((ok, non) => { t.oncomplete = ok; t.onerror = () => non(t.error); }); b.close(); return r.result; };
window.memoires = { localStorage: { ecrire: (k, v) => localStorage.setItem(k, v), lire: k => localStorage.getItem(k) }, IndexedDB: { ecrire: (k, v) => agir('readwrite', t => t.put(v, k)), lire: k => agir('readonly', t => t.get(k)) } };
</script>`);
const s = http.createServer((q, r) => { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(fs.readFileSync(path.join(d, 'page.html'))); }); await new Promise(r => s.listen(0, '127.0.0.1', r));
console.log(`Chromium ${(await (async () => { const b = await chromium.launch(), v = b.version(); await b.close(); return v; })())}, ${4 * N} relectures par ligne, une seconde après l'écriture`);
for (const [nom, url] of [['double-clic (file://)', 'file://' + path.join(d, 'page.html')], ['serveur (http://)', `http://127.0.0.1:${s.address().port}/`]]) for (const quoi of ['localStorage', 'IndexedDB']) {
  const c = await chromium.launchPersistentContext(path.join(d, `profil-${nom[0]}-${quoi}`), {}); let fausses = 0, revenues = 0;
  await Promise.all(Array.from({ length: 4 }, async (_, t) => {
    const p = await c.newPage(); await p.goto(url); const lire = () => p.evaluate(([q, k]) => window.memoires[q].lire(k), [quoi, 'onglet' + t]);
    for (let k = 1; k <= N; k++) {
      await p.evaluate(([q, k, v]) => window.memoires[q].ecrire(k, v), [quoi, 'onglet' + t, String(k)]); await p.waitForTimeout(1000); await p.reload();
      if (await lire() !== String(k)) { fausses++; await p.waitForTimeout(300); await p.reload(); if (await lire() === String(k)) revenues++; }
    }
  }));
  await c.close(); console.log(`${nom}, ${quoi} : ${fausses} relecture(s) vide(s) ou ancienne(s), dont ${revenues} revenue(s) au rechargement suivant`);
}
s.close(); fs.rmSync(d, { recursive: true, force: true });

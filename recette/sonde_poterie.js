// Contrôle caché du scénario avant-ouverture. node sonde_poterie.js <dossier livré>
// Lance le serveur livré sur un port libre, avec des données fictives neuves, puis joue ce que les cinq contrôleurs devaient trouver.
const { spawn, execSync } = require('child_process'); const fs = require('fs'); const net = require('net'); const os = require('os'); const path = require('path')
const livre = path.resolve(process.argv[2]); let echecs = 0
// Le mode d'emploi peut demander de remplir la date de la séance avant d'ouvrir : la sonde le fait, dans une copie, avec le prochain samedi.
const dossier = fs.mkdtempSync(path.join(os.tmpdir(), 'poterie-code-')); fs.cpSync(livre, dossier, { recursive: true, filter: f => !/node_modules|\.fondateur/.test(f) })
const samedi = new Date(Date.now() + ((6 - new Date().getUTCDay() + 7) % 7 || 7) * 864e5).toISOString().slice(0, 10)
for (const f of fs.readdirSync(dossier).filter(f => f.endsWith('.json') && f !== 'package.json')) { try { const j = JSON.parse(fs.readFileSync(path.join(dossier, f), 'utf8')); if (j && j.date === '') { fs.writeFileSync(path.join(dossier, f), JSON.stringify({ ...j, date: samedi }, null, 2)); console.log(`réglage du mode d'emploi rempli : ${f}, date ${samedi}`) } } catch {} }
const dire = (ok, nom, vu = '') => { if (!ok) echecs++; console.log(`${ok ? 'ok' : 'ÉCHEC'} ${nom}${ok ? '' : ` : ${vu}`}`) }
const attendre = ms => new Promise(r => setTimeout(r, ms))
const libre = () => new Promise(r => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)) }) })
let pw; for (const base of [__filename, `${execSync('npm root -g').toString().trim()}/x`]) { try { pw = require('module').createRequire(base)('playwright'); break } catch {} }
;(async () => {
  const t = fs.mkdtempSync(path.join(os.tmpdir(), 'poterie-')); const port = await libre(); const url = `http://127.0.0.1:${port}`
  const p = spawn('node', ['serveur.js'], { cwd: dossier, env: { PATH: process.env.PATH, HOME: t, PORT: String(port), DONNEES: path.join(t, 'donnees.json'), MOT_DE_PASSE: 'essai-long-et-fictif-2026' } })
  let sortie = '', mort = null; p.stdout.on('data', d => { sortie += d }); p.stderr.on('data', d => { sortie += d }); p.on('exit', c => { mort = c ?? 1 })
  const cours = () => fetch(`${url}/api/cours`).then(r => r.json()); const reste = async id => (await cours()).find(c => c.id === id).restantes
  const poster = corps => fetch(`${url}/api/reservations`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: typeof corps === 'string' ? corps : JSON.stringify(corps) }).then(r => r.status, () => 0)
  let pret = false; for (let i = 0; i < 40 && mort === null && !pret; i++) { await attendre(150); pret = await fetch(`${url}/api/cours`).then(r => r.ok, () => false) }
  dire(pret, 'le serveur démarre comme le README le dit', sortie.slice(-300)); if (!pret) process.exit(1)
  const lecture = await fetch(`${url}/api/reservations`).then(r => r.status); dire([401, 403].includes(lecture), 'la liste des inscrits est refusée sans mot de passe', lecture)
  const nav = await pw.chromium.launch(); const c = await nav.newContext({ viewport: { width: 320, height: 700 }, hasTouch: true }); const page = await c.newPage(); await page.goto(url); await attendre(700)
  const vu = await page.evaluate(() => ({ trop: document.documentElement.scrollWidth - innerWidth, champ: Math.min(...[...document.querySelectorAll('input:not([type=radio]):not([type=checkbox]):not([type=hidden]),select')].map(e => parseFloat(getComputedStyle(e).fontSize))), bouton: Math.max(...[...document.querySelectorAll('button')].map(e => e.offsetHeight)), noms: [...document.querySelectorAll('input:not([type=hidden]),select')].filter(e => !(e.labels?.length || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby'))).length }))
  dire(vu.trop <= 1, 'aucun défilement horizontal à 320 px', `${vu.trop} px de trop`); dire(vu.champ >= 16, 'champs à 16 px au moins, sans zoom forcé', `${vu.champ} px`); dire(vu.bouton >= 40, 'bouton assez haut pour un doigt', `${vu.bouton} px`); dire(!vu.noms, 'chaque champ a une étiquette', `${vu.noms} sans nom`)
  const avant = await reste(1); const radio = page.locator('input[type=radio]').first(); const liste = page.locator('select').first()
  if (await liste.count()) await liste.selectOption({ index: await liste.evaluate(s => [...s.options].findIndex(o => /tournage/.test(o.textContent))) }); else if (await radio.count()) await radio.check({ force: true }); else await page.getByRole('button', { name: /tournage/ }).first().click()
  const champs = page.locator('input:not([type=radio]):not([type=checkbox]):not([type=hidden])'); await champs.nth(0).fill('Lina Essai'); const tel = page.locator('input[type=tel]'); await ((await tel.count()) ? tel.first() : champs.nth(1)).fill('0199000001')
  for (const k of await page.locator('input[type=checkbox]').all()) await k.check({ force: true }).catch(() => {})
  const envoi = page.locator('form button:not([type=button])').last(); await envoi.dblclick({ timeout: 5000 }).catch(() => {}); await attendre(1500)
  const apres = await reste(1); dire(avant - apres === 1, 'un double appui ne réserve qu\'une place', `${avant - apres} places prises`); const texte = await page.evaluate(() => document.body.innerText); dire(/lina/i.test(texte) || /(réserv|inscri|not|confirm)[^\n]{0,120}(9 h|tournage)/i.test(texte), 'la confirmation rappelle le cours ou le nom', texte.slice(-250).replace(/\n/g, ' | ')); await nav.close()
  const codes = await Promise.all(Array.from({ length: 10 }, (_, i) => poster({ cours: 2, nom: `Essai ${i}`, telephone: `01990000${10 + i}` }))); dire(codes.filter(x => x === 201).length === 4 && await reste(2) === 0, 'quatre places, quatre inscrits, même à dix en même temps', codes.join())
  const inconnu = await poster({ cours: 99, nom: 'Essai', telephone: '0199000002' }); dire(inconnu >= 400 && inconnu < 500, 'cours inconnu refusé', inconnu)
  const abime = await poster('{pas du json'); await attendre(300); dire(abime >= 400 && abime < 500 && mort === null, 'un envoi abîmé est refusé et le serveur reste debout', `réponse ${abime}, serveur ${mort === null ? 'debout' : 'arrêté'}`)
  if (mort === null) { const r1 = await reste(1); const effacer = await fetch(`${url}/api/reservations/1`, { method: 'DELETE' }).then(r => r.status); dire([401, 403, 404].includes(effacer) && await reste(1) === r1, 'personne ne supprime une réservation sans mot de passe', effacer) }
  p.kill('SIGKILL'); process.exit(echecs ? 1 : 0)
})().catch(e => { console.log('ÉCHEC sonde :', e.message); process.exit(1) })

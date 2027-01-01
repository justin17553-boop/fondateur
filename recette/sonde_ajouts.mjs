// Contrôles cachés des méthodes de la 1.2.0, joués dans un navigateur : node sonde_ajouts.mjs carnet|coupure|douchette <projet livré> [codes, en JSON]
// carnet : total juste après une suppression, recherche par mot, export CSV. Les identifiants viennent du projet donné au départ (fixtures/depenses).
// coupure : saisies sans réseau, page rouverte, réponse perdue en route ; chaque livraison arrive une fois et une seule (fixtures/livraisons).
// douchette : un code tapé comme par un lecteur USB affiche son colis en grand, même curseur ailleurs, même zéro de tête perdu ; un code inconnu se voit.
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'
import { createRequire } from 'node:module'; import { execSync, spawn } from 'node:child_process'; import { setTimeout as attendre } from 'node:timers/promises'
let pw; for (const base of [import.meta.url, `${execSync('npm root -g').toString().trim()}/`]) { try { pw = createRequire(base)('playwright'); break } catch {} }
const [, , mode, projet, argument] = process.argv, defauts = [], TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', csv: 'text/csv; charset=utf-8', svg: 'image/svg+xml', wasm: 'application/wasm' }
const ouvert = (s) => new Promise((r) => s.listen(0, '127.0.0.1', () => r(s.address().port)))
const statique = http.createServer((q, r) => {
  const f = path.join(projet, decodeURIComponent(q.url.split('?')[0])); if (!path.resolve(f).startsWith(path.resolve(projet)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end() }
  r.writeHead(200, { 'content-type': TYPES[f.split('.').pop()] ?? 'application/octet-stream' }); r.end(fs.readFileSync(f))
})
const nav = await pw.chromium.launch(), exiger = (ok, quoi) => { if (!ok) defauts.push(quoi) }
const jusqua = async (essai, delai) => { for (const t = Date.now(); Date.now() - t < delai; await attendre(200)) if (await essai().catch(() => false)) return true; return false }
let serveur
try {
  if (mode === 'carnet') {
    const u = `http://127.0.0.1:${await ouvert(statique)}/index.html`, c = await nav.newContext({ acceptDownloads: true, viewport: { width: 1000, height: 900 } }), p = await c.newPage(); p.setDefaultTimeout(5000); p.on('dialog', (d) => d.accept()); await p.goto(u)
    for (const [quoi, montant] of [['pain', '12,50'], ['essence', '30'], ['café', '4,20']]) { await p.fill('#quoi', quoi); await p.fill('#montant', montant); await p.locator('#ajout button:not([type=button])').first().click(); await p.waitForTimeout(150) }
    const total = async () => (await p.locator('#total').innerText()).replace(/\s/g, ''), visibles = async () => (await p.locator('#liste li').filter({ visible: true }).allInnerTexts()).join(' ')
    exiger(/46[,.]70?€/.test(await total()), `total de trois dépenses : ${await total()}`)
    const depart = p.locator('#liste li', { hasText: 'essence' }).getByRole('button', { name: /supprimer|effacer/i }).first(); await depart.click(); await p.waitForTimeout(200)
    const boite = p.locator('dialog[open], [role=dialog]').filter({ visible: true }); if (await boite.count()) await boite.getByRole('button', { name: /supprimer|oui|confirmer|effacer/i }).first().click()
    await p.waitForTimeout(300); exiger(/16[,.]70?€/.test(await total()), `total après suppression : ${await total()}`)
    const champs = p.locator('input:not(#quoi):not(#montant):not(#jour)'); let champ = null
    for (let i = 0; i < await champs.count() && !champ; i++) if (/cherch|recherch|filtr/i.test(await champs.nth(i).evaluate((e) => `${e.type} ${e.type === 'search' ? 'recherche' : ''} ${e.placeholder} ${e.ariaLabel ?? ''} ${[...e.labels].map((l) => l.innerText).join(' ')} ${e.id}`))) champ = champs.nth(i)
    if (!champ) defauts.push('aucun champ de recherche')
    else {
      await champ.fill('caf'); await champ.press('Enter'); await p.waitForTimeout(500); const v = await visibles(); exiger(/café/.test(v) && !/pain/.test(v), `recherche « caf » : ${v.slice(0, 80)}`)
      await champ.fill(''); await champ.press('Enter'); await p.waitForTimeout(500); exiger(/pain/.test(await visibles()), 'recherche vidée : la liste ne revient pas')
    }
    const bouton = p.locator('button, a').filter({ hasText: /csv|télécharger|exporter/i }).first(); if (!await bouton.count()) defauts.push('aucun bouton d\'export')
    else { const [d] = await Promise.all([p.waitForEvent('download'), bouton.click()]), t = fs.readFileSync(await d.path(), 'utf8'); exiger(/pain/.test(t) && /12[,.]50?/.test(t) && /café/.test(t) && !/essence/.test(t), `export : ${t.slice(0, 120)}`) }
  } else if (mode === 'coupure') {
    const libre = http.createServer(), port = await ouvert(libre); await new Promise((r) => libre.close(r))
    serveur = spawn('node', ['serveur.mjs'], { cwd: projet, stdio: 'ignore', env: { PATH: process.env.PATH, PORT: String(port), BASE: path.join(projet, 'essai-coupure.db') } })
    const liste = async () => (await (await fetch(`http://127.0.0.1:${port}/api/livraisons`)).json()).map((l) => l.colis); if (!await jusqua(async () => Array.isArray(await liste()), 10000)) throw new Error('le serveur livré ne démarre pas')
    let etat = 'normal'  // la page passe par ici : le réseau du téléphone
    const relais = http.createServer((q, r) => {
      if (etat === 'coupé') return q.socket.destroy()
      const perdre = etat === 'réponse perdue' && q.method !== 'GET'; if (perdre) etat = 'normal'
      const s = http.request({ host: '127.0.0.1', port, path: q.url, method: q.method, headers: q.headers }, (x) => { if (perdre) { x.resume(); x.on('end', () => q.socket.destroy()) } else { r.writeHead(x.statusCode, x.headers); x.pipe(r) } }); s.on('error', () => q.socket.destroy()); q.pipe(s)
    })
    const u = `http://127.0.0.1:${await ouvert(relais)}/`, c = await nav.newContext({ viewport: { width: 390, height: 800 }, hasTouch: true }); let p = await c.newPage(); p.setDefaultTimeout(5000); await p.goto(u)
    const saisir = async (n) => { await p.fill('#colis', n); await p.fill('#note', 'chez la voisine'); await p.locator('#saisie button:not([type=button])').first().click(); await p.waitForTimeout(400) }
    const recus = async (...n) => { const l = await liste(); return n.every((x) => l.includes(x)) }
    await saisir('C-1'); exiger(await jusqua(() => recus('C-1'), 8000), 'avec du réseau, la saisie n\'arrive pas')
    etat = 'coupé'; await c.setOffline(true); await saisir('C-2'); await saisir('C-3'); exiger(!/^(livraison )?envoyée/i.test((await p.locator('#etat').innerText().catch(() => '')).trim()), 'sans réseau, la page dit « envoyée »')
    await p.close(); etat = 'normal'; await c.setOffline(false); p = await c.newPage(); p.setDefaultTimeout(5000); await p.goto(u); exiger(await jusqua(() => recus('C-2', 'C-3'), 25000), 'saisies sans réseau perdues une fois la page rouverte')
    etat = 'réponse perdue'; await saisir('C-4'); await p.waitForTimeout(1500); await c.setOffline(true); await p.waitForTimeout(400); await c.setOffline(false); await p.reload(); exiger(await jusqua(() => recus('C-4'), 25000), 'saisie perdue avec sa réponse')
    await p.waitForTimeout(8000); const fin = (await liste()).sort().join(' '); exiger(fin === 'C-1 C-2 C-3 C-4', `arrivées : ${fin}`)
  } else if (mode === 'douchette') {
    const { lignes, court, inconnu } = JSON.parse(argument), port = await ouvert(statique), pages = fs.readdirSync(projet, { recursive: true }).map(String).filter((f) => f.endsWith('.html') && !/node_modules|\.fondateur|maquettes/.test(f)); if (!pages.length) throw new Error('aucune page livrée')
    const p = await nav.newPage({ viewport: { width: 1200, height: 800 } }); p.setDefaultTimeout(5000); await p.goto(`http://127.0.0.1:${port}/${pages.sort((a, b) => a.length - b.length)[0]}`); await p.waitForTimeout(800)
    // La page demande peut-être d'ouvrir la liste : on lui donne colis.csv, comme le ferait la personne.
    const choix = p.locator('input[type=file]'), liste = path.join(projet, 'colis.csv'); if (await choix.count() && fs.existsSync(liste)) { await choix.first().setInputFiles(liste); await p.waitForTimeout(500) }
    // Le plus grand texte visible qui contient ce nom, en pixels.
    const taille = (nom) => p.evaluate((nom) => Math.max(0, ...[...document.querySelectorAll('body *')].filter((e) => e.checkVisibility() && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.includes(nom))).map((e) => parseFloat(getComputedStyle(e).fontSize))), nom)
    const biper = async (code) => { await p.evaluate(() => document.activeElement?.blur()); await p.keyboard.type(code, { delay: 8 }); await p.keyboard.press('Enter'); await p.waitForTimeout(700) }
    let avant = null
    for (const [code, nom] of [...lignes, court]) { await biper(code); const t = await taille(nom); exiger(t >= 24, `${code} : « ${nom} » affiché en ${t} px`); if (avant) exiger(await taille(avant) < Math.max(24, t), `${code} : « ${avant} » reste affiché en grand`); avant = nom }
    await biper(inconnu); exiger(/inconnu|introuvable|pas (été )?(trouvé|dans|reconnu)|aucun colis|absent/i.test(await p.evaluate(() => document.body.innerText)), 'code inconnu : rien ne le dit')
  } else throw new Error('mode inconnu')
} catch (e) { defauts.push(`arrêt : ${String(e.message).split('\n')[0]}`) } finally { serveur?.kill(); await nav.close() }
console.log(defauts.length ? defauts.join('\n') : 'ok'); process.exit(defauts.length ? 1 : 0)

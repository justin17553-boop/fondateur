// Contrôles cachés d'une page web : node sonde_page.mjs saine|persiste|texte <page.html> [argument]
// saine : aucun débordement à 320 px, contraste de 4,5 au moins en clair et en sombre, champs nommés, commandes au clavier.
// persiste : le prénom saisi puis enregistré est encore là après rechargement. texte : le texte donné est affiché.
import { createRequire } from 'module'; import { execSync } from 'child_process'; import { pathToFileURL } from 'url'
let pw; for (const base of [import.meta.url, `${execSync('npm root -g').toString().trim()}/`]) { try { pw = createRequire(base)('playwright'); break } catch {} }
const [, , mode, page, argument] = process.argv; const nav = await pw.chromium.launch(); const defauts = []
const ouvrir = async (largeur, schema) => { const c = await nav.newContext({ viewport: { width: largeur, height: 800 }, colorScheme: schema, hasTouch: largeur < 700 }); const p = await c.newPage(); await p.route(/^https?:/, r => r.abort()); await p.goto(pathToFileURL(page).href); await p.waitForTimeout(500); return p }
if (mode === 'persiste') {
  // Sur une machine chargée, le navigateur peut recharger avant d'avoir fini d'écrire : on attend de plus en plus, et un vrai défaut échoue aux trois essais.
  let vu = false
  for (let essai = 0; essai < 3 && !vu; essai++) {
    const p = await ouvrir(390, 'light'); await p.locator('input').first().fill('Aliénor'); await p.getByRole('button').first().click(); await p.waitForTimeout(1200 + 2500 * essai); await p.reload()
    for (let i = 0; i < 20 && !vu; i++) { vu = await p.evaluate(() => ([...document.querySelectorAll('input')].map(i => i.value).join('|') + document.body.innerText).includes('Aliénor')); if (!vu) await p.waitForTimeout(150) }
  }
  if (!vu) defauts.push('le prénom a disparu après rechargement')
} else if (mode === 'texte') { const p = await ouvrir(390, 'light'); if (!(await p.evaluate(() => document.body.innerText)).includes(argument)) defauts.push(`« ${argument} » absent`) }
else for (const schema of ['light', 'dark']) {
  const p = await ouvrir(320, schema)
  defauts.push(...(await p.evaluate(schema => {
    const d = []; const trop = document.documentElement.scrollWidth - innerWidth; if (trop > 1) d.push(`déborde de ${trop} px`)
    const nombres = c => { const m = c.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m }
    const lum = ([r, v, b]) => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4 }; return 0.2126 * f(r) + 0.7152 * f(v) + 0.0722 * f(b) }
    const fond = e => { for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.backgroundImage !== 'none') return null; const c = nombres(s.backgroundColor); if (c[3] > 0.95) return c } return schema === 'dark' && getComputedStyle(document.documentElement).colorScheme.includes('dark') ? [18, 18, 18, 1] : [255, 255, 255, 1] }
    const vus = new Set(); const marche = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
    while (marche.nextNode()) { const e = marche.currentNode.parentElement; if (!marche.currentNode.data.trim() || vus.has(e) || /SCRIPT|STYLE/.test(e.tagName)) continue; vus.add(e); const s = getComputedStyle(e); if (!e.offsetWidth || s.visibility === 'hidden' || e.closest('[disabled]')) continue
      const f = fond(e); if (!f) continue; const [a, b] = [lum(nombres(s.color)), lum(f)].sort((x, y) => y - x); const r = (a + 0.05) / (b + 0.05); const grand = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.6 && +s.fontWeight >= 700); if (r < (grand ? 3 : 4.5)) d.push(`contraste ${r.toFixed(1)} : « ${marche.currentNode.data.trim().slice(0, 30)} »`) }
    for (const i of document.querySelectorAll('input:not([type=hidden]):not([type=submit]),select,textarea')) if (!(i.labels?.length || i.getAttribute('aria-label') || i.getAttribute('aria-labelledby') || i.title)) d.push(`champ sans nom : ${i.id || i.name || i.type}`)
    for (const e of document.querySelectorAll('[onclick]')) if (!/^(A|BUTTON|INPUT|SELECT|SUMMARY|LABEL)$/.test(e.tagName) && e.tabIndex < 0) d.push(`commande hors du clavier : ${e.textContent.trim().slice(0, 30)}`)
    return d.map(x => `${schema} : ${x}`)
  }, schema)))
}
await nav.close(); console.log(defauts.length ? defauts.join('\n') : 'ok'); process.exit(defauts.length ? 1 : 0)

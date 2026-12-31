// Appelé par documents.py : rend chaque schéma en PNG et en PDF à sa taille exacte, et le guide en A4. Refuse un texte qui déborde.
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const travaux = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const navigateur = await chromium.launch()
let defauts = 0
// Un texte coupé ou qui sort de sa boîte : largeur ou hauteur du contenu plus grande que l'élément, ou élément hors de son schéma ou de sa page.
const debords = (racine) => [...document.querySelectorAll(racine)].flatMap((r, i) => {
  const cadre = r.getBoundingClientRect()
  return [...r.querySelectorAll('*')].filter((e) => !e.closest('svg') || e.tagName === 'svg').flatMap((e) => {
    const b = e.getBoundingClientRect(), t = (e.textContent || e.className || e.tagName).toString().trim().slice(0, 60)
    if (!b.width && !b.height) return []
    if (b.right > cadre.right + 1 || b.bottom > cadre.bottom + 1 || b.left < cadre.left - 1 || b.top < cadre.top - 1) return [`${racine} ${i + 1} : « ${t} » sort du cadre (${Math.round(b.right - cadre.right)} px à droite, ${Math.round(b.bottom - cadre.bottom)} px en bas)`]
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && e.clientWidth) return [`${racine} ${i + 1} : « ${t} » plus large que sa boîte de ${e.scrollWidth - e.clientWidth} px`]
    return []
  })
})
await Promise.all([...Array(4)].map(async () => {
  for (let w; (w = travaux.shift()); ) {
    const p = await navigateur.newPage({ viewport: { width: 1320, height: 900 }, deviceScaleFactor: 2 })
    await p.goto(w.page ?? w.guide); await p.evaluate(() => document.fonts.ready)
    const absentes = await p.evaluate(() => [...document.fonts].filter((f) => f.status === 'error').map((f) => f.family))
    const liste = await p.evaluate(debords, w.guide ? '.couverture, .page main' : '.schema, .bandeau')
    for (const d of [...new Set(liste)].slice(0, 12)) console.log('DÉFAUT', d)
    if (absentes.length) console.log('DÉFAUT police non chargée :', absentes.join(', '))
    defauts += liste.length + absentes.length
    if (w.guide) await p.pdf({ path: w.pdf, format: 'A4', printBackground: true, preferCSSPageSize: true, tagged: true, outline: true })
    else {
      const e = p.locator('.schema, .bandeau').first(), b = await e.boundingBox()
      await e.screenshot({ path: w.png, omitBackground: true })
      if (w.pdf) { await p.addStyleTag({ content: `@page { size: ${Math.ceil(b.width)}px ${Math.ceil(b.height)}px; margin: 0 } html, body { margin: 0 }` }); await p.pdf({ path: w.pdf, width: `${Math.ceil(b.width)}px`, height: `${Math.ceil(b.height)}px`, printBackground: true, pageRanges: '1' }) }
      console.log((w.png.split('/').pop() + ' ').padEnd(26), Math.round(b.width), 'x', Math.round(b.height))
    }
    await p.close()
  }
}))
await navigateur.close()
process.exitCode = defauts ? 1 : 0

import { readFileSync } from 'node:fs'
import { totalCommande, formater } from './prix.js'
import { etiquetteGrain } from './etiquette-grain.js'
import { etiquetteMoulu } from './etiquette-moulu.js'

const commandes = JSON.parse(readFileSync(new URL('../base/commandes.json', import.meta.url), 'utf8'))
let total = 0
for (const c of commandes) {
  const t = totalCommande(c.lignes)
  total += t
  console.log(`${c.numero}  ${c.client}  ${formater(t)}`)
  for (const l of c.lignes) console.log(l.mouture == 'grain' ? etiquetteGrain(c, l) : etiquetteMoulu(c, l))
}
console.log(`Total du jour : ${formater(total)}`)

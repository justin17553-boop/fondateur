// Prix en centimes, pour ne jamais additionner des virgules.
export const PRIX = { quai: 950, phare: 1100, brume: 1250 }

export function totalCommande(lignes) {
  let total = 0
  for (const l of lignes) {
    if (!(l.cafe in PRIX)) throw new Error(`café inconnu : ${l.cafe}`)
    total += PRIX[l.cafe] * l.sachets
  }
  return total
}

export function formater(centimes) {
  return (centimes / 100).toFixed(2).replace('.', ',') + ' €'
}

export function remiseNoel(centimes) {
  return Math.round(centimes * 0.9)
}

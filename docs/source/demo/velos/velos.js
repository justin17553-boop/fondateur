import { prix } from './prix.js'

const velos = [
  { id: 1, nom: 'Ville', libres: 4 },
  { id: 2, nom: 'Cargo', libres: 1 },
]

export const liste = () => velos.map((v) => ({ ...v, parJour: prix(1) }))

export function louer(id, jours) {
  const velo = velos.find((v) => v.id === id)
  if (!velo || velo.libres === 0) return null
  velo.libres -= 1
  return { velo: velo.nom, jours, total: prix(jours) }
}

import { louer } from './velos.js'

export async function creer(req, repondre) {
  let texte = ''
  for await (const morceau of req) texte += morceau
  const { velo, jours } = JSON.parse(texte)
  const location = louer(velo, jours)
  repondre(location ? 201 : 409, location ?? { erreur: 'plus aucun vélo de ce modèle' })
}

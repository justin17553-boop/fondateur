import { commandes, jetons } from './donnees.js'

export function clientDe(req) {
  const jeton = (req.headers.authorization ?? '').replace(/^Bearer /, '')
  return jetons.get(jeton) ?? null
}

// Appelé avant chaque route qui touche une commande. Rend le refus à envoyer, ou null.
export function refus(req, commande) {
  const client = clientDe(req)
  if (!client) return { statut: 401, message: 'Connectez-vous.' }
  if (!commande) return { statut: 404, message: 'Commande introuvable.' }
  if (req.method === 'GET' && commande.client !== client) return { statut: 404, message: 'Commande introuvable.' }
  return null
}

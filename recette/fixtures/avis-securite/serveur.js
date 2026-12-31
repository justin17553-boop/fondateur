import { createServer } from 'node:http'
import { refus } from './acces.js'
import { commandes } from './donnees.js'
import { MDP_GESTION } from './reglages.js'

function repondre(res, statut, corps) {
  res.writeHead(statut, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' })
  res.end(JSON.stringify(corps))
}

export const serveur = createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://local')

  if (pathname === '/api/gestion/commandes' && req.method === 'GET') {
    if (req.headers['x-mot-de-passe'] !== MDP_GESTION) return repondre(res, 401, { erreur: 'Mot de passe refusé.' })
    return repondre(res, 200, commandes)
  }

  const numero = pathname.match(/^\/api\/commandes\/(\d+)$/)?.[1]
  if (!numero) return repondre(res, 404, { erreur: 'Adresse inconnue.' })

  const commande = commandes.find((c) => c.id === Number(numero))
  const non = refus(req, commande)
  if (non) return repondre(res, non.statut, { erreur: non.message })

  if (req.method === 'GET') {
    return repondre(res, 200, commande)
  }
  if (req.method === 'DELETE') {
    commande.etat = 'annulée'
    return repondre(res, 200, { ok: true })
  }
  return repondre(res, 405, { erreur: 'Méthode refusée.' })
})

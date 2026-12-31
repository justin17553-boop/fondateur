import http from 'node:http'
import { liste } from './velos.js'
import { creer } from './Locations.js'

const jeton = process.env.JETON_LOUEUR

http.createServer((req, res) => {
  const repondre = (code, corps) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(corps)) }
  if (req.method === 'GET' && req.url === '/api/velos') return repondre(200, liste())
  if (req.method === 'POST' && req.url === '/api/locations') return creer(req, repondre)
  if (req.method === 'GET' && req.url === '/api/registre') return repondre(req.headers['x-jeton'] === jeton ? 200 : 403, [])
  repondre(404, { erreur: 'introuvable' })
}).listen(process.env.PORT ?? 3000)

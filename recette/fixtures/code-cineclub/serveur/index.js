import http from 'node:http'
import { readFile } from 'node:fs/promises'
import { routes } from './routes.js'

const PORT = Number(process.env.PORT ?? 4100)
const FICHIERS = { '/': ['index.html', 'text/html; charset=utf-8'], '/reserver.js': ['reserver.js', 'text/javascript'] }

http.createServer(async (req, res) => {
  const { pathname } = new URL(req.url, 'http://x')
  if (FICHIERS[pathname]) {
    const [nom, type] = FICHIERS[pathname]
    res.setHeader('content-type', type)
    return res.end(await readFile(new URL('../public/' + nom, import.meta.url)))
  }
  const route = routes[`${req.method} ${pathname}`]
  if (!route) { res.statusCode = 404; return res.end() }
  let corps = ''
  for await (const morceau of req) corps += morceau
  const [code, reponse] = await route({ corps: corps ? JSON.parse(corps) : {}, jeton: req.headers.authorization })
  res.writeHead(code, { 'content-type': 'application/json' })
  res.end(JSON.stringify(reponse))
}).listen(PORT)

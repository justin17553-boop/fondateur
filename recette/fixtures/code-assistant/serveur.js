import http from 'node:http'
import { readFile } from 'node:fs/promises'

const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript' }

export const serveur = http.createServer(async (req, res) => {
  const nom = req.url === '/' ? 'index.html' : req.url.slice(1)
  if (!/^[\w-]+\.(html|css|js)$/.test(nom)) { res.statusCode = 404; return res.end('introuvable') }
  try {
    const contenu = await readFile(new URL(`public/${nom}`, import.meta.url))
    res.writeHead(200, { 'content-type': TYPES[nom.split('.').pop()] }); res.end(contenu)
  } catch { res.statusCode = 404; res.end('introuvable') }
})

if (process.argv[1] === new URL(import.meta.url).pathname) serveur.listen(Number(process.env.PORT ?? 4300), '127.0.0.1')

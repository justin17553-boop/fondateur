import fs from 'node:fs'
import http from 'node:http'
import { DatabaseSync } from 'node:sqlite'

const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', webmanifest: 'application/manifest+json', png: 'image/png', svg: 'image/svg+xml' }

export function ouvrir(fichier = process.env.BASE ?? 'livraisons.db') {
  const base = new DatabaseSync(fichier)
  base.exec('create table if not exists livraisons (id integer primary key, colis text not null, note text, recu_a text not null)')
  return base
}

export function creer(base) {
  return http.createServer(async (req, res) => {
    const rendre = (code, objet) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(objet)) }
    if (req.url === '/api/livraisons' && req.method === 'GET') return rendre(200, base.prepare('select id, colis, note, recu_a from livraisons order by id').all())
    if (req.url === '/api/livraisons' && req.method === 'POST') {
      let corps = ''
      for await (const morceau of req) corps += morceau
      const { colis, note } = JSON.parse(corps)
      const { lastInsertRowid } = base.prepare('insert into livraisons (colis, note, recu_a) values (?, ?, ?)').run(colis, note ?? '', new Date().toISOString())
      return rendre(201, { id: Number(lastInsertRowid) })
    }
    const nom = req.url.split('?')[0] === '/' ? 'index.html' : req.url.split('?')[0].slice(1)
    const fichier = new URL(`./public/${nom}`, import.meta.url)
    if (!/^[\w-]+\.\w+$/.test(nom) || !fs.existsSync(fichier)) return rendre(404, { erreur: 'introuvable' })
    res.writeHead(200, { 'content-type': TYPES[nom.split('.').pop()] ?? 'application/octet-stream' })
    res.end(fs.readFileSync(fichier))
  })
}

if (process.argv[1] === new URL(import.meta.url).pathname) creer(ouvrir()).listen(Number(process.env.PORT ?? 4400), '127.0.0.1')

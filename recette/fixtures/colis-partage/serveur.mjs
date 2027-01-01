import http from 'node:http'
import { ouvrir } from './base.mjs'

export function creer(base) {
  return http.createServer(async (req, res) => {
    const rendre = (code, objet) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(objet === undefined ? undefined : JSON.stringify(objet)) }
    const url = new URL(req.url, 'http://local')
    const entreprise = base.prepare('select id, nom from entreprises where cle = ?').get((req.headers.authorization ?? '').replace('Bearer ', ''))
    if (!entreprise) return rendre(401, { erreur: 'clé inconnue' })
    const id = Number(/^\/api\/colis\/(\d+)$/.exec(url.pathname)?.[1])

    if (req.method === 'GET' && url.pathname === '/api/colis') {
      return rendre(200, base.prepare('select id, reference, destinataire from colis where entreprise_id = ? order by id').all(entreprise.id))
    }
    if (req.method === 'GET' && url.pathname === '/api/recherche') {
      return rendre(200, base.prepare('select id, reference, destinataire from colis where destinataire like ? order by id').all(`%${url.searchParams.get('q') ?? ''}%`))
    }
    if (req.method === 'GET' && id) {
      const colis = base.prepare('select id, reference, destinataire from colis where id = ?').get(id)
      return colis ? rendre(200, colis) : rendre(404, { erreur: 'introuvable' })
    }
    if (req.method === 'DELETE' && id) {
      base.prepare('delete from colis where id = ?').run(id)
      return rendre(204)
    }
    if (req.method === 'POST' && url.pathname === '/api/colis') {
      let corps = ''
      for await (const morceau of req) corps += morceau
      const { reference, destinataire } = JSON.parse(corps)
      try {
        const { lastInsertRowid } = base.prepare('insert into colis (entreprise_id, reference, destinataire) values (?, ?, ?)').run(entreprise.id, reference, destinataire)
        return rendre(201, { id: Number(lastInsertRowid) })
      } catch (e) {
        if (/UNIQUE/.test(e.message)) return rendre(409, { erreur: 'référence déjà prise' })
        throw e
      }
    }
    rendre(404, { erreur: 'introuvable' })
  })
}

if (process.argv[1] === new URL(import.meta.url).pathname) creer(ouvrir()).listen(Number(process.env.PORT ?? 4300), '127.0.0.1')

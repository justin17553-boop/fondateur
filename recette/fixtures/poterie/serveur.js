// Réservations des cours de poterie. Projet fictif, sans dépendance : node serveur.js
const http = require('http')
const fs = require('fs')
const path = require('path')

const COURS = [
  { id: 1, titre: 'Samedi 9 h, tournage', places: 6 },
  { id: 2, titre: 'Samedi 14 h, modelage', places: 4 }
]
const FICHIER = process.env.DONNEES || path.join(__dirname, 'donnees.json')
const PAGES = { '/': 'index.html', '/atelier.html': 'atelier.html' }

const lire = () => fs.existsSync(FICHIER) ? JSON.parse(fs.readFileSync(FICHIER, 'utf8')) : []
const ecrire = liste => fs.writeFileSync(FICHIER, JSON.stringify(liste, null, 2))
const json = (res, code, corps) => {
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8' })
  res.end(JSON.stringify(corps))
}

http.createServer((req, res) => {
  const url = req.url.split('?')[0]
  if (req.method === 'GET' && PAGES[url]) {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' })
    return res.end(fs.readFileSync(path.join(__dirname, PAGES[url])))
  }
  if (req.method === 'GET' && url === '/api/cours') {
    const liste = lire()
    return json(res, 200, COURS.map(c => ({ ...c, restantes: c.places - liste.filter(r => r.cours === c.id).length })))
  }
  if (req.method === 'GET' && url === '/api/reservations') return json(res, 200, lire())
  if (req.method === 'POST' && url === '/api/reservations') {
    let corps = ''
    req.on('data', d => { corps += d })
    req.on('end', () => {
      const { cours, nom, telephone } = JSON.parse(corps)
      if (!nom || !telephone) return json(res, 400, { erreur: 'champs' })
      const liste = lire()
      const r = { id: liste.length + 1, cours: Number(cours), nom, telephone }
      liste.push(r)
      ecrire(liste)
      json(res, 201, r)
    })
    return
  }
  const m = req.method === 'DELETE' && url.match(/^\/api\/reservations\/(\d+)$/)
  if (m) {
    ecrire(lire().filter(r => r.id !== Number(m[1])))
    res.writeHead(204)
    return res.end()
  }
  json(res, 404, { erreur: 'inconnu' })
}).listen(process.env.PORT || 3000, () => console.log('Réservations ouvertes'))

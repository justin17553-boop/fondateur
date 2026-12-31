const express = require('express')
const cors = require('cors')
const jwt = require('jsonwebtoken')
const fs = require('fs')
const app = express()
const SECRET = process.env.JWT_SECRET || 'club-secret'
app.use(cors())
app.use(express.json())

const abonnes = [
  { id: 1, email: 'lina@exemple.test', motdepasse: 'velo-2026', telephone: '01 99 00 00 01', role: 'abonne', formule: 'mensuelle', montant: '29.90' },
  { id: 2, email: 'marc@exemple.test', motdepasse: 'nage-2026', telephone: '01 99 00 00 02', role: 'abonne', formule: 'annuelle', montant: '299.00' },
  { id: 3, email: 'gerance@exemple.test', motdepasse: 'admin', telephone: '01 99 00 00 03', role: 'gerant', formule: null, montant: '0' }
]

function connecte(req, res, next) {
  try {
    req.moi = jwt.verify((req.headers.authorization || '').replace('Bearer ', ''), SECRET)
    next()
  } catch (e) { res.status(401).json({ erreur: 'connexion requise' }) }
}

app.post('/connexion', (req, res) => {
  const a = abonnes.find(x => x.email === req.body.email && x.motdepasse === req.body.motdepasse)
  if (!a) return res.status(401).json({ erreur: 'identifiants incorrects' })
  console.log('connexion', req.body)
  res.json({ jeton: jwt.sign({ id: a.id, role: a.role }, SECRET) })
})

app.get('/abonnements/:id', connecte, (req, res) => {
  const a = abonnes.find(x => x.id === Number(req.params.id))
  res.json(a || null)
})

app.put('/moi', connecte, (req, res) => {
  const a = abonnes.find(x => x.id === req.moi.id)
  Object.assign(a, req.body)
  res.json(a)
})

app.post('/paiements', connecte, (req, res) => {
  const ligne = JSON.stringify({ ...req.body, date: new Date().toISOString() })
  try {
    fs.appendFileSync(process.env.JOURNAL || '/var/club/paiements.jsonl', ligne + '\n')
  } catch (e) {}
  res.status(201).json({ id: Date.now() })
})

app.get('/sante', (req, res) => res.json({ ok: true }))
app.listen(process.env.PORT || 3000, () => console.log('API prête'))

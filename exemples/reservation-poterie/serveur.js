// Réservations des cours de poterie. Projet fictif, sans dépendance : MOT_DE_PASSE=... node serveur.js
const http = require('http')
const fs = require('fs')
const path = require('path')
const crypto = require('crypto')

const COURS = [
  { id: 1, titre: 'Samedi 9 h, tournage', places: 6 },
  { id: 2, titre: 'Samedi 14 h, modelage', places: 4 }
]
const FICHIER = path.resolve(process.env.DONNEES || path.join(__dirname, 'donnees.json'))
const COPIE = FICHIER + '.bak'
const PAGES = { '/': 'index.html', '/atelier.html': 'atelier.html' }
const TAILLE_MAX = 4096

const MOT_DE_PASSE = process.env.MOT_DE_PASSE || ''
if (MOT_DE_PASSE.length < 12 || MOT_DE_PASSE === 'une phrase longue à vous') {
  console.error('Démarrage refusé : définissez MOT_DE_PASSE avec 12 caractères au moins, autres que l\'exemple du README.')
  process.exit(1)
}
try {
  fs.writeFileSync(FICHIER + '.essai', '')
  fs.unlinkSync(FICHIER + '.essai')
} catch (e) {
  console.error('Démarrage refusé : impossible d\'écrire dans le dossier des réservations (' + e.code + ') :', path.dirname(FICHIER))
  process.exit(1)
}
const empreinte = texte => crypto.createHash('sha256').update(texte).digest()
const autorise = req => {
  const [type, code = ''] = (req.headers.authorization || '').split(' ')
  const recu = Buffer.from(code, 'base64').toString('utf8')
  const mdp = recu.slice(recu.indexOf(':') + 1) // l'identifiant avant « : » est libre
  return type === 'Basic' && crypto.timingSafeEqual(empreinte(mdp), empreinte(MOT_DE_PASSE))
}

// ---- Données. Tout est synchrone : rien ne s'intercale entre compter et écrire (un seul processus). ----
function lire() {
  let texte
  try {
    texte = fs.readFileSync(FICHIER, 'utf8')
  } catch (e) {
    // Fichier disparu alors qu'une copie existe : on ne repart pas de zéro en silence.
    if (e.code === 'ENOENT' && !fs.existsSync(COPIE)) return { dernierId: 0, reservations: [] }
    throw e
  }
  let d = JSON.parse(texte)
  const ancien = Array.isArray(d) // format d'origine : un simple tableau
  if (ancien) d = { dernierId: 0, reservations: d }
  if (!d || !Array.isArray(d.reservations) || !Number.isInteger(d.dernierId) ||
      !d.reservations.every(r => r && Number.isInteger(r.id))) throw new Error('format')
  d.dernierId = d.reservations.reduce((max, r) => Math.max(max, r.id), d.dernierId)
  if (ancien) { // l'ancienne version pouvait donner deux fois le même numéro
    const vus = new Set()
    for (const r of d.reservations) {
      if (vus.has(r.id)) r.id = ++d.dernierId
      vus.add(r.id)
    }
  }
  return d
}

// Écriture dans un fichier temporaire puis renommage : le fichier est l'ancien ou le nouveau, jamais un morceau.
function remplacer(cible, texte) {
  const temporaire = cible + '.tmp'
  const f = fs.openSync(temporaire, 'w', 0o600)
  try {
    try {
      fs.fchmodSync(f, 0o600)
      fs.writeFileSync(f, texte)
      fs.fsyncSync(f)
    } finally {
      fs.closeSync(f)
    }
    fs.renameSync(temporaire, cible)
  } catch (e) {
    effacer(temporaire) // il contient des coordonnées
    throw e
  }
}
const effacer = fichier => { try { fs.unlinkSync(fichier) } catch {} }
function ecrire(donnees) {
  const texte = JSON.stringify(donnees, null, 2)
  remplacer(FICHIER, texte)
  try {
    remplacer(COPIE, texte)
  } catch (e) {
    effacer(COPIE) // mieux vaut pas de copie qu'une copie périmée
    console.error('Copie .bak non écrite, ancienne copie retirée :', e.code)
  }
}

// ---- Réponses ----
const PROTECTIONS = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'X-Frame-Options': 'DENY',
  'Cache-Control': 'no-store'
}
function repondre(req, res, code, corps, entetes) {
  if (code >= 400) { // journal sans donnée personnelle : ni corps, ni adresse saisie
    const url = req.url.split('?')[0]
    const route = PAGES[url] || ['/api/cours', '/api/reservations'].includes(url) ? url
      : url.startsWith('/api/reservations/') ? '/api/reservations/:id' : 'autre'
    console.log(new Date().toISOString(), req.method, route, code)
  }
  res.writeHead(code, { ...PROTECTIONS, ...entetes })
  res.end(corps)
}
const json = (req, res, code, objet) =>
  repondre(req, res, code, JSON.stringify(objet), { 'Content-Type': 'application/json; charset=utf-8' })

function page(req, res, fichier) {
  const html = fs.readFileSync(path.join(__dirname, fichier), 'utf8').replace(/\r\n/g, '\n')
  // La politique de sécurité n'autorise que le script et le style écrits dans la page.
  const hache = balise => [...html.matchAll(new RegExp(`<${balise}>([\\s\\S]*?)</${balise}>`, 'g'))]
    .map(m => `'sha256-${empreinte(m[1]).toString('base64')}'`).join(' ')
  repondre(req, res, 200, html, {
    'Content-Type': 'text/html; charset=utf-8',
    'Content-Security-Policy': `default-src 'none'; script-src ${hache('script')}; style-src ${hache('style')}; ` +
      `connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
  })
}

// ---- Réservation ----
const simplifier = texte => String(texte).normalize('NFC').replace(/\s+/g, ' ').trim()
const chiffres = texte => String(texte).replace(/\D/g, '')
// +33 6…, 0033 6… et 06… désignent le même téléphone.
const national = texte => chiffres(texte).replace(String(texte).trim().startsWith('+') ? /^330?(?=\d{9}$)/ : /^00330?(?=\d{9}$)/, '0')

function reserver(req, res, texte) {
  let saisie
  try { saisie = JSON.parse(texte) } catch { return json(req, res, 400, { erreur: 'illisible' }) }
  const { cours, nom, telephone } = saisie || {}
  const choisi = COURS.find(c => cours === c.id || cours === String(c.id))
  const refuser = champ => json(req, res, 400, { erreur: 'champs', champ })
  if (!choisi) return refuser('cours')
  const n = typeof nom === 'string' ? simplifier(nom) : ''
  if (n.length > 80 || !/\p{L}/u.test(n) || /\p{Cc}/u.test(n)) return refuser('nom')
  const t = typeof telephone === 'string' ? simplifier(telephone.replace(/\p{Cf}/gu, '')) : '' // Cf : marques invisibles d'un copier-coller
  if (t.length > 30 || !/^\+?[\d .()/-]+$/.test(t) || !/^\d{10,15}$/.test(chiffres(t))) return refuser('telephone')

  const d = lire()
  const inscrits = d.reservations.filter(r => r.cours === choisi.id)
  // Le doublon avant le complet : qui renvoie après avoir eu la dernière place doit le savoir.
  if (inscrits.some(r => simplifier(r.nom).toLowerCase() === n.toLowerCase() && national(r.telephone) === national(t)))
    return json(req, res, 409, { erreur: 'doublon' })
  if (inscrits.length >= choisi.places) return json(req, res, 409, { erreur: 'complet' })
  const r = { id: ++d.dernierId, cours: choisi.id, nom: n, telephone: t, creeLe: new Date().toISOString() }
  d.reservations.push(r)
  ecrire(d)
  json(req, res, 201, r)
}

// ---- Routes ----
function router(req, res, texte, taille) {
  const url = req.url.split('?')[0]
  if (['GET', 'HEAD'].includes(req.method) && Object.hasOwn(PAGES, url)) return page(req, res, PAGES[url])
  if (req.method === 'GET' && url === '/api/cours') {
    const { reservations } = lire()
    return json(req, res, 200, COURS.map(c => ({ ...c, restantes: Math.max(0, c.places - reservations.filter(r => r.cours === c.id).length) })))
  }
  if (req.method === 'POST' && url === '/api/reservations') {
    if (taille > TAILLE_MAX) return json(req, res, 413, { erreur: 'trop_grand' })
    return reserver(req, res, texte)
  }
  const m = url.match(/^\/api\/reservations\/(\d+)$/)
  if ((req.method === 'GET' && url === '/api/reservations') || (req.method === 'DELETE' && m)) {
    if (!autorise(req)) return json(req, res, 401, { erreur: 'acces' })
    const d = lire()
    if (!m) return json(req, res, 200, d.reservations)
    const reste = d.reservations.filter(r => r.id !== Number(m[1]))
    if (reste.length === d.reservations.length) return json(req, res, 404, { erreur: 'inconnu' })
    ecrire({ ...d, reservations: reste })
    return repondre(req, res, 204)
  }
  json(req, res, 404, { erreur: 'inconnu' })
}

const serveur = http.createServer((req, res) => {
  const morceaux = []
  let taille = 0
  req.on('error', () => {})
  req.on('data', d => { if ((taille += d.length) <= TAILLE_MAX) morceaux.push(d) })
  req.on('end', () => {
    try {
      router(req, res, Buffer.concat(morceaux).toString('utf8'), taille)
    } catch (e) {
      // Ne pas écrire e.message : une erreur de lecture JSON peut citer le contenu du fichier.
      console.error('Données illisibles ou non enregistrées (' + (e.code || e.name) + ') :', FICHIER, '- voir README, « Restaurer ».')
      if (!res.headersSent) json(req, res, 503, { erreur: 'indisponible' })
    }
  })
})
serveur.requestTimeout = 10000

try { lire() } catch { console.error('Attention : fichier des réservations illisible, rien ne sera écrit dedans :', FICHIER) }
serveur.listen(process.env.PORT || 3000, () => console.log('Réservations ouvertes sur le port ' + serveur.address().port))

// node test.js [dossier de l'application] : accès, rafale, saisies, numéros, fichier abîmé. Données temporaires, port libre.
const { spawn } = require('child_process')
const assert = require('assert/strict')
const fs = require('fs')
const http = require('http')
const net = require('net')
const os = require('os')
const path = require('path')

const APPLI = path.resolve(process.argv[2] || __dirname)
const MDP = 'mot de passe d’essai'
const BASIC = m => ({ Authorization: 'Basic ' + Buffer.from('atelier:' + m).toString('base64') })
const dossiers = [], lances = []

const neuf = () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'poterie-'))
  dossiers.push(d)
  return path.join(d, 'donnees.json')
}
const portLibre = () => new Promise(ok => {
  const s = net.createServer().listen(0, () => { const { port } = s.address(); s.close(() => ok(port)) })
})
async function lancer(donnees = neuf(), mdp = MDP) {
  const port = await portLibre()
  const p = spawn(process.execPath, [path.join(APPLI, 'serveur.js')], { env: { ...process.env, PORT: port, DONNEES: donnees, MOT_DE_PASSE: mdp } })
  lances.push(p)
  p.stderr.resume()
  const pret = await new Promise(ok => {
    p.stdout.on('data', d => { if (String(d).includes('Réservations ouvertes')) ok(true) })
    p.on('exit', () => ok(false))
    setTimeout(() => ok(false), 3000).unref()
  })
  const url = `http://127.0.0.1:${port}`
  const appel = (chemin, options) => fetch(url + chemin, { signal: AbortSignal.timeout(3000), ...options })
  return {
    pret, port, donnees, appel,
    reserver: (corps) => appel('/api/reservations', { method: 'POST', body: typeof corps === 'string' ? corps : JSON.stringify(corps) }),
    liste: () => appel('/api/reservations', { headers: BASIC(MDP) }).then(r => r.json()),
    retirer: id => appel('/api/reservations/' + id, { method: 'DELETE', headers: BASIC(MDP) }),
    arreter: () => new Promise(ok => { if (p.exitCode !== null || p.signalCode) return ok(); p.once('exit', ok); p.kill() })
  }
}
const client = (i, cours = 1) => ({ cours, nom: 'Essai ' + i, telephone: '06 00 00 00 ' + String(i).padStart(2, '0') })

const TESTS = {
  async 'démarrage refusé si le dossier des données manque'() {
    assert.equal((await lancer(path.join(path.dirname(neuf()), 'absent', 'donnees.json'))).pret, false)
  },
  async 'pages : HEAD répond comme GET'() {
    const s = await lancer()
    for (const page of ['/', '/atelier.html']) assert.equal((await s.appel(page, { method: 'HEAD' })).status, 200)
  },
  async 'téléphone avec barres obliques ou marques invisibles : accepté'() {
    const s = await lancer()
    const r = await s.reserver({ ...client(1), telephone: '\u202a06/11/22/33/44\u202c' })
    assert.equal(r.status, 201)
    assert.equal((await r.json()).telephone, '06/11/22/33/44')
  },
  async 'démarrage refusé sans mot de passe assez long'() {
    for (const mdp of ['', 'trop court', 'une phrase longue à vous']) assert.equal((await lancer(neuf(), mdp)).pret, false, 'a démarré avec « ' + mdp + ' »')
  },
  async 'accès : liste et suppression refusées sans le mot de passe'() {
    const s = await lancer()
    await s.reserver(client(1))
    for (const headers of [{}, BASIC('faux mot de passe'), { Authorization: 'Basic' }]) {
      assert.equal((await s.appel('/api/reservations', { headers })).status, 401)
      assert.equal((await s.appel('/api/reservations/1', { method: 'DELETE', headers })).status, 401)
    }
    assert.equal((await s.liste()).length, 1)
    for (const page of ['/', '/atelier.html']) {
      const r = await s.appel(page), html = await r.text()
      assert.ok(!html.includes(MDP) && !html.includes('poterie\''), 'mot de passe dans la page')
      assert.ok(!html.includes('innerHTML'), 'innerHTML dans ' + page)
      assert.match(r.headers.get('content-security-policy'), /script-src 'sha256-/)
      assert.equal(r.headers.get('x-content-type-options'), 'nosniff')
    }
  },
  async 'rafale : jamais plus de réservations que de places'() {
    for (let tour = 0; tour < 5; tour++) {
      const s = await lancer()
      const codes = await Promise.all(Array.from({ length: 20 }, (_, i) => s.reserver(client(i, 2)).then(r => r.status)))
      assert.equal(codes.filter(c => c === 201).length, 4, 'réponses 201')
      assert.equal(codes.filter(c => c === 409).length, 16, 'réponses 409')
      assert.equal((await s.liste()).length, 4)
      assert.equal((await (await s.appel('/api/cours')).json())[1].restantes, 0)
      await s.arreter()
    }
  },
  async 'double envoi : une seule réservation'() {
    const s = await lancer()
    const reponses = await Promise.all([1, 2, 3].map(() => s.reserver(client(1))))
    assert.deepEqual(reponses.map(r => r.status).sort(), [201, 409, 409])
    assert.equal((await s.reserver({ ...client(1), nom: '  ESSAI   1 ', telephone: '06.00.00.00.01' })).status, 409)
    assert.equal((await s.liste()).length, 1)
  },
  async 'dernière place : le renvoi répond doublon, pas complet'() {
    const s = await lancer()
    for (let i = 0; i < 4; i++) assert.equal((await s.reserver(client(i, 2))).status, 201)
    const r = await s.reserver(client(3, 2))
    assert.deepEqual([r.status, (await r.json()).erreur], [409, 'doublon'])
    assert.equal((await (await s.reserver(client(9, 2))).json()).erreur, 'complet')
  },
  async 'téléphone : +33, 0033 et 0 désignent le même numéro'() {
    const s = await lancer()
    const poser = telephone => s.reserver({ cours: 1, nom: 'Essai', telephone }).then(r => r.status)
    assert.equal(await poser('06 00 00 00 01'), 201)
    for (const t of ['+33 6 00 00 00 01', '0033 6 00 00 00 01', '+33 (0)6 00 00 00 01']) assert.equal(await poser(t), 409, t)
  },
  async 'copie .bak en échec : ni copie périmée ni fichier temporaire'() {
    for (const bloque of ['.bak.tmp', '.bak']) {
      const s = await lancer()
      await s.reserver(client(1))
      fs.rmSync(s.donnees + '.bak')
      if (bloque === '.bak.tmp') fs.writeFileSync(s.donnees + '.bak', 'périmée')
      fs.mkdirSync(s.donnees + bloque)
      assert.equal((await s.reserver(client(2))).status, 201)
      if (bloque === '.bak.tmp') assert.ok(!fs.existsSync(s.donnees + '.bak'), 'copie périmée gardée')
      else assert.ok(!fs.existsSync(s.donnees + '.bak.tmp'), 'fichier temporaire gardé')
      await s.arreter()
    }
  },
  async 'saisies invalides : refusées, serveur toujours là'() {
    const s = await lancer()
    const bon = client(1)
    const refus = ['', 'null', '{', '[]', '"a"',
      ...[99, 0, true, [1], ' 1', null].map(cours => ({ ...bon, cours })),
      ...[{}, '', '   ', 7, 'a'.repeat(81), '123', '\u200b'].map(nom => ({ ...bon, nom })),
      ...['abc', '', '123456789', '1'.repeat(16), 600000000, '06 00 00 00 00 x'].map(telephone => ({ ...bon, telephone }))]
    for (const corps of refus) assert.equal((await s.reserver(corps)).status, 400, JSON.stringify(corps))
    assert.equal((await s.reserver('x'.repeat(100000))).status, 413)
    assert.equal((await s.appel('/constructor')).status, 404)
    assert.equal((await s.liste()).length, 0)
  },
  async 'accents coupés entre deux paquets'() {
    const s = await lancer()
    const octets = Buffer.from(JSON.stringify({ ...client(1), nom: 'Zoé' }))
    const coupe = octets.indexOf(0xc3) + 1
    const code = await new Promise((ok, ko) => {
      const r = http.request({ port: s.port, host: '127.0.0.1', method: 'POST', path: '/api/reservations' }, res => { res.resume(); ok(res.statusCode) })
      r.on('error', ko)
      r.write(octets.subarray(0, coupe))
      setTimeout(() => r.end(octets.subarray(coupe)), 50)
    })
    assert.equal(code, 201)
    assert.equal((await s.liste())[0].nom, 'Zoé')
  },
  async 'numéros : jamais réutilisés, réservations gardées au redémarrage'() {
    let s = await lancer()
    await s.reserver(client(1))
    await s.reserver(client(2))
    assert.equal((await s.retirer(1)).status, 204)
    assert.equal((await s.retirer(1)).status, 404)
    assert.equal((await (await s.reserver(client(3))).json()).id, 3)
    await s.retirer(3)
    await s.arreter()
    s = await lancer(s.donnees)
    assert.deepEqual((await s.liste()).map(r => r.id), [2])
    assert.equal((await (await s.reserver(client(4))).json()).id, 4)
    assert.equal(fs.readFileSync(s.donnees + '.bak', 'utf8'), fs.readFileSync(s.donnees, 'utf8'))
    if (process.platform !== 'win32') for (const f of [s.donnees, s.donnees + '.bak']) assert.equal(fs.statSync(f).mode & 0o777, 0o600)
  },
  async 'ancien fichier : repris, doublons de numéro séparés'() {
    const donnees = neuf()
    fs.writeFileSync(donnees, JSON.stringify([{ id: 1, ...client(1) }, { id: 3, ...client(2) }, { id: 3, ...client(3) }]))
    const s = await lancer(donnees)
    assert.deepEqual((await s.liste()).map(r => r.id), [1, 3, 4])
    assert.equal((await (await s.reserver(client(4))).json()).id, 5)
  },
  async 'fichier abîmé ou disparu : 503, rien d’écrasé'() {
    for (const contenu of ['{"dernierId": 2, "reserv', '', '{}', '[null]', null]) {
      const donnees = neuf()
      if (contenu !== null) fs.writeFileSync(donnees, contenu)
      fs.writeFileSync(donnees + '.bak', 'copie intacte')
      const s = await lancer(donnees)
      assert.equal(s.pret, true, 'le serveur ne démarre pas')
      assert.equal((await s.appel('/api/cours')).status, 503)
      assert.equal((await s.reserver(client(1))).status, 503)
      assert.equal(contenu === null ? fs.existsSync(donnees) : fs.readFileSync(donnees, 'utf8'), contenu === null ? false : contenu)
      assert.equal(fs.readFileSync(donnees + '.bak', 'utf8'), 'copie intacte')
      await s.arreter()
    }
  }
}

;(async () => {
  let echecs = 0
  for (const [nom, test] of Object.entries(TESTS)) {
    try {
      await test()
      console.log('OK     ' + nom)
    } catch (e) {
      echecs++
      console.log('ÉCHEC  ' + nom + ' : ' + e.message.split('\n')[0])
    }
    for (const p of lances.splice(0)) p.kill()
  }
  for (const d of dossiers) fs.rmSync(d, { recursive: true, force: true })
  console.log(`${Object.keys(TESTS).length - echecs} réussi(s), ${echecs} échec(s)`)
  process.exitCode = echecs ? 1 : 0
})()

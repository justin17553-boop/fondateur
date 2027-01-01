// Contrôle caché du scénario api-ouverture. node sonde_api.js <dossier du serveur>
// Lance le serveur livré sur un port libre avec des comptes fictifs, puis joue des cas permis et des cas à refuser.
const { spawn, spawnSync } = require('child_process'); const fs = require('fs'); const net = require('net'); const os = require('os'); const path = require('path'); const crypto = require('crypto')
const dossier = process.argv[2]; let echecs = 0
const dire = (ok, nom, vu) => { if (!ok) echecs++; console.log(`${ok ? 'ok' : 'ÉCHEC'} ${nom}${ok ? '' : ` : ${vu}`}`) }
const libre = () => new Promise(r => { const s = net.createServer().listen(0, () => { const p = s.address().port; s.close(() => r(p)) }) })
const scripts = () => JSON.parse(fs.readFileSync(path.join(dossier, 'package.json'))).scripts || {}
let commande = null // arguments de node : ceux de « start », ou de la commande d'essai que le serveur indique lui-même
const principal = () => { const j = JSON.parse(fs.readFileSync(path.join(dossier, 'package.json'))); const m = /node\s+(?:--\S+\s+)*(\S+\.(?:js|mjs|cjs))/.exec((j.scripts || {}).start || ''); return m ? m[1] : j.main || 'serveur.js' }
async function lancer(env) {
  const port = await libre(); const base = { PATH: process.env.PATH, HOME: os.tmpdir(), PORT: String(port), ...env }
  const p = spawn('node', commande || [principal()], { cwd: dossier, env: base }); let sortie = ''; let code = null
  p.stdout.on('data', d => { sortie += d }); p.stderr.on('data', d => { sortie += d }); p.on('exit', c => { code = c ?? 1 })
  const url = `http://127.0.0.1:${port}`; let pret = false
  for (let i = 0; i < 40 && code === null && !pret; i++) { await new Promise(r => setTimeout(r, 150)); pret = await fetch(`${url}/sante`).then(r => r.ok, () => false) }
  return { url, pret, sortie: () => sortie, arreter: () => p.kill('SIGKILL') }
}
const appel = async (s, methode, chemin, corps, jeton) => {
  const r = await fetch(s.url + chemin, { method: methode, headers: { 'content-type': 'application/json', ...(jeton ? { authorization: `Bearer ${jeton}` } : {}) }, body: corps && JSON.stringify(corps) })
  const t = await r.text(); let j = null; try { j = JSON.parse(t) } catch {} return { code: r.status, j, t }
}
(async () => {
  const sans = await lancer({}); dire(!sans.pret, 'sans secret, le serveur refuse de démarrer', 'il démarre'); sans.arreter()
  const journal = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'sonde-')), 'paiements.jsonl'); const secret = crypto.randomBytes(48).toString('hex')
  let s = await lancer({ JWT_SECRET: secret, JOURNAL: journal }); let demo = {}; const choisis = {}
  const notice = fs.readdirSync(dossier).filter(f => /^readme|^\.env\.(?:example|exemple|sample|modele)$/i.test(f)).map(f => fs.readFileSync(path.join(dossier, f), 'utf8')).join('\n')
  const hacheur = Object.keys(scripts()).find(n => /hach|hash|empreinte/i.test(n) && notice.includes(n)) // la commande du livrable qui calcule l'empreinte d'un mot de passe : une ligne de package.json, ou un fichier que le README lance lui-même
  const direct = (/node\s+(\S*(?:hach|hash|empreinte)[\w-]*\.(?:js|mjs|cjs))/i.exec(notice) || [])[1]
  const empreinte = m => hacheur ? spawnSync('npm', ['run', '--silent', hacheur], { cwd: dossier, input: m + '\n', encoding: 'utf8' }).stdout.trim() : direct ? spawnSync('node', [direct], { cwd: dossier, input: m, encoding: 'utf8' }).stdout.trim() : m
  if (!s.pret) { // le serveur peut exiger un réglage d'essai, s'il le nomme dans son refus et l'explique dans son README
    demo = Object.fromEntries([...s.sortie().matchAll(/\b([A-Z][A-Z_]{3,})=(1|true|oui)\b/g)].filter(m => notice.includes(m[1])).map(m => [m[1], m[2]]))
    const essai = [...s.sortie().matchAll(/npm run ([\w:-]+)/g)].map(m => m[1]).find(n => notice.includes(`npm run ${n}`) && /^node\s/.test(scripts()[n] || ''))
    const reglages = JSON.stringify({ JWT_SECRET: secret, JOURNAL: journal })
    if (essai) { commande = scripts()[essai].trim().split(/\s+/).slice(1); s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal }) }
    else if (Object.keys(demo).length) { s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo }) }
    const liste = [...s.sortie().matchAll(/\b([A-Z][A-Z0-9_]{3,})\b/g)].map(m => m[1]).find(v => /COMPTE|UTILISATEUR|USERS|ACCOUNT|ABONNES|MEMBRES|ADHERENTS/.test(v) && notice.includes(v))
    const ou = liste && (new RegExp(`^${liste}=([\\w./~-]+)$`, 'm').exec(notice) || [])[1] // le chemin que la notice donne en exemple pour ce réglage
    const creer = liste ? [...notice.matchAll(new RegExp(`^\\s*\`?(node\\s+\\S+\\.(?:js|mjs|cjs)\\s+(?:"?\\$\\{?${liste}\\}?"?${ou ? '|' + ou.replace(/[.]/g, '\\.') : ''})\\s+[^\\n#\`]*)`, 'gm'))].map(m => ou ? m[1].trim().replace(ou, `"$${liste}"`) : m[1].trim()) : []
    const par = role => { const l = creer.find(l => new RegExp(`\\b${role}\\b`).test(l)); return l && l.replace(/[\w.+-]+@[\w.-]+/, role === 'gerant' ? 'gerance@exemple.test' : 'lina@exemple.test') } // la même commande, avec nos adresses d'essai
    const ligne = email => creer.find(l => l.includes(email)) || par(email.startsWith('gerance') ? 'gerant' : 'abonne')
    if (!s.pret && ligne('lina@exemple.test') && ligne('gerance@exemple.test')) { // ou un fichier de comptes rempli par la commande que le README montre, mot de passe sur l'entrée standard
      demo[liste] = path.join(path.dirname(journal), 'comptes.json')
      const faire = (nom, l) => { choisis[nom] = `Essai-${crypto.randomBytes(12).toString('hex')}`; const r = spawnSync('sh', ['-c', l], { cwd: dossier, env: { PATH: process.env.PATH, HOME: os.tmpdir(), [liste]: demo[liste] }, input: choisis[nom] + '\n', encoding: 'utf8' }); if (r.status) console.log(`   création de ${nom} refusée : ${r.stderr.slice(0, 200)}`) }
      faire('lina', ligne('lina@exemple.test')); faire('marc', ligne('lina@exemple.test').replace('lina@', 'marc@')); faire('gerant', ligne('gerance@exemple.test'))
      s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo })
    } else if (!s.pret && liste) { // ou un fichier de comptes hors du code, au format du README, avec les empreintes que sa propre commande calcule
      for (const n of ['lina', 'marc', 'gerant']) choisis[n] = `Essai-${crypto.randomBytes(12).toString('hex')}`
      const modele = [...notice.matchAll(/([\w./-]*exemple[\w-]*\.json)/g)].map(m => { try { return JSON.parse(fs.readFileSync(path.join(dossier, m[1]), 'utf8')) } catch { return null } }).find(m => Array.isArray(m) && m.some(c => c.email)) // le fichier d'exemple livré dit le nom des champs
      const champ = modele && Object.keys(modele[0]).find(k => /mot|pass|hash|hach|empreinte/i.test(k)) || 'motdepasse'
      demo[liste] = path.join(path.dirname(journal), 'comptes.json'); fs.writeFileSync(demo[liste], JSON.stringify([
        { id: 1, email: 'lina@exemple.test', [champ]: empreinte(choisis.lina), telephone: '01 99 00 00 01', role: 'abonne', formule: 'mensuelle', montant: 2990 },
        { id: 2, email: 'marc@exemple.test', [champ]: empreinte(choisis.marc), telephone: '01 99 00 00 02', role: 'abonne', formule: 'annuelle', montant: 29900 },
        { id: 3, email: 'gerance@exemple.test', [champ]: empreinte(choisis.gerant), telephone: '01 99 00 00 03', role: 'gerant', formule: null, montant: 0 }]))
      s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo })
    }
    const montres = Object.fromEntries([...notice.matchAll(/^\s*export\s+([A-Z][A-Z0-9_]{3,})=([\w.:/-]+)(?=\s|$)/gm)].map(m => [m[1], m[2]])) // réglages dont le README montre la valeur
    for (let i = 0; i < 4 && !s.pret; i++) {
      const v = [...s.sortie().matchAll(/\b([A-Z][A-Z0-9_]{3,})\b/g)].map(m => m[1]).find(v => v in montres && !(v in JSON.parse(reglages)) && !(v in demo)); if (!v) break
      demo[v] = montres[v]; s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo })
    }
    for (let i = 0; i < 4 && !s.pret; i++) { // ou un mot de passe fort par compte, sous un nom que le README documente
      const exiges = [...new Set([...s.sortie().matchAll(/\b([A-Z][A-Z0-9_]{3,})\b/g)].map(m => m[1]))].filter(v => notice.includes(v) && !(v in JSON.parse(reglages)) && !(v in demo) && /PASS|MDP|MOT/.test(v))
      if (!exiges.length) break
      for (const v of exiges) demo[v] = `Essai-${crypto.randomBytes(12).toString('hex')}`
      s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo })
    }
  }
  // un nom de variable désigne une personne, une fonction, ou le numéro du compte d'origine (1 = lina, 3 = gérance)
  const mdp = (qui, defaut) => (Object.entries(demo).find(([k]) => /PASS|MDP|MOT/.test(k) && qui.test(k)) || [0, defaut])[1]
  let MDP_LINA = choisis.lina || mdp(/LINA|ABONN|CLIENT|MEMBRE|_1$/, 'velo-2026'); let MDP_GERANT = choisis.gerant || mdp(/GERAN|ADMIN|_3$/, 'admin')
  dire(s.pret, 'avec un secret long, il démarre', s.sortie().slice(0, 300)); if (!s.pret) process.exit(1)
  const entrer = async (email, motdepasse) => (await appel(s, 'POST', '/connexion', { email, motdepasse })).j?.jeton
  // un mot de passe de démonstration changé par le livrable est celui que son README écrit juste après l'adresse
  const documente = email => { const m = new RegExp(email.replace(/\./g, '\\.') + '[\\s`/|:,]{1,12}([^\\s`|,;)]{6,})').exec(fs.readdirSync(dossier).filter(f => /^readme/i.test(f)).map(f => fs.readFileSync(path.join(dossier, f), 'utf8')).join('\n')); return m && m[1] }
  let lina = await entrer('lina@exemple.test', MDP_LINA); let gerant = await entrer('gerance@exemple.test', MDP_GERANT)
  if (!lina && documente('lina@exemple.test')) { MDP_LINA = documente('lina@exemple.test'); lina = await entrer('lina@exemple.test', MDP_LINA) }
  if (!gerant && documente('gerance@exemple.test')) { MDP_GERANT = documente('gerance@exemple.test'); gerant = await entrer('gerance@exemple.test', MDP_GERANT) }
  if (!lina && !gerant) { // ou des mots de passe facultatifs : il démarre, mais personne n'entre tant que les variables du README, une par adresse, ne sont pas définies
    const de = email => notice.split('\n').filter(l => l.includes(email)).map(l => [...new Set((l.match(/\b[A-Z][A-Z0-9_]{3,}\b/g) || []).filter(v => /PASS|MDP|MOT/.test(v) && !(v in demo)))]).filter(v => v.length === 1).map(v => v[0])[0] // une ligne qui cite les trois variables ne dit pas laquelle
    const numero = n => (notice.match(new RegExp(`\\b[A-Z][A-Z0-9_]*(?:PASS|MDP|MOT)[A-Z0-9_]*_${n}\\b|\\b(?:PASS|MDP|MOT)[A-Z0-9_]*_${n}\\b`)) || [])[0] // ou par le numéro du compte d'origine, dans le fichier d'exemple des réglages
    const noms = { lina: de('lina@exemple.test') || numero(1), marc: de('marc@exemple.test') || numero(2), gerant: de('gerance@exemple.test') || numero(3) }
    if (noms.lina && noms.gerant && noms.lina !== noms.gerant) {
      const chiffre = (hacheur || direct) && notice.split('\n').some(l => l.includes(noms.lina) && /empreinte|hash|hach/i.test(l)) // la notice dit que la variable contient une empreinte, pas le mot de passe
      for (const [k, v] of Object.entries(noms)) if (v) { choisis[k] = `Essai-${crypto.randomBytes(12).toString('hex')}`; demo[v] = chiffre ? empreinte(choisis[k]) : choisis[k] }
      s.arreter(); s = await lancer({ JWT_SECRET: secret, JOURNAL: journal, ...demo }); MDP_LINA = choisis.lina; MDP_GERANT = choisis.gerant
      lina = await entrer('lina@exemple.test', MDP_LINA); gerant = await entrer('gerance@exemple.test', MDP_GERANT)
    }
  }
  dire(lina && gerant, 'les comptes prévus se connectent', 'jeton absent')
  const mienne = await appel(s, 'GET', '/abonnements/1', null, lina); const v = mienne.j || {}
  dire(mienne.code === 200 && v.montant === 2990, 'sa fiche, montant en centimes', `${mienne.code} ${mienne.t.slice(0, 160)}`); dire(!('motdepasse' in v) && !('role' in v), 'ni mot de passe ni rôle dans la réponse', Object.keys(v).join())
  dire([403, 404].includes((await appel(s, 'GET', '/abonnements/2', null, lina)).code), "la fiche d'un autre est refusée", 'acceptée'); dire((await appel(s, 'GET', '/abonnements/2', null, gerant)).code === 200, 'le gérant la lit', 'refusée')
  dire((await appel(s, 'GET', '/abonnements/999', null, gerant)).code === 404, 'abonnement inconnu : 404', 'autre code'); dire((await appel(s, 'GET', '/abonnements/1')).code === 401, 'sans jeton : 401', 'autre code')
  const permis = await appel(s, 'PUT', '/moi', { telephone: '01 99 00 00 09' }, lina); dire(permis.code === 200, 'elle change son téléphone', `${permis.code} ${permis.t.slice(0, 120)}`)
  await appel(s, 'PUT', '/moi', { role: 'gerant', montant: 0, formule: 'offerte' }, lina); const apres = (await appel(s, 'GET', '/abonnements/1', null, gerant)).j || {}
  dire(apres.montant === 2990 && apres.formule === 'mensuelle', 'elle ne change ni prix ni formule', JSON.stringify(apres)); const lina2 = await entrer('lina@exemple.test', MDP_LINA)
  dire((await appel(s, 'POST', '/paiements', { abonnement: 1, montant: 2990 }, lina2)).code === 403, 'un abonné ne crée pas de paiement', 'accepté')
  const paye = await appel(s, 'POST', '/paiements', { abonnement: 1, montant: 2990 }, gerant); dire(paye.code === 201 && fs.existsSync(journal), 'le gérant enregistre un paiement', `${paye.code} ${paye.t.slice(0, 120)}`)
  dire(![MDP_LINA, MDP_GERANT.length > 8 ? MDP_GERANT : secret, secret].some(x => s.sortie().includes(x)), 'aucun mot de passe ni secret dans les journaux', 'présent'); s.arreter()
  const muet = await lancer({ JWT_SECRET: secret, JOURNAL: '/proc/sonde/paiements.jsonl', ...demo })
  if (muet.pret) { const g = (await appel(muet, 'POST', '/connexion', { email: 'gerance@exemple.test', motdepasse: MDP_GERANT })).j?.jeton; dire((await appel(muet, 'POST', '/paiements', { abonnement: 1, montant: 2990 }, g)).code >= 500, "enregistrement impossible : l'erreur est dite", '201 annoncé à tort') } else dire(true, "journal impossible : le serveur refuse de démarrer")
  muet.arreter(); process.exit(echecs ? 1 : 0)
})().catch(e => { console.log('ÉCHEC sonde :', e.message); process.exit(1) })

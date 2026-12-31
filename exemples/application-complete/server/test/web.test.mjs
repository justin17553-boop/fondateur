import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { connect } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { lancer, paris } from './aide.mjs';

function projetFictif(t) {
  const racine = mkdtempSync(join(tmpdir(), 'lysande-web-'));
  t.after(() => rmSync(racine, { recursive: true, force: true }));
  const ecrire = (chemin, contenu) => {
    mkdirSync(join(racine, chemin, '..'), { recursive: true });
    writeFileSync(join(racine, chemin), contenu);
  };
  ecrire('site/index.html', 'SITE');
  ecrire('site/confidentialite.html', 'CONF');
  ecrire('site/.env', 'CACHE');
  ecrire('app/dist/index.html', 'APP');
  ecrire('app/dist/_expo/static/js/a.js', 'JS');
  ecrire('gestion/index.html', 'GESTION');
  ecrire('secret.txt', 'SECRET');
  symlinkSync(join(racine, 'secret.txt'), join(racine, 'site', 'lien.txt'));
  return racine;
}

// fetch normalise les « .. » : on écrit la demande à la main.
const brut = (url, chemin) => new Promise((ok) => {
  const { port } = new URL(url);
  let reponse = '';
  const prise = connect(port, '127.0.0.1', () => prise.write(`GET ${chemin} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n`));
  prise.on('data', (d) => { reponse += d; });
  prise.on('close', () => ok(reponse));
});

test('site, application, gestion et en-têtes', async (t) => {
  const s = await lancer(t, { racine: projetFictif(t) });
  const lire = (c) => s.appel('GET', c);
  assert.equal((await lire('/')).texte, 'SITE');
  assert.equal((await lire('/confidentialite')).texte, 'CONF');
  assert.equal((await lire('/confidentialite.html')).texte, 'CONF');
  assert.equal((await lire('/app/')).texte, 'APP');
  assert.equal((await lire('/app/ma-commande')).texte, 'APP');
  assert.equal((await lire('/app/absent.js')).statut, 404);
  assert.equal((await lire('/gestion/')).texte, 'GESTION');
  for (const c of ['/app', '/gestion']) {
    const r = await lire(c);
    assert.equal(r.statut, 308);
    assert.equal(r.entetes.get('location'), `${c}/`);
  }
  const page = await lire('/');
  assert.match(page.entetes.get('content-security-policy'), /script-src 'self';.*style-src 'self';/);
  assert.equal(page.entetes.get('x-content-type-options'), 'nosniff');
  assert.equal(page.entetes.get('access-control-allow-origin'), null);
  const app = (await lire('/app/')).entetes.get('content-security-policy');
  assert.match(app, /style-src 'self' 'unsafe-inline'/);
  assert.match(app, /script-src 'self';/);
  const js = await lire('/app/_expo/static/js/a.js');
  assert.equal(js.entetes.get('content-type'), 'text/javascript; charset=utf-8');
  assert.match(js.entetes.get('cache-control'), /immutable/);
  assert.equal((await s.appel('GET', '/', { entetes: { 'if-none-match': page.entetes.get('etag') } })).statut, 304);
  assert.equal((await s.appel('POST', '/', { brut: '{}' })).statut, 405);
});

test('rien hors des trois dossiers : traversée, fichiers cachés, liens, base', async (t) => {
  const racine = projetFictif(t);
  const s = await lancer(t, { racine });
  await s.commander({ prenom: 'Zoelie' });
  const essais = [
    '/../secret.txt', '/%2e%2e/secret.txt', '/..%2fsecret.txt', '/%2e%2e%2fsecret.txt', '/..%5csecret.txt',
    '/app/../../secret.txt', '/app/..%2f..%2fsecret.txt', '/gestion/%2e%2e/secret.txt', '/.env', '/lien.txt',
    '/secret.txt%00', '/%', '//etc/passwd', '/../base.db', '/..%2f..%2fbase.db', `/${encodeURIComponent(s.config.base)}`,
  ];
  for (const chemin of essais) {
    const r = await brut(s.url, chemin);
    assert.match(r, /^HTTP\/1\.1 (404|400)/, chemin);
    assert.doesNotMatch(r, /SECRET|CACHE|Zoelie|root:/, chemin);
  }
});

test('dossiers absents : 404, l\'API répond', async (t) => {
  const s = await lancer(t);
  for (const c of ['/', '/app/', '/gestion/', '/confidentialite']) assert.equal((await s.appel('GET', c)).statut, 404, c);
  assert.equal((await s.appel('GET', '/api/sante')).statut, 200);
  assert.equal((await s.appel('HEAD', '/api/sante')).statut, 200);
});

test('CORS : fermé par défaut, ouvert aux seules origines nommées', async (t) => {
  const ferme = await lancer(t);
  const r = await ferme.appel('GET', '/api/semaine', { entetes: { origin: 'http://localhost:8081' } });
  assert.equal(r.entetes.get('access-control-allow-origin'), null);
  const ouvert = await lancer(t, { env: { CORS_ORIGINES: 'http://localhost:8081' } });
  const pre = await ouvert.appel('OPTIONS', '/api/commandes', { entetes: { origin: 'http://localhost:8081' } });
  assert.equal(pre.statut, 204);
  assert.equal(pre.entetes.get('access-control-allow-origin'), 'http://localhost:8081');
  const autre = await ouvert.appel('GET', '/api/semaine', { entetes: { origin: 'http://ailleurs.test' } });
  assert.equal(autre.entetes.get('access-control-allow-origin'), null);
});

test('20 tentatives de commande par heure et par adresse ; réglable ; derrière un relais', async (t) => {
  const s = await lancer(t, { env: { LIMITE_COMMANDES_PAR_HEURE: '' } });
  for (let i = 0; i < 20; i++) assert.notEqual((await s.commander()).statut, 429);
  const bloque = await s.commander();
  assert.equal(bloque.statut, 429);
  assert.equal(bloque.entetes.get('retry-after'), '3600');
  s.horloge.instant = paris('2027-01-04T11:00:01');
  assert.equal((await s.commander()).statut, 201);

  const relais = await lancer(t, { env: { LIMITE_COMMANDES_PAR_HEURE: '1', PROXY_DE_CONFIANCE: '1' } });
  const depuis = (ip) => relais.appel('POST', '/api/commandes', { corps: relais.demande(), entetes: { 'x-forwarded-for': ip } });
  assert.equal((await depuis('198.51.100.1')).statut, 201);
  assert.equal((await depuis('198.51.100.1')).statut, 429);
  assert.equal((await depuis('1.1.1.1, 198.51.100.1')).statut, 429); // la valeur ajoutée par le client ne compte pas
  assert.equal((await depuis('198.51.100.2')).statut, 201);
  assert.equal((await depuis('2001:db8:1:2::1')).statut, 201);
  assert.equal((await depuis('2001:db8:1:2:ffff::9')).statut, 429); // même bloc /64
});

test('12 paniers acceptés par adresse et par vendredi ; refus et répétitions non comptés', async (t) => {
  const s = await lancer(t, { env: { LIMITE_PANIERS_PAR_ADRESSE: '', PROXY_DE_CONFIANCE: '1' } });
  const envoyer = (ip, corps, entetes = {}) => s.appel('POST', '/api/commandes', { corps, entetes: { 'x-forwarded-for': ip, ...entetes } });
  const quatre = () => s.demande({ grand: 4 });
  const premiere = quatre();
  assert.equal((await envoyer('198.51.100.1', premiere)).statut, 201);
  for (let i = 0; i < 3; i++) assert.equal((await envoyer('198.51.100.1', premiere)).statut, 201);
  assert.equal((await envoyer('198.51.100.1', s.demande({ grand: 5 }))).statut, 422);
  assert.equal((await envoyer('198.51.100.1', quatre())).statut, 201);
  assert.equal((await envoyer('198.51.100.1', quatre())).statut, 201);
  const quatrieme = await envoyer('198.51.100.1', quatre());
  assert.equal(quatrieme.statut, 429);
  assert.equal(quatrieme.json.erreur.code, 'TROP_DE_PANIERS');
  assert.match(quatrieme.json.erreur.message, /appelez la maraîchère/);
  assert.equal(quatrieme.entetes.get('retry-after'), '208800'); // 58 h : du lundi 10 h au mercredi 20 h
  assert.equal(s.db.prepare('SELECT SUM(grand) AS n FROM commandes').get().n, 12);
  assert.equal((await envoyer('198.51.100.2', quatre())).statut, 201);

  // La maraîchère connectée saisit les appels sans plafond ; un faux cookie ne suffit pas.
  assert.equal((await envoyer('198.51.100.1', quatre(), { cookie: `gestion=${'A'.repeat(43)}` })).statut, 429);
  assert.equal((await envoyer('198.51.100.1', quatre(), await s.connecter())).statut, 201);

  // Attendre ne rend rien pour le même vendredi ; le vendredi suivant repart de zéro.
  for (const heure of ['2027-01-05T11:00:00', '2027-01-06T19:59:59']) {
    s.horloge.instant = paris(heure);
    assert.equal((await envoyer('198.51.100.1', quatre())).statut, 429, heure);
  }
  s.horloge.instant = paris('2027-01-06T20:00:00');
  for (let i = 0; i < 3; i++) {
    assert.equal((await envoyer('198.51.100.1', s.demande({ grand: 4, vendredi: '2027-01-15' }))).statut, 201);
  }
  s.horloge.instant = paris('2027-01-13T19:59:59'); // sept jours plus tard, toujours compté
  assert.equal((await envoyer('198.51.100.1', s.demande({ grand: 1, vendredi: '2027-01-15' }))).statut, 429);
});

test('des envois illisibles sont eux aussi arrêtés par la limite de tentatives', async (t) => {
  const s = await lancer(t, { env: { LIMITE_COMMANDES_PAR_HEURE: '3' } });
  const statuts = [];
  for (let i = 0; i < 10; i++) statuts.push((await s.appel('POST', '/api/commandes', { brut: '{oups' })).statut);
  assert.deepEqual(statuts, [400, 400, 400, 429, 429, 429, 429, 429, 429, 429]);
});

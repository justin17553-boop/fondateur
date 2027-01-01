import test from 'node:test';
import assert from 'node:assert/strict';
import { request } from 'node:http';
import { symlinkSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { demarrer, MOT_DE_PASSE } from './aide.js';

test('C5 : liste avec le mot de passe, refusée sans lui ; déconnexion et expiration', async (t) => {
  const s = await demarrer(t);
  const client = (await s.commander({ petits: 2, grands: 1, telephone: '0600000007' })).json;
  const annulee = (await s.commander({ prenom: 'Dominique' })).json;
  await s.appel('DELETE', '/api/ma-commande', { jeton: annulee.jeton });
  for (const jeton of [undefined, client.jeton, 'x'.repeat(43)]) {
    const r = await s.appel('GET', '/api/gestion/commandes', { jeton });
    assert.equal(r.statut, 401);
    assert.equal(r.texte.includes('0600000007'), false);
  }
  assert.equal((await s.appel('POST', '/api/gestion/session', { corps: { motDePasse: 'faux' } })).json.erreur, 'refuse');
  const ouverture = await s.appel('POST', '/api/gestion/session', { corps: { motDePasse: MOT_DE_PASSE } });
  assert.equal(ouverture.statut, 201);
  assert.ok(Date.parse(ouverture.json.expire) > s.etat.maintenant.getTime());
  const { jeton } = ouverture.json;
  assert.deepEqual((await s.appel('GET', '/api/gestion/commandes', { jeton })).json, {
    vendredi: '2027-01-08', limite: '2027-01-06T20:00:00+01:00', capacite: 40, reserves: 3, totalEuros: 50,
    vendredis: ['2027-01-08', '2027-01-15'],
    commandes: [{ id: 1, prenom: 'Camille', telephone: '0600000007', petits: 2, grands: 1, lieu: 'ferme', total: 50 }],
  });
  // Après le mercredi 20 h : la semaine en cours reste celle à retirer, la suivante se demande.
  s.etat.maintenant = new Date('2027-01-07T09:00:00+01:00');
  const encore = await s.gestion();
  assert.equal((await s.appel('GET', '/api/gestion/commandes', { jeton: encore })).json.vendredi, '2027-01-08');
  assert.equal((await s.appel('GET', '/api/gestion/commandes?vendredi=2027-01-15', { jeton: encore })).json.reserves, 0);
  assert.equal((await s.appel('GET', '/api/gestion/commandes?vendredi=2027-01-14', { jeton: encore })).statut, 422);
  assert.equal((await s.appel('GET', '/api/gestion/commandes', { jeton })).statut, 401, 'session expirée');
  assert.equal((await s.appel('DELETE', '/api/gestion/session', { jeton: encore })).statut, 204);
  assert.equal((await s.appel('GET', '/api/gestion/commandes', { jeton: encore })).statut, 401);
});

test('connexion limitée après des échecs, puis rouverte', async (t) => {
  const s = await demarrer(t);
  const essai = (motDePasse) => s.appel('POST', '/api/gestion/session', { corps: { motDePasse } });
  const rafale = await Promise.all(Array.from({ length: 20 }, () => essai('faux')));
  assert.equal(rafale.filter((r) => r.statut === 401).length, 8);
  assert.equal(rafale.filter((r) => r.statut === 429).length, 12);
  const bloque = await essai(MOT_DE_PASSE);
  assert.equal(bloque.statut, 429);
  assert.equal(bloque.json.erreur, 'trop_de_demandes');
  assert.ok(Number(bloque.entetes.get('retry-after')) > 0);
  s.etat.maintenant = new Date(s.etat.maintenant.getTime() + 15 * 60_000);
  assert.equal((await essai(MOT_DE_PASSE)).statut, 201);
});

test('commandes limitées par adresse', async (t) => {
  const s = await demarrer(t, { debitCommandes: { max: 3, fenetreMs: 60_000 } });
  for (let i = 0; i < 3; i++) assert.equal((await s.commander()).statut, 201);
  const r = await s.commander();
  assert.equal(r.statut, 429);
  assert.equal(r.json.erreur, 'trop_de_demandes');
  assert.equal(s.total(), 3);
});

test('journal : ni prénom, ni téléphone, ni jeton, ni mot de passe, ni adresse demandée', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ prenom: 'Zéphyrine', telephone: '0699999903' })).json;
  await s.appel('GET', '/api/ma-commande', { jeton });
  const g = await s.gestion();
  await s.appel('GET', '/api/gestion/commandes?vendredi=0699999903', { jeton: g });
  await s.appel('GET', '/0699999903');
  await s.appel('GET', '/api/0699999903');
  s.db.exec('drop table secrets; alter table commandes rename to ailleurs');
  const panne = await s.commander({ prenom: 'Zéphyrine', telephone: '0699999903' });
  assert.equal(panne.statut, 500);
  assert.equal(panne.texte.includes('ailleurs'), false);
  const journal = s.etat.journal.join('\n');
  assert.match(journal, /POST \/api\/commandes 201/);
  for (const interdit of ['Zéphyrine', '0699999903', jeton, g, MOT_DE_PASSE]) assert.equal(journal.includes(interdit), false, interdit);
});

test('site, gestion, application et repli ; en-têtes de sécurité', async (t) => {
  const s = await demarrer(t);
  const pages = {
    '/': 'accueil-temoin', '/gestion': 'gestion-temoin', '/confidentialite': 'confidentialite-temoin',
    '/confidentialite.html': 'confidentialite-temoin', '/app/': 'application-temoin', '/app/ma-commande': 'application-temoin',
  };
  for (const [route, temoin] of Object.entries(pages)) {
    const r = await s.appel('GET', route);
    assert.equal(r.statut, 200, route);
    assert.ok(r.texte.includes(temoin), route);
    assert.match(r.entetes.get('content-security-policy'), /default-src 'self'.*frame-ancestors 'none'/);
    assert.equal(r.entetes.get('x-content-type-options'), 'nosniff');
  }
  const app = (await s.appel('GET', '/app/')).entetes.get('content-security-policy');
  assert.match(app, /script-src 'self' 'sha256-[A-Za-z0-9+/=]+'/);
  assert.match(app, /style-src 'self' 'unsafe-inline'/);
  assert.equal((await s.appel('GET', '/app')).entetes.get('location'), '/app/');
  assert.match((await s.appel('GET', '/app/_expo/a.js')).entetes.get('content-type'), /javascript/);
  assert.equal((await s.appel('GET', '/app/_expo/absent.js')).statut, 404);
  assert.equal((await s.appel('GET', '/absent')).statut, 404);
  assert.equal((await s.appel('POST', '/')).statut, 405);
});

test('les fichiers de site/assets/ sont servis', async (t) => {
  const s = await demarrer(t);
  mkdirSync(join(s.dossier, 'site', 'assets'));
  writeFileSync(join(s.dossier, 'site', 'assets', 'logo.svg'), '<svg/>');
  const r = await s.appel('GET', '/assets/logo.svg');
  assert.equal(r.statut, 200);
  assert.equal(r.entetes.get('content-type'), 'image/svg+xml');
});

test('aucune sortie de dossier, même par lien symbolique', async (t) => {
  const s = await demarrer(t);
  symlinkSync(join(s.dossier, 'secret.txt'), join(s.dossier, 'site', 'lien.txt'));
  const { port } = new URL(s.url);
  // http.request envoie le chemin tel quel ; fetch réduirait les « .. ».
  const brut = (path) => new Promise((ok, ko) => {
    request({ host: '127.0.0.1', port, path }, (res) => {
      let texte = '';
      res.on('data', (m) => { texte += m; });
      res.on('end', () => ok({ statut: res.statusCode, texte }));
    }).on('error', ko).end();
  });
  for (const chemin of ['/../secret.txt', '/app/../../secret.txt', '/%2e%2e/secret.txt', '/..%2fsecret.txt',
    '/app/..%2f..%2fsecret.txt', '/..%5csecret.txt', '/%00', '/%', '//../secret.txt', '/lien.txt']) {
    const r = await brut(chemin);
    assert.equal(r.statut, 404, chemin);
    assert.equal(r.texte.includes('SECRET'), false, chemin);
  }
});

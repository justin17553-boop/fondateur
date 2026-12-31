import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lancer, paris, MDP } from './aide.mjs';

test('C5 : la liste exige le mot de passe ; cookie protégé ; déconnexion', async (t) => {
  const s = await lancer(t);
  await s.commander({ prenom: 'Zoelie' });
  for (const entetes of [{}, { cookie: 'gestion=' + 'A'.repeat(43) }, { authorization: `Bearer ${MDP}` }]) {
    const r = await s.appel('GET', '/api/gestion/semaine', { entetes });
    assert.equal(r.statut, 401);
    assert.doesNotMatch(r.texte, /Zoelie/);
  }
  const ouverture = await s.appel('POST', '/api/gestion/session', { corps: { motDePasse: MDP } });
  assert.equal(ouverture.statut, 200);
  assert.match(ouverture.entetes.get('set-cookie'), /^gestion=[\w-]{43}; Path=\/api; HttpOnly; SameSite=Strict; Max-Age=43200$/);
  const cookie = ouverture.entetes.get('set-cookie').split(';')[0];
  assert.equal((await s.appel('GET', '/api/gestion/semaine', { entetes: { cookie } })).statut, 200);
  await s.appel('DELETE', '/api/gestion/session', { entetes: { cookie } });
  assert.equal((await s.appel('GET', '/api/gestion/semaine', { entetes: { cookie } })).statut, 401);
});

test('la session expire après 12 heures', async (t) => {
  const s = await lancer(t);
  const entetes = await s.connecter();
  s.horloge.instant = paris('2027-01-04T22:00:00');
  assert.equal((await s.appel('GET', '/api/gestion/semaine', { entetes })).statut, 401);
});

test('liste : par lieu, triée par prénom, sommes, semaine suivante, annulation', async (t) => {
  const s = await lancer(t);
  const zoe = await s.commander({ prenom: 'Zoé', petit: 1, grand: 1, telephone: '0600000001' });
  await s.commander({ prenom: 'émile', grand: 2 });
  await s.commander({ prenom: 'Bob', lieu: 'cafe' });
  s.horloge.instant = paris('2027-01-07T09:00:00');
  await s.commander({ vendredi: '2027-01-15', grand: 3 });
  const entetes = await s.connecter();
  const liste = (await s.appel('GET', '/api/gestion/semaine', { entetes })).json;
  assert.equal(liste.vendredi, '2027-01-08');
  assert.equal(liste.ouverte, false);
  assert.equal(liste.total, 5);
  assert.deepEqual(liste.suivant, { vendredi: '2027-01-15', total: 3 });
  const [ferme, cafe] = liste.lieux;
  assert.deepEqual(ferme.commandes.map((c) => c.prenom), ['émile', 'Zoé']);
  assert.deepEqual([ferme.petit, ferme.grand, ferme.totalCentimes, cafe.totalCentimes], [1, 3, 8000, 2200]);
  assert.equal(ferme.commandes[1].telephone, '+33600000001');
  assert.equal(ferme.commandes[1].telephoneAffiche, '06 00 00 00 01');

  // La maraîchère annule même après la limite ; le client le voit ; rejouable.
  const reference = zoe.json.commande.reference;
  for (let i = 0; i < 2; i++) {
    const r = await s.appel('POST', `/api/gestion/commandes/${reference}/annulation`, { entetes });
    assert.equal(r.statut, 200);
    assert.equal(r.json.commande.annuleePar, 'maraichere');
  }
  const vue = await s.appel('GET', `/api/commandes/${reference}`, { entetes: s.auth(zoe.json.secret) });
  assert.equal(vue.json.commande.annuleePar, 'maraichere');
  assert.equal((await s.appel('GET', '/api/gestion/semaine', { entetes })).json.total, 3);
  assert.equal((await s.appel('POST', '/api/gestion/commandes/AAAAAAAAAAAAAAAA/annulation', { entetes })).statut, 404);
  assert.equal((await s.appel('POST', `/api/gestion/commandes/${reference}/annulation`)).statut, 401);
});

test('5 mots de passe faux par quart d\'heure, même en rafale', async (t) => {
  const s = await lancer(t);
  const essayer = (motDePasse, entetes) => s.appel('POST', '/api/gestion/session', { corps: { motDePasse }, entetes });
  const rafale = await Promise.all(Array.from({ length: 20 }, () => essayer('faux')));
  assert.equal(rafale.filter((r) => r.statut === 401).length, 5);
  assert.equal(rafale.filter((r) => r.statut === 429).length, 15);
  const bloque = await essayer(MDP, { 'x-forwarded-for': '203.0.113.9' }); // en-tête ignoré sans relais déclaré
  assert.equal(bloque.statut, 429);
  assert.equal(bloque.entetes.get('retry-after'), '900');
  s.horloge.instant = paris('2027-01-04T10:15:01');
  assert.equal((await essayer(MDP)).statut, 200);
});

test('une autre origine ne peut pas agir sur la gestion', async (t) => {
  const s = await lancer(t, { env: { CORS_ORIGINES: 'http://ailleurs.test' } });
  const entetes = { ...(await s.connecter()), origin: 'http://ailleurs.test' };
  const r = await s.commander();
  const refus = await s.appel('POST', `/api/gestion/commandes/${r.json.commande.reference}/annulation`, { entetes });
  assert.equal(refus.statut, 403);
  assert.equal(refus.entetes.get('access-control-allow-origin'), null);
  const meme = { ...entetes, origin: s.url };
  assert.equal((await s.appel('POST', `/api/gestion/commandes/${r.json.commande.reference}/annulation`, { entetes: meme })).statut, 200);
});

test('sans mot de passe configuré, la gestion est fermée ; un mot de passe court arrête le démarrage', async (t) => {
  const s = await lancer(t, { env: { MOT_DE_PASSE_GESTION: '' } });
  assert.equal((await s.appel('POST', '/api/gestion/session', { corps: { motDePasse: '' } })).statut, 503);
  assert.equal((await s.appel('GET', '/api/gestion/semaine')).statut, 503);
  const { lireConfig } = await import('../config.mjs');
  assert.throws(() => lireConfig({ MOT_DE_PASSE_GESTION: 'court', DB_PATH: '/tmp/x.db' }), /12 caractères/);
  assert.throws(() => lireConfig({ DB_PATH: 'donnees/base.db' }, process.cwd()), /hors du dossier/);
  assert.throws(() => lireConfig({ PORT: 'abc', DB_PATH: '/tmp/x.db' }), /PORT/);
});

test('les refus de connexion et les blocages laissent une ligne au journal, sans donnée de la personne', async (t) => {
  const lignes = [];
  t.mock.method(console, 'warn', (ligne) => lignes.push(ligne));
  const s = await lancer(t, { env: { LIMITE_COMMANDES_PAR_HEURE: '2', LIMITE_PANIERS_PAR_ADRESSE: '4' } });
  const essayer = (motDePasse) => s.appel('POST', '/api/gestion/session', { corps: { motDePasse } });
  for (let i = 0; i < 9; i++) await essayer('secret-tape-par-erreur');
  const h = '2027-01-04T09:00:00.000Z refus';
  assert.deepEqual(lignes.splice(0), [
    ...Array(5).fill(`${h} 401 MOT_DE_PASSE_FAUX (gestion)`), `${h} 429 TROP_DE_TENTATIVES (gestion)`,
  ]);

  await s.commander({ grand: 4, prenom: 'Zoelie' });
  for (let i = 0; i < 4; i++) await s.commander({ prenom: 'Zoelie' }); // 1 refus de paniers, puis 3 de tentatives
  assert.deepEqual(lignes.splice(0), [`${h} 429 TROP_DE_PANIERS (commande)`, `${h} 429 TROP_DE_TENTATIVES (commande)`]);

  s.horloge.instant = paris('2027-01-04T11:00:01'); // un nouveau blocage est de nouveau signalé
  for (let i = 0; i < 6; i++) await essayer('faux');
  assert.equal(lignes.filter((l) => l.includes('429')).length, 1);
});

// Défauts D1, D3, D4, D5 et D6 de .fondateur/corrections.md.
import test from 'node:test';
import assert from 'node:assert/strict';
import { demarrer, MOT_DE_PASSE } from './aide.js';
import * as securite from '../securite.js';

const aller = (s, iso) => { s.etat.maintenant = new Date(iso); };
const liste = async (s, vendredi) =>
  (await s.appel('GET', `/api/gestion/commandes${vendredi ? `?vendredi=${vendredi}` : ''}`, { jeton: await s.gestion() })).json;

test('D1 : un vendredi qui a des commandes reste atteignable, même fermé après coup ou passé', async (t) => {
  const fermetures = [];
  const s = await demarrer(t, { fermetures });
  await s.commander(); // pour le 8
  fermetures.push('2027-01-08', '2027-01-15'); // fermeture décidée après la commande
  await s.commander({ vendredi: '2027-01-22' });
  let l = await liste(s);
  assert.equal(l.vendredi, '2027-01-08', 'fermé mais avec une commande : pas masqué');
  assert.deepEqual(l.vendredis, ['2027-01-08', '2027-01-22']);
  aller(s, '2027-01-11T10:00:00+01:00');
  l = await liste(s);
  assert.equal(l.vendredi, '2027-01-22', 'le 15, fermé et vide, est sauté');
  assert.deepEqual(l.vendredis, ['2027-01-08', '2027-01-22', '2027-01-29']);
});

test('D1 : sans fermeture ni commande, ce vendredi et le suivant', async (t) => {
  const s = await demarrer(t);
  assert.deepEqual((await liste(s)).vendredis, ['2027-01-08', '2027-01-15']);
});

test('D3 : un numéro en +33 doit avoir exactement 9 chiffres après l’indicatif', async (t) => {
  const s = await demarrer(t);
  for (const telephone of ['+33 6 12 34 56', '+33 6 12 34 56 7', '+33 6 12 34 56 789', '0033 6 12 34 56', '+330 12 34 56 78']) {
    const r = await s.commander({ telephone });
    assert.equal(r.statut, 422, telephone);
    assert.equal(r.json.champ, 'telephone');
  }
  for (const telephone of ['+33 6 12 34 56 78', '+32 470 12 34 56']) assert.equal((await s.commander({ telephone })).statut, 201, telephone);
});

const derriere = (s, ip) => s.appel('POST', '/api/commandes', { corps: s.commande(), entetes: { 'x-forwarded-for': ip } });

test('D4 : sans relais de confiance, X-Forwarded-For ne contourne pas la limite', async (t) => {
  const s = await demarrer(t, { debitCommandes: { max: 1, fenetreMs: 60_000 } });
  assert.equal((await derriere(s, '203.0.113.1')).statut, 201);
  assert.equal((await derriere(s, '203.0.113.2')).statut, 429);
});

test('D4 : derrière un relais de confiance, chaque client a sa limite (dernière adresse ajoutée)', async (t) => {
  const s = await demarrer(t, { debitCommandes: { max: 1, fenetreMs: 60_000 }, proxyDeConfiance: true });
  assert.equal((await derriere(s, '203.0.113.1')).statut, 201);
  assert.equal((await derriere(s, '203.0.113.2')).statut, 201);
  assert.equal((await derriere(s, '198.51.100.9, 203.0.113.1')).statut, 429);
});

test('D4 : PROXY_DE_CONFIANCE vaut false par défaut et refuse une valeur inconnue', () => {
  assert.equal(securite.lireProxy(undefined), false);
  assert.equal(securite.lireProxy(''), false);
  assert.equal(securite.lireProxy('false'), false);
  assert.equal(securite.lireProxy('true'), true);
  assert.throws(() => securite.lireProxy('oui'), /PROXY_DE_CONFIANCE/);
});

test('D5 : la gestion annule une commande, même après la limite : place libérée, coordonnées effacées', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ petits: 2, telephone: '0600000099' })).json;
  await s.commander({ prenom: 'Reste' });
  aller(s, '2027-01-07T10:00:00+01:00');
  const g = await s.gestion();
  const { commandes } = await liste(s);
  const { id } = commandes.find((c) => c.telephone === '0600000099');
  assert.ok(Number.isInteger(id));
  for (const faux of [undefined, jeton, 'x'.repeat(43)]) {
    assert.equal((await s.appel('DELETE', `/api/gestion/commandes/${id}`, { jeton: faux })).statut, 401);
    assert.equal((await s.appel('DELETE', '/api/gestion/commandes/999', { jeton: faux })).statut, 401);
  }
  assert.equal(s.total(), 3);
  const r = await s.appel('DELETE', `/api/gestion/commandes/${id}`, { jeton: g });
  assert.equal(r.statut, 204);
  assert.equal(r.texte, '');
  assert.equal(s.total(), 1);
  const vue = (await s.appel('GET', '/api/ma-commande', { jeton })).json.commande;
  assert.deepEqual([vue.statut, vue.prenom], ['annulee', '']);
  assert.equal(s.db.prepare('select telephone from commandes where id = ?').get(id).telephone, '');
  assert.equal((await s.appel('DELETE', `/api/gestion/commandes/${id}`, { jeton: g })).statut, 204, 'répétable');
  for (const autre of ['999', 'abc', '1.5', '-1']) {
    const absent = await s.appel('DELETE', `/api/gestion/commandes/${autre}`, { jeton: g });
    assert.equal(absent.statut, 404, autre);
    assert.equal(absent.json.erreur, 'introuvable');
  }
  assert.equal((await s.appel('GET', `/api/gestion/commandes/${id}`, { jeton: g })).statut, 405);
  assert.match(s.etat.journal.join('\n'), /DELETE \/api\/gestion\/commandes\/:id 204/);
  assert.equal(s.etat.journal.join('\n').includes(MOT_DE_PASSE), false);
});

test('D6 : les adresses dont la fenêtre est passée sortent de la mémoire', () => {
  let t = 0;
  const l = securite.limiteur({ max: 2, fenetreMs: 1000 }, () => new Date(t));
  l.compter('203.0.113.1');
  t = 500;
  l.compter('203.0.113.2');
  l.bloque('203.0.113.3'); // une simple lecture ne retient rien
  assert.equal(l.taille(), 2);
  t = 1000;
  l.purger();
  assert.equal(l.taille(), 1);
  t = 1500;
  l.purger();
  assert.equal(l.taille(), 0);
});

test('D11 : après le vendredi du retrait, DELETE efface les coordonnées sans toucher statut ni totaux', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ petits: 2, telephone: '0600000111' })).json;
  await s.commander({ prenom: 'Jour' });
  const supprimer = async (id) => s.appel('DELETE', `/api/gestion/commandes/${id}`, { jeton: await s.gestion() });
  // Le vendredi même, jusqu'à minuit à Paris : la commande est annulée, comme avant.
  aller(s, '2027-01-08T23:59:59+01:00');
  assert.equal((await supprimer(2)).statut, 204);
  assert.equal(s.total(), 2);
  aller(s, '2027-01-09T00:00:00+01:00');
  assert.equal((await supprimer(1)).statut, 204);
  assert.equal((await supprimer(1)).statut, 204, 'répétable');
  const l = await liste(s, '2027-01-08');
  assert.deepEqual([l.reserves, l.totalEuros], [2, 28]);
  assert.deepEqual(l.commandes, [{ id: 1, prenom: '', telephone: '', petits: 2, grands: 0, lieu: 'ferme', total: 28 }]);
  const vue = (await s.appel('GET', '/api/ma-commande', { jeton })).json.commande;
  assert.deepEqual([vue.statut, vue.prenom], ['confirmee', '']);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { demarrer } from './aide.js';
import { effacerAnciennes } from '../base.js';
import { lireFermetures } from '../regles.js';

test('5 paniers par téléphone et par vendredi, quelle que soit l’écriture du numéro', async (t) => {
  const s = await demarrer(t);
  const premiere = await s.commander({ telephone: '06 12 34 56 78', petits: 3 });
  assert.equal(premiere.statut, 201);
  assert.equal((await s.commander({ telephone: '+33 6.12.34.56.78', petits: 2 })).statut, 201);
  for (const telephone of ['0612345678', '+33 (0)6 12 34 56 78', '0033 6 12 34 56 78', '06-12-34-56-78']) {
    const r = await s.commander({ telephone, petits: 0, grands: 1 });
    assert.equal(r.statut, 422, telephone);
    assert.equal(r.json.erreur, 'invalide');
    assert.equal(r.json.champ, 'grands');
    assert.match(r.json.message, /5 paniers au plus par numéro de téléphone/);
  }
  assert.equal(s.total(), 5);
  // Un autre vendredi reste ouvert à ce numéro, et une annulation libère ses paniers.
  await s.appel('DELETE', '/api/ma-commande', { jeton: premiere.json.jeton });
  assert.equal((await s.commander({ telephone: '0612345678', petits: 3 })).statut, 201);
  s.etat.maintenant = new Date('2027-01-07T10:00:00+01:00');
  assert.equal((await s.commander({ telephone: '0612345678', petits: 5, vendredi: '2027-01-15' })).statut, 201);
});

test('20 demandes ensemble avec le même téléphone : 5 paniers, pas un de plus', async (t) => {
  const s = await demarrer(t);
  const r = await Promise.all(Array.from({ length: 20 }, () => s.commander({ telephone: '0600000042' })));
  assert.equal(r.filter((x) => x.statut === 201).length, 5);
  assert.equal(r.filter((x) => x.statut === 422).length, 15);
  assert.equal(s.total(), 5);
  // La base refuse aussi une écriture directe.
  assert.throws(() => s.db.exec(`insert into commandes (cle, jeton_hash, vendredi, petits, grands, lieu, prenom, telephone, total, cree_le)
    values ('a','b','2027-01-08',1,0,'ferme','x','0600000042',14,'z')`), /limite_telephone/);
});

test('l’effacement à 30 jours passe même avec beaucoup de commandes le même vendredi', async (t) => {
  const s = await demarrer(t);
  for (let i = 0; i < 4; i++) await s.commander({ petits: 3 });
  assert.equal(effacerAnciennes(s.db, new Date('2027-03-01T10:00:00+01:00')), 4);
});

test('FERMETURES : la semaine et la commande passent au vendredi ouvert suivant', async (t) => {
  const s = await demarrer(t, { fermetures: ['2027-01-08', '2027-01-15'] });
  const { json } = await s.appel('GET', '/api/semaine');
  assert.equal(json.vendredi, '2027-01-22');
  assert.equal(json.limite, '2027-01-20T20:00:00+01:00');
  const ferme = await s.commander({ vendredi: '2027-01-08' });
  assert.equal(ferme.statut, 409);
  assert.equal(ferme.json.erreur, 'semaine_changee');
  const ok = await s.commander({ vendredi: '2027-01-22' });
  assert.equal(ok.statut, 201);
  assert.equal(ok.json.commande.annulableJusqua, '2027-01-20T20:00:00+01:00');
  assert.equal(s.total('2027-01-08') + s.total('2027-01-15'), 0);
});

test('FERMETURES : liste lue depuis le réglage, vide par défaut, faute de frappe refusée', () => {
  assert.deepEqual(lireFermetures(undefined), []);
  assert.deepEqual(lireFermetures(''), []);
  assert.deepEqual(lireFermetures(' 2027-08-06, 2027-08-13 '), ['2027-08-06', '2027-08-13']);
  assert.throws(() => lireFermetures('2027-08-05'), /2027-08-05/);
  assert.throws(() => lireFermetures('6 août'), /FERMETURES/);
});

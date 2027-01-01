// Parcours, calendrier aux bords, fermetures et pannes, par l'API. Attendus calculés à la main.
// Heure de Paris : UTC+1 en hiver, UTC+2 du 28 mars au 31 octobre 2027.
import test from 'node:test';
import assert from 'node:assert/strict';
import { rmSync } from 'node:fs';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { demarrer } from './aide.js';

const aller = (s, iso) => { s.etat.maintenant = new Date(iso); };
const liste = async (s, vendredi) =>
  (await s.appel('GET', `/api/gestion/commandes${vendredi ? `?vendredi=${vendredi}` : ''}`, { jeton: await s.gestion() })).json;

test('parcours : commander, relire, voir en gestion, annuler, ne plus voir', async (t) => {
  const s = await demarrer(t);
  const c = await s.commander({ prenom: 'Zoé', telephone: '06 11 22 33 44', petits: 2, grands: 1, lieu: 'zinc' });
  assert.equal(c.statut, 201);
  const relue = (await s.appel('GET', '/api/ma-commande', { jeton: c.json.jeton })).json.commande;
  assert.equal(relue.total, 50); // 2 x 14 + 22
  let l = await liste(s);
  assert.deepEqual(l.commandes, [{ id: 1, prenom: 'Zoé', telephone: '0611223344', petits: 2, grands: 1, lieu: 'zinc', total: 50 }]);
  assert.deepEqual([l.reserves, l.totalEuros], [3, 50]);
  assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton: c.json.jeton })).statut, 200);
  l = await liste(s);
  assert.deepEqual([l.commandes, l.reserves, l.totalEuros], [[], 0, 0]);
  assert.equal((await s.appel('GET', '/api/semaine')).json.restants, 40);
});

test('le vendredi même : la gestion montre le retrait du jour, les nouvelles commandes vont au suivant', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ prenom: 'Avant' })).json;
  aller(s, '2027-01-08T10:00:00+01:00');
  assert.equal((await s.appel('GET', '/api/semaine')).json.vendredi, '2027-01-15');
  assert.equal((await s.commander()).json.erreur, 'semaine_changee'); // formulaire resté sur le 8
  assert.equal((await s.commander({ vendredi: '2027-01-15', prenom: 'Après' })).statut, 201);
  assert.deepEqual((await liste(s)).commandes.map((c) => c.prenom), ['Avant']);
  assert.deepEqual((await liste(s, '2027-01-15')).commandes.map((c) => c.prenom), ['Après']);
  assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton })).json.erreur, 'trop_tard');
  aller(s, '2027-01-08T23:59:59+01:00');
  assert.equal((await liste(s)).vendredi, '2027-01-08');
  aller(s, '2027-01-09T00:00:00+01:00');
  assert.equal((await liste(s)).vendredi, '2027-01-15');
});

// [mercredi à 20 h Paris écrit en UTC, vendredi visé avant, vendredi visé à 20:00:00 pile]
const BORDS = [
  ['2026-12-30T19:00:00.000Z', '2027-01-01', '2027-01-08'], // changement d'année
  ['2027-03-24T19:00:00.000Z', '2027-03-26', '2027-04-02'], // dernière limite d'hiver
  ['2027-03-31T18:00:00.000Z', '2027-04-02', '2027-04-09'], // première limite d'été
  ['2027-10-27T18:00:00.000Z', '2027-10-29', '2027-11-05'], // dernière limite d'été
  ['2027-11-03T19:00:00.000Z', '2027-11-05', '2027-11-12'], // première limite d'hiver
  ['2027-12-29T19:00:00.000Z', '2027-12-31', '2028-01-07'], // changement d'année
];

test('20:00:00 pile, changements d’heure et d’année : commande et annulation basculent ensemble', async (t) => {
  const s = await demarrer(t);
  for (const [limite, avant, apres] of BORDS) {
    const juste = new Date(Date.parse(limite) - 1).toISOString();
    aller(s, juste);
    assert.equal((await s.appel('GET', '/api/semaine')).json.vendredi, avant, juste);
    const a = await s.commander({ vendredi: avant });
    const b = await s.commander({ vendredi: avant });
    assert.equal(a.statut, 201, juste);
    assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton: a.json.jeton })).statut, 200, `annulation à ${juste}`);
    aller(s, limite);
    assert.equal((await s.appel('GET', '/api/semaine')).json.vendredi, apres, limite);
    assert.equal((await s.commander({ vendredi: avant })).json.erreur, 'semaine_changee', limite);
    assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton: b.json.jeton })).json.erreur, 'trop_tard', limite);
    assert.equal(s.total(avant), 1, 'la commande non annulée reste');
  }
});

test('fermetures : à cheval sur l’année, et décidées après le mercredi 20 h', async (t) => {
  const s = await demarrer(t, { maintenant: '2026-12-21T10:00:00+01:00', fermetures: ['2026-12-25', '2027-01-01', '2027-01-15'] });
  assert.equal((await s.appel('GET', '/api/semaine')).json.vendredi, '2027-01-08');
  const c = await s.commander({ vendredi: '2027-01-08' });
  assert.equal(c.statut, 201);
  // L'annulation suit la semaine de la commande, pas celle où on l'a passée.
  aller(s, '2027-01-06T19:59:59+01:00');
  assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton: c.json.jeton })).statut, 200);
  aller(s, '2027-01-06T20:00:00+01:00');
  assert.equal((await s.appel('GET', '/api/semaine')).json.vendredi, '2027-01-22');
});

test('panne : base verrouillée, réponse claire sans écriture ; le même envoi passe ensuite', async (t) => {
  const s = await demarrer(t);
  const corps = s.commande({ prenom: 'Secretine', telephone: '0698765432' });
  const verrou = new DatabaseSync(s.chemin);
  verrou.exec('begin immediate');
  const r = await s.appel('POST', '/api/commandes', { corps }); // attend 5 s (busy_timeout)
  assert.equal(r.statut, 500);
  assert.equal(r.json.erreur, 'interne');
  assert.match(r.json.message, /Réessayez/);
  verrou.exec('rollback');
  verrou.close();
  assert.equal(s.total(), 0);
  const journal = s.etat.journal.join('\n');
  assert.match(journal, /erreur interne \/api\/commandes/);
  assert.doesNotMatch(journal, /Secretine|0698765432/);
  assert.equal((await s.appel('POST', '/api/commandes', { corps })).statut, 201);
  assert.equal(s.total(), 1);
});

test('panne : application non construite, /app/ répond 404 et l’API reste disponible', async (t) => {
  const s = await demarrer(t);
  rmSync(join(s.dossier, 'dist'), { recursive: true });
  assert.equal((await s.appel('GET', '/app/')).statut, 404);
  assert.equal((await s.appel('GET', '/api/semaine')).statut, 200);
});

test('fermetures : sans paramètre, la gestion ouvre sur le prochain vendredi à retirer, pas sur un vendredi fermé', async (t) => {
    const s = await demarrer(t, { fermetures: ['2027-01-08', '2027-01-15'] });
    assert.equal((await s.commander({ vendredi: '2027-01-22' })).statut, 201);
    assert.equal((await liste(s)).vendredi, '2027-01-22');
  });

test('annulation par la gestion : la place revient, le client voit « annulée », rien de personnel ne reste', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ prenom: 'Zoé', telephone: '0611223344', petits: 2, grands: 1 })).json;
  await s.commander({ prenom: 'Noé' });
  const [zoe] = (await liste(s)).commandes.filter((c) => c.prenom === 'Zoé');
  // Ni sans session, ni avec le jeton d'un client.
  for (const j of [undefined, jeton]) {
    assert.equal((await s.appel('DELETE', `/api/gestion/commandes/${zoe.id}`, { jeton: j })).statut, 401);
  }
  assert.equal(s.total(), 4);
  aller(s, '2027-01-07T09:00:00+01:00'); // après la limite : la maraîchère peut encore
  const apres = await s.gestion();
  assert.equal((await s.appel('DELETE', `/api/gestion/commandes/${zoe.id}`, { jeton: apres })).statut, 204);
  assert.equal(s.total(), 1);
  assert.deepEqual((await liste(s)).commandes.map((c) => c.prenom), ['Noé']);
  const vue = (await s.appel('GET', '/api/ma-commande', { jeton })).json.commande;
  assert.deepEqual([vue.statut, vue.prenom], ['annulee', '']);
  assert.equal((await s.appel('DELETE', '/api/gestion/commandes/999999', { jeton: apres })).statut, 404);
});

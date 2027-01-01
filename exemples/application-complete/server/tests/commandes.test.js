import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { demarrer } from './aide.js';
import { effacerAnciennes, ouvrirBase } from '../base.js';

const fichiers = (chemin) => [chemin, `${chemin}-wal`].filter(existsSync).map((f) => readFileSync(f, 'latin1')).join('');

test('semaine : la forme du contrat', async (t) => {
  const s = await demarrer(t);
  const { statut, json } = await s.appel('GET', '/api/semaine');
  assert.equal(statut, 200);
  assert.deepEqual(json, {
    vendredi: '2027-01-08', limite: '2027-01-06T20:00:00+01:00', capacite: 40, restants: 40, maxParCommande: 5,
    tarifs: { petit: 14, grand: 22 },
    lieux: [{ id: 'ferme', nom: 'À la ferme', horaire: '16 h à 19 h' }, { id: 'zinc', nom: 'Café Le Zinc Vert', horaire: '17 h à 20 h' }],
  });
});

test('commander puis revoir sa commande ; rien d’autre que prénom et téléphone n’est gardé', async (t) => {
  const s = await demarrer(t);
  const r = await s.commander({ petits: 2, grands: 1, lieu: 'zinc', email: 'x@exemple.invalid' });
  assert.equal(r.statut, 201);
  const attendu = {
    vendredi: '2027-01-08', petits: 2, grands: 1, lieu: 'zinc', prenom: 'Camille', total: 50,
    statut: 'confirmee', annulableJusqua: '2027-01-06T20:00:00+01:00',
  };
  assert.deepEqual(r.json.commande, attendu);
  assert.deepEqual((await s.appel('GET', '/api/ma-commande', { jeton: r.json.jeton })).json, { commande: attendu });
  assert.equal(fichiers(s.chemin).includes('exemple.invalid'), false);
  assert.equal(fichiers(s.chemin).includes(r.json.jeton), false, 'jeton écrit en clair');
  assert.equal((await s.appel('GET', '/api/semaine')).json.restants, 37);
});

test('même clé dix fois en même temps : une seule ligne, la même réponse', async (t) => {
  const s = await demarrer(t);
  const corps = s.commande();
  const r = await Promise.all(Array.from({ length: 10 }, () => s.appel('POST', '/api/commandes', { corps })));
  assert.equal(r.filter((x) => x.statut === 201).length, 1);
  assert.equal(r.filter((x) => x.statut === 200).length, 9);
  assert.equal(new Set(r.map((x) => x.texte)).size, 1);
  assert.equal(s.db.prepare('select count(*) as n from commandes').get().n, 1);
  // Renvoi après la limite : la commande déjà enregistrée, pas « semaine changée ».
  s.etat.maintenant = new Date('2027-01-07T10:00:00+01:00');
  assert.equal((await s.appel('POST', '/api/commandes', { corps })).statut, 200);
});

test('C4 : 20 demandes ensemble quand il reste 5 paniers', async (t) => {
  const s = await demarrer(t);
  for (let i = 0; i < 7; i++) assert.equal((await s.commander({ petits: 5 })).statut, 201);
  assert.equal(s.total(), 35);
  const debit = await Promise.all(Array.from({ length: 20 }, () => s.commander()));
  const bilan = debit.reduce((b, r) => ({ ...b, [r.statut]: (b[r.statut] ?? 0) + 1 }), {});
  assert.deepEqual(bilan, { 201: 5, 409: 15 });
  assert.deepEqual(debit.find((r) => r.statut === 409).json, { erreur: 'complet', message: 'Tous les paniers de ce vendredi sont réservés.', restants: 0 });
  assert.equal(s.total(), 40);
});

test('complet indique ce qui reste ; la base refuse aussi une écriture directe', async (t) => {
  const s = await demarrer(t);
  for (let i = 0; i < 7; i++) await s.commander({ petits: 5 });
  await s.commander({ petits: 3 });
  const r = await s.commander({ petits: 1, grands: 2 });
  assert.equal(r.statut, 409);
  assert.equal(r.json.restants, 2);
  assert.throws(() => s.db.exec(`insert into commandes (cle, jeton_hash, vendredi, petits, grands, lieu, prenom, telephone, total, cree_le)
    values ('a','b','2027-01-08',3,0,'ferme','x','y',42,'z')`), /complet/);
  s.db.exec(`insert into commandes (cle, jeton_hash, vendredi, petits, grands, lieu, prenom, telephone, total, cree_le)
    values ('c','d','2027-01-15',3,0,'ferme','x','z',42,'z')`);
  assert.throws(() => s.db.exec("update commandes set vendredi = '2027-01-08' where cle = 'c'"), /complet/);
  assert.equal(s.total(), 38);
});

test('C3 : la limite change le vendredi visé, et l’ancien formulaire est prévenu', async (t) => {
  const s = await demarrer(t, { maintenant: '2027-01-06T19:59:59+01:00' });
  assert.equal((await s.commander()).statut, 201);
  s.etat.maintenant = new Date('2027-01-06T20:00:00+01:00');
  const r = await s.commander();
  assert.equal(r.statut, 409);
  assert.equal(r.json.erreur, 'semaine_changee');
  assert.equal((await s.commander({ vendredi: '2027-01-15' })).statut, 201);
  assert.equal(s.total('2027-01-15'), 1);
});

test('C3 et C6 : annulation avant la limite, effacement immédiat, répétable ; refus ensuite', async (t) => {
  const s = await demarrer(t);
  const a = (await s.commander({ prenom: 'Zéphyrine', telephone: '0699999901' })).json;
  const b = (await s.commander()).json;
  s.etat.maintenant = new Date('2027-01-06T19:59:59+01:00');
  const r = await s.appel('DELETE', '/api/ma-commande', { jeton: a.jeton });
  assert.equal(r.statut, 200);
  assert.equal(r.json.commande.statut, 'annulee');
  assert.equal(r.json.commande.prenom, '');
  assert.equal(fichiers(s.chemin).includes('0699999901'), false, 'téléphone resté dans les fichiers');
  assert.equal(fichiers(s.chemin).includes('Zéphyrine'.normalize()), false);
  assert.equal(s.total(), 1);
  s.etat.maintenant = new Date('2027-01-06T20:00:00+01:00');
  assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton: a.jeton })).statut, 200);
  const tard = await s.appel('DELETE', '/api/ma-commande', { jeton: b.jeton });
  assert.equal(tard.statut, 409);
  assert.equal(tard.json.erreur, 'trop_tard');
  assert.match(tard.json.message, /mercredi 20 h/);
  assert.equal(s.total(), 1);
});

test('C6 : prénom et téléphone effacés 30 jours après le retrait, pas avant', async (t) => {
  const s = await demarrer(t);
  const { jeton } = (await s.commander({ telephone: '0699999902' })).json;
  assert.equal(effacerAnciennes(s.db, new Date('2027-02-06T23:00:00+01:00')), 0); // J+29
  assert.equal(effacerAnciennes(s.db, new Date('2027-02-07T00:00:00+01:00')), 1); // J+30
  assert.equal(fichiers(s.chemin).includes('0699999902'), false);
  assert.equal((await s.appel('GET', '/api/ma-commande', { jeton })).json.commande.prenom, '');
});

test('saisies refusées avec le bon champ, sans écriture', async (t) => {
  const s = await demarrer(t);
  const cas = [
    [{ prenom: '   ' }, 'prenom'], [{ prenom: 'A'.repeat(41) }, 'prenom'], [{ prenom: 12 }, 'prenom'],
    [{ telephone: '123' }, 'telephone'], [{ telephone: 'appelez-moi' }, 'telephone'],
    [{ petits: -1 }, 'petits'], [{ petits: 1.5 }, 'petits'], [{ grands: '1' }, 'grands'],
    [{ petits: 0 }, 'petits'], [{ petits: 3, grands: 3 }, 'grands'], [{ lieu: 'mairie' }, 'lieu'], [{ cle: 'x' }, undefined],
  ];
  for (const [plus, champ] of cas) {
    const r = await s.commander(plus);
    assert.equal(r.statut, 422, JSON.stringify(plus));
    assert.equal(r.json.erreur, 'invalide');
    assert.equal(r.json.champ, champ, JSON.stringify(plus));
    assert.ok(r.json.message);
  }
  assert.equal((await s.commander({ telephone: '+33 6 00 00 00 01', prenom: 'Anne-Noëlle D’Arc' })).statut, 201);
  assert.equal(s.total(), 1);
});

test('demandes illisibles, trop grandes, mauvaise méthode, jeton inconnu', async (t) => {
  const s = await demarrer(t);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: '{pas du json' })).statut, 400);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: 'null' })).statut, 400);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: `{"a":"${'x'.repeat(5000)}"}` })).statut, 413);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: '{}', entetes: { 'content-type': 'text/plain' } })).statut, 415);
  assert.equal((await s.appel('PUT', '/api/semaine')).statut, 405);
  assert.equal((await s.appel('GET', '/api/nimporte')).json.erreur, 'introuvable');
  assert.equal((await s.appel('GET', '/api/constructor')).statut, 404);
  for (const jeton of [undefined, 'x'.repeat(43)]) {
    assert.equal((await s.appel('GET', '/api/ma-commande', { jeton })).statut, 404);
    assert.equal((await s.appel('DELETE', '/api/ma-commande', { jeton })).statut, 404);
  }
});

test('la base se rouvre : données et jetons conservés', async (t) => {
  const s = await demarrer(t);
  await s.commander();
  const db = ouvrirBase(s.chemin);
  assert.equal(db.prepare('select count(*) as n from commandes').get().n, 1);
  assert.equal(db.prepare('select count(*) as n from secrets').get().n, 1);
  db.close();
});

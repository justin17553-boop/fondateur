// Serveur et application disent-ils la même chose ? Node 22.18 ou plus (lit app/src/regles.ts).
// L'oracle n'utilise ni Intl ni le code éprouvé : changements d'heure recopiés du calendrier.
import test from 'node:test';
import assert from 'node:assert/strict';
import { vendrediDeCommande, jourDeParis as jourServeur } from '../server/regles.js';
import { normaliserTelephone, lireCommande } from '../server/validation.js';
import { jourDeParis as jourApp, bandeauSemaine, validerSaisie } from '../app/src/regles.ts';

const ETE = [ // [début, fin] à 1 h UTC
  ['2026-03-29', '2026-10-25'], ['2027-03-28', '2027-10-31'], ['2028-03-26', '2028-10-29'],
  ['2029-03-25', '2029-10-28'], ['2030-03-31', '2030-10-27'],
].map((p) => p.map((j) => Date.parse(`${j}T01:00:00Z`)));
const H = 3_600_000;
const JOUR = 24 * H;
const decalage = (ms) => (ETE.some(([a, b]) => ms >= a && ms < b) ? 2 : 1);
const iso = (ms) => new Date(ms).toISOString().slice(0, 10);

const VENDREDIS = [];
for (let v = Date.parse('2026-01-02T00:00:00Z'); v < Date.parse('2031-02-01T00:00:00Z'); v += 7 * JOUR) VENDREDIS.push(v);
const limite = (v) => v - 2 * JOUR + (20 - decalage(v - 2 * JOUR + 19 * H)) * H;
const attendu = (ms) => iso(VENDREDIS.find((v) => ms < limite(v)));

// Toutes les limites à la milliseconde près, puis 20 000 instants tirés avec une graine fixe.
const instants = [];
for (const v of VENDREDIS.filter((x) => x < Date.parse('2030-12-20T00:00:00Z'))) instants.push(limite(v) - 1, limite(v));
let graine = 20270101;
const hasard = () => (graine = (graine * 48271) % 2147483647) / 2147483647;
const DEBUT = Date.parse('2026-01-05T00:00:00Z');
const FIN = Date.parse('2030-12-20T00:00:00Z');
for (let i = 0; i < 20_000; i++) instants.push(DEBUT + Math.floor(hasard() * (FIN - DEBUT)));

test(`vendredi visé, jour de Paris et bandeau de l’application sur ${instants.length} instants`, () => {
  for (const ms of instants) {
    const d = new Date(ms);
    const quoi = d.toISOString();
    assert.equal(vendrediDeCommande(d), attendu(ms), quoi);
    const jour = iso(ms + decalage(ms) * H);
    assert.equal(jourServeur(d), jour, quoi);
    assert.equal(jourApp(d), jour, quoi);
    // Sans fermeture : bandeau « limite passée » exactement quand on vise un autre vendredi que celui de la semaine.
    const semaine = new Date(`${jour}T00:00:00Z`).getUTCDay() || 7;
    const ceVendredi = iso(Date.parse(`${jour}T00:00:00Z`) + (5 - semaine) * JOUR);
    assert.equal(bandeauSemaine(attendu(ms), d), attendu(ms) === ceVendredi ? null : 'limite', quoi);
  }
});

// D2 : l'application ne refuse aucun numéro que le serveur accepte. D3 : un +33 incomplet est refusé.
test('tout numéro accepté par le serveur l’est par l’application', () => {
  for (const telephone of ['06 12 34 56 78', '+33 6 12 34 56 78', '0033 6 12 34 56 78', '06/12/34/56/78', '+33 (0)6 12 34 56 78']) {
    assert.equal(normaliserTelephone(telephone), '0612345678', telephone);
    lireCommande({ prenom: 'A', telephone, petits: 1, grands: 0, lieu: 'ferme', vendredi: '2027-01-08', cle: '00000000-0000-4000-8000-000000000000' });
    assert.deepEqual(validerSaisie({ prenom: 'A', telephone, petits: 1, grands: 0, lieu: 'ferme' }, 40, 5), {}, telephone);
  }
});

test('un numéro +33 incomplet ou trop long est refusé par le serveur', () => {
  const corps = { prenom: 'A', petits: 1, grands: 0, lieu: 'ferme', vendredi: '2027-01-08', cle: '00000000-0000-4000-8000-000000000000' };
  for (const telephone of ['+33 6 12 34 56', '0033 6 12 34 56', '+33 6 12 34 56 7', '+33 6 12 34 56 78 9', '+33 0 12 34 56 78']) {
    assert.throws(() => lireCommande({ ...corps, telephone }), (e) => e.corps.champ === 'telephone', telephone);
  }
  assert.equal(lireCommande({ ...corps, telephone: '+32 470 12 34 56' }).telephone, '+32470123456'); // autre pays : accepté
});

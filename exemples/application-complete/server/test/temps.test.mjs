import { test } from 'node:test';
import assert from 'node:assert/strict';
import { limiteAtteinte, limiteUTC, vendrediDeLaListe, vendrediOuvert } from '../temps.mjs';
import { paris } from './aide.mjs';

test('R1 : à 20 h 00 min 00 s le mercredi, on passe au vendredi suivant', () => {
  assert.equal(vendrediOuvert(paris('2027-01-06T19:59:59')), '2027-01-08');
  assert.equal(vendrediOuvert(paris('2027-01-06T20:00:00')), '2027-01-15');
  assert.equal(vendrediOuvert(paris('2027-01-08T23:59:59')), '2027-01-15');
  assert.equal(vendrediOuvert(paris('2027-01-09T00:00:00')), '2027-01-15');
  assert.equal(vendrediOuvert(paris('2026-12-31T12:00:00')), '2027-01-08'); // passage d'année, un jeudi
});

test('R2 : la limite reste à 20 h à Paris lors des changements d\'heure', () => {
  const attendu = { '2027-03-26': '2027-03-24T19', '2027-04-02': '2027-03-31T18', '2027-10-29': '2027-10-27T18', '2027-11-05': '2027-11-03T19' };
  for (const [vendredi, utc] of Object.entries(attendu)) {
    assert.equal(limiteUTC(vendredi), `${utc}:00:00.000Z`);
    assert.equal(limiteAtteinte(vendredi, new Date(Date.parse(`${utc}:00:00Z`) - 1000)), false, vendredi);
    assert.equal(limiteAtteinte(vendredi, new Date(`${utc}:00:00Z`)), true, vendredi);
  }
});

test('R10 : la liste montre le premier vendredi égal ou postérieur à aujourd\'hui', () => {
  assert.equal(vendrediDeLaListe(paris('2027-01-02T00:00:00')), '2027-01-08');
  assert.equal(vendrediDeLaListe(paris('2027-01-06T21:00:00')), '2027-01-08');
  assert.equal(vendrediDeLaListe(paris('2027-01-08T23:59:59')), '2027-01-08');
  assert.equal(vendrediDeLaListe(paris('2027-01-09T00:00:00')), '2027-01-15');
});

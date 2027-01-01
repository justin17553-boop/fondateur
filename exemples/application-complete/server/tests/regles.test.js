import test from 'node:test';
import assert from 'node:assert/strict';
import { vendrediDeCommande, limiteDe, vendrediEnCours, ajouterJours, estVendredi } from '../regles.js';

const a = (iso) => new Date(iso);

test('hiver : mercredi 19 h 59 min 59 s vise le vendredi de la semaine', () => {
  assert.equal(vendrediDeCommande(a('2027-01-06T19:59:59.999+01:00')), '2027-01-08');
});
test('hiver : mercredi 20:00:00 vise le vendredi suivant', () => {
  assert.equal(vendrediDeCommande(a('2027-01-06T20:00:00+01:00')), '2027-01-15');
});
test('été : la limite suit l’heure de Paris (UTC+2), pas UTC', () => {
  assert.equal(vendrediDeCommande(a('2027-07-07T17:59:59Z')), '2027-07-09');
  assert.equal(vendrediDeCommande(a('2027-07-07T18:00:00Z')), '2027-07-16');
});
test('jeudi à dimanche visent le vendredi suivant ; lundi celui de la semaine', () => {
  for (const j of ['07', '08', '09', '10']) assert.equal(vendrediDeCommande(a(`2027-01-${j}T12:00:00+01:00`)), '2027-01-15');
  assert.equal(vendrediDeCommande(a('2027-01-11T00:00:00+01:00')), '2027-01-15');
});
test('le jour est celui de Paris : dimanche 23 h 30 UTC est déjà lundi', () => {
  assert.equal(vendrediEnCours(a('2027-01-08T23:30:00Z')), '2027-01-15');
});
test('la limite porte le décalage d’hiver ou d’été, y compris aux semaines de changement d’heure', () => {
  assert.equal(limiteDe('2027-01-08').iso, '2027-01-06T20:00:00+01:00');
  assert.equal(limiteDe('2027-07-09').iso, '2027-07-07T20:00:00+02:00');
  assert.equal(limiteDe('2027-04-02').iso, '2027-03-31T20:00:00+02:00');
  assert.equal(limiteDe('2027-11-05').iso, '2027-11-03T20:00:00+01:00');
  assert.equal(limiteDe('2027-07-09').instant.toISOString(), '2027-07-07T18:00:00.000Z');
});
test('semaine en cours de la gestion : le prochain vendredi, aujourd’hui compris', () => {
  assert.equal(vendrediEnCours(a('2027-01-07T09:00:00+01:00')), '2027-01-08');
  assert.equal(vendrediEnCours(a('2027-01-08T23:59:00+01:00')), '2027-01-08');
  assert.equal(vendrediEnCours(a('2027-01-09T00:00:00+01:00')), '2027-01-15');
});
test('dates : ajout de jours à travers les années, vendredi réel seulement', () => {
  assert.equal(ajouterJours('2026-12-18', 30), '2027-01-17');
  assert.equal(estVendredi('2027-01-08'), true);
  assert.equal(estVendredi('2027-01-07'), false);
  assert.equal(estVendredi('2027-02-30'), false);
});

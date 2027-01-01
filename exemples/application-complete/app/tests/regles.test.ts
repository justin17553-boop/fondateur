import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  annulationPassee, bandeauSemaine, jourDeParis, jourMois, libellePaniers, phraseRestants, typo, validerSaisie,
} from '../src/regles.ts';

test('jour de Paris, hiver et été', () => {
  assert.equal(jourDeParis(new Date('2027-01-05T23:30:00Z')), '2027-01-06');
  assert.equal(jourDeParis(new Date('2027-07-05T22:30:00Z')), '2027-07-06');
  // Passage à l'heure d'été le dimanche 28 mars 2027 à 1 h UTC.
  assert.equal(jourDeParis(new Date('2027-03-27T22:30:00Z')), '2027-03-27');
  assert.equal(jourDeParis(new Date('2027-03-28T22:30:00Z')), '2027-03-29');
});

test('dates écrites', () => {
  assert.equal(jourMois('2027-01-01'), '1er\u00a0janvier');
  assert.equal(jourMois('2027-01-08'), '8\u00a0janvier');
});

test('bandeau : limite passée, à la seconde, hiver et été', () => {
  assert.equal(bandeauSemaine('2027-01-08', new Date('2027-01-06T19:59:59+01:00')), null);
  assert.equal(bandeauSemaine('2027-01-15', new Date('2027-01-06T20:00:00+01:00')), 'limite');
  assert.equal(bandeauSemaine('2027-07-16', new Date('2027-07-07T20:00:00+02:00')), 'limite');
  assert.equal(bandeauSemaine('2027-07-16', new Date('2027-07-07T19:59:59+02:00')), 'report');
  assert.equal(bandeauSemaine('2027-01-08', new Date('2027-01-02T10:00:00+01:00')), 'limite');
});

test('bandeau : vendredi fermé', () => {
  assert.equal(bandeauSemaine('2027-01-15', new Date('2027-01-04T10:00:00+01:00')), 'report');
});

test('annulation : la limite est exclue', () => {
  const l = '2027-01-06T20:00:00+01:00';
  assert.equal(annulationPassee(l, new Date('2027-01-06T18:59:59Z')), false);
  assert.equal(annulationPassee(l, new Date('2027-01-06T19:00:00Z')), true);
});

test('accords', () => {
  assert.equal(libellePaniers(1, 2), '1 petit panier, 2 grands paniers');
  assert.equal(libellePaniers(0, 1), '1 grand panier');
  assert.equal(phraseRestants(1, 40), '1 panier restant sur 40');
  assert.equal(phraseRestants(12, 40), '12 paniers restants sur 40');
  assert.equal(phraseRestants(0, 40), 'Complet pour ce vendredi');
});

test('saisie', () => {
  const bonne = { petits: 1, grands: 1, lieu: 'zinc', prenom: 'Camille', telephone: '06.00.00.00.00' };
  assert.deepEqual(validerSaisie(bonne, 40, 5), {});
  assert.deepEqual(validerSaisie({ ...bonne, telephone: '+33 6 00 00 00 00' }, 40, 5), {});
  for (const telephone of ['0033 6 00 00 00 00', '06/00/00/00/00', '+33 (0)6 00 00 00 00']) {
    assert.deepEqual(validerSaisie({ ...bonne, telephone }, 40, 5), {}, telephone);
  }
  assert.deepEqual(Object.keys(validerSaisie({ petits: 0, grands: 0, lieu: null, prenom: ' ', telephone: '12' }, 40, 5)),
    ['petits', 'lieu', 'prenom', 'telephone']);
  assert.equal(validerSaisie({ ...bonne, petits: 5 }, 40, 5).petits, '5 paniers au plus par commande.');
  assert.match(validerSaisie(bonne, 1, 5).petits!, /qu’un panier/);
});

test('typographie', () => {
  assert.equal(typo("Total : 14 € jusqu'à 20 h ?"), 'Total\u00a0: 14\u00a0€ jusqu’à 20\u00a0h\u00a0?');
});

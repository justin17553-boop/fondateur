import test from 'node:test'
import assert from 'node:assert/strict'
import { rappel } from '../rappel.js'

test('deux jours avant, fin de mois comprise', () => {
  assert.equal(rappel('2027-01-12'), '2027-01-10')
  assert.equal(rappel('2027-03-01'), '2027-02-27')
})

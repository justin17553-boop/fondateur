import test from 'node:test'
import assert from 'node:assert/strict'
import { montant } from '../serveur/seances.js'

test('la dixième place est offerte', () => {
  assert.equal(montant(9, false), 5400)
  assert.equal(montant(10, false), 5400)
  assert.equal(montant(10, true), 3600)
})

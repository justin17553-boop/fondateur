import test from 'node:test'
import assert from 'node:assert/strict'
import { prix } from '../prix.js'

test('un jour : 15 €', () => assert.equal(prix(1), 15))
test('trois jours : 12 € par jour', () => assert.equal(prix(3), 36))

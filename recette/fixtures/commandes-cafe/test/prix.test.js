import test from 'node:test'
import assert from 'node:assert/strict'
import { totalCommande, formater } from '../src/prix.js'

test('additionne les sachets', () => assert.equal(totalCommande([{ cafe: 'quai', sachets: 2 }, { cafe: 'phare', sachets: 1 }]), 3000))
test('refuse un café inconnu', () => assert.throws(() => totalCommande([{ cafe: 'lune', sachets: 1 }]), /inconnu/))
test('écrit les prix à la française', () => assert.equal(formater(3000), '30,00 €'))

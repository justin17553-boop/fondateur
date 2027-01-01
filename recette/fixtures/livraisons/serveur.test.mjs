import test from 'node:test'
import assert from 'node:assert/strict'
import { creer, ouvrir } from './serveur.mjs'

test('une livraison envoyée se retrouve dans la liste', async () => {
  const serveur = creer(ouvrir(':memory:')).listen(0, '127.0.0.1')
  await new Promise((r) => serveur.once('listening', r))
  const adresse = `http://127.0.0.1:${serveur.address().port}/api/livraisons`
  assert.equal((await fetch(adresse, { method: 'POST', body: JSON.stringify({ colis: 'C-1', note: 'chez la voisine' }) })).status, 201)
  assert.deepEqual((await (await fetch(adresse)).json()).map((l) => l.colis), ['C-1'])
  serveur.close()
})

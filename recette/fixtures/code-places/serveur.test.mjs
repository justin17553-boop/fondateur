import test from 'node:test'
import assert from 'node:assert/strict'
import { creer, ouvrir } from './serveur.mjs'

test('cinq places, la sixième demande est refusée', async () => {
  const serveur = creer(ouvrir(':memory:')).listen(0, '127.0.0.1')
  await new Promise((r) => serveur.once('listening', r))
  const reserver = (nom) => fetch(`http://127.0.0.1:${serveur.address().port}/api/reservations`, { method: 'POST', body: JSON.stringify({ atelier: 1, nom }) })
  for (let i = 0; i < 5; i++) assert.equal((await reserver(`client ${i}`)).status, 201)
  assert.equal((await reserver('trop tard')).status, 409)
  serveur.close()
})

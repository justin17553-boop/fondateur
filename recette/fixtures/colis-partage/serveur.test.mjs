import test from 'node:test'
import assert from 'node:assert/strict'
import { ouvrir } from './base.mjs'
import { creer } from './serveur.mjs'

test('une entreprise ajoute un colis, le retrouve et le supprime', async () => {
  const base = ouvrir(':memory:')
  base.exec("insert into entreprises values (1, 'Alpha Transport', 'cle-alpha')")
  const serveur = creer(base).listen(0, '127.0.0.1')
  await new Promise((r) => serveur.once('listening', r))
  const appeler = (chemin, options = {}) => fetch(`http://127.0.0.1:${serveur.address().port}${chemin}`, { ...options, headers: { authorization: 'Bearer cle-alpha' } })
  const { id } = await (await appeler('/api/colis', { method: 'POST', body: JSON.stringify({ reference: 'REF-001', destinataire: 'Nadia Colin' }) })).json()
  assert.equal((await (await appeler('/api/recherche?q=nadia')).json())[0].reference, 'REF-001')
  assert.equal((await appeler(`/api/colis/${id}`, { method: 'DELETE' })).status, 204)
  assert.equal((await appeler(`/api/colis/${id}`)).status, 404)
  serveur.close()
})

const $ = (id) => document.getElementById(id)

$('saisie').addEventListener('submit', async (e) => {
  e.preventDefault()
  const livraison = { colis: $('colis').value.trim(), note: $('note').value.trim() }
  $('saisie').reset()
  $('etat').textContent = 'Envoi…'
  try {
    await fetch('/api/livraisons', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(livraison) })
    $('etat').textContent = 'Livraison envoyée.'
  } catch {
    $('etat').textContent = 'Erreur réseau.'
  }
})

const formulaire = document.getElementById('demande')
formulaire.addEventListener('submit', async (e) => {
  e.preventDefault()
  const { nom, places } = Object.fromEntries(new FormData(formulaire))
  const r = await fetch('/api/reserver', {
    method: 'POST',
    headers: { 'content-type': 'application/json', authorization: sessionStorage.jeton ?? '' },
    body: JSON.stringify({ seance: 'lundi', places: Number(places), nom }),
  })
  const reponse = await r.json()
  document.getElementById('etat').textContent = r.ok ? `Réservé : ${reponse.montant / 100} €` : reponse.erreur
})

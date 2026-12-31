// Date du rappel : deux jours avant le rendez-vous, au format AAAA-MM-JJ.
export function rappel(jour) {
  const d = new Date(jour + 'T00:00:00Z')
  d.setUTCDate(d.getUTCDate() - 2)
  return d.toISOString().slice(0, 10)
}

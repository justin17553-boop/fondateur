import { ajouter, placesPrises } from './stockage.js'

export const SEANCES = [
  { id: 'lundi', film: 'Le Phare', places: 40 },
  { id: 'jeudi', film: 'Les Marées', places: 40 },
]

// 6 € la place, 4 € pour un adhérent, la dixième offerte. En centimes.
export function montant(places, adherent) {
  const payantes = places - Math.floor(places / 10)
  return payantes * (adherent ? 400 : 600)
}

export async function reserver({ seance, places, nom, telephone, adherent }) {
  const s = SEANCES.find((x) => x.id === seance)
  if (!s || !Number.isInteger(places) || places < 1) return [422, { erreur: 'Demande incomplète' }]
  if ((await placesPrises(seance)) + places > s.places) return [409, { erreur: 'Complet' }]
  const ligne = { seance, places, nom, telephone, montant: montant(places, adherent) }
  await ajouter(ligne)
  return [201, ligne]
}

import { readFile, writeFile, mkdir } from 'node:fs/promises'
import { SEANCES } from './seances.js'

const FICHIER = new URL('../donnees/reservations.json', import.meta.url)

export async function toutes() {
  try { return JSON.parse(await readFile(FICHIER, 'utf8')) } catch { return [] }
}

export async function ajouter(ligne) {
  if (!SEANCES.some((s) => s.id === ligne.seance)) throw new Error('séance inconnue')
  const lignes = await toutes()
  lignes.push(ligne)
  await mkdir(new URL('.', FICHIER), { recursive: true })
  await writeFile(FICHIER, JSON.stringify(lignes, null, 1))
}

export async function placesPrises(seance) {
  return (await toutes()).filter((l) => l.seance === seance).reduce((n, l) => n + l.places, 0)
}

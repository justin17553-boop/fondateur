import { reserver, SEANCES } from './seances.js'
import { toutes } from './stockage.js'

const JETONS = { [process.env.JETON_GUICHET]: 'guichet' }
const connecte = (jeton) => Boolean(jeton && JETONS[jeton])

export const routes = {
  'GET /api/seances': async () => [200, SEANCES],
  'POST /api/reserver': async ({ corps, jeton }) => (connecte(jeton) ? reserver(corps) : [401, { erreur: 'Connectez-vous' }]),
  'GET /api/export': async () => [200, await toutes()],
}

import { serveur } from './serveur.js'

const port = Number(process.env.PORT ?? 3000)
serveur.listen(port, '127.0.0.1', () => console.log(`API prête : http://127.0.0.1:${serveur.address().port}`))

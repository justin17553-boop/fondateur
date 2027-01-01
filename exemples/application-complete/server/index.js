import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { creerServeur } from './app.js';
import { ouvrirBase, effacerAnciennes } from './base.js';
import { lireFermetures } from './regles.js';
import { lireProxy } from './securite.js';

const racine = fileURLToPath(new URL('..', import.meta.url));

function arreter(message) {
  console.error(message);
  process.exit(1);
}

const motDePasse = process.env.GESTION_MOT_DE_PASSE ?? '';
if (motDePasse.length < 12) {
  arreter('GESTION_MOT_DE_PASSE est obligatoire (12 caractères au moins).\nCopiez .env.example en .env et remplissez-le, ou définissez la variable avant « npm start ».');
}
const port = Number(process.env.PORT || 8787);
if (!Number.isInteger(port) || port < 0 || port > 65535) arreter('PORT doit être un nombre entre 0 et 65535.');

let fermetures;
let proxyDeConfiance;
try {
  fermetures = lireFermetures(process.env.FERMETURES);
  proxyDeConfiance = lireProxy(process.env.PROXY_DE_CONFIANCE);
} catch (e) { arreter(e.message); }

const db = ouvrirBase(resolve(racine, process.env.BASE || 'donnees/paniers.sqlite'));
const effacer = () => {
  try { effacerAnciennes(db, new Date()); } catch (e) { console.error(`effacement non fait : ${e.code ?? e.name}`); }
};
effacer();
setInterval(effacer, 3_600_000).unref();

const serveur = creerServeur({ db, motDePasse, site: resolve(racine, 'site'), application: resolve(racine, 'app/dist'), fermetures, proxyDeConfiance });
serveur.on('error', (e) => arreter(e.code === 'EADDRINUSE'
  ? `Le port ${port} est déjà pris. Essayez avec PORT=0.`
  : `Le serveur ne démarre pas : ${e.code ?? e.message}`));
serveur.listen(port, () => console.log(`Les Paniers de Lysande : http://localhost:${serveur.address().port}`));

for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => {
    serveur.close(() => { db.close(); process.exit(0); });
    serveur.closeIdleConnections();
    setTimeout(() => process.exit(0), 3000).unref();
  });
}

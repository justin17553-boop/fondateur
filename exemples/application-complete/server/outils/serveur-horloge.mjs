// OUTIL D'ESSAI, jamais pour la mise en ligne : même serveur, horloge partant d'une date choisie,
// base neuve dans un dossier temporaire.
//   node server/outils/serveur-horloge.mjs 2027-01-06T19:59:00+01:00
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { lireConfig } from '../config.mjs';
import { creerServeur } from '../serveur.mjs';

const depart = Date.parse(process.argv[2] ?? '');
if (Number.isNaN(depart) || process.env.NODE_ENV === 'production') {
  console.error('Usage (essais seulement) : node server/outils/serveur-horloge.mjs 2027-01-06T19:59:00+01:00');
  process.exit(1);
}
const lancement = Date.now();
const base = join(mkdtempSync(join(tmpdir(), 'lysande-essai-')), 'essai.db');
const config = lireConfig({ ...process.env, DB_PATH: base, PORT: process.env.PORT ?? '0' });
const { serveur } = creerServeur(config, { maintenant: () => new Date(depart + Date.now() - lancement) });
serveur.listen(config.port, config.hote, () => {
  console.log(`ESSAI, horloge à partir de ${process.argv[2]} : http://${config.hote}:${serveur.address().port}/`);
});

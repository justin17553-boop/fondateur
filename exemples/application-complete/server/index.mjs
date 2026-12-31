// Démarrage : npm start
import { lireConfig } from './config.mjs';
import { creerServeur } from './serveur.mjs';

try {
  const config = lireConfig(process.env);
  const { serveur } = creerServeur(config);
  serveur.on('error', (e) => {
    console.error(e.code === 'EADDRINUSE'
      ? `Le port ${config.port} est déjà pris. Choisissez-en un autre avec PORT=… (PORT=0 : un port libre).`
      : `Démarrage impossible : ${e.message}`);
    process.exit(1);
  });
  serveur.listen(config.port, config.hote, () => {
    const hote = config.hote.includes(':') ? `[${config.hote}]` : config.hote;
    console.log(`Serveur prêt : http://${hote}:${serveur.address().port}/`);
    console.log(`Base : ${config.base}`);
    if (!config.motDePasse) console.log('Gestion désactivée : définissez MOT_DE_PASSE_GESTION pour l\'ouvrir.');
  });
  for (const signal of ['SIGINT', 'SIGTERM']) {
    process.on(signal, () => {
      serveur.close(() => process.exit(0));
      serveur.closeAllConnections();
    });
  }
} catch (e) {
  console.error(`Démarrage impossible : ${e.message}`);
  process.exit(1);
}

// Assemble la base, l'API et les fichiers. `maintenant` ne se remplace que par le code (tests) :
// aucune variable d'environnement ni aucune requête ne change l'heure.
import { createServer } from 'node:http';
import { ouvrirBase } from './base.mjs';
import { creerCommandes } from './commandes.mjs';
import { creerApi } from './api.mjs';
import { servirStatique } from './statique.mjs';
import { ENTETES_COMMUNS } from './securite.mjs';

export function creerServeur(config, { maintenant = () => new Date() } = {}) {
  const db = ouvrirBase(config.base);
  const commandes = creerCommandes(db, maintenant);
  commandes.purger();
  const api = creerApi({ config, commandes, maintenant });
  const statique = servirStatique(config.racine);

  const serveur = createServer({ requestTimeout: 15_000, headersTimeout: 10_000 }, (requete, reponse) => {
    for (const [nom, valeur] of Object.entries(ENTETES_COMMUNS)) reponse.setHeader(nom, valeur);
    if (config.cookieSecure || (config.relais > 0 && requete.headers['x-forwarded-proto'] === 'https')) {
      reponse.setHeader('strict-transport-security', 'max-age=31536000');
    }
    const chemin = requete.url.split('?')[0];
    if (!chemin.startsWith('/')) {
      reponse.writeHead(400).end();
      return;
    }
    const traitement = chemin.startsWith('/api/')
      ? api.traiter(requete, reponse, chemin)
      : statique(requete, reponse, chemin);
    traitement.catch((e) => {
      console.error('Erreur interne :', e.message);
      reponse.destroy();
    });
  });

  // Passage du samedi 0 h même sans visite.
  const minuteur = setInterval(() => {
    try {
      commandes.purger();
      api.nettoyer();
    } catch (e) {
      console.error('Effacement automatique en échec :', e.message);
    }
  }, 60_000);
  minuteur.unref();
  serveur.on('close', () => {
    clearInterval(minuteur);
    db.close();
  });

  return { serveur, commandes, db };
}

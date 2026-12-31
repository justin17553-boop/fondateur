// Les routes /api/. Contrat : docs/api.md.
import { Refus, introuvable } from './erreurs.mjs';
import { adresseDe, compteur, gestionDesSessions, journaliser } from './securite.mjs';
import { limiteUTC } from './temps.mjs';

const CORPS_MAX = 4096;

function lireCorps(requete) {
  if (!/^application\/json\b/i.test(requete.headers['content-type'] ?? '')) {
    throw new Refus(415, 'TYPE_NON_PRIS_EN_CHARGE', 'Le corps doit être en application/json.');
  }
  return new Promise((ok, echec) => {
    const morceaux = [];
    let taille = 0;
    requete.on('data', (m) => {
      taille += m.length;
      if (taille <= CORPS_MAX) morceaux.push(m);
    });
    requete.on('error', echec);
    requete.on('end', () => {
      if (taille > CORPS_MAX) return echec(new Refus(413, 'CORPS_TROP_GRAND', 'Demande trop grande.'));
      try {
        const corps = JSON.parse(Buffer.concat(morceaux).toString('utf8'));
        if (corps === null || typeof corps !== 'object' || Array.isArray(corps)) throw new Error('objet attendu');
        ok(corps);
      } catch {
        echec(new Refus(400, 'JSON_ILLISIBLE', 'Demande illisible.'));
      }
    });
  });
}

export function creerApi({ config, commandes, maintenant }) {
  const tentatives = compteur(config.limiteCommandes, 3600_000, maintenant, 'commande');
  const echecs = compteur(config.limiteEchecs, 15 * 60_000, maintenant, 'gestion');
  const paniers = compteur(config.limitePaniers, 8 * 24 * 3600_000, maintenant, 'commande'); // paniers acceptés, par adresse et vendredi
  const sessions = gestionDesSessions(config.motDePasse, maintenant);

  const secretDe = (requete) => /^Bearer ([A-Za-z0-9_-]{1,100})$/.exec(requete.headers.authorization ?? '')?.[1] ?? '';

  const https = (requete) => config.cookieSecure
    || (config.relais > 0 && requete.headers['x-forwarded-proto'] === 'https');
  const cookie = (requete, valeur, duree) =>
    `gestion=${valeur}; Path=/api; HttpOnly; SameSite=Strict; Max-Age=${duree}${https(requete) ? '; Secure' : ''}`;

  // Défense en plus du cookie SameSite=Strict : une page d'une autre origine est refusée.
  function memeOrigine(requete) {
    const origine = requete.headers.origin;
    if (origine === undefined) return;
    let hote;
    try { hote = new URL(origine).host; } catch { hote = null; }
    if (hote !== requete.headers.host) throw new Refus(403, 'ORIGINE_REFUSEE', 'Demande refusée.');
  }

  const exigerGestion = () => {
    if (!sessions.active) {
      throw new Refus(503, 'GESTION_DESACTIVEE', "La gestion n'est pas configurée sur ce serveur.");
    }
  };

  const routes = [
    ['GET', /^\/api\/sante$/, () => ({ ok: true })],
    ['GET', /^\/api\/semaine$/, () => commandes.semaine()],
    ['POST', /^\/api\/commandes$/, async (requete) => {
      const adresse = adresseDe(requete, config.relais);
      const tropDeTentatives = 'Trop de tentatives. Réessayez dans un moment.';
      let corps;
      try {
        corps = await lireCorps(requete);
      } catch (e) {
        tentatives.verifier(adresse, tropDeTentatives); // la liste d'une adresse reste bornée
        tentatives.noter(adresse);
        throw e;
      }
      const connue = commandes.dejaEnvoyee(corps.cle); // avant la limite de tentatives (R7)
      if (connue) return { statut: 201, corps: connue };
      tentatives.verifier(adresse, tropDeTentatives);
      tentatives.noter(adresse);
      // La maraîchère connectée saisit les commandes reçues par téléphone : pas de plafond pour elle.
      const libre = sessions.connecte(requete);
      let cle; // connue seulement quand la commande est acceptée : vendredi est alors le vendredi ouvert
      let acceptes = 0;
      const creee = commandes.creer(corps, (n) => {
        if (libre) return;
        cle = `${adresse} ${corps.vendredi}`;
        paniers.verifier(cle, 'Trop de paniers commandés depuis cette connexion. Pour commander, appelez la maraîchère.',
          n, 'TROP_DE_PANIERS', Date.parse(limiteUTC(corps.vendredi)));
        acceptes = n;
      });
      if (acceptes) paniers.noter(cle, acceptes);
      return { statut: 201, corps: creee };
    }],
    ['GET', /^\/api\/commandes\/([A-Za-z0-9_-]{16})$/, (requete, [reference]) =>
      ({ commande: commandes.consulter(reference, secretDe(requete)) })],
    ['POST', /^\/api\/commandes\/([A-Za-z0-9_-]{16})\/annulation$/, (requete, [reference]) =>
      ({ commande: commandes.annulerParClient(reference, secretDe(requete)) })],

    ['POST', /^\/api\/gestion\/session$/, async (requete) => {
      memeOrigine(requete);
      exigerGestion();
      const adresse = adresseDe(requete, config.relais);
      const { motDePasse } = await lireCorps(requete);
      // Vérification et comptage sans attente entre les deux : une rafale ne passe pas au travers.
      echecs.verifier(adresse, "Trop d'essais. Réessayez dans un quart d'heure.");
      if (typeof motDePasse !== 'string' || !sessions.motDePasseJuste(motDePasse)) {
        echecs.noter(adresse);
        journaliser(maintenant, 401, 'MOT_DE_PASSE_FAUX', 'gestion');
        throw new Refus(401, 'MOT_DE_PASSE_FAUX', 'Mot de passe incorrect.');
      }
      const { jeton, expireLe } = sessions.ouvrir();
      return { corps: { expireLe }, entetes: { 'set-cookie': cookie(requete, jeton, sessions.dureeSecondes) } };
    }],
    ['DELETE', /^\/api\/gestion\/session$/, (requete) => {
      memeOrigine(requete);
      sessions.fermer(requete);
      return { corps: { ok: true }, entetes: { 'set-cookie': cookie(requete, '', 0) } };
    }],
    ['GET', /^\/api\/gestion\/semaine$/, (requete) => {
      exigerGestion();
      sessions.exiger(requete);
      return commandes.listeDeGestion();
    }],
    ['POST', /^\/api\/gestion\/commandes\/([A-Za-z0-9_-]{16})\/annulation$/, (requete, [reference]) => {
      memeOrigine(requete);
      exigerGestion();
      sessions.exiger(requete);
      return { commande: commandes.annulerParMaraichere(reference) };
    }],
  ];

  // CORS : aucun par défaut. L'application Android/iOS n'en a pas besoin, le web est servi par
  // ce serveur. CORS_ORIGINES ouvre les routes publiques à des origines nommées, jamais la gestion.
  function cors(requete, reponse, chemin) {
    const origine = requete.headers.origin;
    if (!config.corsOrigines.includes(origine) || chemin.startsWith('/api/gestion')) return false;
    reponse.setHeader('access-control-allow-origin', origine);
    reponse.setHeader('access-control-expose-headers', 'retry-after');
    reponse.setHeader('vary', 'origin');
    if (requete.method !== 'OPTIONS') return false;
    reponse.writeHead(204, {
      'access-control-allow-methods': 'GET, POST',
      'access-control-allow-headers': 'content-type, authorization',
      'access-control-max-age': '600',
    });
    reponse.end();
    return true;
  }

  function envoyer(reponse, statut, corps, entetes = {}) {
    const texte = JSON.stringify(corps);
    reponse.writeHead(statut, {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
      'content-length': Buffer.byteLength(texte),
      ...entetes,
    });
    reponse.end(texte);
  }

  async function traiter(requete, reponse, chemin) {
    try {
      if (cors(requete, reponse, chemin)) return;
      const candidates = routes.filter(([, motif]) => motif.test(chemin));
      if (!candidates.length) throw introuvable();
      const voulue = requete.method === 'HEAD' ? 'GET' : requete.method;
      const route = candidates.find(([methode]) => methode === voulue);
      if (!route) {
        const permises = candidates.map(([methode]) => methode).join(', ');
        throw new Refus(405, 'METHODE_NON_PERMISE', 'Méthode non permise.', {}, { allow: permises });
      }
      const [, motif, action] = route;
      commandes.purger();
      const resultat = await action(requete, motif.exec(chemin).slice(1));
      // Une route rend soit le corps seul, soit { statut, corps, entetes }.
      if (resultat.corps === undefined) return envoyer(reponse, 200, resultat);
      envoyer(reponse, resultat.statut ?? 200, resultat.corps, resultat.entetes);
    } catch (e) {
      if (e instanceof Refus) {
        return envoyer(reponse, e.statut, { erreur: { code: e.code, message: e.message, ...e.details } }, e.entetes);
      }
      console.error('Erreur interne :', e.message); // jamais le corps de la demande
      envoyer(reponse, 500, { erreur: { code: 'ERREUR_INTERNE', message: 'Une erreur est survenue. Réessayez.' } });
    }
  }

  return { traiter, nettoyer: () => { tentatives.nettoyer(); echecs.nettoyer(); paniers.nettoyer(); } };
}

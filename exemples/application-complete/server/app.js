import http from 'node:http';
import { createHmac, randomBytes } from 'node:crypto';
import { REGLAGES } from './reglages.js';
import { transaction, purgerJournal, effacerAnciennes } from './base.js';
import { vendrediDeCommande, vendrediEnCours, ajouterJours, limiteDe, estVendredi, jourDeParis } from './regles.js';
import { ENTETES, csp, empreinte, memeSecret, limiteur, origine } from './securite.js';
import { fichierPour } from './statique.js';
import { lireCommande, Refus } from './validation.js';

const TAILLE_MAX = 4096;

function lireJson(req) {
  if (!/^application\/json\b/i.test(req.headers['content-type'] ?? '')) {
    return Promise.reject(new Refus(415, 'illisible', 'La demande doit être envoyée en JSON.'));
  }
  return new Promise((resoudre, rejeter) => {
    const morceaux = [];
    let taille = 0;
    req.on('data', (m) => {
      taille += m.length;
      if (taille <= TAILLE_MAX) morceaux.push(m);
    });
    req.on('error', rejeter);
    req.on('end', () => {
      if (taille > TAILLE_MAX) return rejeter(new Refus(413, 'trop_gros', 'La demande est trop grande.'));
      try {
        const corps = JSON.parse(Buffer.concat(morceaux).toString('utf8'));
        if (!corps || typeof corps !== 'object' || Array.isArray(corps)) throw new Error();
        resoudre(corps);
      } catch {
        rejeter(new Refus(400, 'illisible', 'La demande est illisible.'));
      }
    });
  });
}

const porteur = (req) => /^Bearer ([A-Za-z0-9_-]{20,100})$/.exec(req.headers.authorization ?? '')?.[1];

export function creerServeur({
  db, motDePasse, site, application,
  horloge = () => new Date(),
  journal = (ligne) => console.log(ligne),
  debitCommandes = REGLAGES.debitCommandes,
  debitConnexion = REGLAGES.debitConnexion,
  proxyDeConfiance = false,
  fermetures = [],
}) {
  if (typeof motDePasse !== 'string' || motDePasse.length < 12) {
    throw new Error('GESTION_MOT_DE_PASSE est obligatoire (12 caractères au moins).');
  }
  const secret = db.prepare("select valeur from secrets where nom = 'jetons'").get().valeur;
  const limiteCommandes = limiteur(debitCommandes, horloge);
  const limiteConnexion = limiteur(debitConnexion, horloge);
  const sessions = new Map(); // empreinte du jeton → expiration (ms)

  // Le jeton se recalcule à partir de la clé : la même clé rend la même réponse,
  // sans que le jeton soit écrit en clair dans la base.
  const jetonDe = (cle) => createHmac('sha256', secret).update(cle).digest('base64url');

  const vue = (l) => ({
    vendredi: l.vendredi, petits: l.petits, grands: l.grands, lieu: l.lieu, prenom: l.prenom,
    total: l.total, statut: l.statut, annulableJusqua: limiteDe(l.vendredi).iso,
  });

  const reserves = (vendredi) => db.prepare(
    "select coalesce(sum(petits + grands), 0) as n from commandes where vendredi = ? and statut = 'confirmee'",
  ).get(vendredi).n;

  function trop(attente) {
    return new Refus(429, 'trop_de_demandes', 'Trop de demandes. Réessayez dans quelques minutes.', {}, { 'retry-after': String(attente) });
  }

  function semaine() {
    const vendredi = vendrediDeCommande(horloge(), fermetures);
    return [200, {
      vendredi, limite: limiteDe(vendredi).iso, capacite: REGLAGES.capacite,
      restants: Math.max(0, REGLAGES.capacite - reserves(vendredi)),
      maxParCommande: REGLAGES.maxParCommande, tarifs: REGLAGES.tarifs, lieux: REGLAGES.lieux,
    }];
  }

  async function commander(req) {
    const qui = origine(req, proxyDeConfiance);
    const attente = limiteCommandes.bloque(qui);
    if (attente) throw trop(attente);
    limiteCommandes.compter(qui);
    const c = lireCommande(await lireJson(req));
    const jeton = jetonDe(c.cle);
    return transaction(db, () => {
      // La clé d'abord : un renvoi après la limite ou après « complet » retrouve sa commande.
      const parCle = db.prepare('select * from commandes where cle = ?');
      const deja = parCle.get(c.cle);
      if (deja) return [200, { jeton, commande: vue(deja) }];
      const maintenant = horloge();
      if (c.vendredi !== vendrediDeCommande(maintenant, fermetures)) {
        throw new Refus(409, 'semaine_changee', 'La date de retrait a changé. Vérifiez la nouvelle date puis validez à nouveau.');
      }
      const restants = Math.max(0, REGLAGES.capacite - reserves(c.vendredi));
      if (c.petits + c.grands > restants) {
        throw new Refus(409, 'complet', restants === 0
          ? 'Tous les paniers de ce vendredi sont réservés.'
          : `Il ne reste que ${restants} panier${restants > 1 ? 's' : ''} pour ce vendredi.`, { restants });
      }
      const dejaPris = db.prepare(
        "select coalesce(sum(petits + grands), 0) as n from commandes where vendredi = ? and statut = 'confirmee' and telephone = ?",
      ).get(c.vendredi, c.telephone).n;
      if (dejaPris + c.petits + c.grands > REGLAGES.maxParCommande) {
        throw new Refus(422, 'invalide',
          `${REGLAGES.maxParCommande} paniers au plus par numéro de téléphone et par vendredi, commandes déjà passées comprises.`,
          { champ: c.petits ? 'petits' : 'grands' });
      }
      db.prepare(`insert into commandes (cle, jeton_hash, vendredi, petits, grands, lieu, prenom, telephone, total, cree_le)
        values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`).run(
        c.cle, empreinte(jeton), c.vendredi, c.petits, c.grands, c.lieu, c.prenom, c.telephone,
        c.petits * REGLAGES.tarifs.petit + c.grands * REGLAGES.tarifs.grand, maintenant.toISOString(),
      );
      return [201, { jeton, commande: vue(parCle.get(c.cle)) }];
    });
  }

  function maCommande(req) {
    const jeton = porteur(req);
    const ligne = jeton && db.prepare('select * from commandes where jeton_hash = ?').get(empreinte(jeton));
    if (!ligne) throw new Refus(404, 'introuvable', 'Aucune commande trouvée.');
    return ligne;
  }

  function annuler(req) {
    const [reponse, efface] = transaction(db, () => {
      let ligne = maCommande(req);
      if (ligne.statut === 'annulee') return [[200, { commande: vue(ligne) }], false];
      if (horloge() >= limiteDe(ligne.vendredi).instant) {
        throw new Refus(409, 'trop_tard', 'L’annulation n’est plus possible : la limite du mercredi 20 h est passée.');
      }
      db.prepare("update commandes set statut = 'annulee', prenom = '', telephone = '' where id = ? and statut = 'confirmee'").run(ligne.id);
      ligne = maCommande(req);
      return [[200, { commande: vue(ligne) }], true];
    });
    if (efface) purgerJournal(db);
    return reponse;
  }

  async function connecter(req) {
    const qui = origine(req, proxyDeConfiance);
    const { motDePasse: essai } = await lireJson(req);
    // Vérification et comptage sans attente entre les deux : une rafale ne passe pas au travers.
    const attente = limiteConnexion.bloque(qui);
    if (attente) throw trop(attente);
    if (typeof essai !== 'string' || !memeSecret(essai, motDePasse)) {
      limiteConnexion.compter(qui);
      throw new Refus(401, 'refuse', 'Mot de passe refusé.');
    }
    limiteConnexion.oublier(qui);
    const t = horloge().getTime();
    for (const [k, fin] of sessions) if (fin <= t) sessions.delete(k);
    const jeton = randomBytes(32).toString('base64url');
    const fin = t + REGLAGES.heuresSessionGestion * 3_600_000;
    sessions.set(empreinte(jeton), fin);
    return [201, { jeton, expire: new Date(fin).toISOString() }];
  }

  function session(req) {
    const jeton = porteur(req);
    const cle = jeton && empreinte(jeton);
    if (!cle || !(sessions.get(cle) > horloge().getTime())) {
      throw new Refus(401, 'refuse', 'Connexion requise.');
    }
    return cle;
  }

  // Vendredis à montrer à la maraîchère : un vendredi fermé est sauté seulement s'il est vide.
  function vendredisDeGestion() {
    const avecCommandes = db.prepare("select distinct vendredi from commandes where statut = 'confirmee'").all()
      .map((l) => l.vendredi);
    const aMontrer = (depuis) => {
      let v = depuis;
      while (fermetures.includes(v) && !avecCommandes.includes(v)) v = ajouterJours(v, 7);
      return v;
    };
    const enCours = aMontrer(vendrediEnCours(horloge()));
    const vendredis = [...new Set([
      ...avecCommandes, enCours, aMontrer(ajouterJours(enCours, 7)), vendrediDeCommande(horloge(), fermetures),
    ])].sort();
    return { enCours, vendredis };
  }

  function annulerEnGestion(req, url, id) {
    session(req);
    const trouvee = transaction(db, () => {
      const ligne = db.prepare('select vendredi, statut from commandes where id = ?').get(id);
      if (!ligne) return false;
      // Après le vendredi du retrait, la vente a eu lieu : seules les coordonnées s'effacent.
      const statut = ligne.vendredi < jourDeParis(horloge()) ? ligne.statut : 'annulee';
      db.prepare("update commandes set statut = ?, prenom = '', telephone = '' where id = ?").run(statut, id);
      return true;
    });
    if (!trouvee) throw new Refus(404, 'introuvable', 'Commande introuvable.');
    purgerJournal(db);
    return [204];
  }

  function liste(req, url) {
    session(req);
    const { enCours, vendredis } = vendredisDeGestion();
    const vendredi = url.searchParams.get('vendredi') ?? enCours;
    if (!estVendredi(vendredi)) throw new Refus(422, 'invalide', 'La date demandée n’est pas un vendredi (AAAA-MM-JJ).');
    effacerAnciennes(db, horloge());
    const commandes = db.prepare(`select id, prenom, telephone, petits, grands, lieu, total from commandes
      where vendredi = ? and statut = 'confirmee' order by lieu, prenom collate nocase, id`).all(vendredi).map((l) => ({ ...l }));
    return [200, {
      vendredi, limite: limiteDe(vendredi).iso, capacite: REGLAGES.capacite,
      reserves: commandes.reduce((n, c) => n + c.petits + c.grands, 0),
      totalEuros: commandes.reduce((n, c) => n + c.total, 0),
      commandes, vendredis,
    }];
  }

  const routes = {
    '/api/semaine': { GET: semaine },
    '/api/commandes': { POST: commander },
    '/api/ma-commande': { GET: (req) => [200, { commande: vue(maCommande(req)) }], DELETE: annuler },
    '/api/gestion/session': { POST: connecter, DELETE: (req) => { sessions.delete(session(req)); return [204]; } },
    '/api/gestion/commandes': { GET: liste },
  };

  const parId = { DELETE: annulerEnGestion };

  async function traiter(req, res) {
    const debut = performance.now();
    let etiquette = '(fichier)'; // jamais l'adresse reçue dans le journal
    const envoyer = (statut, entetes, corps) => {
      res.writeHead(statut, { ...ENTETES, 'content-security-policy': csp(), ...entetes });
      res.end(req.method === 'HEAD' ? undefined : corps);
      journal(`${new Date().toISOString()} ${['GET', 'HEAD', 'POST', 'DELETE'].includes(req.method) ? req.method : 'AUTRE'} ${etiquette} ${statut} ${Math.round(performance.now() - debut)}ms`);
    };
    const json = (statut, objet, entetes = {}) => envoyer(statut,
      { 'cache-control': 'no-store', ...(objet && { 'content-type': 'application/json; charset=utf-8' }), ...entetes },
      objet && JSON.stringify(objet));

    try {
      if (!req.url.startsWith('/')) throw new Refus(400, 'illisible', 'La demande est illisible.');
      // Pas de « new URL » sur le chemin : il réduirait les « .. » avant notre contrôle.
      const chemin = req.url.split('?')[0];
      if (chemin === '/api' || chemin.startsWith('/api/')) {
        const id = /^\/api\/gestion\/commandes\/([1-9]\d{0,14})$/.exec(chemin)?.[1];
        const route = id ? parId : Object.hasOwn(routes, chemin) ? routes[chemin] : null;
        etiquette = id ? '/api/gestion/commandes/:id' : route ? chemin : '/api/(inconnue)';
        if (!route) throw new Refus(404, 'introuvable', 'Adresse inconnue.');
        if (!Object.hasOwn(route, req.method)) {
          throw new Refus(405, 'methode', 'Action non prévue.', {}, { allow: Object.keys(route).join(', ') });
        }
        const url = new URL(`http://local${req.url}`);
        json(...await route[req.method](req, url, Number(id)));
        return;
      }
      if (req.method !== 'GET' && req.method !== 'HEAD') throw new Refus(405, 'methode', 'Action non prévue.', {}, { allow: 'GET, HEAD' });
      const fichier = await fichierPour(chemin, { site, application });
      if (fichier) envoyer(fichier.statut, fichier.entetes, fichier.corps);
      else envoyer(404, { 'content-type': 'text/plain; charset=utf-8' }, 'Page introuvable.');
    } catch (erreur) {
      if (erreur instanceof Refus) return json(erreur.statut, erreur.corps, erreur.entetes);
      // Ni le message ni la demande : ils pourraient contenir une donnée de client.
      journal(`erreur interne ${etiquette} ${erreur?.code ?? erreur?.name}\n${String(erreur?.stack).split('\n').filter((l) => l.startsWith('    at ')).join('\n')}`);
      if (!res.headersSent) json(500, { erreur: 'interne', message: 'Un problème est survenu. Réessayez dans un instant.' });
    }
  }

  const serveur = http.createServer(traiter);
  serveur.requestTimeout = 15_000;
  serveur.headersTimeout = 10_000;
  const purge = setInterval(() => { limiteCommandes.purger(); limiteConnexion.purger(); }, 60_000).unref();
  serveur.on('close', () => clearInterval(purge));
  return serveur;
}

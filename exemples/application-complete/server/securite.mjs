// Limites anti-abus, sessions de gestion et en-têtes de sécurité. Rien n'est écrit sur disque.
import { createHash, createHmac, randomBytes, timingSafeEqual } from 'node:crypto';
import { isIPv6 } from 'node:net';
import { Refus } from './erreurs.mjs';

/** Ligne de journal d'un refus : heure, statut, code. Jamais d'adresse ni de saisie. */
export function journaliser(maintenant, statut, code, ou) {
  console.warn(`${maintenant().toISOString()} refus ${statut} ${code} (${ou})`);
}

/** Compteur glissant par clé, en mémoire seulement. `ou` nomme le compteur dans le journal. */
export function compteur(maximum, dureeMs, maintenant, ou) {
  const essais = new Map();
  const bloquees = new Set(); // une seule ligne de journal par blocage
  const recents = (cle) => {
    const depuis = maintenant().getTime() - dureeMs;
    const liste = (essais.get(cle) ?? []).filter((t) => t > depuis);
    if (liste.length) essais.set(cle, liste);
    else {
      essais.delete(cle);
      bloquees.delete(cle);
    }
    return liste;
  };
  return {
    // Refuse si ajouter `n` unités (n <= maximum) dépasserait le maximum. `finMs` : moment où
    // réessayer, quand ce n'est pas l'expiration des essais les plus anciens.
    verifier(cle, message, n = 1, code = 'TROP_DE_TENTATIVES', finMs) {
      const liste = recents(cle);
      const enTrop = liste.length + n - maximum;
      if (enTrop <= 0) {
        bloquees.delete(cle);
        return;
      }
      if (!bloquees.has(cle)) {
        bloquees.add(cle);
        journaliser(maintenant, 429, code, ou);
      }
      const attente = Math.ceil(((finMs ?? liste[enTrop - 1] + dureeMs) - maintenant().getTime()) / 1000);
      throw new Refus(429, code, message, { reessayerDans: attente }, { 'retry-after': String(attente) });
    },
    noter(cle, n = 1) {
      const liste = recents(cle);
      liste.push(...Array(n).fill(maintenant().getTime()));
      essais.set(cle, liste);
    },
    nettoyer() {
      for (const cle of [...essais.keys()]) recents(cle);
    },
  };
}

/**
 * Adresse réseau du demandeur. Derrière N relais de confiance, on prend la N-ième valeur de
 * X-Forwarded-For en partant de la droite (les précédentes viennent du client, donc inventables).
 * En IPv6, une personne dispose d'un bloc /64 entier : on compte par bloc.
 */
export function adresseDe(requete, relais) {
  let adresse = requete.socket.remoteAddress ?? '';
  if (relais > 0) {
    const chaine = String(requete.headers['x-forwarded-for'] ?? '').split(',').map((s) => s.trim()).filter(Boolean);
    adresse = chaine[chaine.length - relais] ?? adresse;
  }
  adresse = adresse.replace(/^::ffff:(?=\d+\.)/, '');
  if (!isIPv6(adresse)) return adresse;
  const [gauche, droite] = adresse.split('%')[0].split('::');
  const debut = gauche ? gauche.split(':') : [];
  const fin = droite ? droite.split(':') : [];
  const groupes = droite === undefined ? debut : [...debut, ...Array(Math.max(0, 8 - debut.length - fin.length)).fill('0'), ...fin];
  return groupes.slice(0, 4).map((g) => parseInt(g, 16).toString(16)).join(':');
}

const DUREE_SESSION_MS = 12 * 3600_000;
const MAX_SESSIONS = 20;

export function gestionDesSessions(motDePasse, maintenant) {
  const cle = randomBytes(32);
  const empreinte = (texte) => createHmac('sha256', cle).update(texte).digest();
  const attendu = motDePasse ? empreinte(motDePasse) : null;
  const sessions = new Map(); // empreinte du jeton -> expiration
  const nom = (jeton) => createHash('sha256').update(jeton).digest('hex');
  const jetonDe = (requete) => /(?:^|;\s*)gestion=([A-Za-z0-9_-]{43})(?:;|$)/.exec(requete.headers.cookie ?? '')?.[1];

  const connecte = (requete) => {
    const jeton = jetonDe(requete);
    const expire = jeton && sessions.get(nom(jeton));
    return Boolean(expire) && expire > maintenant().getTime();
  };

  return {
    connecte,
    active: attendu !== null,
    dureeSecondes: DUREE_SESSION_MS / 1000,
    // Comparaison d'empreintes de même longueur : durée indépendante de la saisie.
    motDePasseJuste: (saisie) => attendu !== null && timingSafeEqual(empreinte(saisie), attendu),
    ouvrir() {
      const jeton = randomBytes(32).toString('base64url');
      while (sessions.size >= MAX_SESSIONS) sessions.delete(sessions.keys().next().value);
      const expire = maintenant().getTime() + DUREE_SESSION_MS;
      sessions.set(nom(jeton), expire);
      return { jeton, expireLe: new Date(expire).toISOString() };
    },
    exiger(requete) {
      if (!connecte(requete)) {
        throw new Refus(401, 'NON_CONNECTE', 'Saisissez le mot de passe.');
      }
    },
    fermer(requete) {
      const jeton = jetonDe(requete);
      if (jeton) sessions.delete(nom(jeton));
    },
  };
}

const csp = (style) => [
  "default-src 'self'",
  "script-src 'self'",
  `style-src ${style}`,
  "img-src 'self' data: blob:",
  "font-src 'self' data:",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'none'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join('; ');

export const CSP_PAGES = csp("'self'");
// react-native-web crée ses styles depuis le script : le style en ligne est permis sous /app/ seulement.
export const CSP_APPLICATION = csp("'self' 'unsafe-inline'");

export const ENTETES_COMMUNS = {
  'content-security-policy': CSP_PAGES,
  'x-content-type-options': 'nosniff',
  'x-frame-options': 'DENY',
  'referrer-policy': 'no-referrer',
  'cross-origin-opener-policy': 'same-origin',
  'cross-origin-resource-policy': 'same-origin',
  'permissions-policy': 'camera=(), microphone=(), geolocation=(), payment=()',
};

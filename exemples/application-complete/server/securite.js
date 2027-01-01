import { createHash, timingSafeEqual } from 'node:crypto';

export const empreinte = (texte) => createHash('sha256').update(texte).digest('hex');

export const memeSecret = (a, b) =>
  timingSafeEqual(createHash('sha256').update(a).digest(), createHash('sha256').update(b).digest());

export const ENTETES = Object.freeze({
  'x-content-type-options': 'nosniff',
  'x-frame-options': 'DENY',
  'referrer-policy': 'no-referrer',
  'permissions-policy': 'camera=(), microphone=(), geolocation=(), payment=()',
  'cross-origin-opener-policy': 'same-origin',
  'cross-origin-resource-policy': 'same-origin',
  'strict-transport-security': 'max-age=31536000', // ignoré par les navigateurs en HTTP
});

// Les styles en ligne sont requis par l'export web Expo ; les scripts en ligne ne passent
// que par leur empreinte (ceux que contient l'index.html de l'application).
export function csp(scripts = []) {
  return [
    "default-src 'self'",
    ["script-src 'self'", ...scripts].join(' '),
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "font-src 'self' data:",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join('; ');
}

// Fenêtre fixe en mémoire : suffisant pour un seul serveur.
export function limiteur({ max, fenetreMs }, horloge) {
  const vus = new Map();
  const valide = (cle) => {
    const v = vus.get(cle);
    return v && v.fin > horloge().getTime() ? v : null;
  };
  return {
    // Renvoie 0 si permis, sinon le nombre de secondes à attendre.
    bloque(cle) {
      const v = valide(cle);
      return v && v.n >= max ? Math.ceil((v.fin - horloge().getTime()) / 1000) : 0;
    },
    compter(cle) {
      const v = valide(cle);
      if (v) v.n += 1;
      else vus.set(cle, { n: 1, fin: horloge().getTime() + fenetreMs });
    },
    oublier(cle) { vus.delete(cle); },
    // Les adresses IP ne restent pas en mémoire après leur fenêtre.
    purger() {
      const t = horloge().getTime();
      for (const [cle, v] of vus) if (v.fin <= t) vus.delete(cle);
    },
    taille: () => vus.size,
  };
}

// Réglage PROXY_DE_CONFIANCE : « true » seulement derrière un relais qui ajoute X-Forwarded-For.
export function lireProxy(texte) {
  const valeur = String(texte ?? '').trim();
  if (valeur === '' || valeur === 'false') return false;
  if (valeur === 'true') return true;
  throw new Error('PROXY_DE_CONFIANCE vaut « true » ou « false ».');
}

// Une adresse IPv6 compte pour son préfixe /64.
export function origine(req, proxyDeConfiance) {
  const transmis = proxyDeConfiance && req.headers['x-forwarded-for'];
  const ip = (transmis ? String(transmis).split(',').at(-1).trim() : req.socket.remoteAddress) || '?';
  if (!ip.includes(':') || ip.startsWith('::ffff:')) return ip;
  const [tete, queue] = ip.split('::');
  const groupes = tete ? tete.split(':') : [];
  if (queue !== undefined) {
    const fin = queue ? queue.split(':') : [];
    groupes.push(...Array(Math.max(0, 8 - groupes.length - fin.length)).fill('0'), ...fin);
  }
  return groupes.slice(0, 4).join(':');
}

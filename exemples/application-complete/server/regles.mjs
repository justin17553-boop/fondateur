// Valeurs de l'activité (activite.md, produit.md) et contrôle des saisies.

export const CAPACITE = 40;
export const MAX_PAR_COMMANDE = 4; // vaut aussi par numéro et par vendredi (R6)
export const PRIX_CENTIMES = { petit: 1400, grand: 2200 };
export const LIEUX = [
  { id: 'ferme', nom: 'À la ferme', debut: '16:00', fin: '19:00' },
  { id: 'cafe', nom: 'Café Le Zinc Vert', debut: '17:00', fin: '20:00' },
];

export const total = (petit, grand) => petit * PRIX_CENTIMES.petit + grand * PRIX_CENTIMES.grand;

/** Rend le numéro au format +…, ou null. « 06 00 00 00 00 » et « +33 6 00 00 00 00 » sont le même. */
export function normaliserTelephone(saisie) {
  if (typeof saisie !== 'string' || saisie.length > 30) return null;
  const n = saisie.replace(/\(0\)/g, '').replace(/[\s.\-()]/g, '');
  if (/^0[1-9]\d{8}$/.test(n)) return `+33${n.slice(1)}`;
  if (!/^\+[1-9]\d{7,14}$/.test(n)) return null;
  if (!n.startsWith('+33')) return n;
  const reste = n.slice(3).replace(/^0/, '');
  return /^[1-9]\d{8}$/.test(reste) ? `+33${reste}` : null;
}

export function telephoneAffiche(numero) {
  return /^\+33\d{9}$/.test(numero) ? `0${numero.slice(3)}`.replace(/(\d\d)(?=\d)/g, '$1 ') : numero;
}

/** Prénom de 1 à 40 caractères, sans caractère de contrôle ni d'inversion du sens de lecture. */
export function normaliserPrenom(saisie) {
  if (typeof saisie !== 'string') return null;
  const p = saisie.normalize('NFC').trim();
  const longueur = [...p].length;
  if (longueur < 1 || longueur > 40) return null;
  if (/[\p{Cc}\p{Cs}\p{Zl}\p{Zp}\u200B\u200E\u200F\u202A-\u202E\u2066-\u2069\uFEFF]/u.test(p)) return null;
  return p;
}

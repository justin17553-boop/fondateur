// Contrôle de la saisie avant l'envoi. Mêmes règles que le serveur (server/regles.mjs), qui reste juge.
import { INSEC, nombrePaniers } from './format.mjs';
import { LIMITE_4 } from './textes.mjs';

export const PRENOM_MAX = 40;
export const SAISIE_VIDE = Object.freeze({ petit: 0, grand: 0, lieu: null, prenom: '', telephone: '' });

export function telephoneValide(saisie) {
  if (typeof saisie !== 'string' || saisie.length > 30) return false;
  const n = saisie.replace(/\(0\)/g, '').replace(/[\s.\-()]/g, '');
  if (/^0[1-9]\d{8}$/.test(n)) return true;
  if (!/^\+[1-9]\d{7,14}$/.test(n)) return false;
  return !n.startsWith('+33') || /^[1-9]\d{8}$/.test(n.slice(3).replace(/^0/, ''));
}

const prenomValide = (p) => {
  const t = p.normalize('NFC').trim();
  return [...t].length >= 1 && [...t].length <= PRENOM_MAX
    && !/[\p{Cc}\p{Cs}\p{Zl}\p{Zp}\u200B\u200E\u200F\u202A-\u202E\u2066-\u2069\uFEFF]/u.test(t);
};

export const MESSAGES_CHAMP = {
  paniers: 'Choisissez au moins un panier.',
  lieu: 'Choisissez un lieu de retrait.',
  prenom: 'Indiquez votre prénom.',
  telephone: `Ce numéro semble incomplet. Exemple${INSEC}: 06${INSEC}00${INSEC}00${INSEC}00${INSEC}00.`,
};

/** Les champs refusés, dans l'ordre de l'écran : le premier reçoit le défilement et le focus. */
export function erreursDe(saisie) {
  const erreurs = {};
  if (saisie.petit + saisie.grand < 1) erreurs.paniers = MESSAGES_CHAMP.paniers;
  if (!saisie.lieu) erreurs.lieu = MESSAGES_CHAMP.lieu;
  if (!prenomValide(saisie.prenom)) erreurs.prenom = MESSAGES_CHAMP.prenom;
  if (!telephoneValide(saisie.telephone)) erreurs.telephone = MESSAGES_CHAMP.telephone;
  return erreurs;
}

/**
 * Peut-on ajouter un panier, et sinon pourquoi ? Après un envoi resté sans réponse, le nombre libre
 * ne borne plus : la commande à retrouver a peut-être pris les dernières places.
 */
export function etatQuantites(total, { restants, maxParCommande }, envoiEnAttente = false) {
  const libres = envoiEnAttente ? maxParCommande : restants;
  const reste = `Il reste ${nombrePaniers(restants)}.`;
  if (total > libres) return { ajout: false, raison: reste };
  if (total >= maxParCommande) return { ajout: false, raison: LIMITE_4 };
  if (total >= libres) return { ajout: false, raison: reste };
  return { ajout: true, raison: null };
}

export const totalCentimes = (saisie, prix) => saisie.petit * prix.petit + saisie.grand * prix.grand;

import { REGLAGES } from './reglages.js';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export class Refus extends Error {
  constructor(statut, erreur, message, plus = {}, entetes = {}) {
    super(erreur);
    this.statut = statut;
    this.corps = { erreur, message, ...plus };
    this.entetes = entetes;
  }
}

// Une seule écriture par numéro : +33 6…, 0033 6… et 06… sont le même téléphone.
export function normaliserTelephone(saisie) {
  return saisie.replace(/[\s.()/-]/g, '').replace(/^00/, '+').replace(/^\+330?(?=[1-9]\d{8}$)/, '0');
}

const invalide = (message, champ) => new Refus(422, 'invalide', message, champ ? { champ } : {});

export function lireCommande(corps) {
  const { prenom, telephone, petits, grands, lieu, vendredi, cle } = corps;
  if (typeof cle !== 'string' || !UUID.test(cle)) throw invalide('Le formulaire a un problème. Fermez-le puis rouvrez-le.');
  const nom = typeof prenom === 'string' ? prenom.normalize('NFC').trim() : '';
  if (!/^\p{L}[\p{L}\p{M} '’.-]{0,39}$/u.test(nom)) {
    throw invalide('Indiquez votre prénom (40 caractères au plus, sans chiffres).', 'prenom');
  }
  const tel = typeof telephone === 'string' ? normaliserTelephone(telephone) : '';
  // Un +33 complet a déjà été ramené à 0… : ce qui reste en +33 est incomplet ou trop long.
  if (tel.startsWith('+33') || !/^(0[1-9]\d{8}|\+[1-9]\d{7,14})$/.test(tel)) {
    throw invalide('Indiquez un numéro de téléphone valide, par exemple 06 12 34 56 78.', 'telephone');
  }
  const max = REGLAGES.maxParCommande;
  for (const [champ, n] of [['petits', petits], ['grands', grands]]) {
    if (!Number.isInteger(n) || n < 0 || n > max) throw invalide(`Choisissez entre 0 et ${max} paniers.`, champ);
  }
  if (petits + grands < 1) throw invalide('Choisissez au moins un panier.', 'petits');
  if (petits + grands > max) throw invalide(`${max} paniers au plus par commande.`, grands ? 'grands' : 'petits');
  if (!REGLAGES.lieux.some((l) => l.id === lieu)) throw invalide('Choisissez un lieu de retrait.', 'lieu');
  if (typeof vendredi !== 'string') throw invalide('La date de retrait manque. Rouvrez le formulaire.');
  return { cle: cle.toLowerCase(), prenom: nom, telephone: tel, petits, grands, lieu, vendredi };
}

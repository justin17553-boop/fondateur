import { trouverCode } from './codes.js';
import { appliquerFidelite } from './fidelite.js';

export function total(articles, client = {}, nomCode) {
  const brut = articles.reduce((somme, a) => somme + a.prix * a.quantite, 0);
  const code = appliquerFidelite(trouverCode(nomCode), client);
  const remise = code ? Math.round((brut * code.taux) / 100) : 0;
  return { brut, remise, net: brut - remise };
}

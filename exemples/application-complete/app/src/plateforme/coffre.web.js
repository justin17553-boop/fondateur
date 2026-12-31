// Navigateur : stockage de la même origine, protégé par la CSP du serveur (aucun script tiers).
const PREFIXE = 'lysande.';

export const coffre = {
  lire: async (nom) => window.localStorage.getItem(PREFIXE + nom),
  ecrire: async (nom, valeur) => window.localStorage.setItem(PREFIXE + nom, valeur),
  effacer: async (nom) => window.localStorage.removeItem(PREFIXE + nom),
};

export async function preparerCoffre() {}

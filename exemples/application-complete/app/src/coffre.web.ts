// Web : stockage du navigateur.
const CLE = 'lysande.commandes';

export const coffre = {
  lire: async () => window.localStorage.getItem(CLE),
  ecrire: async (v: string) => window.localStorage.setItem(CLE, v),
};

// Android et iPhone : trousseau chiffré du système.
import * as SecureStore from 'expo-secure-store';

const CLE = 'lysande.commandes';

export const coffre = {
  lire: () => SecureStore.getItemAsync(CLE),
  ecrire: (v: string) => SecureStore.setItemAsync(CLE, v),
};

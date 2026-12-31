// Android et iOS : trousseau du système (chiffré), jamais recopié sur un autre appareil.
import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import { File, Paths } from 'expo-file-system';

const OPTIONS = { keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY };

export const coffre = {
  lire: (nom) => SecureStore.getItemAsync(nom, OPTIONS),
  ecrire: (nom, valeur) => SecureStore.setItemAsync(nom, valeur, OPTIONS),
  effacer: (nom) => SecureStore.deleteItemAsync(nom, OPTIONS),
};

// Le trousseau d'iOS survit à la désinstallation : au premier lancement, on l'efface, pour que
// « supprimer l'application » efface bien ce qu'elle gardait (politique de confidentialité).
export async function preparerCoffre() {
  if (Platform.OS !== 'ios') return;
  try {
    const temoin = new File(Paths.document, 'installee');
    if (temoin.exists) return;
    let references = [];
    try { references = JSON.parse(await coffre.lire('references')) ?? []; } catch { /* rien à lire */ }
    for (const nom of [...references.map((r) => `c_${r}`), 'references', 'cle_envoi']) await coffre.effacer(nom);
    temoin.create();
  } catch { /* sera retenté au prochain lancement */ }
}

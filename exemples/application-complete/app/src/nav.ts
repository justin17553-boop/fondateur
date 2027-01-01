import { useCallback, useEffect, useState } from 'react';
import { BackHandler, Platform } from 'react-native';

export type Vue = 'commander' | 'commande';

export const RACINE_WEB = '/app/';
export const adresseDe = (v: Vue) => (v === 'commande' ? `${RACINE_WEB}#ma-commande` : RACINE_WEB);
const vueDeAdresse = (): Vue => (window.location.hash === '#ma-commande' ? 'commande' : 'commander');

/** Deux écrans : l'historique du navigateur sur le web, le retour système sur Android. */
export function useVue(): [Vue, (v: Vue) => void] {
  const web = Platform.OS === 'web';
  const [vue, setVue] = useState<Vue>(() => (web ? vueDeAdresse() : 'commander'));

  useEffect(() => {
    if (web) {
      const lire = () => setVue(vueDeAdresse());
      window.addEventListener('popstate', lire);
      window.addEventListener('hashchange', lire);
      return () => { window.removeEventListener('popstate', lire); window.removeEventListener('hashchange', lire); };
    }
    const s = BackHandler.addEventListener('hardwareBackPress', () => {
      if (vue === 'commander') return false;
      setVue('commander');
      return true;
    });
    return () => s.remove();
  }, [web, vue]);

  const aller = useCallback((v: Vue) => {
    if (web && v !== vueDeAdresse()) window.history.pushState(null, '', adresseDe(v));
    setVue(v);
  }, [web]);

  return [vue, aller];
}

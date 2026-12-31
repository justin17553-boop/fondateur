import { Platform } from 'react-native';

export const C = {
  fond: '#F5F7EF', surface: '#FFFFFF', pale: '#E3EBD3', terre: '#22261C', doux: '#545B4A',
  fane: '#24532F', radis: '#B3204D', radisSurvol: '#961A40', erreur: '#9A3412', contour: '#7C846F',
  filet: 'rgba(34,38,28,0.12)',
};
const police = Platform.select({ web: { fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif' }, default: {} });
const texte = { ...police, color: C.terre, fontSize: 17, lineHeight: 25 };
export const T = {
  texte,
  petit: { ...texte, fontSize: 15, lineHeight: 21, color: C.doux },
  h1: { ...texte, fontSize: 30, lineHeight: 34, fontWeight: '800', color: C.fane },
  h2: { ...texte, fontSize: 22, lineHeight: 28, fontWeight: '700', color: C.fane },
  fort: { ...texte, fontWeight: '700' },
  chiffres: { fontVariant: ['tabular-nums'] },
};

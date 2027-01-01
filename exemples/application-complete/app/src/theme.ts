import { Platform, type TextStyle } from 'react-native';

// Les couleurs du brief §3, réunies ici seulement (app.json et index.html reprennent fond et vert).
export const C = {
  fond: '#F4F7F1',
  surface: '#FFFFFF',
  encre: '#17251C',
  encreDouce: '#4A5A4F',
  vert: '#1F5C3A',
  vertSurvol: '#17482D',
  vertAppui: '#133B25',
  betterave: '#8E1F55',
  fane: '#DCE9CF',
  ligne: '#6F8073',
  erreur: '#A3231B',
  inactif: '#E4E9E2',
} as const;

export const E = { xs: 4, s: 8, m: 12, l: 16, xl: 24, xxl: 32, xxxl: 48 } as const;
export const R = { champ: 6, carte: 12, case: 3 } as const;

// Sur le web, des rem pour suivre la taille de texte réglée dans le navigateur.
const taille = (pt: number) => (Platform.OS === 'web' ? (`${pt / 16}rem` as unknown as number) : pt);
const police = Platform.OS === 'web' ? 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif' : undefined;

const t = (pt: number, ligne: number, poids: TextStyle['fontWeight'], couleur: string = C.encre): TextStyle => ({
  fontSize: taille(pt), lineHeight: taille(Math.round(pt * ligne)), fontWeight: poids, color: couleur, fontFamily: police,
});

export const T = {
  titre1: t(32, 1.15, '800'),
  titre2: t(24, 1.25, '700'),
  titre3: t(18, 1.3, '700'),
  texte: t(17, 1.5, '400'),
  fort: t(17, 1.5, '700'),
  aide: t(15, 1.45, '400', C.encreDouce),
  chiffre: { ...t(32, 1.2, '800', C.betterave), fontVariant: ['tabular-nums'] } as TextStyle,
};

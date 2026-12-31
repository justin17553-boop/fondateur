import { Platform } from 'react-native';

// Web : chemins relatifs (même origine). Android et iOS : adresse fixée à la construction.
// La référence à process.env doit rester écrite en toutes lettres pour être remplacée par Expo.
export const BASE_API = Platform.OS === 'web' ? '' : (process.env.EXPO_PUBLIC_API_URL ?? '').replace(/\/+$/, '');
export const SANS_SERVEUR = Platform.OS !== 'web' && !BASE_API;
export const adressePage = (page) => `${BASE_API}/${page}.html`;

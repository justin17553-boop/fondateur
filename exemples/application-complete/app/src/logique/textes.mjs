// Textes repris à plusieurs endroits. Les « [à compléter] » restent visibles tant qu'ils ne sont pas levés.
import { INSEC } from './format.mjs';

export const BOUTON_COMMANDER = 'Commander avec obligation de paiement';
export const NUMERO_MARAICHERE = `[à compléter${INSEC}: numéro]`;
export const LIMITE_4 = '4 paniers au plus par numéro et par vendredi.';
export const SANS_REPONSE = 'Nous n’avons pas eu la réponse. Réessayez : la commande ne sera pas comptée deux fois.'.replace(' :', `${INSEC}:`);

// Le rappel du vendredi : quand, et quoi dire. La programmation est dans src/plateforme/.
import { euros, instantParis, lieuEtHoraires } from './format.mjs';

export const instantRappel = (vendredi) => instantParis(vendredi, 14);
export const rappelPossible = (vendredi, maintenantMs) => maintenantMs < instantRappel(vendredi);

export const contenuRappel = ({ commande, lieu }) => ({
  title: 'Votre panier vous attend',
  body: `Aujourd’hui, ${lieuEtHoraires(lieu)}. ${euros(commande.totalCentimes)} à payer sur place.`,
});

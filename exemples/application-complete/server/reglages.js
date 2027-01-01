// Les réglages de l'activité, réunis ici (faits : activite.md ; choix : cadrage).
export const REGLAGES = Object.freeze({
  capacite: 40,
  maxParCommande: 5,
  tarifs: Object.freeze({ petit: 14, grand: 22 }),
  lieux: Object.freeze([
    Object.freeze({ id: 'ferme', nom: 'À la ferme', horaire: '16 h à 19 h' }),
    Object.freeze({ id: 'zinc', nom: 'Café Le Zinc Vert', horaire: '17 h à 20 h' }),
  ]),
  joursAvantEffacement: 30,
  heuresSessionGestion: 8,
  debitCommandes: Object.freeze({ max: 30, fenetreMs: 10 * 60_000 }),
  debitConnexion: Object.freeze({ max: 8, fenetreMs: 15 * 60_000 }), // échecs seulement
});

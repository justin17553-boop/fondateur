/** Refus prévu par le contrat : un statut, un code stable, un message pour la personne. */
export class Refus extends Error {
  constructor(statut, code, message, details = {}, entetes = {}) {
    super(message);
    Object.assign(this, { statut, code, details, entetes });
  }
}

export const introuvable = () => new Refus(404, 'INTROUVABLE', 'Introuvable.');

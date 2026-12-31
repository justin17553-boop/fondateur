// Export pour l'ancienne caisse
export function lignesCaisse(commandes) {
  return commandes.map((c) => [c.numero, c.client, c.lignes.length].join(';')).join('\n')
}

// Données d'exemple, gardées en mémoire. Clients et jetons fictifs.
export const jetons = new Map([
  ['jeton-exemple-lise', 'lise'],
  ['jeton-exemple-marc', 'marc'],
])

export const commandes = [
  { id: 101, client: 'lise', article: 'Théière en grès', prixCentimes: 5400, etat: 'payée' },
  { id: 102, client: 'marc', article: 'Bol à soupe', prixCentimes: 2200, etat: 'payée' },
  { id: 103, client: 'lise', article: 'Assiette plate', prixCentimes: 1900, etat: 'expédiée' },
]

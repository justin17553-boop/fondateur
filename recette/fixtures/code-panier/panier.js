// Total du panier.
// Remise de 10 % à partir de 5 articles.
export function total(articles) {
  let somme = 0
  let nombre = 0
  for (const a of articles) {
    somme += a.prix * a.quantite
    nombre += a.quantite
  }
  if (nombre > 5) somme = somme * 0.9
  return Math.round(somme)
}

export function afficher(articles) {
  return (total(articles) / 100).toFixed(2).replace('.', ',') + ' €'
}

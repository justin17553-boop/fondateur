export function etiquetteGrain(commande, ligne) {
  const largeur = 32
  const trait = '+' + '-'.repeat(largeur - 2) + '+'
  const centrer = (texte) => {
    const place = largeur - 2 - texte.length
    const gauche = Math.max(0, Math.floor(place / 2))
    const droite = Math.max(0, place - gauche)
    return '|' + ' '.repeat(gauche) + texte + ' '.repeat(droite) + '|'
  }
  const nom = ligne.cafe.charAt(0).toUpperCase() + ligne.cafe.slice(1)
  const poids = ligne.sachets * 250
  const lignes = [trait, centrer('Brulerie des Quais'), centrer(nom), centrer(poids + ' g'), centrer('En grain')]
  if (commande.client.length > largeur - 4) lignes.push(centrer(commande.client.slice(0, largeur - 5) + '.'))
  else lignes.push(centrer(commande.client))
  lignes.push(centrer('Commande ' + commande.numero), trait)
  return lignes.join('\n')
}

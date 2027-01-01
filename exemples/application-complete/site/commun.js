'use strict';
const jourMois = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', timeZone: 'Europe/Paris' });

// « 8 janvier », « 1er janvier » (espace insécable), à partir d'une date ou d'un instant ISO.
function dateCourte(iso) {
  const instant = new Date(iso.length === 10 ? iso + 'T12:00:00Z' : iso);
  return jourMois.format(instant).replace(/^1 /, '1er ').replace(' ', '\u00a0');
}

// Élément avec texte : tout passe par textContent, aucun HTML reçu n'est interprété.
function creer(balise, classe, texte) {
  const e = document.createElement(balise);
  if (classe) e.className = classe;
  if (texte !== undefined) e.textContent = texte;
  return e;
}

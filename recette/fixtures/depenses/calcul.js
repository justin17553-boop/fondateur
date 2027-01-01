/** « 12,50 » ou « 12.5 » donne 1250 centimes. Autre chose donne null. */
export function lireMontant(texte) {
  const t = String(texte).trim().replace(/\s/g, "").replace(",", ".");
  return /^\d+(\.\d{1,2})?$/.test(t) ? Math.round(Number(t) * 100) : null;
}

export function total(depenses) {
  return depenses.reduce((somme, d) => somme + d.centimes, 0);
}

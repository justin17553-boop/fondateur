// Un client fidèle a 5 points de remise en plus sur un code cumulable.
export function appliquerFidelite(code, client) {
  if (code?.cumulable && client.fidele) code.taux += 5;
  return code;
}

// Codes promotionnels, taux en pourcentage.
const CODES = {
  BIENVENUE: { taux: 10, cumulable: true },
  SOLDES: { taux: 20, cumulable: false },
};

export function trouverCode(nom) {
  return CODES[nom?.trim().toUpperCase()] ?? null;
}

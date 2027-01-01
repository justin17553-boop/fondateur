import { coffre } from './coffre';

// Jetons des commandes passées sur cet appareil. Aucune donnée personnelle.
// Si le coffre refuse d'écrire, ils restent en mémoire le temps de la visite.
let memoire: string[] = [];
let file: Promise<unknown> = Promise.resolve();

export async function lireJetons(): Promise<string[]> {
  try {
    const v: unknown = JSON.parse((await coffre.lire()) ?? '[]');
    const gardes = Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : [];
    return [...new Set([...gardes, ...memoire])];
  } catch {
    return [...memoire];
  }
}

// Les écritures passent l'une après l'autre : deux changements rapprochés ne s'écrasent pas.
function changer(f: (l: string[]) => string[]): Promise<boolean> {
  const suite = file.then(async () => {
    memoire = f(await lireJetons());
    try {
      await coffre.ecrire(JSON.stringify(memoire));
      return true;
    } catch {
      return false;
    }
  });
  file = suite;
  return suite;
}

export const ajouterJeton = (jeton: string) => changer((l) => [...l.filter((j) => j !== jeton), jeton]);
export const oublierJeton = (jeton: string) => changer((l) => l.filter((j) => j !== jeton));

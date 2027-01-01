// Calendrier des commandes, en heure de Paris. Les dates sont des chaînes AAAA-MM-JJ.
const FUSEAU = 'Europe/Paris';
const HEURE_LIMITE = 20;

const format = new Intl.DateTimeFormat('en-CA', {
  timeZone: FUSEAU, hourCycle: 'h23',
  year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit',
});

function aParis(instant) {
  const p = Object.fromEntries(format.formatToParts(instant).map((x) => [x.type, x.value]));
  const jour = `${p.year}-${p.month}-${p.day}`;
  const commeUtc = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second);
  return { jour, commeUtc };
}

const enUtc = (jour) => new Date(`${jour}T00:00:00Z`);
const jourSemaine = (jour) => enUtc(jour).getUTCDay() || 7; // lundi 1 … dimanche 7

export function ajouterJours(jour, n) {
  const d = enUtc(jour);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

export function estVendredi(jour) {
  if (typeof jour !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(jour)) return false;
  const d = enUtc(jour);
  return !Number.isNaN(d.getTime()) && d.toISOString().startsWith(jour) && d.getUTCDay() === 5;
}

// Limite d'un vendredi : le mercredi précédent à 20 h (jamais un jour de changement d'heure).
export function limiteDe(vendredi) {
  const mercredi = ajouterJours(vendredi, -2);
  const naif = Date.parse(`${mercredi}T${HEURE_LIMITE}:00:00Z`);
  const decalage = aParis(new Date(naif)).commeUtc - naif;
  const heures = String(Math.round(decalage / 3_600_000)).padStart(2, '0');
  return { instant: new Date(naif - decalage), iso: `${mercredi}T${HEURE_LIMITE}:00:00+${heures}:00` };
}

export function vendrediDeCommande(instant, fermetures = []) {
  const { jour } = aParis(instant);
  let vendredi = ajouterJours(jour, 5 - jourSemaine(jour));
  if (instant >= limiteDe(vendredi).instant) vendredi = ajouterJours(vendredi, 7);
  while (fermetures.includes(vendredi)) vendredi = ajouterJours(vendredi, 7);
  return vendredi;
}

export function vendrediEnCours(instant) {
  const { jour } = aParis(instant);
  return ajouterJours(jour, (5 - jourSemaine(jour) + 7) % 7);
}

export const jourDeParis = (instant) => aParis(instant).jour;

// Réglage FERMETURES : vendredis sans retrait, séparés par des virgules ou des espaces.
export function lireFermetures(texte) {
  const jours = String(texte ?? '').split(/[\s,;]+/).filter(Boolean);
  const faux = jours.find((j) => !estVendredi(j));
  if (faux) throw new Error(`FERMETURES : « ${faux} » n’est pas un vendredi écrit AAAA-MM-JJ.`);
  return jours;
}

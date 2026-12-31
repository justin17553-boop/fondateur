// Dates à l'heure de Paris. Un vendredi est une chaîne « AAAA-MM-JJ » : on compte en jours
// de calendrier, jamais en tranches de 168 heures (changements d'heure).

const FORMAT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Europe/Paris', hourCycle: 'h23',
  year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', second: '2-digit',
});

/** Heure murale de Paris : { date: 'AAAA-MM-JJ', heure: 'HH:MM:SS' }. */
export function heureDeParis(instant) {
  const p = Object.fromEntries(FORMAT.formatToParts(instant).map((x) => [x.type, x.value]));
  return { date: `${p.year}-${p.month}-${p.day}`, heure: `${p.hour}:${p.minute}:${p.second}` };
}

export function ajouterJours(date, jours) {
  const d = new Date(`${date}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + jours);
  return d.toISOString().slice(0, 10);
}

/** Premier vendredi égal ou postérieur à la date de Paris : celui de la liste de gestion. */
export function vendrediDeLaListe(instant) {
  const { date } = heureDeParis(instant);
  const jour = new Date(`${date}T00:00:00Z`).getUTCDay(); // 0 = dimanche, 5 = vendredi
  return ajouterJours(date, (5 - jour + 7) % 7);
}

/** La limite d'un vendredi (mercredi précédent, 20 h 00 à Paris) est-elle atteinte ? */
export function limiteAtteinte(vendredi, instant) {
  const { date, heure } = heureDeParis(instant);
  return `${date} ${heure}` >= `${ajouterJours(vendredi, -2)} 20:00:00`;
}

/** L'instant de la limite, en ISO 8601 UTC. */
export function limiteUTC(vendredi) {
  const mercredi = ajouterJours(vendredi, -2);
  const suppose = Date.parse(`${mercredi}T20:00:00Z`);
  const { date, heure } = heureDeParis(new Date(suppose));
  const decalage = Date.parse(`${date}T${heure}Z`) - suppose;
  return new Date(suppose - decalage).toISOString();
}

/** Premier vendredi dont la limite n'est pas atteinte : celui que vise une commande. */
export function vendrediOuvert(instant) {
  const v = vendrediDeLaListe(instant);
  return limiteAtteinte(v, instant) ? ajouterJours(v, 7) : v;
}

const EN_FRANCAIS = new Intl.DateTimeFormat('fr-FR', { timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long' });

/** « vendredi 15 janvier » */
export function dateEnFrancais(date) {
  return EN_FRANCAIS.format(new Date(`${date}T12:00:00Z`)).replace(/ 1 /, ' 1er ');
}

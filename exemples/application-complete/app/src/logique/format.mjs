// Mise en forme des valeurs reçues du serveur. Rien ici ne décide d'une date de retrait ou d'une limite.
export const INSEC = '\u00a0';
const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
const HEURE_MS = 3600_000;

const enDate = (iso) => new Date(`${iso}T00:00:00Z`);
const numero = (j) => (j === 1 ? '1er' : String(j));
const deuxChiffres = (n) => String(n).padStart(2, '0');

/** « 2027-01-08 » → « vendredi 8 janvier ». Lue en UTC : aucun fuseau ne peut la décaler. */
export function dateLongue(iso) {
  const d = enDate(iso);
  return `${JOURS[d.getUTCDay()]} ${numero(d.getUTCDate())}${INSEC}${MOIS[d.getUTCMonth()]}`;
}
export const jourMois = (iso) => dateLongue(iso).slice(dateLongue(iso).indexOf(' ') + 1);
export const jourSeul = (iso) => numero(enDate(iso).getUTCDate());

// Règle européenne : heure d'été du dernier dimanche de mars au dernier dimanche d'octobre, à 1 h UTC.
// Écrite ici pour ne pas dépendre des données de fuseaux du téléphone.
function dernierDimanche1hUTC(annee, mois) {
  const fin = new Date(Date.UTC(annee, mois + 1, 0, 1));
  return fin.getTime() - fin.getUTCDay() * 24 * HEURE_MS;
}
function decalageParis(ms) {
  const annee = new Date(ms).getUTCFullYear();
  return ms >= dernierDimanche1hUTC(annee, 2) && ms < dernierDimanche1hUTC(annee, 9) ? 2 : 1;
}

/** Date et heure de Paris d'un instant ISO. */
export function aParis(instant) {
  const ms = Date.parse(instant);
  const d = new Date(ms + decalageParis(ms) * HEURE_MS);
  return { jour: d.toISOString().slice(0, 10), heure: d.getUTCHours(), minute: d.getUTCMinutes() };
}

/** L'instant (millisecondes) d'une heure de Paris, un jour donné. Sert au rappel et au retrait des cartes. */
export function instantParis(jour, heure) {
  const commeUTC = enDate(jour).getTime() + heure * HEURE_MS;
  return commeUTC - decalageParis(commeUTC - HEURE_MS) * HEURE_MS;
}

/** « 16:00 » → « 16 h », « 16:30 » → « 16 h 30 ». */
export function heure(hhmm) {
  const [h, m] = hhmm.split(':');
  return `${Number(h)}${INSEC}h${m === '00' ? '' : `${INSEC}${m}`}`;
}

const heureDe = ({ heure: h, minute: m }) => heure(`${h}:${deuxChiffres(m)}`);

/** La limite reçue du serveur, dite en clair : « mercredi 6 janvier », « mercredi 6 », « 20 h ». */
export function limite(instant) {
  const p = aParis(instant);
  return { date: dateLongue(p.jour), court: `${JOURS[enDate(p.jour).getUTCDay()]} ${jourSeul(p.jour)}`, heure: heureDe(p) };
}

export function euros(centimes) {
  const reste = centimes % 100;
  return `${Math.floor(centimes / 100)}${reste ? `,${deuxChiffres(reste)}` : ''}${INSEC}€`;
}

/** « 1 petit panier et 2 grands paniers ». */
export function paniers(petit, grand) {
  const un = (n, taille) => (n ? `${n}${INSEC}${taille}${n > 1 ? 's' : ''} panier${n > 1 ? 's' : ''}` : null);
  return [un(petit, 'petit'), un(grand, 'grand')].filter(Boolean).join(' et ');
}

export const nombrePaniers = (n) => `${n}${INSEC}panier${n > 1 ? 's' : ''}`;

export function lieuEtHoraires(lieu) {
  const debut = lieu.id === 'ferme' ? 'à la ferme' : lieu.id === 'cafe' ? 'au café Le Zinc Vert' : lieu.nom;
  return `${debut} de ${heure(lieu.debut)} à ${heure(lieu.fin)}`;
}

export const majuscule = (t) => t.charAt(0).toUpperCase() + t.slice(1);

/** Date et heure de l'appareil, pour « dernière version connue ». */
export function momentLocal(instant) {
  const d = new Date(instant);
  return `${numero(d.getDate())}${INSEC}${MOIS[d.getMonth()]} à ${heure(`${d.getHours()}:${deuxChiffres(d.getMinutes())}`)}`;
}

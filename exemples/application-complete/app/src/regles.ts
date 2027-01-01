// Règles de calcul, sans dépendance : testées par `npm test`.
// Les dates sont des chaînes AAAA-MM-JJ, en heure de Paris. Le serveur reste seul juge.

const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];

// Heure d'été européenne : du dernier dimanche de mars au dernier dimanche d'octobre, à 1 h UTC.
// Calculée ici pour ne pas dépendre d'Intl sur le téléphone.
function dernierDimanche(annee: number, mois: number): number {
  const fin = new Date(Date.UTC(annee, mois + 1, 0));
  return Date.UTC(annee, mois, fin.getUTCDate() - fin.getUTCDay(), 1);
}

function decalageParis(ms: number): number {
  const annee = new Date(ms).getUTCFullYear();
  return ms >= dernierDimanche(annee, 2) && ms < dernierDimanche(annee, 9) ? 2 : 1;
}

export function jourDeParis(instant: Date): string {
  const ms = instant.getTime();
  return new Date(ms + decalageParis(ms) * 3_600_000).toISOString().slice(0, 10);
}

export function ajouterJours(jour: string, n: number): string {
  const d = new Date(`${jour}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

/** « 8 janvier », « 1er janvier » */
export function jourMois(jour: string): string {
  const [, m, j] = jour.split('-').map(Number) as [number, number, number];
  return `${j === 1 ? '1er' : j}\u00a0${MOIS[m - 1]}`; // la date ne se coupe pas
}

/** Jour de Paris d'un instant ISO avec décalage : « 6 janvier » */
export const jourMoisDe = (iso: string): string => jourMois(jourDeParis(new Date(iso)));

/** Pourquoi le vendredi proposé n'est pas celui de la semaine en cours. */
export function bandeauSemaine(vendredi: string, maintenant: Date): 'limite' | 'report' | null {
  const jour = jourDeParis(maintenant);
  const jourSemaine = new Date(`${jour}T00:00:00Z`).getUTCDay() || 7;
  const ceVendredi = ajouterJours(jour, 5 - jourSemaine);
  if (vendredi <= ceVendredi) return null;
  const mercredi = ajouterJours(ceVendredi, -2);
  const naif = Date.parse(`${mercredi}T20:00:00Z`);
  const limite = naif - decalageParis(naif) * 3_600_000;
  return maintenant.getTime() >= limite && vendredi === ajouterJours(ceVendredi, 7) ? 'limite' : 'report';
}

export const annulationPassee = (annulableJusqua: string, maintenant: Date): boolean =>
  maintenant.getTime() >= Date.parse(annulableJusqua);

export function libellePaniers(petits: number, grands: number): string {
  const un = (n: number, adj: string) => (n ? `${n} ${adj}${n > 1 ? 's' : ''} panier${n > 1 ? 's' : ''}` : '');
  return [un(petits, 'petit'), un(grands, 'grand')].filter(Boolean).join(', ');
}

export function phraseRestants(restants: number, capacite: number): string {
  if (restants <= 0) return 'Complet pour ce vendredi';
  return `${restants} panier${restants > 1 ? 's' : ''} restant${restants > 1 ? 's' : ''} sur ${capacite}`;
}

export const phraseTropPeu = (restants: number): string =>
  restants === 1 ? 'Il ne reste qu’un panier. Réduisez votre commande.' : `Il ne reste que ${restants} paniers. Réduisez votre commande.`;

export type Lieu = string;
export type Saisie = { petits: number; grands: number; lieu: Lieu | null; prenom: string; telephone: string };
export type Champ = 'petits' | 'grands' | 'lieu' | 'prenom' | 'telephone';
export type Erreurs = Partial<Record<Champ, string>>;

/** Ordre d'affichage : la première erreur est celle vers laquelle on défile. */
export const ORDRE_CHAMPS: Champ[] = ['petits', 'grands', 'lieu', 'prenom', 'telephone'];

// Même normalisation que server/validation.js : +33 6…, 0033 6… et 06… sont le même numéro.
export const normaliserTelephone = (saisie: string): string =>
  saisie.replace(/[\s.()/-]/g, '').replace(/^00/, '+').replace(/^\+330?(?=[1-9]\d{8}$)/, '0');

// Jamais plus strict que le serveur (server/validation.js), qui garde le dernier mot.
export function validerSaisie(s: Saisie, restants: number, maxParCommande: number): Erreurs {
  const e: Erreurs = {};
  const total = s.petits + s.grands;
  if (total < 1) e.petits = 'Choisissez au moins un panier.';
  else if (total > maxParCommande) e.petits = `${maxParCommande} paniers au plus par commande.`;
  else if (total > restants) e.petits = phraseTropPeu(restants);
  if (!s.lieu) e.lieu = 'Choisissez un lieu de retrait.';
  if (!s.prenom.trim()) e.prenom = 'Indiquez votre prénom.';
  if (!/^(0[1-9]\d{8}|\+[1-9]\d{7,14})$/.test(normaliserTelephone(s.telephone))) {
    e.telephone = 'Indiquez un numéro de téléphone valide.';
  }
  return e;
}

/** Apostrophes courbes et espaces insécables, appliquées à l'affichage. */
export const typo = (texte: string): string =>
  texte.replace(/'/g, '’').replace(/ ([:;?!€»])/g, '\u00a0$1').replace(/« /g, '«\u00a0').replace(/(\d) h\b/g, '$1\u00a0h');

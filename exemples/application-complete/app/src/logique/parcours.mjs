// Les gestes qui touchent à la fois le serveur et l'appareil : commander, actualiser, annuler.
import { INSEC, dateLongue, lieuEtHoraires, nombrePaniers, paniers } from './format.mjs';
import { perimee } from './magasin.mjs';
import { LIMITE_4, NUMERO_MARAICHERE, SANS_REPONSE } from './textes.mjs';

const JOUR_MS = 86_400_000;
const nonEnregistree = 'La commande n’a pas été enregistrée. Rechargez l’application puis réessayez.';

export function messageRefus(refus) {
  switch (refus.code) {
    case 'PAS_ASSEZ':
      return `Il reste ${nombrePaniers(refus.restants)}. Réduisez la quantité${INSEC}: rien n’a été enregistré.`;
    case 'LIMITE_PAR_NUMERO': return LIMITE_4;
    case 'TROP_DE_TENTATIVES': return 'Trop d’essais depuis cette connexion. Réessayez dans une heure.';
    case 'TROP_DE_PANIERS':
      return `Trop de paniers commandés depuis cette connexion${INSEC}: rien n’a été enregistré. Pour commander, appelez la maraîchère${INSEC}: ${NUMERO_MARAICHERE}.`;
    default: return nonEnregistree;
  }
}

const pasEncore = 'Ce que vous venez de saisir n’est pas commandé.';

/** La clé désignait un envoi précédent, resté sans réponse ou parti d'un autre onglet. */
function messageAncienne({ commande, lieu }, gardee) {
  if (commande.etat === 'annulee') return `Un envoi précédent avait été enregistré puis annulé. ${pasEncore}`;
  const suite = gardee ? `Il est dans «${INSEC}Ma commande${INSEC}».` : `Pour l’annuler, appelez ${NUMERO_MARAICHERE}.`;
  return `Un envoi précédent avait bien été enregistré${INSEC}: ${paniers(commande.petit, commande.grand)}, ${dateLongue(commande.vendredi)}, ${lieuEtHoraires(lieu)}. ${suite} ${pasEncore}`;
}

/** La phrase d'action, à taire quand la semaine est complète. */
const suiteAncienne = ({ commande }) => (commande.etat === 'annulee'
  ? 'Pour le commander, touchez de nouveau le bouton.'
  : 'Pour une commande en plus, touchez de nouveau le bouton.');

/**
 * Envoie la commande. Issues : confirmee, annulee (clé d'une commande annulée depuis),
 * ancienne (la clé a rendu une autre commande : la saisie n'est pas enregistrée), date (la semaine
 * a changé), complet, champ, refus, sans_reponse.
 */
export async function commander({ api, magasin }, { saisie, semaine }) {
  let envoi = await magasin.envoi();
  // Une clé restée en attente depuis plus d'une semaine ne désigne plus la commande que l'on fait.
  if (envoi.vendredi && Date.parse(semaine.vendredi) - Date.parse(envoi.vendredi) > 7 * JOUR_MS) {
    await magasin.renouvelerEnvoi();
    envoi = await magasin.envoi();
  }
  // Noté avant le départ : si l'application est fermée pendant l'envoi, on le saura.
  await magasin.ecrireEnvoi({ ...envoi, vendredi: envoi.vendredi ?? semaine.vendredi, enAttente: true });
  const r = await api.commander({
    cle: envoi.cle, vendredi: semaine.vendredi, petit: saisie.petit, grand: saisie.grand,
    lieu: saisie.lieu, prenom: saisie.prenom.trim(), telephone: saisie.telephone.trim(),
  });

  if (r.ok) {
    const { commande, secret } = r.donnees;
    const lieu = semaine.lieux.find((l) => l.id === commande.lieu) ?? { id: commande.lieu, nom: commande.lieu, debut: '00:00', fin: '00:00' };
    const entree = { secret, commande, lieu, luLe: new Date().toISOString(), rappel: null };
    const gardee = await magasin.garder(entree);
    await magasin.renouvelerEnvoi();
    // Jamais « C'est noté » pour autre chose que ce qui vient d'être saisi.
    const autre = commande.vendredi !== semaine.vendredi || ['petit', 'grand', 'lieu'].some((n) => commande[n] !== saisie[n]);
    if (autre) return { issue: 'ancienne', message: messageAncienne(entree, gardee), suite: suiteAncienne(entree), entree, gardee };
    return { issue: commande.etat === 'annulee' ? 'annulee' : 'confirmee', entree, gardee };
  }
  if (r.sansReponse) return { issue: 'sans_reponse', message: SANS_REPONSE };
  // Le serveur reconnaît une clé enregistrée avant tout contrôle : un refus prouve qu'elle ne l'est pas.
  await magasin.ecrireEnvoi({ ...envoi, vendredi: null, enAttente: false });
  if (r.code === 'DATE_DEPASSEE') return { issue: 'date' };
  if (r.code === 'COMPLET') return { issue: 'complet' };
  if (r.code === 'SAISIE_INVALIDE') {
    const champ = r.champ === 'petit' || r.champ === 'grand' ? 'paniers' : r.champ;
    if (['paniers', 'lieu', 'prenom', 'telephone'].includes(champ)) return { issue: 'champ', champ };
    if (champ === 'cle') await magasin.renouvelerEnvoi();
    return { issue: 'refus', message: nonEnregistree };
  }
  return { issue: 'refus', message: messageRefus(r), restants: r.restants };
}

/** Relit les commandes de l'appareil. Retire les périmées et les inconnues ; rend les rappels à défaire. */
export async function actualiser({ api, magasin }, maintenantMs = Date.now()) {
  const rappelsADefaire = [];
  const cartes = [];
  await Promise.all((await magasin.entrees()).map(async (entree) => {
    const ref = entree.commande.reference;
    const oublier = async () => {
      if (entree.rappel) rappelsADefaire.push(entree.rappel);
      await magasin.retirer(ref);
    };
    if (perimee(entree.commande.vendredi, maintenantMs)) return oublier();
    const r = await api.consulter(ref, entree.secret);
    if (!r.ok) {
      if (r.code === 'INTROUVABLE') return oublier();
      return cartes.push({ ...entree, aJour: false });
    }
    const neuve = { ...entree, commande: r.donnees.commande, luLe: new Date(maintenantMs).toISOString() };
    if (neuve.commande.etat === 'annulee' && entree.rappel) {
      rappelsADefaire.push(entree.rappel);
      neuve.rappel = null;
    }
    await magasin.garder(neuve);
    cartes.push({ ...neuve, aJour: true });
  }));
  cartes.sort((a, b) => a.commande.vendredi.localeCompare(b.commande.vendredi));
  return { cartes, rappelsADefaire };
}

/** Annule. Issues : annulee, trop_tard, echec. Recommencer est sans danger. */
export async function annuler({ api, magasin }, entree) {
  const r = await api.annuler(entree.commande.reference, entree.secret);
  if (r.ok) {
    const neuve = { ...entree, commande: r.donnees.commande, rappel: null, luLe: new Date().toISOString() };
    await magasin.garder(neuve);
    return { issue: 'annulee', entree: { ...neuve, aJour: true }, rappelADefaire: entree.rappel };
  }
  if (r.code === 'TROP_TARD') {
    const neuve = { ...entree, commande: { ...entree.commande, annulable: false } };
    await magasin.garder(neuve);
    return { issue: 'trop_tard', entree: { ...neuve, aJour: true } };
  }
  return { issue: 'echec' };
}

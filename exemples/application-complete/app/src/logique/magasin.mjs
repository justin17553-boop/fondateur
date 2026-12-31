// Ce que l'appareil garde : référence, secret d'annulation, dernière commande reçue, clé d'envoi.
// Jamais le prénom ni le téléphone. `coffre` : { lire, ecrire, effacer } de chaînes.
import { instantParis } from './format.mjs';

const LISTE = 'references';
const CLE = 'cle_envoi';
const fiche = (reference) => `c_${reference}`;
const CHAMPS = ['reference', 'vendredi', 'petit', 'grand', 'totalCentimes', 'lieu', 'etat', 'annuleePar', 'limiteAnnulation', 'annulable'];
export const seulementLaCommande = (c) => Object.fromEntries(CHAMPS.map((n) => [n, c[n]]));

/** Une carte reste jusqu'à la fin du samedi qui suit le retrait (heure de Paris). */
export const perimee = (vendredi, maintenantMs) => maintenantMs >= instantParis(vendredi, 48);

export function creerMagasin(coffre, alea) {
  let cleEnMemoire = null;
  let ecritureRatee = false;
  const lireJson = async (nom) => {
    try {
      return JSON.parse(await coffre.lire(nom));
    } catch {
      return null;
    }
  };
  const references = async () => (await lireJson(LISTE)) ?? [];

  async function ecrireEnvoi(envoi) {
    cleEnMemoire = envoi;
    try {
      await coffre.ecrire(CLE, JSON.stringify(envoi));
      ecritureRatee = false;
    } catch {
      ecritureRatee = true; // la clé reste en mémoire le temps de la visite
    }
  }

  return {
    /** La clé en cours : la même tant qu'aucun 201 n'est arrivé. */
    async envoi() {
      // Relue à chaque fois : un autre onglet a pu envoyer sa commande et changer de clé.
      // La mémoire ne sert que si l'appareil ne garde rien.
      const gardee = ecritureRatee ? null : await lireJson(CLE);
      if (gardee?.cle) cleEnMemoire = gardee;
      if (!cleEnMemoire?.cle) await ecrireEnvoi({ cle: alea(), vendredi: null, enAttente: false });
      return cleEnMemoire;
    },
    ecrireEnvoi,
    async renouvelerEnvoi() {
      await ecrireEnvoi({ cle: alea(), vendredi: null, enAttente: false });
    },

    /** Rend false si l'appareil ne peut rien garder. */
    async garder(entree) {
      try {
        const ref = entree.commande.reference;
        const propre = { ...entree, commande: seulementLaCommande(entree.commande) };
        await coffre.ecrire(fiche(ref), JSON.stringify(propre));
        const liste = await references();
        if (!liste.includes(ref)) await coffre.ecrire(LISTE, JSON.stringify([...liste, ref]));
        return true;
      } catch {
        return false;
      }
    },
    async entrees() {
      const lues = await Promise.all((await references()).map((r) => lireJson(fiche(r))));
      return lues.filter((e) => e?.commande && e.secret).sort((a, b) => a.commande.vendredi.localeCompare(b.commande.vendredi));
    },
    async retirer(reference) {
      try {
        await coffre.ecrire(LISTE, JSON.stringify((await references()).filter((r) => r !== reference)));
        await coffre.effacer(fiche(reference));
      } catch { /* sera retentée à la prochaine ouverture */ }
    },
  };
}

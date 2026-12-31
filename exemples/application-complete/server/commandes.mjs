// Les opérations sur les commandes. L'horloge est toujours fournie par l'appelant.
import { createHash, createHmac, randomBytes, timingSafeEqual } from 'node:crypto';
import { transaction } from './base.mjs';
import { Refus, introuvable } from './erreurs.mjs';
import {
  CAPACITE, LIEUX, MAX_PAR_COMMANDE, PRIX_CENTIMES, total,
  normaliserPrenom, normaliserTelephone, telephoneAffiche,
} from './regles.mjs';
import {
  ajouterJours, dateEnFrancais, heureDeParis, limiteAtteinte, limiteUTC, vendrediDeLaListe, vendrediOuvert,
} from './temps.mjs';

const sha256 = (texte) => createHash('sha256').update(texte).digest('hex');
const FORMAT_CLE = /^[A-Za-z0-9_-]{32,64}$/;
const PAR_PRENOM = new Intl.Collator('fr', { sensitivity: 'base' });

export function creerCommandes(db, maintenant) {
  const cleSecrets = db.prepare("SELECT valeur FROM reglages WHERE nom = 'cle_secrets'").get().valeur;
  // Dérivé de la clé d'envoi : un envoi répété retrouve le même secret sans qu'il soit stocké.
  const secretDe = (cle) => createHmac('sha256', cleSecrets).update(cle).digest('base64url');

  const q = {
    parCle: db.prepare('SELECT * FROM commandes WHERE cle_hash = ?'),
    parReference: db.prepare('SELECT * FROM commandes WHERE reference = ?'),
    pris: db.prepare("SELECT COALESCE(SUM(petit + grand), 0) AS n FROM commandes WHERE vendredi = ? AND etat = 'active'"),
    prisParNumero: db.prepare("SELECT COALESCE(SUM(petit + grand), 0) AS n FROM commandes WHERE vendredi = ? AND telephone = ? AND etat = 'active'"),
    inserer: db.prepare(`INSERT INTO commandes (reference, cle_hash, secret_hash, vendredi, petit, grand, lieu, prenom, telephone)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`),
    annuler: db.prepare(`UPDATE commandes SET etat = 'annulee', annulee_par = ?, prenom = NULL, telephone = NULL
      WHERE reference = ? AND etat = 'active'`),
    liste: db.prepare("SELECT * FROM commandes WHERE vendredi = ? AND etat = 'active' ORDER BY id"),
    purger: db.prepare('UPDATE commandes SET prenom = NULL, telephone = NULL WHERE vendredi < ? AND (prenom IS NOT NULL OR telephone IS NOT NULL)'),
  };

  // Réécrit le fichier pour qu'aucune copie d'une valeur effacée n'y reste.
  function compacter() {
    try {
      db.exec('VACUUM');
    } catch (e) {
      console.error('Compactage de la base remis à plus tard :', e.message);
    }
  }

  const publique = (c) => ({
    reference: c.reference,
    vendredi: c.vendredi,
    petit: c.petit,
    grand: c.grand,
    totalCentimes: total(c.petit, c.grand),
    lieu: c.lieu,
    etat: c.etat,
    annuleePar: c.annulee_par,
    limiteAnnulation: limiteUTC(c.vendredi),
    annulable: c.etat === 'active' && !limiteAtteinte(c.vendredi, maintenant()),
  });

  function semaine() {
    const instant = maintenant();
    const vendredi = vendrediOuvert(instant);
    const restants = Math.max(0, CAPACITE - q.pris.get(vendredi).n);
    return {
      vendredi,
      limite: limiteUTC(vendredi),
      vendrediSuivant: ajouterJours(vendredi, 7),
      capacite: CAPACITE,
      restants,
      complet: restants === 0,
      maxParCommande: MAX_PAR_COMMANDE,
      devise: 'EUR',
      prixCentimes: PRIX_CENTIMES,
      lieux: LIEUX,
      maintenant: instant.toISOString(),
    };
  }

  /** Envoi déjà connu : la commande existante, avant tout autre contrôle (R7). */
  function dejaEnvoyee(cle) {
    if (typeof cle !== 'string' || !FORMAT_CLE.test(cle)) return null;
    const c = q.parCle.get(sha256(cle));
    return c ? { commande: publique(c), secret: secretDe(cle) } : null;
  }

  function valider(corps) {
    const invalide = (champ, message) => { throw new Refus(422, 'SAISIE_INVALIDE', message, { champ }); };
    const { cle, vendredi, petit, grand, lieu } = corps;
    if (typeof cle !== 'string' || !FORMAT_CLE.test(cle)) invalide('cle', "Clé d'envoi absente ou mal formée.");
    if (typeof vendredi !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(vendredi)) invalide('vendredi', 'Date de retrait absente ou mal formée.');
    for (const [champ, n] of [['petit', petit], ['grand', grand]]) {
      if (!Number.isInteger(n) || n < 0) invalide(champ, 'La quantité doit être un nombre entier, zéro ou plus.');
    }
    if (petit + grand < 1) invalide('petit', 'Choisissez au moins un panier.');
    if (petit + grand > MAX_PAR_COMMANDE) invalide('petit', `${MAX_PAR_COMMANDE} paniers au plus par numéro et par vendredi.`);
    if (!LIEUX.some((l) => l.id === lieu)) invalide('lieu', 'Choisissez un lieu de retrait.');
    const prenom = normaliserPrenom(corps.prenom);
    if (!prenom) invalide('prenom', 'Indiquez votre prénom (40 caractères au plus).');
    const telephone = normaliserTelephone(corps.telephone);
    if (!telephone) invalide('telephone', 'Ce numéro semble incomplet. Exemple : 06 00 00 00 00.');
    return { cle, vendredi, petit, grand, lieu, prenom, telephone };
  }

  /** `avantEcriture(n)` est appelé quand tout est accepté ; s'il lève, rien n'est enregistré. */
  function creer(corps, avantEcriture = () => {}) {
    const s = valider(corps);
    return transaction(db, () => {
      const connue = dejaEnvoyee(s.cle);
      if (connue) return connue;
      const ouvert = vendrediOuvert(maintenant()); // lu sous le verrou : c'est l'heure de l'écriture
      if (s.vendredi !== ouvert) {
        const debut = s.vendredi < ouvert ? 'La limite de mercredi 20 h est passée.' : 'La date de retrait a changé.';
        throw new Refus(409, 'DATE_DEPASSEE',
          `${debut} Votre commande serait pour le ${dateEnFrancais(ouvert)}. Rien n'est encore enregistré.`,
          { vendredi: ouvert });
      }
      const demande = s.petit + s.grand;
      const restants = Math.max(0, CAPACITE - q.pris.get(ouvert).n);
      if (restants === 0) {
        throw new Refus(409, 'COMPLET', `Complet pour ${dateEnFrancais(ouvert)}.`, { vendredi: ouvert, restants });
      }
      if (demande > restants) {
        throw new Refus(409, 'PAS_ASSEZ',
          `Il reste ${restants} panier${restants > 1 ? 's' : ''}. Réduisez la quantité : rien n'a été enregistré.`,
          { vendredi: ouvert, restants });
      }
      if (q.prisParNumero.get(ouvert, s.telephone).n + demande > MAX_PAR_COMMANDE) {
        throw new Refus(409, 'LIMITE_PAR_NUMERO', `${MAX_PAR_COMMANDE} paniers au plus par numéro et par vendredi.`);
      }
      avantEcriture(demande);
      const reference = randomBytes(12).toString('base64url');
      const secret = secretDe(s.cle);
      q.inserer.run(reference, sha256(s.cle), sha256(secret), ouvert, s.petit, s.grand, s.lieu, s.prenom, s.telephone);
      return { commande: publique(q.parReference.get(reference)), secret };
    });
  }

  // Référence inconnue ou secret faux : même réponse.
  function duClient(reference, secret) {
    const c = q.parReference.get(reference);
    const attendu = Buffer.from(c?.secret_hash ?? sha256(''), 'hex');
    const bon = timingSafeEqual(attendu, Buffer.from(sha256(secret), 'hex'));
    if (!c || !bon) throw introuvable();
    return c;
  }

  const consulter = (reference, secret) => publique(duClient(reference, secret));

  function annulerParClient(reference, secret) {
    let efface = false;
    const resultat = transaction(db, () => {
      const c = duClient(reference, secret);
      if (c.etat === 'annulee') return publique(c);
      if (limiteAtteinte(c.vendredi, maintenant())) {
        throw new Refus(409, 'TROP_TARD', "La limite du mercredi 20 h est passée : l'annulation n'est plus possible ici.");
      }
      q.annuler.run('client', reference);
      efface = true;
      return publique(q.parReference.get(reference));
    });
    if (efface) compacter();
    return resultat;
  }

  function annulerParMaraichere(reference) {
    const efface = q.annuler.run('maraichere', reference).changes > 0;
    const c = q.parReference.get(reference);
    if (!c) throw introuvable();
    if (efface) compacter();
    return publique(c);
  }

  function listeDeGestion() {
    const instant = maintenant();
    const vendredi = vendrediDeLaListe(instant);
    const lignes = q.liste.all(vendredi);
    const lieux = LIEUX.map((lieu) => {
      const siennes = lignes.filter((c) => c.lieu === lieu.id)
        .sort((a, b) => PAR_PRENOM.compare(a.prenom ?? '', b.prenom ?? '') || a.id - b.id);
      const petit = siennes.reduce((n, c) => n + c.petit, 0);
      const grand = siennes.reduce((n, c) => n + c.grand, 0);
      return {
        ...lieu,
        petit,
        grand,
        totalCentimes: total(petit, grand),
        commandes: siennes.map((c) => ({
          reference: c.reference,
          prenom: c.prenom,
          telephone: c.telephone,
          telephoneAffiche: telephoneAffiche(c.telephone),
          petit: c.petit,
          grand: c.grand,
          totalCentimes: total(c.petit, c.grand),
        })),
      };
    });
    const suivant = ajouterJours(vendredi, 7);
    return {
      vendredi,
      ouverte: !limiteAtteinte(vendredi, instant),
      limite: limiteUTC(vendredi),
      capacite: CAPACITE,
      petit: lieux.reduce((n, l) => n + l.petit, 0),
      grand: lieux.reduce((n, l) => n + l.grand, 0),
      total: q.pris.get(vendredi).n,
      lieux,
      suivant: { vendredi: suivant, total: q.pris.get(suivant).n },
    };
  }

  /** Efface prénoms et téléphones des retraits passés (R11). Rend le nombre de lignes. */
  function purger() {
    const n = Number(q.purger.run(heureDeParis(maintenant()).date).changes);
    if (n > 0) compacter();
    return n;
  }

  return { semaine, dejaEnvoyee, creer, consulter, annulerParClient, annulerParMaraichere, listeDeGestion, purger };
}

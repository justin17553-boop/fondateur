// Outils communs des tests : un vrai serveur sur un port libre, une base neuve, une horloge réglable.
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomUUID } from 'node:crypto';
import { lireConfig } from '../config.mjs';
import { creerServeur } from '../serveur.mjs';

export const MDP = 'mot-de-passe-d-essai';

/** Heure de Paris d'hiver par défaut : préciser +02:00 en été. */
export const paris = (s, decalage = '+01:00') => new Date(`${s}${decalage}`);

export async function lancer(t, { heure = paris('2027-01-04T10:00:00'), env = {}, racine } = {}) {
  const dossier = mkdtempSync(join(tmpdir(), 'lysande-test-'));
  const projet = racine ?? join(dossier, 'projet');
  mkdirSync(projet, { recursive: true });
  const config = lireConfig({
    DB_PATH: join(dossier, 'base.db'), MOT_DE_PASSE_GESTION: MDP, LIMITE_COMMANDES_PAR_HEURE: '1000', LIMITE_PANIERS_PAR_ADRESSE: '1000', ...env,
  }, projet);
  const horloge = { instant: heure };
  const app = creerServeur(config, { maintenant: () => horloge.instant });
  await new Promise((ok) => app.serveur.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${app.serveur.address().port}`;
  t.after(async () => {
    app.serveur.closeAllConnections();
    await new Promise((ok) => app.serveur.close(ok));
    rmSync(dossier, { recursive: true, force: true });
  });

  async function appel(methode, chemin, { corps, entetes = {}, brut } = {}) {
    const r = await fetch(url + chemin, {
      method: methode,
      redirect: 'manual',
      headers: { ...((corps || brut) && { 'content-type': 'application/json' }), ...entetes },
      body: brut ?? (corps && JSON.stringify(corps)),
    });
    const texte = await r.text();
    const json = texte && r.headers.get('content-type')?.startsWith('application/json') ? JSON.parse(texte) : undefined;
    return { statut: r.status, entetes: r.headers, texte, json };
  }

  let numero = 0;
  const demande = (surcharge = {}) => ({
    cle: randomUUID(), vendredi: '2027-01-08', petit: 0, grand: 1, lieu: 'ferme',
    prenom: 'Camille', telephone: `06 00 00 ${String(Math.floor(++numero / 100)).padStart(2, '0')} ${String(numero % 100).padStart(2, '0')}`,
    ...surcharge,
  });
  const commander = (surcharge) => appel('POST', '/api/commandes', { corps: demande(surcharge) });
  const auth = (secret) => ({ authorization: `Bearer ${secret}` });
  const annuler = (r) => appel('POST', `/api/commandes/${r.json.commande.reference}/annulation`, { entetes: auth(r.json.secret) });
  async function connecter() {
    const r = await appel('POST', '/api/gestion/session', { corps: { motDePasse: MDP } });
    return { cookie: r.entetes.get('set-cookie').split(';')[0] };
  }
  /** Remplit un vendredi : n paniers, 4 par commande au plus. */
  async function remplir(n, surcharge = {}) {
    for (let reste = n; reste > 0; reste -= 4) await commander({ grand: Math.min(4, reste), ...surcharge });
  }
  return { url, dossier, config, horloge, appel, demande, commander, annuler, auth, connecter, remplir, ...app };
}

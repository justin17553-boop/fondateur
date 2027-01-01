// Serveur réel sur un port libre, base et dossiers temporaires, horloge réglable. Données fictives.
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomUUID } from 'node:crypto';
import { creerServeur } from '../app.js';
import { ouvrirBase } from '../base.js';

export const MOT_DE_PASSE = 'essai-fictif-' + randomUUID();

export async function demarrer(t, { maintenant = '2027-01-04T10:00:00+01:00', ...options } = {}) {
  const dossier = mkdtempSync(join(tmpdir(), 'paniers-'));
  const site = join(dossier, 'site');
  const application = join(dossier, 'dist');
  mkdirSync(site);
  mkdirSync(join(application, '_expo'), { recursive: true });
  writeFileSync(join(site, 'index.html'), '<p>accueil-temoin</p>');
  writeFileSync(join(site, 'gestion.html'), '<p>gestion-temoin</p>');
  writeFileSync(join(site, 'confidentialite.html'), '<p>confidentialite-temoin</p>');
  writeFileSync(join(application, 'index.html'), '<style>a{}</style><script>var x=1;</script><p>application-temoin</p>');
  writeFileSync(join(application, '_expo', 'a.js'), '//js');
  writeFileSync(join(dossier, 'secret.txt'), 'SECRET-HORS-DOSSIER');

  const chemin = join(dossier, 'base.sqlite');
  const db = ouvrirBase(chemin);
  const etat = { maintenant: new Date(maintenant), journal: [] };
  const serveur = creerServeur({
    db, motDePasse: MOT_DE_PASSE, site, application,
    horloge: () => etat.maintenant,
    journal: (l) => etat.journal.push(l),
    ...options,
  });
  await new Promise((ok) => serveur.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${serveur.address().port}`;
  t.after(() => {
    serveur.closeAllConnections();
    serveur.close();
    db.close();
    rmSync(dossier, { recursive: true, force: true });
  });

  async function appel(methode, route, { corps, jeton, brut, entetes = {} } = {}) {
    const reponse = await fetch(url + route, {
      method: methode,
      redirect: 'manual',
      headers: {
        ...((corps || brut !== undefined) && { 'content-type': 'application/json' }),
        ...(jeton && { authorization: `Bearer ${jeton}` }),
        ...entetes,
      },
      body: brut ?? (corps && JSON.stringify(corps)),
    });
    const texte = await reponse.text();
    let json;
    try { json = JSON.parse(texte); } catch { /* fichier */ }
    return { statut: reponse.status, entetes: reponse.headers, texte, json };
  }

  let numero = 0; // un téléphone différent par commande, sauf demande contraire
  const commande = (plus = {}) => ({
    prenom: 'Camille', telephone: `06 00 00 ${String(++numero).padStart(4, '0')}`, petits: 1, grands: 0, lieu: 'ferme',
    vendredi: '2027-01-08', cle: randomUUID(), ...plus,
  });
  const commander = (plus) => appel('POST', '/api/commandes', { corps: commande(plus) });
  const total = (vendredi = '2027-01-08') => db.prepare(
    "select coalesce(sum(petits+grands),0) as n from commandes where vendredi=? and statut='confirmee'").get(vendredi).n;
  const gestion = async () => (await appel('POST', '/api/gestion/session', { corps: { motDePasse: MOT_DE_PASSE } })).json.jeton;

  return { url, db, chemin, dossier, etat, appel, commande, commander, total, gestion };
}

// La logique de l'application branchée sur le vrai serveur : commander, voir en gestion, annuler.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { creerApi } from '../src/logique/api.mjs';
import { creerMagasin } from '../src/logique/magasin.mjs';
import { actualiser, annuler, commander } from '../src/logique/parcours.mjs';
import { lancer, paris } from '../../server/test/aide.mjs';

function coffreNeuf() {
  const contenu = new Map();
  return { lire: async (n) => contenu.get(n) ?? null, ecrire: async (n, v) => { contenu.set(n, v); }, effacer: async (n) => { contenu.delete(n); } };
}

/** Un appareil : la vraie API, la vraie mémoire ; `perdre` coupe la réponse après que le serveur a reçu. */
function appareil(s, coffre = coffreNeuf()) {
  const reseau = { perdre: false };
  const api = creerApi({
    base: s.url,
    fetch: async (url, options) => {
      const r = await fetch(url, options);
      if (reseau.perdre && options.method === 'POST') throw new Error('réponse perdue');
      return r;
    },
  });
  const magasin = creerMagasin(coffre, randomUUID);
  const envoyer = async (saisie) => commander({ api, magasin }, {
    saisie: { petit: 0, grand: 1, lieu: 'ferme', prenom: 'Zoelie', telephone: '06 00 00 00 01', ...saisie },
    semaine: (await api.semaine()).donnees,
  });
  return { api, magasin, coffre, reseau, envoyer };
}

const enBase = (s) => s.db.prepare('SELECT vendredi, petit, grand, lieu, etat, annulee_par FROM commandes ORDER BY id').all().map((l) => ({ ...l }));

async function gestion(s) {
  const entetes = await s.connecter();
  return {
    liste: async () => (await s.appel('GET', '/api/gestion/semaine', { entetes })).json,
    annuler: (reference) => s.appel('POST', `/api/gestion/commandes/${reference}/annulation`, { entetes }),
  };
}

test('parcours : commander, voir dans la liste de la maraîchère, annuler de chaque côté', async (t) => {
  const s = await lancer(t);
  const a = appareil(s);
  const premiere = await a.envoyer({ petit: 1, grand: 1, lieu: 'cafe' });
  assert.equal(premiere.issue, 'confirmee');
  assert.equal(premiere.entree.commande.totalCentimes, 3600);

  const g = await gestion(s);
  let liste = await g.liste();
  assert.equal(liste.total, 2);
  assert.deepEqual(liste.lieux[1].commandes.map((c) => [c.prenom, c.telephoneAffiche, c.totalCentimes]), [['Zoelie', '06 00 00 00 01', 3600]]);

  assert.equal((await annuler(a, premiere.entree)).issue, 'annulee');
  assert.equal((await g.liste()).total, 0);
  assert.equal((await a.api.semaine()).donnees.restants, 40);

  const seconde = await a.envoyer({ grand: 2 });
  liste = await g.liste();
  assert.equal((await g.annuler(liste.lieux[0].commandes[0].reference)).statut, 200);
  const { cartes } = await actualiser(a, Date.parse('2027-01-04T10:00:00Z'));
  const vue = cartes.find((c) => c.commande.reference === seconde.entree.commande.reference);
  assert.equal(vue.commande.annuleePar, 'maraichere');
});

test('panne : réponse perdue puis nouvel essai, une seule commande', async (t) => {
  const s = await lancer(t);
  const a = appareil(s);
  a.reseau.perdre = true;
  assert.equal((await a.envoyer()).issue, 'sans_reponse');
  a.reseau.perdre = false;
  assert.equal((await a.envoyer()).issue, 'confirmee');
  assert.equal(enBase(s).length, 1);
});

test('limite : envoyé après mercredi 20 h, rien n\'est enregistré avant un second geste', async (t) => {
  const s = await lancer(t, { heure: paris('2027-01-06T19:58:00') });
  const a = appareil(s);
  const vue = (await a.api.semaine()).donnees;
  s.horloge.instant = paris('2027-01-06T20:00:00');
  const r = await commander(a, { saisie: { petit: 0, grand: 1, lieu: 'ferme', prenom: 'Zoelie', telephone: '0600000001' }, semaine: vue });
  assert.equal(r.issue, 'date');
  assert.equal(enBase(s).length, 0);
  assert.equal((await a.envoyer()).entree.commande.vendredi, '2027-01-15');
});

test('envois simultanés d\'un même numéro : 4 paniers au plus', async (t) => {
  const s = await lancer(t);
  const issues = await Promise.all(Array.from({ length: 10 }, (_, i) => s.commander({ grand: (i % 3) + 1, telephone: '06 00 00 00 07' })));
  const pris = enBase(s).reduce((n, l) => n + l.petit + l.grand, 0);
  assert.ok(pris >= 2 && pris <= 4, `${pris} paniers pris`);
  assert.ok(issues.every((r) => r.statut === 201 || r.json.erreur.code === 'LIMITE_PAR_NUMERO'));
});

test('nouvelle commande une semaine après une réponse perdue : pas de « c\'est noté » pour l\'ancienne', async (t) => {
  const s = await lancer(t, { heure: paris('2027-01-05T10:00:00') });
  const a = appareil(s);
  a.reseau.perdre = true;
  await a.envoyer({ grand: 1 }); // enregistrée pour le 8, l'appareil ne le sait pas
  a.reseau.perdre = false;
  s.horloge.instant = paris('2027-01-11T10:00:00');
  const r = await a.envoyer({ petit: 2, grand: 0 });
  const commandee = enBase(s).some((l) => l.vendredi === '2027-01-15' && l.petit === 2);
  assert.ok(commandee || r.issue !== 'confirmee',
    `confirmation du ${r.entree?.commande.vendredi} affichée, rien d'enregistré pour le 2027-01-15`);
});

test('deux onglets : la commande du second est enregistrée, pas remplacée par celle du premier', async (t) => {
  const s = await lancer(t);
  const coffre = coffreNeuf();
  const premier = appareil(s, coffre);
  const second = appareil(s, coffre);
  await premier.magasin.envoi(); // chaque onglet lit la clé à l'ouverture
  await second.magasin.envoi();
  await premier.envoyer({ grand: 1 });
  await second.envoyer({ petit: 2, grand: 0, lieu: 'cafe', telephone: '06 00 00 00 09' });
  assert.deepEqual(enBase(s).map((l) => [l.petit, l.grand, l.lieu]), [[0, 1, 'ferme'], [2, 0, 'cafe']]);
});

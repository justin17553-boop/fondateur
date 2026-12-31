import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as f from '../src/logique/format.mjs';
import { erreursDe, etatQuantites, telephoneValide, totalCentimes } from '../src/logique/saisie.mjs';
import { creerApi } from '../src/logique/api.mjs';
import { creerMagasin, perimee } from '../src/logique/magasin.mjs';
import { actualiser, annuler, commander, messageRefus } from '../src/logique/parcours.mjs';
import { instantRappel, rappelPossible } from '../src/logique/rappel.mjs';
import { BOUTON_COMMANDER } from '../src/logique/textes.mjs';
import { normaliserTelephone } from '../../server/regles.mjs';

const net = (t) => t.replaceAll('\u00a0', ' ');

test('dates de retrait lues sans décalage de fuseau', () => {
  assert.equal(net(f.dateLongue('2027-01-08')), 'vendredi 8 janvier');
  assert.equal(net(f.jourMois('2027-01-01')), '1er janvier');
  assert.equal(f.jourSeul('2027-01-15'), '15');
});

test('la limite du serveur est dite à l’heure de Paris, été comme hiver (R2)', () => {
  for (const [utc, jour] of [['2027-03-24T19:00:00.000Z', 24], ['2027-03-31T18:00:00.000Z', 31], ['2027-10-27T18:00:00.000Z', 27], ['2027-11-03T19:00:00.000Z', 3]]) {
    const l = f.limite(utc);
    assert.equal(net(l.heure), '20 h', utc);
    assert.equal(l.court, `mercredi ${jour}`, utc);
  }
});

test('rappel le vendredi à 14 h de Paris, absent ensuite', () => {
  assert.equal(new Date(instantRappel('2027-01-08')).toISOString(), '2027-01-08T13:00:00.000Z');
  assert.equal(new Date(instantRappel('2027-07-02')).toISOString(), '2027-07-02T12:00:00.000Z');
  assert.equal(rappelPossible('2027-01-08', Date.parse('2027-01-08T12:59:00Z')), true);
  assert.equal(rappelPossible('2027-01-08', Date.parse('2027-01-08T13:00:00Z')), false);
});

test('montants, paniers et horaires', () => {
  assert.equal(net(f.euros(5800)), '58 €');
  assert.equal(net(f.euros(1450)), '14,50 €');
  assert.equal(net(f.paniers(1, 2)), '1 petit panier et 2 grands paniers');
  assert.equal(net(f.paniers(0, 1)), '1 grand panier');
  assert.equal(net(f.lieuEtHoraires({ id: 'cafe', debut: '17:00', fin: '20:00' })), 'au café Le Zinc Vert de 17 h à 20 h');
});

test('quantités : 4 au plus, et pas plus que le nombre libre', () => {
  const s = (restants) => ({ restants, maxParCommande: 4 });
  assert.equal(etatQuantites(3, s(40)).ajout, true);
  assert.equal(etatQuantites(4, s(40)).raison, '4 paniers au plus par numéro et par vendredi.');
  assert.equal(net(etatQuantites(2, s(2)).raison), 'Il reste 2 paniers.');
  assert.equal(net(etatQuantites(3, s(1)).raison), 'Il reste 1 panier.');
  // Envoi resté sans réponse : la quantité doit pouvoir être ressaisie, même semaine pleine.
  assert.equal(etatQuantites(0, s(0), true).ajout, true);
  assert.equal(totalCentimes({ petit: 1, grand: 2 }, { petit: 1400, grand: 2200 }), 5800);
});

test('saisie : ordre des erreurs, et numéro jugé comme par le serveur', () => {
  assert.deepEqual(Object.keys(erreursDe({ petit: 0, grand: 0, lieu: null, prenom: '  ', telephone: '06' })), ['paniers', 'lieu', 'prenom', 'telephone']);
  assert.deepEqual(erreursDe({ petit: 1, grand: 0, lieu: 'ferme', prenom: 'Camille', telephone: '06 00 00 00 00' }), {});
  for (const n of ['06 00 00 00 00', '06.00.00.00.00', '+33 6 00 00 00 00', '+33 (0)6 00 00 00 00', '+32470000000', '00 33 6 00 00 00 00', '0600', '+330000', '6000000000', '']) {
    assert.equal(telephoneValide(n), normaliserTelephone(n) !== null, n);
  }
});

test('libellé juridique du bouton', () => assert.equal(BOUTON_COMMANDER, 'Commander avec obligation de paiement'));

test('API : refus, erreur du serveur et coupure sont distingués', async () => {
  const avec = (statut, corps) => creerApi({ fetch: async () => ({ ok: statut < 300, status: statut, json: async () => corps }) });
  const refus = await avec(409, { erreur: { code: 'PAS_ASSEZ', restants: 2 } }).commander({});
  assert.equal(refus.code, 'PAS_ASSEZ');
  assert.equal(net(messageRefus(refus)), 'Il reste 2 paniers. Réduisez la quantité : rien n’a été enregistré.');
  assert.equal((await avec(500, { erreur: { code: 'ERREUR_INTERNE' } }).commander({})).sansReponse, true);
  assert.equal((await avec(200, {}).semaine()).sansReponse, true);
  assert.equal((await creerApi({ fetch: async () => { throw new Error('coupure'); } }).semaine()).sansReponse, true);
  const lent = creerApi({ delaiMs: 5, fetch: (u, { signal }) => new Promise((_, non) => signal.addEventListener('abort', () => non(new Error('délai')))) });
  assert.equal((await lent.semaine()).sansReponse, true);
});

// Un coffre en mémoire et un faux serveur qui suit la règle de la clé d'envoi.
function banc() {
  const contenu = new Map();
  const coffre = { lire: async (n) => contenu.get(n) ?? null, ecrire: async (n, v) => { contenu.set(n, v); }, effacer: async (n) => { contenu.delete(n); } };
  let tirage = 0;
  const magasin = creerMagasin(coffre, () => `cle-${++tirage}`);
  const commande = { reference: 'REF1', vendredi: '2027-01-08', petit: 0, grand: 1, totalCentimes: 2200, lieu: 'ferme', etat: 'active', annuleePar: null, limiteAnnulation: '2027-01-06T19:00:00.000Z', annulable: true };
  const semaine = { vendredi: '2027-01-08', restants: 40, maxParCommande: 4, lieux: [{ id: 'ferme', nom: 'À la ferme', debut: '16:00', fin: '19:00' }] };
  const saisie = { petit: 0, grand: 1, lieu: 'ferme', prenom: 'Prénomsecret', telephone: '06 00 00 00 00' };
  return { contenu, magasin, commande, semaine, saisie };
}

test('plafond par connexion : le message dit d’appeler, sans annoncer de durée', () => {
  const m = net(messageRefus({ code: 'TROP_DE_PANIERS' }));
  assert.match(m, /rien n’a été enregistré\. Pour commander, appelez la maraîchère : \[à compléter : numéro\]\./);
  assert.doesNotMatch(m, /24|heure|Réessayez/);
});

test('une coupure garde la clé ; seul un 201 la change', async () => {
  const { magasin, commande, semaine, saisie } = banc();
  const cles = [];
  let coupe = true;
  const api = { commander: async (c) => { cles.push(c.cle); return coupe ? { ok: false, sansReponse: true } : { ok: true, donnees: { commande, secret: 's3' } }; } };
  assert.equal((await commander({ api, magasin }, { saisie, semaine })).issue, 'sans_reponse');
  assert.equal((await magasin.envoi()).enAttente, true);
  coupe = false;
  assert.equal((await commander({ api, magasin }, { saisie, semaine })).issue, 'confirmee');
  assert.deepEqual(cles, ['cle-1', 'cle-1']);
  assert.notEqual((await magasin.envoi()).cle, 'cle-1');
});

test('un refus garde la clé et ne laisse rien en attente', async () => {
  const { magasin, semaine, saisie } = banc();
  const api = { commander: async () => ({ ok: false, code: 'DATE_DEPASSEE' }) };
  assert.equal((await commander({ api, magasin }, { saisie, semaine })).issue, 'date');
  assert.deepEqual(await magasin.envoi(), { cle: 'cle-1', vendredi: null, enAttente: false });
});

test('une clé en attente depuis plus d’une semaine est abandonnée', async () => {
  const { magasin, semaine, saisie } = banc();
  await magasin.ecrireEnvoi({ cle: 'vieille', vendredi: '2026-12-18', enAttente: true });
  let vue;
  await commander({ api: { commander: async (c) => { vue = c.cle; return { ok: false, sansReponse: true }; } }, magasin }, { saisie, semaine });
  assert.notEqual(vue, 'vieille');
});

test('l’appareil ne garde ni prénom ni téléphone', async () => {
  const { contenu, magasin, commande, semaine, saisie } = banc();
  const api = { commander: async () => ({ ok: true, donnees: { commande: { ...commande, prenom: saisie.prenom }, secret: 's3' } }) };
  await commander({ api, magasin }, { saisie, semaine });
  const tout = [...contenu.values()].join();
  assert.ok(tout.includes('s3'));
  assert.ok(!tout.includes('Prénomsecret') && !tout.includes('06 00'));
});

test('appareil qui ne peut rien garder : la confirmation le dit', async () => {
  const { commande, semaine, saisie } = banc();
  const refuse = async () => { throw new Error('plein'); };
  const magasin = creerMagasin({ lire: refuse, ecrire: refuse, effacer: refuse }, () => 'k');
  const r = await commander({ api: { commander: async () => ({ ok: true, donnees: { commande, secret: 's' } }) }, magasin }, { saisie, semaine });
  assert.equal(r.issue, 'confirmee');
  assert.equal(r.gardee, false);
});

test('actualiser : hors réseau, annulation par la maraîchère, péremption', async () => {
  const { magasin, commande } = banc();
  await magasin.garder({ secret: 's', commande, rappel: 'n1' });
  const lundi = Date.parse('2027-01-04T10:00:00Z');
  let r = await actualiser({ api: { consulter: async () => ({ ok: false, sansReponse: true }) }, magasin }, lundi);
  assert.equal(r.cartes[0].aJour, false);
  r = await actualiser({ api: { consulter: async () => ({ ok: true, donnees: { commande: { ...commande, etat: 'annulee', annuleePar: 'maraichere' } } }) }, magasin }, lundi);
  assert.deepEqual(r.rappelsADefaire, ['n1']);
  assert.equal(r.cartes[0].commande.annuleePar, 'maraichere');
  assert.equal(perimee('2027-01-08', Date.parse('2027-01-09T22:59:00Z')), false);
  assert.equal(perimee('2027-01-08', Date.parse('2027-01-09T23:00:00Z')), true);
  r = await actualiser({ api: {}, magasin }, Date.parse('2027-01-10T10:00:00Z'));
  assert.deepEqual(r.cartes, []);
  assert.deepEqual(await magasin.entrees(), []);
});

test('annuler : réussite, trop tard, sans réponse', async () => {
  const { magasin, commande } = banc();
  const entree = { secret: 's', commande, rappel: 'n1' };
  const avec = (reponse) => annuler({ api: { annuler: async () => reponse }, magasin }, entree);
  const ok = await avec({ ok: true, donnees: { commande: { ...commande, etat: 'annulee', annuleePar: 'client' } } });
  assert.equal(ok.rappelADefaire, 'n1');
  assert.equal((await avec({ ok: false, code: 'TROP_TARD' })).entree.commande.annulable, false);
  assert.equal((await avec({ ok: false, sansReponse: true })).issue, 'echec');
});

test('clé qui rend une autre commande : dite comme telle, puis le clic suivant commande la saisie', async () => {
  const { magasin, commande, semaine, saisie } = banc();
  const cles = [];
  const api = { commander: async (c) => {
    cles.push(c.cle);
    return { ok: true, donnees: { commande: cles.length === 1 ? commande : { ...commande, reference: 'REF2', petit: 2, grand: 0 }, secret: 's' } };
  } };
  const demande = { saisie: { ...saisie, petit: 2, grand: 0 }, semaine };
  const r = await commander({ api, magasin }, demande);
  assert.equal(r.issue, 'ancienne');
  assert.match(net(r.message), /précédent avait bien été enregistré : 1 grand panier, vendredi 8 janvier.*n’est pas commandé\.$/);
  assert.equal((await commander({ api, magasin }, demande)).issue, 'confirmee');
  assert.notEqual(cles[0], cles[1]);
  assert.equal((await magasin.entrees()).length, 2);
});

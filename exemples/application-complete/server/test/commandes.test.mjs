import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { join } from 'node:path';
import { lancer, paris } from './aide.mjs';

test('C1 : voir la semaine, commander, relire, annuler', async (t) => {
  const s = await lancer(t);
  const semaine = (await s.appel('GET', '/api/semaine')).json;
  assert.equal(semaine.vendredi, '2027-01-08');
  assert.equal(semaine.limite, '2027-01-06T19:00:00.000Z');
  assert.equal(semaine.restants, 40);
  const r = await s.commander({ petit: 1, grand: 1, lieu: 'cafe' });
  assert.equal(r.statut, 201);
  assert.equal(r.json.commande.totalCentimes, 3600);
  assert.equal(r.json.commande.annulable, true);
  assert.equal((await s.appel('GET', '/api/semaine')).json.restants, 38);
  const chemin = `/api/commandes/${r.json.commande.reference}`;
  const relue = await s.appel('GET', chemin, { entetes: s.auth(r.json.secret) });
  assert.deepEqual(relue.json.commande, r.json.commande);
  const annulee = await s.annuler(r);
  assert.equal(annulee.json.commande.etat, 'annulee');
  assert.equal(annulee.json.commande.annuleePar, 'client');
  assert.equal((await s.annuler(r)).statut, 200);
  assert.equal((await s.appel('GET', '/api/semaine')).json.restants, 40);
});

test('R12 et C5 : sans le bon secret, rien ; aucune réponse publique ne porte prénom ni téléphone', async (t) => {
  const s = await lancer(t);
  const corps = s.demande({ prenom: 'Zoelie', telephone: '06 12 34 56 78' });
  const r = await s.appel('POST', '/api/commandes', { corps });
  const chemin = `/api/commandes/${r.json.commande.reference}`;
  const reponses = [
    r,
    await s.appel('POST', '/api/commandes', { corps }),
    await s.appel('GET', chemin, { entetes: s.auth(r.json.secret) }),
    await s.appel('GET', '/api/semaine'),
    await s.annuler(r),
  ];
  for (const x of reponses) assert.doesNotMatch(x.texte, /Zoelie|612345678|12 34 56/);
  const sans = await s.appel('GET', chemin);
  const faux = await s.appel('GET', chemin, { entetes: s.auth('x'.repeat(43)) });
  const inconnue = await s.appel('GET', '/api/commandes/AAAAAAAAAAAAAAAA', { entetes: s.auth(r.json.secret) });
  for (const x of [sans, faux, inconnue]) {
    assert.equal(x.statut, 404);
    assert.equal(x.texte, sans.texte);
  }
  assert.equal((await s.appel('POST', `${chemin}/annulation`)).statut, 404);
});

test('R3 : la date affichée n\'est plus la bonne : refus sans enregistrement', async (t) => {
  const s = await lancer(t, { heure: paris('2027-01-06T20:01:00') });
  const r = await s.commander({ vendredi: '2027-01-08' });
  assert.equal(r.statut, 409);
  assert.equal(r.json.erreur.code, 'DATE_DEPASSEE');
  assert.equal(r.json.erreur.vendredi, '2027-01-15');
  assert.match(r.json.erreur.message, /vendredi 15 janvier/);
  assert.equal(s.db.prepare('SELECT COUNT(*) AS n FROM commandes').get().n, 0);
  assert.equal((await s.commander({ vendredi: '2027-01-15' })).statut, 201);
  assert.equal((await s.commander({ vendredi: '2027-01-22' })).json.erreur.code, 'DATE_DEPASSEE');
});

test('R4 : une commande entre en entier ou pas du tout', async (t) => {
  const s = await lancer(t);
  await s.remplir(38);
  const trop = await s.commander({ grand: 3 });
  assert.equal(trop.statut, 409);
  assert.equal(trop.json.erreur.code, 'PAS_ASSEZ');
  assert.equal(trop.json.erreur.restants, 2);
  assert.equal((await s.commander({ grand: 1, petit: 1 })).statut, 201);
  const plein = await s.commander({ grand: 1 });
  assert.equal(plein.json.erreur.code, 'COMPLET');
  assert.equal((await s.appel('GET', '/api/semaine')).json.complet, true);
});

test('R6 : 4 paniers par numéro et par vendredi, quelle que soit l\'écriture du numéro', async (t) => {
  const s = await lancer(t);
  assert.equal((await s.commander({ grand: 3, telephone: '06 00 00 00 00' })).statut, 201);
  const deux = await s.commander({ grand: 2, telephone: '+33 6 00 00 00 00' });
  assert.equal(deux.json.erreur.code, 'LIMITE_PAR_NUMERO');
  assert.equal((await s.commander({ grand: 1, telephone: '+33 (0)6.00-00.00.00' })).statut, 201);
  assert.equal((await s.commander({ grand: 1, telephone: '0600000000' })).statut, 409);
});

test('R7 : un envoi répété crée une seule commande, même après la limite', async (t) => {
  const s = await lancer(t, { env: { LIMITE_COMMANDES_PAR_HEURE: '1' } });
  const corps = s.demande();
  const dix = await Promise.all(Array.from({ length: 10 }, () => s.appel('POST', '/api/commandes', { corps })));
  assert.deepEqual([...new Set(dix.map((r) => r.statut))], [201]);
  assert.equal(new Set(dix.map((r) => r.texte)).size, 1);
  s.horloge.instant = paris('2027-01-07T09:00:00');
  const tard = await s.appel('POST', '/api/commandes', { corps });
  assert.equal(tard.statut, 201);
  assert.equal(tard.json.commande.reference, dix[0].json.commande.reference);
  assert.equal(tard.json.secret, dix[0].json.secret);
  assert.equal(s.db.prepare('SELECT COUNT(*) AS n FROM commandes').get().n, 1);
});

test('R8 : annulation jusqu\'au mercredi 20 h, les places se libèrent', async (t) => {
  const s = await lancer(t, { heure: paris('2027-01-04T10:00:00') });
  const avant = await s.commander({ grand: 2 });
  const autre = await s.commander({ grand: 2 });
  s.horloge.instant = paris('2027-01-06T19:59:59');
  assert.equal((await s.annuler(avant)).statut, 200);
  s.horloge.instant = paris('2027-01-06T20:00:00');
  const tard = await s.annuler(autre);
  assert.equal(tard.statut, 409);
  assert.equal(tard.json.erreur.code, 'TROP_TARD');
  assert.equal((await s.annuler(avant)).statut, 200); // déjà annulée : rien ne change
  s.horloge.instant = paris('2027-01-06T20:05:00');
  const suivante = await s.commander({ vendredi: '2027-01-15' });
  s.horloge.instant = paris('2027-01-13T19:59:59');
  assert.equal((await s.annuler(suivante)).statut, 200);
});

const champs = (s) => s.db.prepare('SELECT prenom, telephone, vendredi, grand, lieu, etat FROM commandes ORDER BY id').all().map((l) => ({ ...l }));
const octets = (dossier) => readdirSync(dossier).filter((n) => n.startsWith('base.db'))
  .map((n) => readFileSync(join(dossier, n), 'latin1')).join('');

test('R9 : une annulation efface aussitôt prénom et téléphone, jusque dans le fichier', async (t) => {
  const s = await lancer(t);
  await s.remplir(20);
  const r = await s.commander({ prenom: 'Zoelie', telephone: '06 99 88 77 66' });
  await s.remplir(12);
  assert.match(octets(s.dossier), /Zoelie/);
  await s.annuler(r);
  assert.doesNotMatch(octets(s.dossier), /Zoelie|699887766/);
});

test('R11 : effacement le samedi 0 h, lignes anonymes gardées', async (t) => {
  const s = await lancer(t);
  const r = await s.commander({ prenom: 'Zoelie', telephone: '06 99 88 77 66', grand: 2 });
  s.horloge.instant = paris('2027-01-06T21:00:00');
  await s.commander({ vendredi: '2027-01-15', prenom: 'Basile' });
  s.horloge.instant = paris('2027-01-08T23:59:59');
  assert.equal(s.commandes.purger(), 0);
  s.horloge.instant = paris('2027-01-09T00:00:00');
  await s.appel('GET', '/api/semaine'); // l'effacement précède toute réponse
  const [vieille, suivante] = champs(s);
  assert.deepEqual(vieille, { prenom: null, telephone: null, vendredi: '2027-01-08', grand: 2, lieu: 'ferme', etat: 'active' });
  assert.equal(suivante.prenom, 'Basile');
  assert.doesNotMatch(octets(s.dossier), /Zoelie|699887766/);
  const relue = await s.appel('GET', `/api/commandes/${r.json.commande.reference}`, { entetes: s.auth(r.json.secret) });
  assert.equal(relue.statut, 200);
});

test('R11 : un serveur arrêté efface au redémarrage', async (t) => {
  const s = await lancer(t);
  await s.commander({ prenom: 'Zoelie' });
  const { creerServeur } = await import('../serveur.mjs');
  const second = creerServeur(s.config, { maintenant: () => paris('2027-01-11T09:00:00') });
  t.after(() => second.db.close());
  assert.equal(champs(s)[0].prenom, null);
});

test('C4 : seuls prénom et téléphone sont enregistrés comme données de la personne', async (t) => {
  const s = await lancer(t);
  await s.commander({ email: 'a@exemple.test', adresse: '1 rue Fictive' });
  const colonnes = s.db.prepare('PRAGMA table_info(commandes)').all().map((c) => c.name).sort();
  assert.deepEqual(colonnes, ['annulee_par', 'cle_hash', 'etat', 'grand', 'id', 'lieu', 'petit', 'prenom', 'reference', 'secret_hash', 'telephone', 'vendredi']);
  assert.doesNotMatch(octets(s.dossier), /exemple\.test|rue Fictive/);
});

test('saisies refusées : un code, un champ, rien d\'enregistré', async (t) => {
  const s = await lancer(t);
  const cas = [
    [{ cle: 'courte' }, 'cle'], [{ cle: undefined }, 'cle'], [{ vendredi: '8 janvier' }, 'vendredi'],
    [{ petit: -1 }, 'petit'], [{ grand: 1.5 }, 'grand'], [{ grand: '1' }, 'grand'], [{ grand: 0 }, 'petit'],
    [{ grand: 5 }, 'petit'], [{ lieu: 'marche' }, 'lieu'], [{ prenom: '   ' }, 'prenom'],
    [{ prenom: 'a'.repeat(41) }, 'prenom'], [{ prenom: 'a\nb' }, 'prenom'], [{ telephone: '06 00 00' }, 'telephone'],
    [{ telephone: '+33 6 00 00' }, 'telephone'], [{ telephone: 'appelez-moi' }, 'telephone'],
  ];
  for (const [surcharge, champ] of cas) {
    const r = await s.commander(surcharge);
    assert.equal(r.statut, 422, JSON.stringify(surcharge));
    assert.equal(r.json.erreur.champ, champ, JSON.stringify(surcharge));
  }
  assert.equal((await s.appel('POST', '/api/commandes', { brut: '{oups' })).statut, 400);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: '[1]' })).statut, 400);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: `{"a":"${'x'.repeat(5000)}"}` })).statut, 413);
  assert.equal((await s.appel('POST', '/api/commandes', { brut: '{}', entetes: { 'content-type': 'text/plain' } })).statut, 415);
  assert.equal((await s.appel('GET', '/api/rien')).statut, 404);
  const methode = await s.appel('DELETE', '/api/semaine');
  assert.equal(methode.statut, 405);
  assert.equal(methode.entetes.get('allow'), 'GET');
  assert.equal(s.db.prepare('SELECT COUNT(*) AS n FROM commandes').get().n, 0);
  assert.equal((await s.commander({ prenom: 'Éléonore-Zoé', telephone: '+44 20 7946 0000' })).statut, 201);
});

test('la base elle-même refuse le 41e panier et le 5e d\'un numéro', async (t) => {
  const s = await lancer(t);
  const inserer = (grand, tel) => s.db.prepare(`INSERT INTO commandes (reference, cle_hash, secret_hash, vendredi, petit, grand, lieu, telephone)
    VALUES (?, ?, 'x', '2027-01-08', 0, ?, 'ferme', ?)`).run(randomUUID(), randomUUID(), grand, tel);
  for (let i = 0; i < 9; i++) inserer(4, `n${i}`);
  inserer(3, 'a');
  assert.throws(() => inserer(2, 'b'), /PLAFOND_40/);
  inserer(1, 'b');
  assert.throws(() => s.db.prepare('UPDATE commandes SET grand = 4 WHERE telephone = ?').run('a'), /PLAFOND_40/);
  s.db.prepare("UPDATE commandes SET etat = 'annulee', telephone = NULL WHERE telephone = 'n0'").run();
  inserer(2, 'd');
  s.db.prepare("UPDATE commandes SET etat = 'annulee', telephone = NULL WHERE telephone = 'n1'").run();
  assert.throws(() => inserer(3, 'd'), /PLAFOND_NUMERO/);
  inserer(2, 'd');
  inserer(3, 'e');
  assert.throws(() => s.db.prepare("UPDATE commandes SET etat = 'active' WHERE etat = 'annulee'").run(), /PLAFOND_40/);
  assert.throws(() => s.db.prepare("UPDATE commandes SET etat = 'annulee' WHERE telephone = 'd'").run(), /CHECK/);
});

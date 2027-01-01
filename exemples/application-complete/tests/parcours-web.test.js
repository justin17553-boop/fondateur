// Parcours dans un vrai navigateur : application web construite (app/dist) et page de gestion.
// Playwright n'est pas une dépendance du projet : PLAYWRIGHT=<dossier du paquet>, sinon « npm root -g ».
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';
import { creerServeur } from '../server/app.js';
import { ouvrirBase } from '../server/base.js';

const racine = fileURLToPath(new URL('..', import.meta.url));
assert.ok(existsSync(join(racine, 'app/dist/index.html')), 'app/dist absent : construisez d’abord (cd app && npm run build:web)');
const { chromium } = createRequire(import.meta.url)(
  process.env.PLAYWRIGHT || join(execFileSync('npm', ['root', '-g']).toString().trim(), 'playwright'));

const navigateur = await chromium.launch();
test.after(() => navigateur.close());

async function monter(t, { fermetures = [], quand = '2027-01-04T10:00:00+01:00' } = {}) {
  const dossier = mkdtempSync(join(tmpdir(), 'paniers-web-'));
  const db = ouvrirBase(join(dossier, 'base.sqlite'));
  const motDePasse = `essai-${randomUUID()}`;
  let maintenant = new Date(quand);
  const serveur = creerServeur({
    db, motDePasse, fermetures, site: join(racine, 'site'), application: join(racine, 'app/dist'),
    horloge: () => maintenant, journal: () => {},
  });
  await new Promise((ok) => serveur.listen(0, '127.0.0.1', ok));
  const baseURL = `http://127.0.0.1:${serveur.address().port}`;
  const pages = [];
  const contextes = [];
  const erreurs = [];
  const ouvrir = async () => {
    // Téléphone réglé sur un autre fuseau : les dates affichées doivent rester celles de Paris.
    const contexte = await navigateur.newContext({ baseURL, viewport: { width: 390, height: 844 }, timezoneId: 'America/Los_Angeles', locale: 'fr-FR' });
    contextes.push(contexte);
    const page = await contexte.newPage();
    page.setDefaultTimeout(8000);
    page.on('pageerror', (e) => erreurs.push(e.message));
    await page.clock.setFixedTime(maintenant);
    pages.push(page);
    return page;
  };
  t.after(async () => {
    for (const c of contextes) await c.close();
    serveur.closeAllConnections();
    serveur.close();
    db.close();
    rmSync(dossier, { recursive: true, force: true });
    assert.deepEqual(erreurs, [], 'erreur JavaScript dans une page');
  });
  const aller = async (iso) => { maintenant = new Date(iso); for (const p of pages) await p.clock.setFixedTime(maintenant); };
  const lignes = () => db.prepare('select count(*) as n from commandes').get().n;
  return { db, motDePasse, ouvrir, aller, lignes };
}

// Les textes utilisent des espaces insécables : « . » les accepte comme les autres.
const voir = (page, motif) => page.getByText(motif).filter({ visible: true }).first().waitFor();
const bouton = (page, nom) => page.getByRole('button', { name: nom });

async function commander(page, { prenom = 'Camille', telephone = '06 00 00 00 01' } = {}) {
  await page.goto('/app/');
  await bouton(page, /Ajouter un petit panier/).click();
  await bouton(page, /Ajouter un grand panier/).click();
  await page.getByRole('radio', { name: /Zinc Vert/ }).click();
  await page.locator('#prenom').fill(prenom);
  await page.locator('#telephone').fill(telephone);
  await bouton(page, /^Commander avec obligation de paiement$/).click();
}

async function gestion(s) {
  const page = await s.ouvrir();
  await page.goto('/gestion');
  await page.locator('#mdp').fill(s.motDePasse);
  await page.locator('#ouvrir').click();
  await page.locator('#contenu-liste .resume').waitFor();
  return page;
}
const texteListe = async (page) => (await page.locator('#contenu-liste').innerText()).replace(/\s+/g, ' ');
const recharger = async (page, id) => {
  const reponse = page.waitForResponse((r) => r.url().includes('/api/gestion/commandes'));
  await page.locator(`#${id}`).click();
  await reponse;
  await page.locator('#contenu-liste .resume').waitFor();
};

test('commander, relire après rechargement, la liste la montre ; annuler, la liste ne la montre plus', async (t) => {
  const s = await monter(t);
  const client = await s.ouvrir();
  await commander(client);
  await voir(client, /Commande confirmée, Camille/);
  await client.reload();
  await voir(client, /Retrait vendredi 8.janvier/);
  await voir(client, /36.€ à payer sur place/);
  await voir(client, /jusqu’au mercredi 6.janvier à 20.h/);

  const liste = await gestion(s);
  assert.match(await liste.locator('#titre-liste').innerText(), /Vendredi 8\sjanvier/);
  assert.match(await texteListe(liste), /2 paniers sur 40.*36 € à encaisser.*Au Zinc Vert.*Camille.*06 00 00 00 01/);

  await bouton(client, /Annuler la commande/).click();
  await bouton(client, /Oui, annuler/).click();
  await voir(client, /Commande annulée/);
  await recharger(liste, 'actualiser');
  const apres = await texteListe(liste);
  assert.match(apres, /0 panier sur 40.*Aucune commande pour ce vendredi/);
  assert.doesNotMatch(apres, /Camille|06 00 00 00 01/);
  await client.reload();
  await voir(client, /Aucune commande pour l’instant/);
});

test('panne : la réponse se perd après l’enregistrement, « Réessayer » ne commande pas deux fois', async (t) => {
  const s = await monter(t);
  const client = await s.ouvrir();
  let perdue = false;
  await client.route('**/api/commandes', async (route) => {
    if (perdue) return route.continue();
    perdue = true;
    await route.fetch(); // le serveur enregistre
    await route.abort(); // le client ne reçoit rien
  });
  await commander(client);
  await voir(client, /pas reçu de réponse/);
  assert.equal(s.lignes(), 1);
  await bouton(client, /^Réessayer avec obligation de paiement$/).click();
  await voir(client, /Commande confirmée, Camille/);
  assert.equal(s.lignes(), 1);
});

test('mercredi 20:00:00 pile puis vendredi : plus d’annulation, commande suivante pour le 15', async (t) => {
  const s = await monter(t);
  const client = await s.ouvrir();
  await commander(client);
  await voir(client, /Commande confirmée/);
  await s.aller('2027-01-06T20:00:00+01:00');
  await client.reload();
  await voir(client, /n’est plus possible d’annuler.: la limite était le mercredi 6.janvier/);
  assert.equal(await bouton(client, /Annuler la commande/).count(), 0);

  await s.aller('2027-01-08T10:00:00+01:00');
  await client.reload();
  await voir(client, /Retrait vendredi 8.janvier/);
  await client.goto('/app/');
  await client.reload();
  await voir(client, /Retrait vendredi 15.janvier/);
  const liste = await gestion(s);
  assert.match(await texteListe(liste), /Commandes closes.*Camille/);
});

for (const [nom, quand, fermetures] of [
  ['deux vendredis fermés de suite', '2027-01-04T10:00:00+01:00', ['2027-01-08', '2027-01-15']],
  ['le vendredi suivant fermé, après le mercredi 20 h', '2027-01-07T10:00:00+01:00', ['2027-01-15']],
]) {
  test(`fermetures (${nom}) : la commande prise est visible dans la gestion`, async (t) => {
    const s = await monter(t, { fermetures, quand });
    const client = await s.ouvrir();
    await commander(client);
    await voir(client, /Commande confirmée/);
    await voir(client, /Retrait vendredi 22.janvier/);
    const liste = await gestion(s);
    // Par les seuls contrôles de la page : les deux boutons, puis « Autre vendredi » s'il est proposé.
    let vu = await texteListe(liste);
    await recharger(liste, 'suivant');
    vu += await texteListe(liste);
    for (const v of await liste.locator('#autre:visible option').evaluateAll((o) => o.map((x) => x.value).filter(Boolean))) {
      const reponse = liste.waitForResponse((r) => r.url().includes(`vendredi=${v}`));
      await liste.locator('#autre').selectOption(v);
      await reponse;
      await liste.locator('#contenu-liste .resume').waitFor();
      vu += await texteListe(liste);
    }
    assert.match(vu, /Camille/);
  });
}

test('la gestion annule : « Garder » ne change rien, « Oui, annuler » libère la place et le client le voit', async (t) => {
  const s = await monter(t);
  const client = await s.ouvrir();
  await commander(client);
  await voir(client, /Commande confirmée/);
  const liste = await gestion(s);
  await bouton(liste, 'Annuler la commande de Camille').click();
  await bouton(liste, 'Garder la commande').click();
  await recharger(liste, 'actualiser');
  assert.match(await texteListe(liste), /2 paniers sur 40.*Camille/);
  await bouton(liste, 'Annuler la commande de Camille').click();
  await bouton(liste, 'Oui, annuler').click();
  await voir(liste, /Commande de Camille annulée/);
  assert.match(await texteListe(liste), /0 panier sur 40.*Aucune commande pour ce vendredi/);
  await client.reload();
  await voir(client, /La commande du vendredi 8.janvier a été annulée/);
  assert.equal(await bouton(client, /Annuler la commande/).count(), 0);
  await client.goto('/app/');
  await client.reload();
  await voir(client, /40 paniers restants sur 40/);
});

// R5 : envois simultanés vers DEUX processus qui partagent la même base.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomUUID } from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';

const outil = new URL('../outils/serveur-horloge.mjs', import.meta.url);
const index = new URL('../index.mjs', import.meta.url);

async function demarrer(t, script, args, env) {
  const enfant = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', script.pathname, ...args], { env: { ...process.env, ...env } });
  t.after(() => enfant.kill());
  let sortie = '';
  return new Promise((ok, echec) => {
    enfant.stdout.on('data', (d) => {
      sortie += d;
      const url = /(http:\/\/127\.0\.0\.1:\d+)\//.exec(sortie)?.[1];
      if (url) ok(url);
    });
    enfant.stderr.on('data', (d) => { sortie += d; });
    enfant.on('exit', () => echec(new Error(sortie)));
  });
}

test('R5 : 39 pris, 20 envois de 1 en même temps sur deux processus : 1 accepté, total 40', async (t) => {
  const dossier = mkdtempSync(join(tmpdir(), 'lysande-rafale-'));
  t.after(() => rmSync(dossier, { recursive: true, force: true }));
  const env = { DB_PATH: join(dossier, 'base.db'), PORT: '0', HOST: '127.0.0.1', LIMITE_COMMANDES_PAR_HEURE: '1000', LIMITE_PANIERS_PAR_ADRESSE: '1000' };
  const urls = [await demarrer(t, index, [], env), await demarrer(t, index, [], env)];
  // Horloge réelle : on vise le vendredi que le serveur annonce.
  const { vendredi } = await (await fetch(`${urls[0]}/api/semaine`)).json();
  let n = 0;
  const envoyer = (grand) => fetch(`${urls[n % 2]}/api/commandes`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ cle: randomUUID(), vendredi, petit: 0, grand, lieu: 'ferme', prenom: 'Essai', telephone: `06000001${String(++n).padStart(2, '0')}` }),
  }).then((r) => r.status);
  for (let i = 0; i < 9; i++) assert.equal(await envoyer(4), 201);
  assert.equal(await envoyer(3), 201);
  const bilan = {};
  for (const statut of await Promise.all(Array.from({ length: 20 }, () => envoyer(1)))) bilan[statut] = (bilan[statut] ?? 0) + 1;
  assert.deepEqual(bilan, { 201: 1, 409: 19 });
  const db = new DatabaseSync(env.DB_PATH, { readOnly: true });
  assert.equal(db.prepare("SELECT SUM(petit + grand) AS n FROM commandes WHERE etat = 'active'").get().n, 40);
  db.close();
});

test('l\'outil d\'horloge démarre à la date demandée ; le serveur normal ignore toute date passée en variable', async (t) => {
  const essai = await demarrer(t, outil, ['2027-01-06T20:00:00+01:00'], { HOST: '127.0.0.1', PORT: '0' });
  assert.equal((await (await fetch(`${essai}/api/semaine`)).json()).vendredi, '2027-01-15');
  const dossier = mkdtempSync(join(tmpdir(), 'lysande-heure-'));
  t.after(() => rmSync(dossier, { recursive: true, force: true }));
  const vrai = await demarrer(t, index, ['2001-01-01T00:00:00Z'], { DB_PATH: join(dossier, 'b.db'), PORT: '0', HOST: '127.0.0.1', MAINTENANT: '2001-01-01', FAKETIME: '' });
  const r = await (await fetch(`${vrai}/api/semaine?maintenant=2001-01-01`, { headers: { date: 'Mon, 01 Jan 2001 00:00:00 GMT' } })).json();
  assert.ok(Math.abs(Date.parse(r.maintenant) - Date.now()) < 60_000);
});

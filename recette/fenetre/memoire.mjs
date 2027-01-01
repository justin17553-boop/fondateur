// La mémoire de remplacement de la page à emporter (scripts/retouche/memoire.js) face à la vraie IndexedDB du navigateur :
// les mêmes gestes des deux côtés, et deux journaux qui doivent être identiques. node memoire.mjs <dossier fondateur>
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
let playwright; try { playwright = createRequire(import.meta.url)('playwright'); } catch { playwright = createRequire(path.join(execSync('npm root -g', { encoding: 'utf8' }).trim(), 'x.js'))('playwright'); }

/* eslint-disable no-undef */
const gestes = async () => {
  const j = window.journal = [], dit = (n, v) => j.push([n, JSON.parse(JSON.stringify(v ?? null, (k, x) => x instanceof Date ? 'D' + +x : ArrayBuffer.isView(x) || x instanceof ArrayBuffer ? 'B' + new Uint8Array(x.buffer || x) : typeof x === 'bigint' ? 'n' + x : x))]);
  const nom = 'essai' + Math.random();
  const essaie = (n, f) => { try { const r = f(); dit(n, 'permis'); return r; } catch (e) { dit(n, e.name); } };
  const attends = d => new Promise((ok, non) => { d.onsuccess = () => ok(d.result); d.onerror = () => non(d.error); });
  const fini = t => new Promise(ok => { t.addEventListener('complete', () => ok('complete')); t.addEventListener('abort', () => ok('abort ' + (t.error && t.error.name))); });
  const ouvre = (v, monter) => new Promise((ok, non) => { const d = indexedDB.open(nom, v); d.onupgradeneeded = e => { dit('monte', [e.oldVersion, e.newVersion, d.transaction.mode, e.target === d, e.type]); monter?.(d.result, d.transaction, e); }; d.onsuccess = () => ok(d.result); d.onerror = () => non(d.error); d.onblocked = () => dit('bloqué'); });
  essaie('version 0', () => indexedDB.open(nom, 0));
  let db = await ouvre(2, (b, t) => {
    const a = b.createObjectStore('gens', { keyPath: 'id' }); a.createIndex('ville', 'adresse.ville'); a.createIndex('mail', 'mail', { unique: true }); a.createIndex('gouts', 'gouts', { multiEntry: true }); a.createIndex('double', ['adresse.ville', 'age']);
    b.createObjectStore('notes', { autoIncrement: true }); b.createObjectStore('fiches', { keyPath: 'num', autoIncrement: true }); b.createObjectStore('vrac');
    dit('réserves', [...b.objectStoreNames]); dit('index', [...a.indexNames]); dit('contient', [b.objectStoreNames.contains('gens'), b.objectStoreNames.contains('rien')]);
    essaie('réserve double', () => b.createObjectStore('gens'));
  });
  dit('base', [db.name === nom, db.version, [...db.objectStoreNames], db instanceof IDBDatabase, indexedDB instanceof IDBFactory]);
  essaie('créer hors niveau', () => db.createObjectStore('x')); essaie('réserve inconnue', () => db.transaction('rien')); essaie('aucune', () => db.transaction([]));
  let t = db.transaction(['gens', 'notes', 'fiches'], 'readwrite'), g = t.objectStore('gens');
  const gens = [['b', 'Lyon', 30, 'b@x', ['thé', 'café']], ['a', 'Lyon', 25, 'a@x', ['thé']], ['d', 'Nice', 40, 'd@x', []], ['c', 'Brest', 30, 'c@x', ['café', 'café', 'eau']], ['e', undefined, 5, 'e@x', 'thé']].map(([id, ville, age, mail, gouts]) => ({ id, adresse: { ville }, age, mail, gouts, ne: new Date(age * 1e10) }));
  for (const x of gens) g.add(x);
  dit('clé rendue', await attends(g.put({ ...gens[0], age: 31 })));
  dit('notes', [await attends(t.objectStore('notes').add('un')), await attends(t.objectStore('notes').add('dix', 10)), await attends(t.objectStore('notes').add('onze'))]);
  dit('fiches', [await attends(t.objectStore('fiches').add({ x: 1 })), await attends(t.objectStore('fiches').put({ num: 7.5, x: 2 })), await attends(t.objectStore('fiches').add({ x: 3 }))]);
  essaie('sans clé', () => g.add({ mail: 'z' })); essaie('clé en trop', () => g.add({ id: 1 }, 1)); essaie('clé refusée', () => g.add({ id: {} })); essaie('fonction', () => g.add({ id: 'f', f() {} }));
  dit('tx', [t.mode, [...t.objectStoreNames], t instanceof IDBTransaction, g instanceof IDBObjectStore, g.keyPath, g.autoIncrement, g.name, g.transaction === t, t.objectStore('gens') === g]);
  dit('fin 1', await fini(t)); essaie('après la fin', () => g.get('a'));
  const L = (s = 'gens') => db.transaction(s).objectStore(s), R = IDBKeyRange;
  dit('get', await attends(L().get('b'))); dit('get rien', await attends(L().get('zz')) === undefined); dit('tout', (await attends(L().getAll())).map(x => x.id)); dit('fiches', await attends(L('fiches').getAll()));
  dit('bornes', [await attends(L().getAllKeys(R.bound('b', 'd', true))), await attends(L().getAllKeys(R.lowerBound('c'))), await attends(L().getAllKeys(R.upperBound('b', true))), await attends(L().getAllKeys(null, 2)), await attends(L().count(R.only('a'))), await attends(L().count()), await attends(L().getKey(R.lowerBound('bb')))]);
  dit('index ville', [await attends(L().index('ville').getAllKeys()), (await attends(L().index('ville').getAll('Lyon'))).map(x => x.id), await attends(L().index('ville').getKey('Nice')), (await attends(L().index('ville').get('Lyon'))).id, await attends(L().index('ville').count())]);
  dit('index goûts', [await attends(L().index('gouts').getAllKeys()), await attends(L().index('gouts').getAllKeys('thé')), await attends(L().index('gouts').count('café'))]);
  dit('index double', await attends(L().index('double').getAllKeys(R.bound(['Lyon', 0], ['Lyon', 99]))));
  const i = L().index('mail'); dit('index', [i.name, i.keyPath, i.unique, i.multiEntry, i.objectStore.name, i instanceof IDBIndex]);
  essaie('index inconnu', () => L().index('rien')); essaie('écrire en lecture', () => L().put({ id: 'q' })); essaie('effacer sans clé', () => db.transaction('gens', 'readwrite').objectStore('gens').delete());
  const parcours = (source, q, sens, chaque) => new Promise((ok, non) => { const l = [], d = source.openCursor(q, sens); d.onerror = () => non(d.error); d.onsuccess = () => { const c = d.result; if (!c) return ok(l); l.push([c.key, c.primaryKey]); chaque ? chaque(c, l) : c.continue(); }; });
  for (const sens of ['next', 'nextunique', 'prev', 'prevunique']) { dit('curseur ' + sens, await parcours(L(), null, sens)); dit('ville ' + sens, await parcours(L().index('ville'), null, sens)); dit('goûts ' + sens, await parcours(L().index('gouts'), R.lowerBound('eau'), sens)); }
  dit('avancer', await parcours(L(), null, 'next', c => c.advance(2))); dit('sauter', await parcours(L(), null, 'next', (c, l) => l.length === 1 ? c.continue('d') : c.continue()));
  dit('clé et place', await parcours(L().index('ville'), null, 'next', (c, l) => l.length === 1 ? c.continuePrimaryKey('Lyon', 'b') : c.continue()));
  t = db.transaction('gens', 'readwrite'); const vus = await parcours(t.objectStore('gens'), null, 'next', c => { if (c.key === 'b') c.update({ ...c.value, age: 99 }); if (c.key === 'c') c.delete(); c.continue(); }); dit('parcours écrit', [vus, await fini(t), (await attends(L().get('b'))).age, await attends(L().count())]);
  { const s = db.transaction('gens').objectStore('gens'), d = s.openKeyCursor(); await attends(d); dit('curseur clé', [d.result instanceof IDBCursor, d.result instanceof IDBCursorWithValue, d.result.source === s, d.result.direction, d.result.request === d, 'value' in d.result]); }
  { const d = L().openCursor(); await attends(d); dit('curseur valeur', [d.result instanceof IDBCursorWithValue, d instanceof IDBRequest, d.readyState, d.source.name, d.transaction.mode]); }
  // Erreurs : tout s'annule, sauf si l'application a répondu
  t = db.transaction('gens', 'readwrite'); g = t.objectStore('gens'); const ordre = []; t.onerror = e => ordre.push('tx ' + e.target.error.name + ' ' + (e.target instanceof IDBRequest)); t.onabort = () => ordre.push('abandon'); g.put({ id: 'nouveau', mail: 'n@x' }); const du = g.add({ id: 'a', mail: 'autre' }); du.onerror = e => ordre.push('demande ' + e.target.error.name + ' ' + e.bubbles + ' ' + e.cancelable); const apres = g.put({ id: 'suite', mail: 's@x' }); apres.onerror = () => ordre.push('suite ' + apres.error.name); dit('doublon', [await fini(t), ordre, await attends(L().count())]);
  t = db.transaction('gens', 'readwrite'); g = t.objectStore('gens'); g.add({ id: 'a', mail: 'zz' }).onerror = e => { e.preventDefault(); e.stopPropagation(); }; g.put({ id: 'nouveau', mail: 'n@x' }); dit('doublon accepté', [await fini(t), await attends(L().count())]);
  t = db.transaction('gens', 'readwrite'); t.objectStore('gens').put({ id: 'm', mail: 'a@x' }); dit('mail déjà pris', [await fini(t), await attends(L().count())]);
  t = db.transaction(['gens', 'notes'], 'readwrite'); t.objectStore('gens').clear(); t.objectStore('notes').delete(R.lowerBound(1)); await attends(t.objectStore('gens').count()).then(n => dit('vidé', n)); t.abort(); dit('abandon', [await fini(t), await attends(L().count()), await attends(L('notes').count()), t.error]); essaie('abandon deux fois', () => t.abort());
  // Ordre des réponses
  { const o = [], a = db.transaction('gens', 'readwrite'), b = db.transaction('gens', 'readwrite'); b.objectStore('gens').get('a').onsuccess = () => o.push('b1'); b.oncomplete = () => o.push('b fini'); const s = a.objectStore('gens'); s.get('a').onsuccess = () => { o.push('a1'); s.get('b').onsuccess = () => o.push('a3'); Promise.resolve().then(() => s.get('d')).then(d => { d.onsuccess = () => o.push('a4'); }); }; s.get('b').onsuccess = () => o.push('a2'); a.oncomplete = () => o.push('a fini'); await fini(b); dit('ordre', o); }
  { const d = L().get('a'); essaie('trop tôt', () => d.result); dit('état', d.readyState); await attends(d); }
  // Clés de tous genres
  t = db.transaction('vrac', 'readwrite'); const v = t.objectStore('vrac'); for (const k of ['b', 'a', 'B', 'é', 2, -1, 10, 1.5, new Date(5), new Date(1), [1, 'a'], [1], [], ['z'], new Uint8Array([2, 1]), new Uint8Array([2]), Infinity]) v.put(1, k); dit('clés rangées', await attends(v.getAllKeys()));
  essaie('clé NaN', () => v.put(1, NaN)); essaie('clé vraie', () => v.put(1, true)); essaie('clé nulle', () => v.put(1, null)); await fini(t);
  dit('comparer', [indexedDB.cmp(1, 2), indexedDB.cmp('b', 'a'), indexedDB.cmp([1], [1]), indexedDB.cmp(new Date(1), 5)]); essaie('comparer refus', () => indexedDB.cmp({}, 1));
  // Nouvelle version : l'ancienne connexion est prévenue, les données restent
  db.onversionchange = e => { dit('prévenue', [e.oldVersion, e.newVersion]); db.close(); };
  const db2 = await ouvre(3, (b, x) => { x.objectStore('gens').deleteIndex('mail'); x.objectStore('gens').createIndex('age', 'age'); b.deleteObjectStore('vrac'); b.createObjectStore('neuve'); }); dit('montée', [db2.version, [...db2.objectStoreNames], [...db2.transaction('gens').objectStore('gens').indexNames], await attends(db2.transaction('gens').objectStore('gens').index('age').getAllKeys())]);
  essaie('base fermée', () => db.transaction('gens')); db = db2;
  await ouvre(1).then(() => dit('vieille version', 'permis'), e => dit('vieille version', e.name)); const db3 = await ouvre(); dit('sans version', db3.version); db3.close();
  db.onversionchange = () => db.close(); await ouvre(4, (b, x) => { b.createObjectStore('perdue'); x.abort(); }).then(() => dit('montée ratée', 'permis'), e => dit('montée ratée', e.name)); const db4 = await ouvre(); dit('comme avant', [db4.version, [...db4.objectStoreNames]]);
  dit('bases', (await indexedDB.databases()).filter(b => b.name === nom).map(b => b.version)); db4.onversionchange = () => db4.close(); await attends(indexedDB.deleteDatabase(nom)); dit('effacée', (await indexedDB.databases()).filter(b => b.name === nom).length);
  const db5 = await ouvre(); dit('neuve', [db5.version, [...db5.objectStoreNames]]); db5.close(); await attends(indexedDB.deleteDatabase(nom));
  return j;
};

const autres = async () => {   // ce que la page à emporter remplace en plus d'IndexedDB
  localStorage.setItem('a', 1); localStorage.b = 'deux'; sessionStorage.setItem('c', 'x'); document.cookie = 'nom=Lou; path=/'; document.cookie = 'vu=1'; document.cookie = 'vu=; max-age=0';
  history.pushState({ e: 1 }, '', '/autre'); await Promise.resolve();
  return [localStorage.getItem('a'), localStorage.b, localStorage.length, Object.keys(localStorage), localStorage.getItem('rien'), 'b' in localStorage, delete localStorage.b, localStorage.length, sessionStorage.getItem('c'), document.cookie, history.state, 'serviceWorker' in navigator && typeof navigator.serviceWorker.register, (await caches.keys()).length];
};
const programme = fs.readFileSync(path.join(process.argv[2], 'scripts/retouche/memoire.js'), 'utf8'), tete = '<!doctype html><meta charset="utf-8"><title>x</title>', code = `<script>window.gestes = ${gestes}; window.autres = ${autres};</script>`;
const s = http.createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(tete + (q.url === '/cadre' ? '<iframe sandbox="allow-scripts" src="/faux"></iframe>' : q.url === '/faux' ? `<script>${programme}</script>${code}` : code)); });
await new Promise(ok => s.listen(0, '127.0.0.1', ok));
const base = `http://127.0.0.1:${s.address().port}`, nav = await playwright.chromium.launch(), vraie = await nav.newPage(), cadre = await nav.newPage(), fautes = [];
for (const p of [vraie, cadre]) p.on('pageerror', e => fautes.push(e.message));
await vraie.goto(base + '/vraie'); await cadre.goto(base + '/cadre'); const faux = cadre.frames()[1]; await faux.waitForFunction(() => window.gestes);
let ecarts = 0, n = 0;
for (const quoi of ['gestes', 'autres']) {
  const jouer = x => x.evaluate(k => Promise.race([window[k](), new Promise(r => setTimeout(() => r(window.journal || []), 12000))]), quoi), [a, b] = await Promise.all([jouer(vraie), jouer(faux)]);
  for (let i = 0; i < Math.max(a.length, b.length); i++) { n++; const x = JSON.stringify(a[i]), y = JSON.stringify(b[i]); if (x !== y) { ecarts++; console.log(`ÉCART ${quoi} ${i}\n  vraie         ${String(x).slice(0, 300)}\n  remplaçante   ${String(y).slice(0, 300)}`); } }
}
console.log(`${n - ecarts} réponse(s) identique(s) sur ${n}`, fautes.join(' | ')); await nav.close(); s.close();
process.exit(ecarts || fautes.length || n < 80 ? 1 : 0);

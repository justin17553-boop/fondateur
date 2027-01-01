// Joue tels quels les extraits de code de quatre modules, sur des données fictives :
//   mobile-native           la page garde ses données : rechargée 80 fois, dans deux onglets, navigateur fermé puis rouvert, et ouverte par le Wi-Fi
//   lire-des-codes          l'étiquette passe devant une fausse caméra, un faux lecteur tape au clavier, une étiquette imprimée est relue
//   travailler-sans-reseau  neuf coupures, puis le compte des lignes au serveur ; pour la neuvième, le serveur est vraiment arrêté
//   plusieurs-entreprises   Alpha contre Bravo dans un vrai PostgreSQL (PGlite), puis chaque verrou est retiré
// npm ci --ignore-scripts && node essais.mjs [donnees|codes|clavier|etiquette|file|ouverture|entreprises]   (il faut Playwright et son Chromium, et poppler pour l'étiquette)
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import { createRequire } from "node:module"; import { execFileSync } from "node:child_process"; import os from "node:os";
const ici = path.dirname(fileURLToPath(import.meta.url)), modules = process.env.MODULES ?? path.join(ici, "../../fondateur/skills/fondateur/modules");
const extrait = (m, nom) => { const t = fs.readFileSync(path.join(modules, m + ".md"), "utf8"), x = new RegExp("```(?:js|sql) " + nom + "\\n([\\s\\S]*?)\\n```").exec(t); if (!x) throw new Error(`${m}.md : extrait « ${nom} » introuvable`); return x[1]; };
const require = createRequire(import.meta.url); const chromium = () => require("playwright").chromium.launch(); const pause = (ms) => new Promise((r) => setTimeout(r, ms));
let rates = 0; const dire = (quoi, ok, detail = "") => { if (!ok) rates++; console.log(`${ok ? "OK  " : "RATÉ"} ${quoi}${detail ? " | " + detail : ""}`); };
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const types = { ".js": "text/javascript", ".wasm": "application/wasm", ".html": "text/html" };
function serveur(pages, api, port = 0) {
  const s = http.createServer((q, r) => { const u = q.url.split("?")[0];
    if (q.method === "POST") { let b = ""; q.on("data", (d) => b += d).on("end", () => api(q, r, b)); return; }
    if (pages[u]) { r.writeHead(200, { "content-type": u.endsWith(".js") ? "text/javascript" : "text/html" }); return typeof pages[u] === "function" ? pages[u](r) : r.end(pages[u]); }
    const f = u.startsWith("/moteurs/") ? path.join(ici, "node_modules/zxing-wasm/dist/reader", path.basename(u)) : path.join(ici, "node_modules", u);
    fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] ?? "application/octet-stream" }); r.end(b); }); }).listen(port, "127.0.0.1");
  return new Promise((ok) => s.on("listening", () => ok({ url: `http://127.0.0.1:${s.address().port}`, fermer: () => new Promise((fini) => { s.close(fini); s.closeAllConnections(); }) }))); }
const carte = '<script type="importmap">{"imports":{"barcode-detector/ponyfill":"/barcode-detector/dist/es/ponyfill.js","zxing-wasm/reader":"/zxing-wasm/dist/es/reader/index.js"}}</script>';

async function donnees() {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), "donnees-")), profil = path.join(d, "profil"), page = path.join(d, "page.html"), pw = require("playwright").chromium;
  const html = `<!doctype html><html lang="fr"><meta charset="utf-8"><title>Données</title><p id="n"></p><script>${extrait("mobile-native", "donnees")}\nlet prevenu = 0; const afficher = async () => { prevenu++; document.getElementById("n").textContent = (await lire()).length; }; afficher();</script>`; fs.writeFileSync(page, html);
  const url = "file://" + page, combien = (p) => p.evaluate(async () => (await lire()).length); let c = await pw.launchPersistentContext(profil); const a = await c.newPage(), b = await c.newPage(); await a.goto(url); await b.goto(url);
  let faux = 0; for (let k = 0; k < 80; k++) { const p = k % 2 ? a : b; await p.evaluate((k) => garder({ id: cle(), nom: "Nom " + k }), k); await p.reload(); if (await combien(p) !== k + 1) faux++; }
  dire("double-clic : 80 écritures, chacune relue après un rechargement", !faux, `${faux} relectures fausses`);
  await a.evaluate(() => { prevenu = 0; }); await b.evaluate(() => garder({ id: "de trop", nom: "x" })); await a.waitForFunction(() => prevenu > 0, null, { timeout: 5000 }).catch(() => {}); await pause(200); dire("le second onglet se met à jour seul", await a.textContent("#n") === "81", await a.textContent("#n"));
  await b.evaluate(() => oublier("de trop")); await c.close(); c = await pw.launchPersistentContext(profil); const e = await c.newPage(); await e.goto(url); const n = await combien(e), cles = await e.evaluate(async () => new Set((await lire()).map((x) => x.id)).size); dire("navigateur fermé puis rouvert : tout est là, chaque clé différente", n === 80 && cles === 80, `${n} lignes, ${cles} clés`); await c.close();
  const ip = Object.values(os.networkInterfaces()).flat().find((i) => i.family === "IPv4" && !i.internal)?.address; if (!ip) { console.log("NON JOUÉ page ouverte par le Wi-Fi : aucune adresse de réseau ici"); fs.rmSync(d, { recursive: true, force: true }); return; }
  const s = http.createServer((q, r) => { r.writeHead(200, { "content-type": "text/html" }); r.end(html); }).listen(0, "0.0.0.0"); await new Promise((ok) => s.on("listening", ok)); const nav = await pw.launch({ args: ["--no-proxy-server"] }), w = await nav.newPage(); await w.goto(`http://${ip}:${s.address().port}/`);
  const x = await w.evaluate(async () => { await garder({ id: cle(), nom: "Wi-Fi" }); return { sur: isSecureContext, uuid: typeof crypto.randomUUID, camera: typeof navigator.mediaDevices, n: (await lire()).length }; });
  dire("par le Wi-Fi : la page garde encore, sans randomUUID ni caméra", egal(x, { sur: false, uuid: "undefined", camera: "undefined", n: 1 }), JSON.stringify(x)); await nav.close(); s.close(); fs.rmSync(d, { recursive: true, force: true });
}

async function codes() {
  const bwipjs = (await import("bwip-js")).default, d = fs.mkdtempSync(path.join(os.tmpdir(), "etiquettes-"));
  const une = (bcid, text) => bwipjs.toBuffer({ bcid, text, scale: 3, paddingwidth: 10, paddingheight: 10, backgroundcolor: "FFFFFF", includetext: !["qrcode", "datamatrix"].includes(bcid) });
  const jeu = { code128: ["code128", "COLIS-000123"], ean13: ["ean13", "0123456789012"], upca: ["upca", "012345678905"], qr: ["qrcode", "https://exemple.test/colis/42"], datamatrix: ["datamatrix", "DM-7788"], gs1: ["gs1-128", "(01)09521234543213(10)LOT7(17)270131"], sscc: ["sscc18", "(00)006141411234567890"] };
  for (const [n, [b, t]] of Object.entries(jeu)) fs.writeFileSync(path.join(d, n + ".png"), await une(b, t));
  const attendus = { code128: ["COLIS-000123"], ean13: ["00123456789012"], upca: ["00012345678905"], qr: ["https://exemple.test/colis/42"], datamatrix: ["DM-7788"], gs1: ["010952123454321310LOT7\u001d17270131"], sscc: ["00006141411234567890"], deux: ["COLIS-000123", "DM-7788"], floue: [] };
  const s = await serveur({ "/lecteur.js": extrait("lire-des-codes", "lecteur"), "/": `<!doctype html><html lang="fr"><title>Lecture</title><video id="v" playsinline muted></video>${carte}<script type="module">import { lire } from "/lecteur.js"; window.lire = async (ms) => { const lus = []; const arreter = await lire(document.getElementById("v"), (x) => lus.push(x)); await new Promise(r => setTimeout(r, ms)); const flux = document.getElementById("v").srcObject; arreter(); return { lus, eteinte: flux.getTracks().every((p) => p.readyState === "ended") }; }; window.pret = true;</script></html>` });
  const b = await chromium(), c = await b.newContext(); const dehors = []; await c.route((u) => u.hostname !== "127.0.0.1", (r) => { dehors.push(r.request().url()); r.abort(); });
  // deux codes sur une étiquette, et une image floue, dessinées par le navigateur
  const p0 = await c.newPage(); const url = (n) => "data:image/png;base64," + fs.readFileSync(path.join(d, n + ".png"), "base64");
  for (const [n, html] of [["deux", `<img src="${url("code128")}" style="margin:20px"><img src="${url("datamatrix")}" style="margin:20px;width:150px;image-rendering:pixelated">`], ["floue", `<img src="${url("code128")}" style="filter:blur(12px);margin:30px">`]]) { await p0.setContent(`<body style="margin:0;background:#fff"><div id="e" style="display:inline-block">${html}</div>`); await p0.waitForTimeout(100); await p0.locator("#e").screenshot({ path: path.join(d, n + ".png") }); }
  const essai = new Function("page", "fs", "etiquette", `return (async () => { ${extrait("lire-des-codes", "camera")} })()`);
  for (const [n, attendu] of Object.entries(attendus)) { const p = await c.newPage(); await essai(p, fs, path.join(d, n + ".png")); await p.goto(s.url); await p.waitForFunction(() => window.pret); const x = await p.evaluate(() => window.lire(1200)); dire(`étiquette ${n}`, egal(x.lus.map((l) => l.normalise).sort(), [...attendu].sort()) && x.eteinte, x.lus.map((l) => `${l.type} ${JSON.stringify(l.brut)} → ${JSON.stringify(l.normalise)}`).join(" ; ") || "rien de lu, saisie à la main"); await p.close(); }
  const { normaliser } = await import("data:text/javascript," + encodeURIComponent(/export const normaliser = [^\n]+/.exec(extrait("lire-des-codes", "lecteur"))[0]));
  dire("le même article, lu par le web, Expo ou VisionCamera", ["ean_13", "ean13", "ean-13"].every((x) => normaliser("0012345678905", x) === "00012345678905") && ["upc_a", "upc-a"].every((x) => normaliser("012345678905", x) === "00012345678905") && normaliser("12345678901231", "itf14") === "12345678901231" && normaliser(" COLIS-1 ", "code128") === "COLIS-1" && normaliser("01234565", "upc_e") === "01234565");
  dire("aucun appel vers l'extérieur, le moteur vient de l'application", !dehors.length, dehors[0] ?? ""); await b.close(); s.fermer(); fs.rmSync(d, { recursive: true });
}

async function clavier() {
  const b = await chromium(), p = await b.newPage(); await p.setContent(`<!doctype html><html lang="fr"><title>Lecteur</title><button id="b" onclick="appuis++">Valider</button><input id="i" aria-label="Note"><script>var appuis = 0; const lus = [], normaliser = (x) => x, trouve = (x) => lus.push(x.brut);\n${extrait("lire-des-codes", "clavier")}</script></html>`);
  const lu = async () => p.evaluate(() => { const r = { lus: [...lus], appuis }; lus.length = 0; appuis = 0; return r; }), N = "3760123456789";
  const taper = async (t, delay) => { await p.keyboard.type(t, { delay }); await p.keyboard.press("Enter"); const r = await lu(); await p.waitForTimeout(200); return r; };
  for (const d of [0, 10, 80, 100]) dire(`lecteur, ${d} ms entre deux touches`, egal(await taper(N, d), { lus: [N], appuis: 0 }));
  await p.focus("#b"); dire("bouton en surbrillance : lu, pas appuyé", egal(await taper(N, 10), { lus: [N], appuis: 0 }));
  await p.focus("#i"); dire("dans un champ de note : rien n'est intercepté", egal(await taper("12345", 10), { lus: [], appuis: 0 }) && await p.inputValue("#i") === "12345");
  await p.evaluate(() => document.activeElement.blur()); dire("frappe humaine : rien", egal(await taper("bonjour", 180), { lus: [], appuis: 0 }));
  await p.evaluate((n) => { const az = { 1: "&", 2: "é", 3: '"', 4: "'", 5: "(", 6: "-", 7: "è", 8: "_", 9: "ç", 0: "à" }; for (const x of n) document.body.dispatchEvent(new KeyboardEvent("keydown", { key: az[x], code: "Digit" + x, bubbles: true })); document.body.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", code: "Enter", bubbles: true })); }, N);
  dire("lecteur américain sur clavier français", egal(await lu(), { lus: [N], appuis: 0 }));
  await p.evaluate(() => { for (const x of "COLIS-000123") document.body.dispatchEvent(new KeyboardEvent("keydown", { key: x, code: x === "-" ? "Digit6" : /\d/.test(x) ? "Numpad" + x : "Key" + x, bubbles: true })); document.body.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", code: "Enter", bubbles: true })); });
  dire("tiret d'un clavier français, sur la touche 6 : reste un tiret", egal(await lu(), { lus: ["COLIS-000123"], appuis: 0 })); await b.close();
}

async function etiquette() {
  const bwipjs = (await import("bwip-js")).default; const { readBarcodes, prepareZXingModule } = await import("zxing-wasm/reader"); prepareZXingModule({ overrides: { wasmBinary: fs.readFileSync(path.join(ici, "node_modules/zxing-wasm/dist/reader/zxing_reader.wasm")).buffer } });
  const css = /```css\n([\s\S]*?)\n```/.exec(fs.readFileSync(path.join(modules, "lire-des-codes.md"), "utf8"))[1], d = fs.mkdtempSync(path.join(os.tmpdir(), "impression-")), N = ["COLIS-000123", "COLIS-000124", "COLIS-000125"];
  const b = await chromium(), p = await b.newPage(); await p.setContent(`<!doctype html><html lang="fr"><title>Étiquettes</title><style>${css} * { box-sizing: border-box } body { font: 9pt sans-serif } .etiquette:last-child { break-after: auto } svg { width: 70mm; height: 20mm; display: block }</style>${N.map((n) => `<div class="etiquette"><b>Personne Fictive</b><br>12 rue Inventée<br>${bwipjs.toSVG({ bcid: "code128", text: n, scale: 2, height: 12 })}${n}</div>`).join("")}</html>`);
  for (const [prefer, attendu] of [[true, "282.96 x 142.08 pts"], [false, "792 x 612 pts"]]) { const f = path.join(d, `${prefer}.pdf`); await p.pdf({ path: f, preferCSSPageSize: prefer }); const info = execFileSync("pdfinfo", [f]).toString(); execFileSync("pdftoppm", ["-r", "203", "-png", f, path.join(d, String(prefer))]);
    const lus = []; for (const x of fs.readdirSync(d).filter((x) => x.startsWith(`${prefer}-`)).sort()) lus.push(...(await readBarcodes(new Blob([fs.readFileSync(path.join(d, x))]))).map((r) => r.text));
    dire(`preferCSSPageSize ${prefer} : page de ${attendu}`, info.includes(attendu) && /Pages:\s+3\b/.test(info) && egal(lus, N), "relu à 203 points par pouce : " + lus.join(", ")); }
  await b.close(); fs.rmSync(d, { recursive: true });
}

async function file() {
  const recus = new Map(), ordre = []; let mode = "ok", appels = 0;
  const s = await serveur({ "/file.js": extrait("travailler-sans-reseau", "file"), "/": '<!doctype html><html lang="fr"><title>File</title><script type="module">import * as f from "/file.js"; Object.assign(window, f); window.etats = async () => (await f.attente()).reduce((s, x) => ({ ...s, [x.etat]: (s[x.etat] || 0) + 1 }), {}); window.pret = true;</script></html>' }, async (q, r, corps) => {
    appels++; const x = JSON.parse(corps), cle = q.headers["idempotency-key"], fin = (c) => { r.writeHead(c); r.end(); };
    if (mode === "muet") return; if (mode === "500") return fin(503); if (x.quoi === "casse") return fin(500); if (x.quoi === "invalide") return fin(422); if (x.quoi === "conflit") return fin(409);
    if (!recus.has(cle)) { recus.set(cle, x); ordre.push([x.objet, x.quoi]); }
    if (mode === "lent") await pause(250); if (mode === "perdue") return q.socket.destroy(); fin(201); });
  const b = await chromium(), c = await b.newContext(); await c.addInitScript(() => { const vrai = AbortSignal.timeout; AbortSignal.timeout = (ms) => vrai.call(AbortSignal, ms / 40); }); const ouvrir = async () => { const p = await c.newPage(); await p.goto(s.url); await p.waitForFunction(() => window.pret); return p; };
  let p = await ouvrir(); const envoyer = (x = p, qui = "lea") => x.evaluate((qui) => envoyer(qui), qui), etats = () => p.evaluate(() => etats());
  const voir = async (quoi, r, attendu, n, a) => { const e = await etats(), avant = appels; dire(quoi, egal(e, attendu) && recus.size === n && (a === undefined || avant === a), `${r} | file ${JSON.stringify(e)} | serveur ${recus.size} | appels ${appels}`); };
  await c.setOffline(true); await p.evaluate(async () => { for (let i = 0; i < 20; i++) await saisir("colis" + (i % 4), "etape" + String(i).padStart(2, "0"), "lea"); });
  await voir("1. vingt saisies hors ligne", await envoyer(), { "en attente": 20 }, 0, 0); await c.setOffline(false);
  mode = "500"; await voir("2. serveur en panne : un seul appel", await envoyer(), { "en attente": 20 }, 0, 1);
  mode = "perdue"; await voir("3. enregistré, mais réponse perdue", await envoyer(), { "en attente": 20 }, 1);
  mode = "lent"; p.evaluate(() => { envoyer("lea"); }).catch(() => {}); await pause(900); await p.close(); mode = "ok"; p = await ouvrir(); const reste = (await etats())["en attente"]; dire("4. page fermée en plein envoi : la file est intacte", reste > 0 && reste < 20 && reste + recus.size >= 20, `file ${reste} | serveur ${recus.size}`);
  const q2 = await ouvrir(); const r = await Promise.all([envoyer(), envoyer(q2)]); await voir("5. deux onglets en même temps", r.join(" / "), {}, 20); await q2.close();
  await p.evaluate(async () => { await saisir("colis9", "invalide", "lea"); await saisir("colis9", "suite", "lea"); await saisir("colis7", "conflit", "lea"); await saisir("colis8", "autre", "lea"); });
  await voir("6. un autre compte est connecté", await envoyer(p, "tom"), { "en attente": 4 }, 20); const e = { "à choisir": 1, "échec": 1, "en attente": 1 }, trie = async () => { const x = await etats(); return Object.fromEntries(Object.entries(x).sort()); };
  await envoyer(); const a = appels; dire("7. un 422 et un 409 : le reste passe", egal(await trie(), Object.fromEntries(Object.entries(e).sort())) && recus.size === 21, JSON.stringify(await etats())); await envoyer(); dire("   nouvel essai : rien ne tourne en rond", appels === a);
  mode = "muet"; await p.evaluate(() => saisir("colis5", "dernier", "lea")); const debut = Date.now(), m = await envoyer(), duree = Date.now() - debut, gardes = (await etats())["en attente"]; mode = "ok"; const suite = await envoyer();
  dire("8. réseau présent, serveur muet : la file se libère et repart", m === "plus tard" && duree < 3000 && gardes === e["en attente"] + 1 && suite === "fini" && recus.size === 22, `${m} après ${duree} ms (délai réduit 40 fois), puis ${suite}, ${recus.size} lignes`);
  await p.evaluate(async () => { await saisir("colis1", "casse", "lea"); await saisir("colis1", "z1", "lea"); await saisir("colis2", "z2", "lea"); await saisir("colis3", "z3", "lea"); }); const m9 = await envoyer();
  dire("un seul envoi casse le serveur : les autres objets passent, le sien attend", m9 === "plus tard" && recus.size === 24 && (await etats())["en attente"] === 3, `${m9}, ${recus.size} lignes, file ${JSON.stringify(await etats())}`);
  const q3 = await ouvrir(); for (let i = 0; i < 6; i++) await (i % 2 ? q3 : p).evaluate((i) => saisir("colis6", "tour" + i, "lea"), i); const tour = await p.evaluate(async () => (await attente()).filter((x) => x.objet === "colis6").map((x) => x.quoi)); dire("deux onglets notent à tour de rôle le même colis : l'ordre reste celui des gestes", egal(tour, [0, 1, 2, 3, 4, 5].map((i) => "tour" + i)), tour.join(" ")); await q3.close();
  const par = {}; for (const [o, q] of ordre) (par[o] ??= []).push(q); dire("autant de lignes que de gestes, aucune en double, ordre gardé par objet", new Set(ordre.map(String)).size === ordre.length && Object.values(par).every((l) => egal(l, [...l].sort())), `${recus.size} lignes pour ${appels} appels`);
  await b.close(); s.fermer();
}

async function ouverture() {
  const recus = new Map(), page = (titre) => `<!doctype html><html lang="fr"><title>${titre}</title><p id="etat"></p><script type="module">import * as f from "/file.js"; Object.assign(window, f); navigator.serviceWorker.register("/sw.js"); document.getElementById("etat").textContent = (await f.attente()).length + " en attente"; window.pret = true;</script></html>`;
  const pages = { "/file.js": extrait("travailler-sans-reseau", "file"), "/sw.js": extrait("travailler-sans-reseau", "ouverture"), "/": page("Version 1") }, api = (q, r, corps) => { recus.set(q.headers["idempotency-key"], JSON.parse(corps)); r.writeHead(201); r.end(); };
  let s = await serveur(pages, api); const port = +new URL(s.url).port, b = await chromium(), c = await b.newContext(), ouvrir = async (u = s.url) => { const p = await c.newPage(); await p.goto(u); await p.waitForFunction(() => window.pret, null, { timeout: 8000 }); return p; };
  let p = await ouvrir(); await p.evaluate(() => navigator.serviceWorker.ready); await p.evaluate(async () => { for (let i = 0; i < 3; i++) await saisir("colis" + i, "étape", "lea"); });
  await p.close(); await s.fermer(); await c.setOffline(true); const refuse = await fetch(s.url).then(() => false, () => true);   // le serveur est arrêté, pas seulement le réseau du navigateur
  p = await ouvrir(); const vue = await p.textContent("#etat"); await p.evaluate(() => saisir("colis9", "au sous-sol", "lea")); const n = await p.evaluate(async () => (await attente()).length), envoi = await p.evaluate(() => envoyer("lea"));
  dire("9. réseau coupé, page fermée puis rouverte : elle s'affiche, montre la file et accepte une saisie", refuse && vue === "3 en attente" && n === 4 && envoi === "plus tard", `« ${vue} », puis ${n} après la saisie, envoi « ${envoi} »`);
  const p2 = await ouvrir(s.url + "/fiche?colis=9").catch(() => null); dire("   une autre adresse du site s'ouvre aussi", !!p2); await p2?.close();
  pages["/"] = page("Version 2"); s = await serveur(pages, api, port); await c.setOffline(false); await p.reload(); await p.waitForFunction(() => window.pret); const titre = await p.title(), fin = await p.evaluate(() => envoyer("lea"));
  dire("   réseau revenu : la nouvelle version se voit tout de suite, et les quatre gestes partent", titre === "Version 2" && fin === "fini" && recus.size === 4, `${titre}, ${recus.size} lignes au serveur`);
  const code = pages["/file.js"]; pages["/file.js"] = (r) => { r.write(code.slice(0, 40)); setTimeout(() => r.end(code.slice(40)), 6000); };   // un réseau lent : la réponse commence tout de suite, la fin met six secondes
  await p.reload(); const lent = await p.waitForFunction(() => window.pret, null, { timeout: 12000 }).then(() => true, () => false); dire("   réseau très lent : un fichier qui met six secondes à arriver n'est pas coupé en route", lent);
  await b.close(); await s.fermer();
}
async function entreprises() {
  const { PGlite } = await import("@electric-sql/pglite"), sql = extrait("plusieurs-entreprises", "verrous");
  const retirer = { "": [], "l'entreprise dans l'unicité": ["unique (entreprise_id, code)", "unique (code)"], "l'entreprise dans le lien": ["foreign key (entreprise_id, colis_id) references colis (entreprise_id, id)", "foreign key (colis_id) references colis (id)"], "la règle sur une table": ["alter table evenements enable row level security;", ""], "l'entreprise immuable": ["create trigger fixe before update on colis for each row execute function prive.entreprise_fixe();", ""] };
  const attendues = { "": [], "l'entreprise dans l'unicité": ["enregistrer un code déjà pris chez Bravo"], "l'entreprise dans le lien": ["accrocher un événement au colis de Bravo"], "la règle sur une table": ["lire les événements de Bravo"], "l'entreprise immuable": ["membre des deux : déplacer une ligne"] };
  for (const [verrou, [avant, apres]] of Object.entries(retirer)) {
    if (avant && !sql.includes(avant)) throw new Error("verrou introuvable dans le module : " + avant);
    const db = new PGlite(); await db.exec("create role application nologin;\n" + (avant ? sql.replace(avant, apres) : sql));
    const [A, B] = (await db.query("insert into entreprises (nom) values ('Alpha'), ('Bravo') returning id")).rows.map((r) => r.id), pa = "00000000-0000-4000-8000-00000000000a", pb = "00000000-0000-4000-8000-00000000000b", pd = "00000000-0000-4000-8000-00000000000d";
    await db.query("insert into membres (entreprise_id, personne_id) values ($1,$3),($2,$4),($1,$5),($2,$5)", [A, B, pa, pb, pd]);
    const l = {}; for (const [e, k] of [[A, "A-1"], [B, "B-1"]]) { l[e] = (await db.query("insert into colis (entreprise_id, code) values ($1,$2) returning id", [e, k])).rows[0].id; await db.query("insert into evenements (entreprise_id, colis_id, quoi) values ($1,$2,'arrivé')", [e, l[e]]); }
    const seul = (await db.query("insert into colis (entreprise_id, code) values ($1,'A-2') returning id", [A])).rows[0].id;
    const comme = async (qui, q, v = []) => { try { return await db.transaction(async (t) => { await t.query("select set_config('app.personne', $1, true)", [qui]); await t.exec("set local role application"); const r = await t.query(q, v); return { n: r.affectedRows || r.rows.length }; }); } catch (e) { return { refus: e.message }; } };
    const essais = { "lire les colis de Bravo": [pa, "select 1 from colis where entreprise_id = $1", [B], (r) => !r.n], "lire les événements de Bravo": [pa, "select 1 from evenements where entreprise_id = $1", [B], (r) => !r.n], "créer chez Bravo": [pa, "insert into colis (entreprise_id, code) values ($1,'X')", [B], (r) => r.refus], "modifier chez Bravo": [pa, "update colis set etat = 'perdu' where id = $1", [l[B]], (r) => !r.n], "effacer chez Bravo": [pa, "delete from colis where id = $1", [l[B]], (r) => !r.n], "accrocher un événement au colis de Bravo": [pa, "insert into evenements (entreprise_id, colis_id, quoi) values ($1,$2,'faux')", [A, l[B]], (r) => r.refus], "enregistrer un code déjà pris chez Bravo": [pa, "insert into colis (entreprise_id, code) values ($1,'B-1')", [A], (r) => !r.refus], "lire la liste des membres": [pa, "select 1 from membres", [], (r) => r.refus], "lire la fiche de Bravo": [pa, "select 1 from entreprises where id = $1", [B], (r) => !r.n], "membre des deux, Alpha ouverte : lire Bravo": [pd, "select 1 from colis where entreprise_id = $1 and id = $2", [A, l[B]], (r) => !r.n], "membre des deux : déplacer une ligne": [pd, "update colis set entreprise_id = $1 where id = $2", [B, seul], (r) => r.refus] };
    const fuites = []; for (const [q, [qui, s, v, ok]] of Object.entries(essais)) if (!ok(await comme(qui, s, v))) fuites.push(q);
    const intact = (await db.query("select etat from colis where id = $1", [l[B]])).rows[0]?.etat === "attendu", sienne = (await comme(pa, "select nom from entreprises")).n === 1, soi = (await comme(pb, "update colis set etat = 'arrivé' where id = $1", [l[B]])).n === 1, deux = (await comme(pd, "select 1 from colis")).n >= 3;
    dire(verrou ? `sans ${verrou} : l'essai échoue bien` : "quatre verrous : onze essais, aucune fuite", egal(fuites, attendues[verrou]) && intact && sienne && soi && deux, fuites.join(" ; "));
    if (!verrou) { await db.exec("create view v1 as select * from colis; create view v2 with (security_invoker = true) as select * from colis; grant select on v1, v2 to application;"); const v1 = (await comme(pa, "select 1 from v1")).n, v2 = (await comme(pa, "select 1 from v2")).n, t = (await comme(pa, "select 1 from colis")).n; dire("une vue simple montre tout, security_invoker la ferme", v1 > t && v2 === t, `Alpha voit ${t} lignes dans la table, ${v1} dans la vue simple, ${v2} dans l'autre`); }
    if (!verrou) {  // un droit oublié sur « membres » : la table reste fermée, faute de règle
      await db.exec("grant select on membres to application"); const m = await comme(pa, "select 1 from membres"); dire("un droit oublié sur la table des membres n'ouvre rien", m.n === 0, JSON.stringify(m)); }
    if (!verrou) {  // le programme se connecte avec le compte qui a créé les tables : la règle ne joue pas ; avec un second rôle, elle joue
      await db.exec("create role proprio nologin; grant usage on schema prive to proprio; alter table colis owner to proprio"); const sans = (await db.transaction(async (t) => { await t.query("select set_config('app.personne', $1, true)", [pa]); await t.exec("set local role proprio"); return (await t.query("select 1 from colis")).rows.length; }));
      const tous = (await db.query("select 1 from colis")).rows.length, avec = (await comme(pa, "select 1 from colis")).n; dire("le propriétaire des tables échappe à la règle, le second rôle non", sans === tous && avec === tous - 1, `Alpha voit ${sans} colis sur ${tous}, puis ${avec}`); }
    await db.close();
  }
}

const tous = { donnees, codes, clavier, etiquette, file, ouverture, entreprises }, choix = process.argv.slice(2); if (choix.some((c) => !tous[c])) { console.error("Essais connus : " + Object.keys(tous).join(", ")); process.exit(2); }
for (const n of choix.length ? choix : Object.keys(tous)) { console.log(`\n## ${n}`); try { await tous[n](); } catch (e) { dire(n, false, String(e.message).split("\n")[0]); } }
console.log(rates ? `\n${rates} raté(s)` : "\nTous réussis"); process.exit(rates ? 1 : 0);

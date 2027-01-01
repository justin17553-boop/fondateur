// La fenêtre de retouche dans un vrai navigateur, sur des projets qui l'ont déjà mise en défaut : une page que son programme redessine sans cesse,
// une phrase calculée, un clic pressé pendant ce temps, un mot présent à plusieurs endroits, un bouton redessiné sous le doigt,
// un site de trois pages au même en-tête, un numéro de téléphone écrit partout, une image et un lien écrits par le programme, deux onglets ouverts, un texte à côté d'une image, un site en deux langues, une application qui garde ses données, la fenêtre affichée dans la page d'un autre programme,
// la page à emporter rouverte avec ses photos, celle d'une application qui garde des données, et celle d'un programme découpé en modules.
// node parcours.mjs <dossier fondateur> ; code 0 si tout est juste.
import { createRequire } from 'node:module';
import { execFileSync, execSync, spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
let playwright; try { playwright = createRequire(import.meta.url)('playwright'); } catch { playwright = createRequire(path.join(execSync('npm root -g', { encoding: 'utf8' }).trim(), 'x.js'))('playwright'); }
const R = path.resolve(process.argv[2] || 'fondateur', 'scripts/retoucher.py'), PYTHON = process.env.PYTHON || 'python3', env = { ...process.env };
delete env.CLAUDE_CODE_REMOTE;

const pause = ms => new Promise(r => setTimeout(r, ms)), aFermer = [];
let faux = 0;
const juge = (nom, vrai, detail = '') => { if (!vrai) faux++; console.log(`${vrai ? 'juste' : 'FAUX '} | ${nom}${vrai ? '' : ' | ' + (typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 600)}`); };
/** Attend qu'une chose soit vraie : une machine chargée prend son temps, un défaut ne passe jamais. */
const bientot = async (nom, faire, attendu, delai = 9000) => { let vu; for (const fin = Date.now() + delai; Date.now() < fin; await pause(150)) { try { vu = await faire(); } catch (e) { vu = e.message.split('\n')[0]; } if (attendu(vu)) return juge(nom, true); } juge(nom, false, vu); };
const projet = fichiers => { const d = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'fenetre-'))); aFermer.push(() => fs.rmSync(d, { recursive: true, force: true })); for (const [f, t] of Object.entries(fichiers)) { fs.mkdirSync(path.dirname(path.join(d, f)), { recursive: true }); fs.writeFileSync(path.join(d, f), t); } return d; };
const lire = (d, f) => fs.readFileSync(path.join(d, f), 'utf8');
const lancer = d => new Promise((ok, non) => { const p = spawn(PYTHON, ['-I', R, d, '--sans-ouvrir'], { env }); aFermer.push(() => p.kill('SIGTERM')); let s = '', e = ''; p.stderr.on('data', x => { e += x; }); p.stdout.on('data', x => { s += x; const m = /FENÊTRE (http\S+)/.exec(s); if (m) ok(m[1]); }); p.on('exit', c => non(new Error(`fini ${c} ${e}`))); });
const nav = await playwright.chromium.launch(); aFermer.push(() => nav.close());
const ouvrir = async (url, options = {}) => { const c = await nav.newContext({ viewport: { width: 1360, height: 860 }, locale: 'fr-FR', ...options }), page = await c.newPage(), erreurs = [], refus = []; page.on('pageerror', e => erreurs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && /Error/.test(m.text())) erreurs.push(m.text()); }); page.on('response', r => { if (r.status() === 403) refus.push(new URL(r.url()).pathname); }); await page.goto(url); return { page, erreurs, refus }; };

const REDESSINE = `const titre = 'Des fleurs fraîches', textes = ['Livrées le jour même.', 'Ouvert dès neuf heures.'];
let places = 12;
const dessiner = () => { document.querySelector('main').innerHTML = '<h1>' + titre + '</h1>' + textes.map(t => '<p>' + t + '</p>').join('') + \`<p>Il reste \${places} places pour l’atelier</p>\`; };
dessiner(); setInterval(dessiner, 500);
`;
const PAGE = '<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Fleurs de Lou</title><style>:root { --rose: #a03050; } h1 { color: var(--rose); font-size: 40px; }</style></head><body><main></main><script src="app.js"></script></body></html>\n';

const scenarios = {
  async 'page qui se redessine deux fois par seconde'() {
    const d = projet({ 'index.html': PAGE, 'app.js': REDESSINE }), { page, erreurs, refus } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first();
    await vue.locator('h1').click();
    await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Des fleurs fraîches');
    await zone.fill(''); await zone.pressSequentially('Des bouquets du matin', { delay: 110 });   // plus de deux secondes : la page se redessine quatre fois sous les doigts
    await bientot('le titre est dans le code', () => lire(d, 'app.js'), t => t.includes("titre = 'Des bouquets du matin'"));
    await pause(1500); juge('le panneau est resté sur le titre', await zone.inputValue().catch(() => '') === 'Des bouquets du matin', await page.locator('#contenu').innerText());
    await vue.locator('p').first().click(); await bientot('le texte suivant est choisi', () => zone.inputValue(), v => v === 'Livrées le jour même.');
    await zone.fill('Livrées ce soir.'); await vue.locator('p').nth(1).click();   // choisir aussitôt autre chose fait partir l'écriture en attente
    await bientot('le texte est dans le code', () => lire(d, 'app.js'), t => t.includes("'Livrées ce soir.'"));
    await bientot('le troisième est choisi', () => zone.inputValue(), v => v === 'Ouvert dès neuf heures.');
    await vue.locator('html').click({ position: { x: 600, y: 600 } }); await bientot('un clic dans le vide rend la liste', () => page.locator('#contenu').innerText(), t => /Tout ce qui se voit/.test(t));
    await vue.locator('p').nth(2).click(); const fixe = page.locator('#contenu .trous input');
    await bientot('la phrase calculée montre ce qui se change', () => fixe.evaluateAll(l => l.map(x => x.value)), v => v.includes('places pour l’atelier'));
    await fixe.last().fill('places samedi'); await bientot('elle est dans le code', () => lire(d, 'app.js'), t => t.includes('${places} places samedi</p>'));
    let tenue = true; for (let i = 0; i < 12; i++) { tenue &&= (await vue.locator('p').nth(2).innerText()) === 'Il reste 12 places samedi'; await pause(100); }
    juge('l’écran la montre, même redessiné', tenue, await vue.locator('p').nth(2).innerText());
    await page.locator('#souhait').click(); await bientot('la page relue la calcule', () => vue.locator('p').nth(2).innerText(), t => t === 'Il reste 12 places samedi');
    juge('la clé reste invisible à la page', await vue.locator('body').evaluate(() => document.cookie) === '', ''); juge('aucun refus, aucune erreur', !refus.length && !erreurs.length, [refus, erreurs]);
  },
  async 'clic suivi aussitôt de la frappe, quand la page se redessine et que l’ordinateur est lent'() {
    const d = projet({ 'index.html': PAGE, 'app.js': REDESSINE }), { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first();
    await page.route('**/quoi', async r => { await pause(120 + Math.random() * 380); await r.continue(); });   // la réponse arrive avant, pendant ou après le redessin
    const code = () => [/titre = '(.*?)'/, /textes = \['(.*?)'/].map(x => x.exec(lire(d, 'app.js'))[1]), attendu = code();
    await page.evaluate(() => { window.gestes = 0; addEventListener('message', e => { if (e.data?.retouche === 'choisi' && !e.data.suite && !e.data.meme) window.gestes++; }); });
    await vue.locator('h1').click(); await zone.waitFor();
    for (let i = 1; i <= 8; i++) {
      attendu[i % 2] = `Texte numéro ${i}`;
      await vue.locator(i % 2 ? 'p' : 'h1').first().click(); await page.waitForFunction(n => window.gestes > n, i);
      await zone.fill(attendu[i % 2]);   // dès que le clic est connu, sans regarder ce que montre le panneau
      await bientot(`${i} : dans le code, chaque texte est à sa place`, code, c => c.join() === attendu.join());
    }
    await bientot('l’écran dit la même chose', () => vue.locator('h1, p').allInnerTexts(), l => l.slice(0, 2).join() === attendu.join()); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'mot présent à plusieurs endroits'() {
    const page_ = (autre, reste) => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${autre}</title></head><body><nav><a href="index.html">Nos pains</a> <a href="contact.html">Nous</a></nav><main>${reste}</main></body></html>\n`;
    const d = projet({ 'index.html': page_('Accueil', '<ul></ul><script src="app.js"></script>'), 'contact.html': page_('Contact', '<p>Venez nous voir.</p>'), 'app.js': `const carte = [{ nom: 'Café noisette' }, { nom: 'Café noisette' }, { nom: 'Café' }];\ndocument.querySelector('ul').innerHTML = carte.map(c => '<li>' + c.nom + '</li>').join('');\n` });
    const { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), taper = async (debut, suite) => { await zone.fill(debut); await pause(1100); await zone.press('End'); await zone.pressSequentially(suite, { delay: 40 }); };   // la pause écrit un mot qui existe aussi ailleurs
    await vue.locator('li').first().click(); await page.locator('#contenu select').selectOption('*'); await taper('Café', ' crème');
    await bientot('changé partout, sauf là où le mot était différent', () => lire(d, 'app.js').split('\n')[0], t => t === "const carte = [{ nom: 'Café crème' }, { nom: 'Café crème' }, { nom: 'Café' }];");
    await vue.locator('nav a').first().click(); await bientot('le menu est choisi', () => zone.inputValue(), v => v === 'Nos pains'); await taper('Nous', ' trouver');
    for (const f of ['index.html', 'contact.html']) await bientot(`${f} : seul le bon lien du menu a changé`, () => /<nav>(.*)<\/nav>/.exec(lire(d, f))[1].replace(/<[^>]+>/g, '|'), t => t === '|Nous trouver| |Nous|');
    juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'bouton redessiné sous le doigt'() {
    const d = projet({ 'index.html': PAGE, 'app.js': REDESSINE }), { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), taille = () => +/font-size: ([\d.]+)px/.exec(lire(d, 'index.html'))[1], plus = page.locator('#contenu [aria-label="Taille du texte : Plus grand"]');
    await page.evaluate(() => addEventListener('message', e => { if (e.data?.retouche === 'choisi') window.dernier = e.data.d; }));
    await vue.locator('h1').click(); await plus.waitFor(); const avant = taille(), b = await plus.boundingBox();
    await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2); await page.mouse.down();
    await vue.locator('html').evaluate((_, d) => parent.postMessage({ retouche: 'choisi', meme: true, d }, '*'), await page.evaluate(() => window.dernier)); await pause(150); await page.mouse.up();
    await bientot('le geste compte quand même', taille, t => t > avant); await pause(800); const milieu = taille();
    // Safari, sur Mac : un bouton ne prend pas le curseur, le champ le perd sans dire où il va
    await page.evaluate(() => document.addEventListener('mousedown', e => { if (e.target.closest('button')) { e.preventDefault(); document.activeElement.blur(); } }, true));
    const zone = page.locator('#contenu textarea').first(); await zone.fill(''); await zone.pressSequentially('Roses du jour', { delay: 90 }); await plus.click({ delay: 180 });
    await bientot('même en quittant un champ', taille, t => t > milieu); await bientot('et le texte tapé est gardé', () => lire(d, 'app.js'), t => t.includes("titre = 'Roses du jour'")); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'logo, menu et lien d’un site de trois pages'() {
    const IMAGE = c => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="${c}"/></svg>`), PAGES = { 'index.html': '', 'contact.html': '', 'blog/un.html': '../' };
    const site = () => projet({ 'logo.svg': IMAGE('red'), ...Object.fromEntries(Object.entries(PAGES).map(([f, h]) => [f, `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Page ${f}</title></head><body><header><img src="${h}logo.svg" alt="Fleurs de Lou" width="40" height="40"><nav><a href="${h}contact.html">Nous écrire</a> <a href="https://fleurs.example/ancien">Réseau</a></nav></header><main><h1>Page ${f}</h1><img src="${h}logo.svg" alt="Un grand logo" width="80" height="80"></main></body></html>\n`])) });
    const photo = path.join(site(), 'neuf.svg'), tete = (d, f) => lire(d, f).split('</header>'), changes = d => Object.entries(PAGES).map(([f, h]) => { const [t, reste] = tete(d, f); return [t.includes(`src="${h}neuf.svg"`), t.includes('>Écrivez-nous</a>'), t.includes('href="https://fleurs.example/neuf"'), reste.includes(`src="${h}logo.svg"`)].join(); }), TOUT = 'true,true,true,true';
    fs.writeFileSync(photo, IMAGE('blue'));
    for (const seule of [false, true]) {
      const d = site(), ou = seule ? 'page à emporter' : 'fenêtre', url = seule ? 'file://' + path.resolve(d, /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', d], { encoding: 'utf8', env }))[1].trim()) : await lancer(d);
      const { page, erreurs } = await ouvrir(url), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), aussi = page.locator('#contenu .case', { hasText: 'Changer aussi sur 2 autres pages' });
      await vue.locator('header img').click(); await bientot(`${ou} : la case est là, cochée`, () => aussi.first().locator('input').isChecked(), v => v === true);
      await page.locator('#contenu input[type=file]').setInputFiles(photo); await bientot(`${ou} : le logo change à l’écran`, () => vue.locator('header img').getAttribute('src'), v => /neuf|blob:|data:/.test(v));
      await vue.locator('nav a').first().click(); await bientot(`${ou} : le menu est choisi`, () => zone.inputValue(), v => v === 'Nous écrire'); await zone.fill('Écrivez-nous');
      await vue.locator('nav a').last().click(); const adresse = page.locator('#contenu input[inputmode=url]'); await bientot(`${ou} : l’adresse est là`, () => adresse.inputValue(), v => v === 'https://fleurs.example/ancien'); await adresse.fill('fleurs.example/neuf'); await adresse.press('Enter');
      if (seule) {
        await page.locator('#pages').selectOption('blog/un.html'); await bientot(`${ou} : l’autre page montre déjà les trois changements`, () => vue.locator('header').evaluate(h => [h.querySelector('img').src.slice(0, 5), h.querySelector('a').textContent, h.querySelector('a:last-child').href].join()), v => v === 'data:,Écrivez-nous,https://fleurs.example/neuf' || v === 'data:,Écrivez-nous,fleurs.example/neuf' || /data:,Écrivez-nous,.*fleurs\.example\/neuf$/.test(v));
        await vue.locator('nav a').first().click(); await bientot(`${ou} : là aussi, le mot du menu se change`, () => zone.inputValue(), v => v === 'Écrivez-nous');
        await page.locator('#terminer').click(); await bientot(`${ou} : le message est prêt`, () => page.locator('#fin textarea').inputValue(), t => /^fondateur-retouches /m.test(t));
        const message = path.join(d, 'message.txt'); fs.writeFileSync(message, await page.locator('#fin textarea').inputValue()); fs.mkdirSync(path.join(d, 'photos')); fs.copyFileSync(photo, path.join(d, 'photos/neuf.svg')); execFileSync(PYTHON, ['-I', R, 'appliquer', d, message, '--images', path.join(d, 'photos')], { env });
      }
      await bientot(`${ou} : les trois pages ont changé, en-tête seulement`, () => changes(d), v => v.every(x => x === TOUT)); juge(`${ou} : aucune erreur`, !erreurs.length, erreurs);
    }
  },
  async 'textes à côté d’une image, site en deux langues, retour sur les retouches d’hier'() {
    const image = '<img src="p.svg" alt="" width="30">', cas = [[`<ul><li>${image} <span>Pain de seigle</span></li></ul>`, 'Pain de seigle'], [`<ul><li><input type="checkbox"> <span>Acheter du lait</span></li></ul>`, 'Acheter du lait'], [`<p>${image} <strong>Camille Durand</strong></p>`, 'Camille Durand'], [`<h2>${image} <span>Nos recettes</span></h2>`, 'Nos recettes'],
      ['<table><tr><td><span>Facture 12</span> <button>Ouvrir</button></td></tr></table>', 'Facture 12'], ['<ul><li><strong>Étape une</strong><p>Choisir son pain</p></li></ul>', 'Étape une']];
    const d = projet({ 'p.svg': '<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30"><rect width="30" height="30" fill="#a03050"/></svg>', 'index.html': `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Gîte des Hêtres</title></head><body><h1 data-t="titre">Dormir au calme</h1><a href="#" data-t="ecrire">Contact</a>\n${cas.map(c => c[0]).join('\n')}\n<script>
const T = { fr: { titre: 'Dormir au calme', ecrire: 'Contact' }, en: { titre: 'Quiet nights', ecrire: 'Contact' } };
const changer = l => { document.documentElement.lang = l; for (const e of document.querySelectorAll('[data-t]')) e.textContent = T[l][e.dataset.t]; }; changer(localStorage.getItem('langue') || 'fr');
</script></body></html>\n` }), code = () => lire(d, 'index.html');
    let { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(); const passe = page;
    for (const [, t] of cas) { await vue.getByText(t, { exact: true }).click(); await bientot(`« ${t} » se change`, () => zone.inputValue(), v => v === t); }
    await zone.fill('Première étape'); await bientot('il est dans le code', code, t => t.includes('<strong>Première étape</strong>'));
    await vue.locator('h1').click(); await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Dormir au calme'); await zone.fill("Dormir à l'orée du bois");
    await bientot('le titre change dans la page et dans son dictionnaire, en français', code, t => t.includes(">Dormir à l'orée du bois</h1>") && t.includes("fr: { titre: 'Dormir à l\\'orée du bois'") && t.includes("titre: 'Quiet nights'"));
    await vue.locator('h1').evaluate(() => { localStorage.setItem('langue', 'en'); location.reload(); }); await bientot('la page passe en anglais', () => vue.locator('h1').innerText(), t => t === 'Quiet nights');
    await vue.locator('h1').click(); await bientot('le titre anglais est choisi', () => zone.inputValue(), v => v === 'Quiet nights'); await zone.fill('Sleep by the woods'); await bientot('seul l’anglais change', code, t => t.includes("en: { titre: 'Sleep by the woods'") && t.includes("fr: { titre: 'Dormir"));
    await page.locator('#terminer').click(); await page.locator('#fin h2').waitFor(); juge('aucune erreur', !erreurs.length, erreurs);
    ({ page, erreurs } = await ouvrir(await lancer(d))); await page.locator('#projet').waitFor(); await page.getByText('Historique', { exact: true }).click();
    await bientot('rouverte, la fenêtre dit où sont les retouches d’hier', () => page.locator('#contenu').innerText(), t => /une autre fois/.test(t)); await passe.close(); juge('aucune erreur à la réouverture', !erreurs.length, erreurs);
  },
  async 'données gardées par l’application dans le navigateur'() {
    const page_ = programme => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Miels</title></head><body><h1>Nos miels</h1><ul id="l"></ul><script>\nconst MIELS = [\n  { id: 1, nom: 'Acacia', prix: 8, stock: 12 },\n  { id: 2, nom: 'Sapin', prix: 9.5, stock: 4 },\n];\nconst dessiner = l => { document.querySelector('#l').innerHTML = l.map(m => '<li><b>' + m.nom + '</b> <span>' + m.prix.toFixed(2).replace('.', ',') + ' €</span></li>').join(''); };\n${programme}\n</script></body></html>\n`;
    for (const [ou, programme] of [['localStorage', "const g = JSON.parse(localStorage.getItem('miels')) || { le: 1, liste: MIELS }; localStorage.setItem('miels', JSON.stringify(g)); dessiner(g.liste);"], ['IndexedDB', "const o = indexedDB.open('miels', 1); o.onupgradeneeded = () => { const s = o.result.createObjectStore('l', { keyPath: 'id' }); for (const m of MIELS) s.add(m); }; o.onsuccess = () => { o.result.transaction('l').objectStore('l').getAll().onsuccess = e => dessiner(e.target.result); };"]]) {
      const d = projet({ 'index.html': page_(programme) }), { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), avis = page.locator('#contenu .alerte'), ecran = () => vue.locator('#l').innerText();
      await vue.getByText('8,00 €').click(); const prix = page.locator('#contenu .donnee input'); await bientot(`${ou} : le prix est choisi`, () => prix.inputValue(), v => v === '8,00'); juge(`${ou} : rien à signaler avant`, await avis.count() === 0); await prix.fill('12'); await prix.press('Enter');
      await bientot(`${ou} : le prix est dans le code`, () => lire(d, 'index.html'), t => t.includes("nom: 'Acacia', prix: 12,")); await bientot(`${ou} : la page montre encore l’ancien, et la fenêtre le dit`, async () => [await ecran(), await avis.innerText()].join(' '), t => t.includes('Acacia 8,00 €') && /garde ses données dans ce navigateur.*« Acacia »/.test(t));
      await page.getByRole('button', { name: 'Repartir des données du code' }).click(); await bientot(`${ou} : repartie du code, elle montre le nouveau`, ecran, t => t.includes('Acacia 12,00 €')); await bientot(`${ou} : l’avis disparaît`, () => avis.count(), n => n === 0); juge(`${ou} : aucune erreur`, !erreurs.length, erreurs);
    }
  },
  async 'numéro de téléphone changé partout'() {
    const page_ = corps => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Delvaux</title></head><body><header><a href="tel:+33536494567">05 36 49 45 67</a></header><main>${corps}</main><footer><a href="tel:+33536494567">05 36 49 45 67</a></footer></body></html>\n`;
    const site = () => projet({ 'index.html': page_('<h1>Le bon pain</h1><p>Ouvert dès 7 h. <a href="https://wa.me/33536494567">Écrivez-nous</a></p>'), 'contact.html': page_('<h1>Contact</h1><p>Appelez le 05 36 49 45 67.</p>') });
    const compte = (d, re) => ['index.html', 'contact.html'].map(f => (lire(d, f).match(re) || []).length).join();
    for (const seule of [false, true]) {
      const d = site(), avant = lire(d, 'index.html') + lire(d, 'contact.html'), ou = seule ? 'page à emporter' : 'fenêtre', url = seule ? 'file://' + path.resolve(d, /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', d], { encoding: 'utf8', env }))[1].trim()) : await lancer(d);
      const { page, erreurs } = await ouvrir(url), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), liens = () => vue.locator('header a, footer a').evaluateAll(l => l.map(a => `${a.getAttribute('href')} ${a.textContent}`).join('|')), NEUF = 'tel:+33536498877 05 36 49 88 77|tel:+33536498877 05 36 49 88 77';
      await vue.locator('header a').click(); await bientot(`${ou} : le numéro est choisi`, () => zone.inputValue(), v => v === '05 36 49 45 67'); await bientot(`${ou} : la case est cochée d’office`, () => page.locator('#contenu .case input').first().isChecked(), v => v === true);
      await zone.press('End'); for (let i = 0; i < 5; i++) await zone.press('Backspace'); await pause(1000); if (!seule) await bientot(`${ou} : incomplet, il ne touche ni les liens, ni les pieds de page, ni WhatsApp`, () => compte(d, /36 49 45 67|33536494567/g), v => v === '4,4');
      for (const x of ['8', '8 ', '77']) { await zone.pressSequentially(x, { delay: 60 }); await pause(700); }
      await bientot(`${ou} : à l’écran, en-tête et pied de page, texte et lien`, liens, v => v === NEUF);
      if (seule) {
        await page.locator('#pages').selectOption('contact.html'); await bientot(`${ou} : l’autre page le montre déjà`, async () => [await liens(), await vue.locator('main p').innerText()].join(), v => v === NEUF + ',Appelez le 05 36 49 88 77.');
        await page.locator('#terminer').click(); await bientot(`${ou} : le message est prêt`, () => page.locator('#fin textarea').inputValue(), t => /^fondateur-retouches /m.test(t));
        const message = path.join(d, 'message.txt'); fs.writeFileSync(message, await page.locator('#fin textarea').inputValue()); execFileSync(PYTHON, ['-I', R, 'appliquer', d, message], { env });
      }
      await bientot(`${ou} : plus aucun ancien numéro dans le code`, () => compte(d, /36 49 45 67|33536494567/g) + ' ' + compte(d, /36 49 88 77|33536498877/g), v => v === '0,0 5,5');
      if (!seule) { await page.locator('#annuler').click(); await bientot(`${ou} : un seul « Annuler » rend tout`, () => lire(d, 'index.html') + lire(d, 'contact.html'), t => t === avant); }
      juge(`${ou} : aucune erreur`, !erreurs.length, erreurs);
    }
  },
  async 'deux onglets, et Claude dans la même phrase'() {
    const d = projet({ 'index.html': PAGE.replace('<main></main><script src="app.js"></script>', '<main><p>Pain de seigle, 4 euros.</p><p>Pain aux noix, 5 euros.</p></main>') }), url = await lancer(d), A = await ouvrir(url), B = await ouvrir(url), code = () => /<main><p>(.*?)<\/p>/.exec(lire(d, 'index.html'))[1];
    const un = o => ({ vue: o.page.frameLocator('#vue'), zone: o.page.locator('#contenu textarea').first() }), a = un(A), b = un(B);
    for (const x of [b, a]) { await x.vue.locator('p').first().click(); await bientot('la phrase est choisie', () => x.zone.inputValue(), v => v === 'Pain de seigle, 4 euros.'); }
    await a.zone.press('End'); await a.zone.pressSequentially(' Bien cuit.', { delay: 40 }); await bientot('le premier onglet écrit', code, t => t === 'Pain de seigle, 4 euros. Bien cuit.');
    await bientot('le second montre la nouvelle phrase, curseur dedans', () => b.zone.evaluate(z => `${z.value}${document.activeElement === z ? '|' : ''}`), v => v === 'Pain de seigle, 4 euros. Bien cuit.|');
    await b.zone.press('End'); await b.zone.pressSequentially(' Tranché.', { delay: 40 }); await bientot('le second continue la phrase, rien n’est perdu', code, t => t === 'Pain de seigle, 4 euros. Bien cuit. Tranché.');
    await bientot('le premier suit', () => a.zone.inputValue(), v => v === 'Pain de seigle, 4 euros. Bien cuit. Tranché.'); fs.writeFileSync(path.join(d, 'index.html'), lire(d, 'index.html').replace('seigle,', 'seigle complet,'));
    await bientot('Claude change un mot : le champ le montre', () => a.zone.inputValue(), v => v === 'Pain de seigle complet, 4 euros. Bien cuit. Tranché.'); await a.zone.press('End'); await a.zone.pressSequentially(' Merci.', { delay: 40 });
    await bientot('le mot de Claude et la suite tapée sont dans le code', code, t => t === 'Pain de seigle complet, 4 euros. Bien cuit. Tranché. Merci.'); juge('aucune erreur', !A.erreurs.length && !B.erreurs.length, [A.erreurs, B.erreurs]);
  },
  async 'deux boutons au même texte, et un bloc remonté'() {
    const B = '<button>Ajouter</button>', d = projet({ 'index.html': PAGE.replace('<main></main><script src="app.js"></script>', `<main><section><h2>Roses</h2>${B}</section><section><h2>Lilas</h2>${B}</section></main>`) }), { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), code = () => lire(d, 'index.html').match(/<main>.*<\/main>/s)[0].replace(/<\/?(?:main|section)>/g, '');
    await vue.locator('button').nth(1).click(); await bientot('le second bouton est choisi', () => zone.inputValue(), v => v === 'Ajouter');
    await pause(1500);   // les fichiers sont surveillés au plus tard une demi-seconde après l'ouverture : sur une machine chargée, ce programme va plus vite que n'importe qui
    fs.writeFileSync(path.join(d, 'index.html'), lire(d, 'index.html').replace(/Ajouter(?=<\/button><\/section><\/main>)/, 'Commander')); await bientot('Claude le change : le panneau reste sur lui', () => zone.inputValue(), v => v === 'Commander');
    await zone.press('End'); await zone.pressSequentially(' du lilas', { delay: 60 }); await bientot('la suite va au bon bouton', code, t => t === '<h2>Roses</h2><button>Ajouter</button><h2>Lilas</h2><button>Commander du lilas</button>');
    await vue.locator('h2').nth(1).click(); await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Lilas'); await page.locator('#contenu button', { hasText: 'Partie' }).first().click(); await page.locator('#contenu button', { hasText: /^Monter$/ }).click();
    await bientot('le bloc est passé devant', code, t => t === '<h2>Lilas</h2><button>Commander du lilas</button><h2>Roses</h2><button>Ajouter</button>'); await bientot('il est toujours choisi', () => page.locator('#contenu').innerText(), t => /Lilas|Commander du lilas/.test(t) || /Partie/.test(t)); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'image et lien écrits par un programme'() {
    const rond = c => `<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60"><circle r="28" cx="40" cy="30" fill="${c}"/></svg>`, d = projet({ 'img/four.svg': rond('#a03050'), 'index.html': PAGE, 'app.js': "const main = document.querySelector('main');\nmain.innerHTML = `<h1>L’atelier</h1><img src=\"img/four.svg\" alt=\"L'équipe devant le four\" width=\"80\" height=\"60\">\n  <p><a href=\"carte.html\">Voir la carte</a> ou <a href=\"carte.html\">Réserver</a></p>`;\n" });
    const { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), code = () => lire(d, 'app.js'), depart = code(); await vue.locator('img').click();
    await page.locator('#contenu input[type=file]').setInputFiles({ name: 'neuf.svg', mimeType: 'image/svg+xml', buffer: Buffer.from(rond('#17703d')) }); await bientot('l’image change dans le programme, à côté de l’ancienne', code, t => t.includes('src="img/neuf.svg"') && fs.existsSync(path.join(d, 'img/neuf.svg')));
    await bientot('elle se voit à l’écran', () => vue.locator('img').evaluate(e => e.getAttribute('src') + ' ' + e.naturalWidth), v => v === 'img/neuf.svg 80');
    await vue.locator('a').nth(1).click(); const lien = page.locator('#contenu input[type=text], #contenu input[type=url]').first(); await bientot('l’adresse du lien est proposée', () => lien.inputValue(), v => v === 'carte.html'); await lien.fill('reserver.html'); await lien.press('Tab');
    await bientot('ce lien change, l’autre garde la sienne', code, t => t.includes('<a href="carte.html">Voir la carte</a> ou <a href="reserver.html">Réserver</a>')); for (let k = 0; k < 2; k++) { await page.locator('#annuler').click(); await pause(900); } await bientot('annuler rend le programme de départ', code, t => t === depart); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'bandeau qui change de texte tout seul'() {
    const MOTS = ['Livraison offerte', 'Ouvert le dimanche', 'Pain bio'], ligne = l => `const MOTS = [${l.map(x => `'${x}'`).join(', ')}];`;
    const d = projet({ 'index.html': PAGE, 'app.js': `${ligne(MOTS)}\nlet i = 0; document.querySelector('main').innerHTML = '<p></p>'; const tourner = () => { document.querySelector('main p').textContent = MOTS[i++ % 3]; }; tourner(); setInterval(tourner, 900);\n` });
    const { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(); await vue.locator('main p').click(); await bientot('un de ses textes est choisi', () => zone.inputValue(), v => MOTS.includes(v)); const choisi = await zone.inputValue(); await zone.press('End');
    let tenu = true; for (let k = 0; k < 24; k++) { tenu &&= await zone.inputValue() === choisi; await pause(120); } juge('le champ garde le texte choisi, pendant que le bandeau tourne', tenu, await zone.inputValue()); await zone.pressSequentially(' à Sète', { delay: 60 });
    await bientot('lui seul change dans le code', () => lire(d, 'app.js').split('\n')[0], t => t === ligne(MOTS.map(x => x === choisi ? `${x} à Sète` : x))); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'page à emporter rouverte : photos, nom en deux morceaux, photo collée'() {
    const d = projet({ 'pain.svg': '<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60"><rect width="60" height="60" fill="#a03050"/></svg>', 'index.html': '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Martin Dupont, boulanger</title></head><body><header><a>Martin <span>Dupont</span></a></header><h1>Chez Martin Dupont</h1><img src="pain.svg" alt="Pain" width="60" height="60"></body></html>\n' });
    const url = 'file://' + path.resolve(d, /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', d], { encoding: 'utf8', env }))[1].trim()), c = await nav.newContext({ viewport: { width: 1360, height: 860 }, locale: 'fr-FR' }), erreurs = [], nouvelle = async () => { const p = await c.newPage(); p.on('pageerror', e => erreurs.push(e.message)); await p.goto(url); await p.frameLocator('#vue').locator('h1').waitFor(); return p; };
    let page = await nouvelle(), vue = page.frameLocator('#vue'); const zone = () => page.locator('#contenu textarea').first(), image = () => vue.locator('img').getAttribute('src');
    await vue.locator('h1').click(); await bientot('le titre est choisi', () => zone().inputValue(), v => v === 'Chez Martin Dupont'); await zone().fill('Le pain de Martin Dupont');
    await vue.locator('img').click(); await page.locator('#contenu input[type=file]').setInputFiles({ name: 'neuf.svg', mimeType: 'image/svg+xml', buffer: Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60"><circle r="30" cx="30" cy="30" fill="#17703d"/></svg>') }); await bientot('la photo change à l’écran', image, v => /^(data|blob):/.test(v)); const photo = await image(); await pause(900);
    await page.close(); page = await nouvelle(); vue = page.frameLocator('#vue'); await bientot('rouverte, elle a gardé le texte et la photo', async () => [await vue.locator('h1').innerText(), await image()].join('|'), v => v.startsWith('Le pain de Martin Dupont|') && /^\S+\|?(data|blob):|\|(data|blob):/.test(v) && (photo.startsWith('blob:') || v.endsWith(photo)));
    await page.getByText('Page', { exact: true }).first().click(); const champs = page.locator('#contenu input[type=text]'); await bientot('le nom actuel est proposé', () => champs.first().inputValue(), v => v === 'Martin Dupont'); await champs.nth(1).fill('Lune Bleue'); await page.getByRole('button', { name: 'Changer partout' }).click();
    await bientot('le nom change dans le titre', () => vue.locator('h1').innerText(), t => t === 'Le pain de Lune Bleue'); await bientot('le logo en deux morceaux est signalé', () => page.locator('#contenu').innerText(), t => /deux morceaux/.test(t));
    await vue.locator('h1').click(); await bientot('le titre est repris', () => zone().inputValue(), v => v === 'Le pain de Lune Bleue'); const colle = await zone().evaluate(z => { const t = new DataTransfer(); t.items.add(new File([new Uint8Array(8)], 'IMG_4821.jpg', { type: 'image/jpeg' })); t.setData('text/plain', 'IMG_4821.jpg'); z.dispatchEvent(new ClipboardEvent('paste', { clipboardData: t, bubbles: true, cancelable: true })); return z.value; }); juge('une photo collée dans un champ n’y laisse pas son nom de fichier', !colle.includes('IMG_4821'), colle);
    juge('aucune erreur', !erreurs.length, erreurs); await c.close();
  },
  async 'le nom du site, changé en cliquant dessus'() {
    const tete = (t, plus = '') => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta property="og:site_name" content="Fleurs de Brume"><title>${t} | Fleurs de Brume</title></head><body><header><a class="nom" href="index.html">Fleurs de Brume</a></header>${plus}<footer><p>© Fleurs de Brume</p></footer></body></html>\n`;
    const fichiers = { 'index.html': tete('Accueil', '<h1>Bienvenue chez Fleurs de Brume, à Nantes</h1><p class="a">La brume du matin.</p>'), 'contact.html': tete('Contact', '<h1>Nous écrire</h1>') }, compte = (d, x) => Object.keys(fichiers).reduce((n, f) => n + lire(d, f).split(x).length - 1, 0);
    const d = projet(fichiers), { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), offre = page.locator('#contenu .reste'), bouton = page.getByRole('button', { name: /^Mettre « .+ » partout$/ });
    await vue.locator('p.a').click(); await zone.fill('La brume du soir.'); await bientot('un autre texte est écrit', () => lire(d, 'index.html'), t => t.includes('La brume du soir.')); juge('il ne propose rien', !await bouton.count(), await page.locator('#contenu').innerText());
    await vue.locator('h1').click(); await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Bienvenue chez Fleurs de Brume, à Nantes'); await zone.fill('Bienvenue chez Fleurs de Lune, à Nantes');
    await bientot('la fenêtre dit combien il en reste, et propose', () => offre.innerText(), t => t.startsWith('« Fleurs de Brume » est encore écrit à 8 autres endroits.') && /Mettre « Fleurs de Lune » partout/.test(t));
    juge('rien d’autre n’a changé avant son accord', compte(d, 'Fleurs de Brume') === 8, String(compte(d, 'Fleurs de Brume'))); await bouton.click();
    await bientot('tout le site porte le nouveau nom', () => `${compte(d, 'Fleurs de Brume')} ${compte(d, 'Fleurs de Lune')}`, t => t === '0 9'); await bientot('la page le montre', () => vue.locator('header').innerText(), t => t.trim() === 'Fleurs de Lune');
    await bientot('le titre est resté choisi', () => zone.inputValue(), v => v === 'Bienvenue chez Fleurs de Lune, à Nantes'); juge('la proposition a disparu', !await bouton.count());
    await page.locator('#annuler').click(); await bientot('un seul geste l’annule', () => compte(d, 'Fleurs de Brume'), n => n === 8); juge('aucune erreur', !erreurs.length, erreurs);
    const e = projet(fichiers), url = 'file://' + path.resolve(e, /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', e], { encoding: 'utf8', env }))[1].trim()), c = await nav.newContext({ viewport: { width: 1360, height: 860 }, locale: 'fr-FR' }), p = await c.newPage(), fautes = []; p.on('pageerror', x => fautes.push(x.message)); await p.goto(url);
    const la = p.frameLocator('#vue'), champ = p.locator('#contenu textarea').first(); await la.locator('header .nom').click(); await bientot('page à emporter : le nom est choisi', () => champ.inputValue(), v => v === 'Fleurs de Brume'); await champ.fill('Fleurs de Lune');
    await bientot('elle propose aussi', () => p.locator('#contenu .reste').innerText(), t => t.startsWith('« Fleurs de Brume » est encore écrit ailleurs.')); await p.getByRole('button', { name: 'Mettre « Fleurs de Lune » partout' }).click(); await bientot('le titre suit', () => la.locator('h1').innerText(), t => t === 'Bienvenue chez Fleurs de Lune, à Nantes');
    await p.getByRole('button', { name: 'Terminer' }).first().click(); const message = await p.locator('textarea[readonly], pre').first().evaluate(x => x.value ?? x.textContent); fs.writeFileSync(path.join(e, 'message.txt'), message);
    const sortie = execFileSync(PYTHON, ['-I', R, 'appliquer', e, path.join(e, 'message.txt')], { encoding: 'utf8', env }); juge('son message change tout le site', compte(e, 'Fleurs de Brume') === 0 && compte(e, 'Fleurs de Lune') === 9, sortie); juge('aucune erreur dans la page', !fautes.length, fautes); await c.close();
  },
  async 'un « à compléter » rempli une fois'() {
    const page_ = (t, corps) => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${t} | Fleurs de Brume</title></head><body>${corps}<footer>[à compléter : téléphone]</footer></body></html>`;
    const d = projet({ 'index.html': page_('Accueil', '<h1>Fleurs de Brume</h1><p class="a">Appelez le [à compléter : téléphone].</p><p class="b">Ouvert [à compléter]</p><p class="c">Livré [à compléter]</p>'), 'contact.html': page_('Contact', '<h1>Nous écrire</h1>') });
    const { page, erreurs } = await ouvrir(await lancer(d)), vue = page.frameLocator('#vue'), zone = page.locator('#contenu textarea').first(), offre = page.locator('#contenu .reste'), bouton = page.getByRole('button', { name: /^Mettre « .+ » partout$/ });
    await vue.locator('p.b').click(); await bientot('la phrase est choisie', () => zone.inputValue(), v => v === 'Ouvert [à compléter]'); await zone.fill('Ouvert le samedi'); await bientot('elle est écrite', () => lire(d, 'index.html'), t => t.includes('Ouvert le samedi')); juge('« [à compléter] » seul : rien n’est proposé', !await bouton.count() && lire(d, 'index.html').includes('Livré [à compléter]'));
    await vue.locator('p.a').click(); await bientot('le numéro est choisi', () => zone.inputValue(), v => v.startsWith('Appelez le [')); await zone.fill('Appelez le 02 61 91 00 00.');
    await bientot('elle dit où il manque encore', () => offre.innerText(), t => t.startsWith('« [à compléter : téléphone] » est encore écrit à 2 autres endroits.')); await bouton.click();
    await bientot('le numéro est partout', () => ['index.html', 'contact.html'].map(f => lire(d, f).split('02 61 91 00 00').length - 1).join(), t => t === '2,1'); await page.locator('[data-o=histoire]').click(); await bientot('l’historique le dit', () => page.locator('#contenu').innerText(), t => t.includes('Complété partout'));
    juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'fenêtre affichée dans la page d’un autre programme'() {
    const d = projet({ 'index.html': PAGE.replace('<main></main><script src="app.js"></script>', '<h1>Bonjour</h1>') }), url = await lancer(d);
    const s = http.createServer((_, r) => { r.setHeader('Content-Type', 'text/html; charset=utf-8'); r.end(`<!doctype html><title>Éditeur</title><iframe src="${url}" style="width:100%;height:95vh;border:0"></iframe>`); }); await new Promise(r => s.listen(0, 'localhost', r)); aFermer.push(() => s.close());
    const { page, refus } = await ouvrir(`http://localhost:${s.address().port}`), dedans = page.frameLocator('iframe'), vue = dedans.frameLocator('#vue');
    await bientot('la page s’affiche sans cookie', () => vue.locator('h1').innerText(), t => t === 'Bonjour'); juge('elle avait d’abord été refusée', refus.length > 0, refus);
    await vue.locator('h1').click(); await dedans.locator('#contenu textarea').first().fill('Bonsoir'); await bientot('le changement est dans le code', () => lire(d, 'index.html'), t => t.includes('<h1>Bonsoir</h1>'));
  },
  async 'page à emporter d’une application qui garde des données'() {
    const d = projet({ 'index.html': `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Mes colis</title></head><body><h1>Mes colis</h1><p id="n">…</p><button>Ajouter</button><script>
const garde = JSON.parse(localStorage.getItem('reglages') || '{"visites":0}'); garde.visites++; localStorage.setItem('reglages', JSON.stringify(garde));
const ouverte = indexedDB.open('colis', 1); ouverte.onupgradeneeded = () => ouverte.result.createObjectStore('liste', { keyPath: 'id', autoIncrement: true });
ouverte.onsuccess = () => { const compter = () => { ouverte.result.transaction('liste').objectStore('liste').count().onsuccess = e => { document.querySelector('#n').textContent = e.target.result + ' colis rangés'; }; };
  document.querySelector('button').onclick = () => { const t = ouverte.result.transaction('liste', 'readwrite'); t.objectStore('liste').add({ le: Date.now() }); t.oncomplete = compter; }; compter(); };
</script></body></html>\n` });
    const f = /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', d], { encoding: 'utf8', env }))[1].trim(), { page, erreurs } = await ouvrir('file://' + (path.isAbsolute(f) ? f : path.join(d, f)), { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), vue = page.frameLocator('#vue');
    await bientot('l’application s’ouvre, vide', () => vue.locator('#n').innerText(), t => t === '0 colis rangés');
    await page.locator('[data-mode=utiliser]').tap(); await vue.locator('button').tap(); await vue.locator('button').tap(); await bientot('elle marche', () => vue.locator('#n').innerText(), t => t === '2 colis rangés'); await page.locator('[data-mode=retoucher]').tap();
    await vue.locator('h1').tap(); const zone = page.locator('#contenu textarea').first(); await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Mes colis'); await zone.fill('Colis de Lou');
    await bientot('l’écran le montre', () => vue.locator('h1').innerText(), t => t === 'Colis de Lou'); await page.locator('#terminer').tap(); await bientot('le message est prêt', () => page.locator('#fin textarea').inputValue(), t => /^fondateur-retouches /m.test(t));
    const message = path.join(d, 'message.txt'); fs.writeFileSync(message, await page.locator('#fin textarea').inputValue()); execFileSync(PYTHON, ['-I', R, 'appliquer', d, message], { env });
    juge('le message s’écrit dans le code', lire(d, 'index.html').includes('<h1>Colis de Lou</h1>'), lire(d, 'index.html')); juge('aucune erreur', !erreurs.length, erreurs);
  },
  async 'page à emporter d’un programme découpé en modules'() {
    const PIEGE = '</script> 100 % #1 a\\b "c" & ‘d’ <b> 📦', d = projet({
      'index.html': '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Épicerie</title></head><body><main></main><script type="module" src="src/app.js"></script></body></html>\n',
      'src/app.js': "import { TITRE, piege } from './textes.js';\nimport { total } from \"./calculs/total.js\";\nconst trouver = x => document.querySelector(x);\ntrouver('main').innerHTML = `<h1>${TITRE}</h1><p id=\"t\">Total : ${total(12.5, 7)} €</p><p id=\"p\"></p><button>Plus</button><p id=\"s\"></p>`;\ntrouver('#p').textContent = piege;\ntrouver('button').onclick = async () => { trouver('#s').textContent = (await import('./suite.js')).default; };\n",
      'src/textes.js': `export const TITRE = 'Chez Anaïs';\nexport const piege = ${JSON.stringify(PIEGE)};\n`, 'src/suite.js': "export default 'chargé plus tard';\n",
      'src/calculs/total.js': "export const total = (...l) => l.reduce((x, y) => x + y, 0).toFixed(2).replace('.', ',');\n" });
    const f = /^PAGE (.+?)(?: \(|$)/m.exec(execFileSync(PYTHON, ['-I', R, 'seule', d], { encoding: 'utf8', env }))[1].trim(), { page, erreurs } = await ouvrir('file://' + path.resolve(d, f)), vue = page.frameLocator('#vue');
    await bientot('les modules se chargent', () => vue.locator('h1').innerText(), t => t === 'Chez Anaïs'); await bientot('celui d’un sous-dossier aussi', () => vue.locator('#t').innerText(), t => t === 'Total : 19,50 €');
    await bientot('aucun caractère n’est perdu', () => vue.locator('#p').innerText(), t => t === PIEGE); await page.locator('[data-mode=utiliser]').click(); await vue.locator('button').click(); await bientot('un module demandé plus tard arrive', () => vue.locator('#s').innerText(), t => t === 'chargé plus tard');
    await page.locator('[data-mode=retoucher]').click(); await vue.locator('h1').click(); const zone = page.locator('#contenu textarea').first(); await bientot('le titre est choisi', () => zone.inputValue(), v => v === 'Chez Anaïs'); await zone.fill('Chez Maëlys'); await bientot('l’écran le montre', () => vue.locator('h1').innerText(), t => t === 'Chez Maëlys');
    await page.locator('#terminer').click(); await bientot('le message est prêt', () => page.locator('#fin textarea').inputValue(), t => /^fondateur-retouches /m.test(t)); const message = path.join(d, 'message.txt'); fs.writeFileSync(message, await page.locator('#fin textarea').inputValue());
    const sortie = execFileSync(PYTHON, ['-I', R, 'appliquer', d, message], { encoding: 'utf8', env }); juge('le message s’écrit dans le bon module', lire(d, 'src/textes.js').includes("TITRE = 'Chez Maëlys'"), sortie + lire(d, 'src/textes.js')); juge('aucune erreur', !erreurs.length, erreurs);
  },
};
const choix = process.argv.slice(3);
for (const [nom, jouer] of Object.entries(scenarios)) {
  if (choix.length && !choix.some(x => nom.includes(x))) continue;
  console.log(`— ${nom}`);
  try { await jouer(); } catch (e) { juge('jusqu’au bout', false, e.message); }
}
for (const f of aFermer.reverse()) await f();
console.log(faux ? `${faux} FAUX` : 'TOUT EST JUSTE');
process.exit(faux ? 1 : 0);

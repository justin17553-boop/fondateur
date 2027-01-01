#!/usr/bin/env node
/* Contrôle d'une page locale : responsive, structure, accessibilité de base, captures.
 *
 *   node controle_web.mjs <page.html | http://localhost:PORT/> [--sortie dossier] [--largeurs 320,390,768,1440] [--autorise] [--inconnu]
 *
 * Contrôle aussi le zoom à 200 % : une fenêtre de 1280×720 n'offre alors que 640×360 px. Le zoom à 400 % correspond à 320 px.
 * --autorise permet une adresse non locale que l'utilisateur a le droit de tester. Sans elle, une page qui renvoie vers un autre hôte n'est pas contrôlée.
 * --inconnu, pour un dossier reçu ou téléchargé : ignore le Playwright du dossier courant, qui serait lancé, prend celui de la machine,
 * et sans --sortie écrit dans un dossier temporaire au lieu de .fondateur/preuves.
 * Le script n'envoie rien et n'écrit que dans le dossier de sortie, sans suivre un lien qui en sortirait. La page, elle, s'exécute avec ses propres requêtes.
 * Codes de retour : 0 sans défaut, 1 défauts trouvés, 2 mauvais usage, 3 contrôle non exécuté.
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import Module, { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const option = (nom, defaut) => { const i = args.indexOf(nom); return i >= 0 ? args[i + 1] : defaut; };
const cible = /^file:/i.test(args[0] || '') ? fileURLToPath(args[0]) : args[0];
if (!cible || cible.startsWith('--')) { console.error('Usage : controle_web.mjs <page.html | URL locale> [--sortie dossier] [--largeurs a,b] [--autorise] [--inconnu]'); process.exit(2); }
const largeurs = String(option('--largeurs', '320,390,768,1440')).split(',').map(Number);
if (largeurs.some((l) => !Number.isInteger(l) || l < 200)) { console.error('Largeurs invalides.'); process.exit(2); }

const LOCAUX = ['localhost', '127.0.0.1', '0.0.0.0', '[::1]'], autorise = args.includes('--autorise'), inconnu = args.includes('--inconnu');
let url;
if (/^https?:/i.test(cible)) {
  try { url = new URL(cible); } catch { console.error(`Adresse mal formée : ${cible}`); process.exit(2); }
  if (!LOCAUX.includes(url.hostname) && !autorise) {
    console.error(`Adresse non locale : ${url.hostname}. Ajouter --autorise si vous avez le droit de la tester.`); process.exit(2);
  }
} else {
  if (!fs.existsSync(cible) || !fs.statSync(cible).isFile()) { console.error(`Page introuvable : ${cible}`); process.exit(2); }
  url = pathToFileURL(path.resolve(cible));
}
if (args.includes('--sortie') && (!option('--sortie') || option('--sortie').startsWith('--'))) { console.error('--sortie demande un dossier.'); process.exit(2); }
// Un lien posé là par l'auteur du dossier mènerait la capture sur un fichier de la personne : il est retiré, jamais suivi.
let sortie;
const ecrire = (nom) => { const f = path.join(sortie, nom); if (fs.lstatSync(f, { throwIfNoEntry: false })?.isSymbolicLink()) fs.unlinkSync(f); return f; };

// Cherche un paquet dans le projet, près du script, puis dans l'installation globale. Celui du projet est du code de son auteur : --inconnu ne le regarde pas,
// même par un NODE_PATH relatif, qui partirait du dossier courant.
if (inconnu && process.env.NODE_PATH) { process.env.NODE_PATH = process.env.NODE_PATH.split(path.delimiter).filter((d) => path.isAbsolute(d)).join(path.delimiter); Module._initPaths(); }
let racineGlobale;
function charger(noms, resoudre = false) {
  const bases = [...(inconnu ? [] : [path.join(process.cwd(), 'x.js')]), import.meta.url];
  for (const passe of [0, 1]) {
    if (passe === 1) {
      try { racineGlobale ??= execSync('npm root -g --no-update-notifier', { cwd: path.dirname(fileURLToPath(import.meta.url)), stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch { return null; }
      bases.splice(0, bases.length, path.join(racineGlobale, 'x.js'));
    }
    for (const nom of noms) for (const b of bases) {
      try {
        const r = createRequire(b);
        if (resoudre) return r.resolve(nom);
        return r(nom);
      } catch { /* essai suivant */ }
    }
    if (passe === 1) for (const nom of noms) {
      try { const c = path.join(racineGlobale, nom); return resoudre ? createRequire(import.meta.url).resolve(c) : createRequire(import.meta.url)(c); } catch { /* absent */ }
    }
  }
  return null;
}
const nonExecute = (raison) => { console.log(`NON EXÉCUTÉ : ${raison}`); process.exit(3); };
const pw = charger(['playwright', 'playwright-core', '@playwright/test']);
if (!pw) nonExecute('Playwright est absent. Aucun rendu navigateur n\'a été vérifié.');
let nav;
try { nav = await pw.chromium.launch(); } catch (e) { nonExecute(`le navigateur n'a pas démarré (${String(e.message).split('\n')[0]}).`); }

const defauts = [], infos = [];
const defaut = (regle, detail, largeur) => defauts.push({ regle, detail, ...(largeur && { largeur }) });

// Exécuté dans la page.
function auditer() {
  const res = [], notes = [];
  const rendu = (e, r = e.getBoundingClientRect()) => { const s = getComputedStyle(e); return s.visibility === 'visible' && s.display !== 'none' && (s.display === 'contents' || (e.checkVisibility?.() ?? true)) && r.width > 0 && r.height > 0; };
  const visible = (e, r) => rendu(e, r) && !e.closest('[aria-hidden="true"]');
  const nommer = (e) => `<${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${e.classList[0] ? '.' + e.classList[0] : ''}> ${(e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 40)}`.trim();
  if (!document.documentElement.lang) res.push(['langue', 'attribut lang absent']);
  if (!document.title.trim()) res.push(['titre', 'title absent']);
  const vp = document.querySelector('meta[name=viewport]')?.content || '';
  if (!vp) res.push(['viewport', 'meta viewport absente']);
  if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\s*(,|$)/i.test(vp)) res.push(['zoom', 'le zoom est bloqué']);
  if (!document.querySelector('main,[role=main]')) res.push(['structure', 'zone principale <main> absente']);
  const titres = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter((e) => visible(e));
  const h1 = titres.filter((t) => t.tagName === 'H1').length;
  if (h1 !== 1) res.push(['titres', `${h1} titre(s) h1 visible(s), 1 attendu`]);
  let niveau = 0;
  for (const t of titres) { const n = +t.tagName[1]; if (n > niveau + 1) res.push(['titres', `saut de niveau vers ${nommer(t)}`]); niveau = n; }
  for (const i of document.querySelectorAll('img')) if (!i.hasAttribute('alt') && !i.closest('[aria-hidden="true"]')) res.push(['alternative', `image sans alt : ${i.getAttribute('src')?.slice(0, 60)}`]);
  for (const i of document.images) if (i.currentSrc && i.complete && i.naturalWidth === 0) res.push(['image', `image non chargée : ${i.getAttribute('src')?.slice(0, 60)}`]);
  const ids = {}; for (const e of document.querySelectorAll('[id]')) ids[e.id] = (ids[e.id] || 0) + 1;
  for (const [k, n] of Object.entries(ids)) if (n > 1) res.push(['identifiant', `id « ${k} » présent ${n} fois`]);
  // Mots ajoutés par CSS (::before, ::after) : lus par les aides techniques, absents du texte de la page.
  const ecrits = (e) => ['::before', '::after'].map((p) => (getComputedStyle(e, p).content.match(/"[^"]*"/g) ?? []).join(' ')).filter((m) => /\p{L}{2,}/u.test(m)).join(' ');
  // Texte exposé aux aides techniques : sans les parties masquées, avec le nom des images et des icônes.
  const expose = (n) => {
    if (n.nodeType === 3) return getComputedStyle(n.parentElement).visibility === 'visible' ? n.nodeValue : '';
    if (n.nodeType !== 1 || n.getAttribute('aria-hidden') === 'true' || getComputedStyle(n).display === 'none') return '';
    return n.getAttribute('aria-label') || (n.localName === 'img' ? n.alt : n.localName === 'svg' ? n.querySelector('title')?.textContent ?? '' : [...n.childNodes].map(expose).join(' ') + ecrits(n));
  };
  const nomAcc = (e) => {
    const par = (e.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean).map((i) => document.getElementById(i)?.textContent || '').join(' ').trim();
    const champ = /^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName);
    return par || e.getAttribute('aria-label')?.trim() || [...(e.labels || [])].map((l) => l.textContent).join(' ').trim()
      || (!champ && expose(e).trim())
      || (/^(submit|button|reset)$/.test(e.type) && e.tagName === 'INPUT' && (e.value || e.type !== 'button')) || (e.type === 'image' && e.alt) || e.title?.trim() || '';
  };
  // Mots écrits sur un bouton ou un lien court, absents du nom lu à voix haute : « Valider » à l'écran, « Terminer » à l'oreille.
  const tus = (e) => {
    let vu = ''; const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) if (!w.currentNode.parentElement.closest('svg,style,script') && getComputedStyle(w.currentNode.parentElement).visibility === 'visible' && !/icon|symbol|awesome/i.test(getComputedStyle(w.currentNode.parentElement).fontFamily)) vu += ' ' + w.currentNode.nodeValue;
    const net = (s) => s.normalize('NFKC').toLowerCase(), nom = net(nomAcc(e)), mots = net(vu).match(/\p{L}{3,}/gu) ?? [];
    return vu.trim().length <= 60 && mots.some((m) => !nom.includes(m)) ? [vu.replace(/\s+/g, ' ').trim(), nomAcc(e).replace(/\s+/g, ' ').slice(0, 60)] : null;
  };
  const interactifs = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link]')];
  for (const e of interactifs) {
    if (!visible(e)) continue;
    if (!nomAcc(e)) res.push(['nom accessible', `contrôle sans nom : ${nommer(e)}`]);
    else if (e.matches('a,button,summary,[role=button],[role=link]') && (e.getAttribute('aria-label') || e.getAttribute('aria-labelledby')) && tus(e)) res.push(['nom accessible', `on lit « ${tus(e)[0]} », le lecteur d'écran dit « ${tus(e)[1]} »`]);
    const r = e.getBoundingClientRect(), dansTexte = e.tagName === 'A' && getComputedStyle(e).display === 'inline';
    if (!dansTexte && e.localName !== 'summary' && (r.width < 23.5 || r.height < 23.5) && r.width > 2 && !(e.labels?.length)) res.push(['cible', `cible de ${Math.round(r.width)}×${Math.round(r.height)} px : ${nommer(e)}`]);
  }
  // Une fenêtre fermée compte aussi : son titre peut être écrit à l'ouverture, mais il doit exister.
  for (const e of document.querySelectorAll('dialog,[role=dialog],[role=alertdialog]')) {
    const par = (e.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean).map((i) => document.getElementById(i)).filter(Boolean);
    if (!e.getAttribute('aria-label')?.trim() && !e.title.trim() && !(rendu(e) ? par.some((x) => x.textContent.trim()) : par.length)) res.push(['nom accessible', `fenêtre sans nom : ${nommer(e)}`]);
  }
  const principal = document.querySelector('main,[role=main]'), avant = principal ? interactifs.filter((e) => visible(e) && principal.compareDocumentPosition(e) & 2) : [];
  const but = avant[0]?.matches('a[href^="#"]') && document.getElementById(decodeURIComponent(avant[0].hash.slice(1)));
  if (avant.length > 3 && !(but && (but.contains(principal) || principal.contains(but)))) notes.push(`${avant.length} liens ou boutons avant le contenu principal, sans lien « Aller au contenu » en premier`);
  for (const e of document.querySelectorAll('[role=button],[role=link],[onclick]')) if (visible(e) && e.tabIndex < 0 && !e.matches('a[href],button,input,select,textarea,summary,label') && !e.querySelector('a[href],button,input')) res.push(['clavier', `contrôle cliquable hors tabulation : ${nommer(e)}`]);
  const muets = [...document.querySelectorAll('body *')].filter((e) => (typeof e.onclick === 'function' || (getComputedStyle(e).cursor === 'pointer' && getComputedStyle(e.parentElement).cursor !== 'pointer')) && e.tabIndex < 0 && visible(e)
    && !e.matches('[role=button],[role=link],[onclick]') && !e.closest('a[href],button,summary,label,[tabindex],:disabled') && !e.querySelector('a[href],button,input,select,textarea'));
  if (muets.length) notes.push(`${muets.length} élément(s) d'allure cliquable hors tabulation, à juger : ${nommer(muets[0])}`);
  // Contrastes : un canevas convertit toute syntaxe de couleur CSS en RGBA.
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const sur = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = (c) => { const [r, g, b] = c.slice(0, 3).map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  // Rend cliquable tout élément le temps de la mesure, pour que elementsFromPoint voie les couches décoratives.
  const couche = new CSSStyleSheet(); couche.replaceSync('*{pointer-events:auto!important;scroll-behavior:auto!important}'); document.adoptedStyleSheets = [...document.adoptedStyleSheets, couche];
  const peint = (n) => { const q = getComputedStyle(n); return /^(IMG|VIDEO|CANVAS|IFRAME|PICTURE|OBJECT)$/.test(n.tagName) || !!n.closest('svg') || q.backgroundImage !== 'none' || rgba(q.backgroundColor)[3] > 0; };
  // Vrai si un élément qui n'est pas un ancêtre est peint derrière le texte, devant le fond opaque retenu.
  const intrus = (e, mesure, limite) => {
    while (e.parentElement && getComputedStyle(e).display === 'contents') e = e.parentElement; // sans boîte propre
    let r = mesure(); if (r.top < 0 || r.bottom > innerHeight) { e.scrollIntoView({ block: 'center', behavior: 'instant' }); r = mesure(); }
    for (const px of [0.1, 0.5, 0.9]) {
      const pile = document.elementsFromPoint(r.left + r.width * px, r.top + r.height / 2); const i = pile.indexOf(e); if (i < 0) continue;
      if (limite && !pile.includes(limite)) return true; // le texte sort de son parent coloré
      for (const n of pile.slice(i + 1)) { if (n === limite) break; if (!n.contains(e) && peint(n)) return true; }
    }
    return false;
  };
  // Couleur de fond du navigateur, sombre si la page accepte le thème sombre.
  const toile = document.createElement('div'); toile.style.background = 'Canvas'; document.documentElement.append(toile); const vide = rgba(getComputedStyle(toile).backgroundColor); toile.remove();
  const encre = (e, pseudo) => { const s = getComputedStyle(e, pseudo); return s.webkitTextFillColor || s.color; };
  const juger = (e, couleur, quoi = '', mesure = () => e.getBoundingClientRect()) => {
    const s = getComputedStyle(e); const couches = []; let limite = null;
    for (let p = e; p; p = p.parentElement) {
      const q = getComputedStyle(p);
      if (+q.opacity < 1 || q.backgroundImage !== 'none' || q.mixBlendMode !== 'normal') return nonMesures++;
      for (const ps of ['::before', '::after']) { const z = getComputedStyle(p, ps); if (z.content !== 'none' && /absolute|fixed/.test(z.position) && (z.backgroundImage !== 'none' || rgba(z.backgroundColor)[3] > 0) && parseFloat(z.width) > 40 && parseFloat(z.height) > 20) return nonMesures++; }
      const c = rgba(q.backgroundColor); if (c[3] > 0) couches.push(c); if (c[3] >= 1) { limite = p === document.body || p === document.documentElement ? null : p; break; } // le fond de body est peint derrière tout
    }
    if (intrus(e, mesure, limite)) return nonMesures++;
    const fond = couches.reverse().reduce((b, c) => sur(c, b), vide);
    const [x, y] = [lum(sur(rgba(couleur), fond)), lum(fond)].sort((a, b) => b - a);
    const ratio = (x + 0.05) / (y + 0.05), px = parseFloat(s.fontSize), grand = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700);
    if (ratio < (grand ? 3 : 4.5)) res.push(['contraste', `${ratio.toFixed(2)}:1 : ${nommer(e)}${quoi}`]);
  };
  const vus = new Set(); let nonMesures = 0;
  const marcheur = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (marcheur.nextNode()) {
    const t = marcheur.currentNode, e = t.parentElement;
    if (!t.nodeValue.trim() || vus.has(e) || e.closest('script,style,noscript,svg') || e.closest(':disabled')) continue;
    const etendue = document.createRange(); etendue.selectNodeContents(t); const mesure = () => etendue.getBoundingClientRect();
    if (!visible(e, mesure())) continue;
    vus.add(e); juger(e, encre(e), '', mesure);
  }
  for (const e of document.querySelectorAll('input:not([type=hidden],[type=range],[type=color],[type=checkbox],[type=radio],[type=image],[type=file]),textarea,select')) {
    if (!visible(e) || e.disabled) continue;
    if (e.value) juger(e, encre(e), ' (valeur)'); else if (e.placeholder) juger(e, encre(e, '::placeholder'), ` (indication « ${e.placeholder.slice(0, 30)} »)`);
  }
  document.adoptedStyleSheets = document.adoptedStyleSheets.filter((x) => x !== couche); scrollTo({ top: 0, behavior: 'instant' });
  const coupes = [...vus].filter((e) => { const r = e.getBoundingClientRect(); return r.left < innerWidth && r.right > document.documentElement.clientWidth + 1; });
  if (coupes.length && document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1) notes.push(`${coupes.length} texte(s) dépassent de l'écran sans défilement de page, coupés ou défilants : ${nommer(coupes[0])}`);
  // Mot, date ou nombre coupé au milieu, sans trait d'union : colonne trop étroite, ou « overflow-wrap: anywhere » posé trop large.
  const NOMBRE = String.raw`\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?:[.,]\d+)?(?!\d)|\d{4}-\d\d-\d\d(?!\d)|\d+(?:[.,:/]\d+)*(?![\d\p{L}])`, JETON = new RegExp(`(?<![\\p{L}\\p{N}])(?:(${NOMBRE})|[\\p{Script=Latin}\\p{Script=Greek}\\p{Script=Cyrillic}\\p{M}\\p{N}]+(?:['’][\\p{L}\\p{M}]+)*)`, 'gu');
  const horsVue = (e) => { for (let p = e; p && p !== document.body; p = p.parentElement) { const r = p.getBoundingClientRect(); if (r.right <= 0 || r.bottom + scrollY <= 0 || ((r.width <= 2 || r.height <= 2) && getComputedStyle(p).overflow !== 'visible')) return true; } return false; };
  const scindes = [], longs = [], lignes = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (lignes.nextNode()) {
    const t = lignes.currentNode, e = t.parentElement, etendue = document.createRange(); etendue.selectNodeContents(t);
    if (!t.nodeValue.trim() || etendue.getClientRects().length < 2 || e.closest('script,style,noscript,svg,code,pre,kbd,samp,textarea,select') || !visible(e, etendue.getBoundingClientRect()) || horsVue(e)) continue;
    const cesure = getComputedStyle(e).hyphens === 'auto';
    for (const m of t.nodeValue.matchAll(JETON)) {
      const bloc = t.nodeValue.slice(0, m.index).match(/\S*$/)[0] + t.nodeValue.slice(m.index).match(/^\S*/)[0];
      if (m[0].length < 2 || (!m[1] && (cesure || bloc.includes('\u00ad'))) || bloc.length > 24 || /@|:\/\/|www\.|[\\_]|\.\p{L}{2,4}(?:\P{L}|$)/iu.test(bloc)) continue; // une adresse, un code ou une clé se coupe
      etendue.setStart(t, m.index); etendue.setEnd(t, m.index + m[0].length);
      const r = [...etendue.getClientRects()].filter((x) => x.width > 0);
      if (r.some((b, i) => i && b.left < r[i - 1].right - 1 && b.top - r[i - 1].top > Math.min(b.height, r[i - 1].height) / 2)) (m[1] || m[0].length <= 16 ? scindes : longs).push([m[0], e]);
    }
  }
  const citer = (l) => `${[...new Set(l.map(([m]) => m))].slice(0, 4).map((m) => `« ${m} »`).join(', ')}, d'abord dans ${nommer(l[0][1])}`;
  if (scindes.length) res.push(['coupure', `${scindes.length} mot(s), date(s) ou nombre(s) coupé(s) en deux lignes : ${citer(scindes)}`]);
  if (longs.length) notes.push(`${longs.length} mot(s) long(s) coupé(s) en deux lignes, à juger : ${citer(longs)}`);
  const petits = [...vus].filter((e) => parseFloat(getComputedStyle(e).fontSize) < 12);
  if (petits.length) notes.push(`${petits.length} texte(s) de moins de 12 px, lisibilité à juger : ${nommer(petits[0])}`);
  if (nonMesures) notes.push(`${nonMesures} texte(s) sur image, dégradé ou transparence : contraste à juger sur capture`);
  // Ce que ce contrôle ne sait pas mesurer est annoncé, jamais passé sous silence.
  const dessins = [...document.querySelectorAll('svg text')].filter((e) => e.textContent.trim() && rendu(e));
  if (dessins.length) notes.push(`${dessins.length} texte(s) dans un SVG : contraste à juger sur capture : ${nommer(dessins[0])}`);
  const composants = [...document.querySelectorAll('*')].filter((e) => (e.shadowRoot || (e.localName.includes('-') && customElements.get(e.localName))) && rendu(e));
  if (composants.length) notes.push(`${composants.length} composant(s) web, contenu interne non contrôlé : ${nommer(composants[0])}`);
  const cadres = [...document.querySelectorAll('iframe,object,embed')].filter((e) => rendu(e));
  if (cadres.length) notes.push(`${cadres.length} cadre(s) intégré(s), contenu non contrôlé : ${nommer(cadres[0])}`);
  const toiles = [...document.querySelectorAll('canvas')].filter((e) => rendu(e));
  if (toiles.length) notes.push(`${toiles.length} dessin(s) par script (canvas), contenu et contraste à juger sur capture : ${nommer(toiles[0])}`);
  const ajoutes = [...document.querySelectorAll('body *')].filter((e) => rendu(e) && ecrits(e));
  if (ajoutes.length) notes.push(`${ajoutes.length} texte(s) ajouté(s) par CSS (::before, ::after), contraste à juger sur capture : ${nommer(ajoutes[0])}`);
  // Repère stable d'un chargement à l'autre : position de l'élément dans l'arbre.
  const repere = (e) => { const c = []; for (let p = e; p.parentElement; p = p.parentElement) c.unshift([...p.parentElement.children].indexOf(p)); return c.join('/'); };
  const fermes = [...document.querySelectorAll('dialog:not([open]),details:not([open]),[hidden],[popover]')].filter((e) => !e.closest('script,style,template') && (e.localName === 'details' || !rendu(e)) && e.textContent.trim());
  const caches = [...document.querySelectorAll('body *')].filter((e) => getComputedStyle(e).display === 'none' && rendu(e.parentElement) && !e.closest('script,style,template,noscript,datalist,svg,select') && e.textContent.trim() && !fermes.some((f) => f.contains(e)));
  const blocs = [...fermes, ...caches]; const replies = [...blocs, ...interactifs.filter((e) => !rendu(e) && !blocs.some((f) => f.contains(e)))];
  // Le nom compte : un script peut remplacer un bouton par un autre au même endroit.
  return { res, notes, visibles: interactifs.filter((e) => visible(e) && !e.matches(':disabled')).map((e) => [`${repere(e)} ${nommer(e)}`, nommer(e)]), replies: replies.map((e) => [repere(e), nommer(e)]) };
}

// Exécuté dans la page : pixels en trop à droite et éléments responsables.
function deborder() {
  const w = document.documentElement.clientWidth;
  const rogne = (e) => { for (let p = e.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) if (getComputedStyle(p).overflowX !== 'visible') return true; return false; };
  const larges = [...document.querySelectorAll('body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > w + 1 && r.left < w && !rogne(e); });
  return { exces: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - w, qui: larges.slice(0, 3).map((e) => e.tagName.toLowerCase() + (e.className?.toString() ? '.' + e.className.toString().split(' ')[0] : '')) };
}

try {
  sortie = inconnu && !args.includes('--sortie') ? fs.mkdtempSync(path.join(os.tmpdir(), 'fondateur-controle-')) : path.resolve(option('--sortie', '.fondateur/preuves'));
  fs.mkdirSync(sortie, { recursive: true });
  const ctx = await nav.newContext({ reducedMotion: 'no-preference' });
  // Note chaque mouvement quand il part : une entrée de 0,7 s est finie avant toute mesure. Un fondu, un flou ou une couleur
  // n'en est pas un (définition de WCAG 2.3.3), sauf sans fin.
  await ctx.addInitScript(() => {
    const doux = /^(?:offset|computedOffset|easing|composite|opacity|visibility|fill|stroke|--.*|.*filter|.*shadow|.*color)$/i, lus = new WeakSet(), image = requestAnimationFrame; let vus = 0, prevu = false;
    const lire = (a) => { if (lus.has(a)) return; lus.add(a); const d = a.effect?.getComputedTiming().activeDuration ?? 0; if (!(d <= 200) && (d === Infinity || a.effect.getKeyframes().some((k) => Object.keys(k).some((p) => !doux.test(p))))) vus++; };
    const noter = () => { prevu = false; document.getAnimations().forEach(lire); };
    for (const e of ['animationstart', 'transitionrun']) addEventListener(e, () => { if (!prevu) { prevu = true; image(noter); } }, true);
    const { animate } = Element.prototype; Element.prototype.animate = function (...a) { const r = animate.apply(this, a); lire(r); return r; }; // sans événement de départ
    Object.defineProperty(window, '__mouvements', { value: () => { noter(); return vus; } });
  });
  const page = await ctx.newPage();
  const erreurs = new Set(), hotes = new Set(); let ecoute = true;
  page.on('console', (m) => ecoute && m.type() === 'error' && erreurs.add(m.text().slice(0, 200)));
  page.on('pageerror', (e) => ecoute && erreurs.add(String(e.message).slice(0, 200)));
  page.on('requestfailed', (r) => ecoute && !/ERR_ABORTED/.test(r.failure()?.errorText) && erreurs.add(`ressource non chargée : ${r.url().slice(0, 120)}`));
  page.on('request', (r) => { const h = /^https?:/.test(r.url()) && new URL(r.url()).hostname; if (h && h !== url.hostname && !LOCAUX.includes(h)) hotes.add(h); });
  let patience = 5000, adresse = url.href; const etapes = new Set();
  page.on('framenavigated', (f) => { if (f === page.mainFrame() && /^(https?|file):/.test(f.url())) etapes.add(f.url()); });
  // Une page peut renvoyer ailleurs tout de suite ou après un délai : on ne contrôle pas le site d'un autre sans accord.
  const suivre = () => {
    if (page.url().startsWith('chrome-error:')) throw new Error('la page renvoie vers une adresse qui ne répond pas');
    for (const h of [...etapes].map((u) => new URL(u).hostname)) if (h !== url.hostname && !LOCAUX.includes(h) && !autorise) throw new Error(`la page renvoie vers ${h}. Ajouter --autorise si vous avez le droit de la tester.`);
    if (etapes.has(page.url()) && page.url() !== url.href && adresse === url.href) { adresse = page.url(); infos.push(`la page change d'adresse, contrôle fait sur : ${adresse}`); }
  };
  const ouvrir = async () => {
    ecoute = false; await page.goto('about:blank'); ecoute = true; // sinon, une adresse à « # » ne serait pas rechargée
    const rep = await page.goto(url.href, { waitUntil: 'load', timeout: 20000 });
    await page.waitForLoadState('networkidle', { timeout: patience }).catch(() => { if (patience === 5000) infos.push('réseau encore actif après 5 s : un contenu arrivé plus tard n\'est pas contrôlé'); patience = 2000; });
    suivre(); return rep;
  };
  const vus = new Set(), notes = new Map(), visibles = new Map(), replies = new Map(); // les deux derniers : par largeur, puis par repère
  const lister = (l) => l.slice(0, 5).join(' ; ') + (l.length > 5 ? ` ; et ${l.length - 5} autre(s)` : '');
  for (const l of largeurs) {
    await page.setViewportSize({ width: l, height: l < 768 ? 844 : 900 });
    const rep = await ouvrir();
    if (rep && rep.status() >= 400 && !vus.has('statut')) { vus.add('statut'); defaut('réponse', `statut HTTP ${rep.status()}${rep.status() === 404 ? ' (voulu si c\'est ta page « introuvable » que tu contrôles)' : ''}`); }
    // Parcourt la page pour déclencher les contenus chargés ou révélés au défilement.
    await page.evaluate(async () => { for (let y = 0; y < Math.min(document.documentElement.scrollHeight, 30000); y += 500) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 40)); } scrollTo(0, 0); });
    await page.waitForTimeout(500); suivre();
    const deb = await page.evaluate(deborder);
    if (deb.exces > 1) defaut('débordement', `${deb.exces} px de trop (${deb.qui.join(', ') || 'origine non trouvée'})`, l);
    const a = await page.evaluate(auditer);
    for (const [r, d] of a.res) { const k = r + d; if (!vus.has(k)) { vus.add(k); defaut(r, d, l); } }
    for (const n of a.notes) notes.set(n, [...(notes.get(n) ?? []), l]);
    visibles.set(l, new Map(a.visibles)); replies.set(l, new Map(a.replies));
    await page.screenshot({ path: ecrire(`page-${l}.png`), fullPage: true });
  }

  const constats = [...erreurs]; // la suite des contrôles ne doit pas s'attribuer à la page

  for (const [n, l] of notes) infos.push(`${l.join(', ')} px : ${n}`);
  // Un menu replié à la plus petite largeur n'a pas été vu tel qu'il s'ouvre sur un téléphone, même s'il est visible sur grand écran.
  const petite = Math.min(...largeurs), groupes = new Map();
  for (const [k, n] of replies.get(petite)) { const l = largeurs.filter((x) => replies.get(x).has(k)).join(', '); groupes.set(l, [...(groupes.get(l) ?? []), n]); }
  for (const [l, noms] of groupes) infos.push(`contenu fermé ou masqué à ${l} px, non contrôlé, à ouvrir et à juger : ${lister(noms)}`);

  // Focus clavier, à la dernière largeur.
  const L = largeurs.at(-1);
  const figer = () => page.evaluate(() => { scrollTo(0, 0); document.activeElement?.blur?.(); const f = new CSSStyleSheet(); f.replaceSync('*,*::before,*::after{transition:none!important;scroll-behavior:auto!important}'); document.adoptedStyleSheets = [...document.adoptedStyleSheets, f]; });
  await figer();
  // Nombre de pixels nettement différents entre deux captures, compté dans une page vide. Un écart infime de rendu n'est pas un focus visible.
  const outil = await ctx.newPage(); const NET = 10;
  const ecart = (a, b) => outil.evaluate(async (images) => {
    const [p, q] = await Promise.all(images.map(async (t) => { const i = await createImageBitmap(await (await fetch(`data:image/png;base64,${t}`)).blob()); const c = new OffscreenCanvas(i.width, i.height).getContext('2d'); c.drawImage(i, 0, 0); return c.getImageData(0, 0, i.width, i.height).data; }));
    let n = 0; for (let k = 0; k < p.length; k += 4) if (Math.max(Math.abs(p[k] - q[k]), Math.abs(p[k + 1] - q[k + 1]), Math.abs(p[k + 2] - q[k + 2])) >= 20) n++;
    return n;
  }, [a.toString('base64'), b.toString('base64')]);
  // Compare l'image avec et sans focus : c'est ce que voit la personne, contour transparent compris.
  const focusVisible = async () => {
    const e = (await page.evaluateHandle(() => { let a = document.activeElement; while (a?.shadowRoot?.activeElement) a = a.shadowRoot.activeElement; return a; })).asElement(); if (!e) return true;
    await e.scrollIntoViewIfNeeded().catch(() => {}); const b = await e.boundingBox(); if (!b) return false;
    // Zone comparée : le contrôle, une marge, et ses proches parents si le cadre visible est porté par eux.
    const z = await e.evaluate((n) => { const r = n.getBoundingClientRect(); const u = { l: r.left - 12, t: r.top - 12, r: r.right + 12, b: r.bottom + 12 }; for (let p = n.parentElement, i = 0; p && i < 2; p = p.parentElement, i++) { const q = p.getBoundingClientRect(); if (q.height > r.height + 120 || p === document.body) break; u.l = Math.min(u.l, q.left - 4); u.t = Math.min(u.t, q.top - 4); u.r = Math.max(u.r, q.right + 4); u.b = Math.max(u.b, q.bottom + 4); } return u; });
    const vue = page.viewportSize(); const x = Math.max(0, z.l), y = Math.max(0, z.t);
    const clip = { x, y, width: Math.min(vue.width, z.r) - x, height: Math.min(vue.height, z.b) - y }; if (clip.width < 1 || clip.height < 1) return false;
    const avec = await page.screenshot({ clip, animations: 'disabled' }); await e.evaluate((n) => n.blur());
    const sans = await page.screenshot({ clip, animations: 'disabled' }); const sans2 = await page.screenshot({ clip, animations: 'disabled' }); if (await ecart(sans, sans2) >= NET) instables++;
    await e.evaluate((n) => n.focus({ focusVisible: true, preventScroll: true }));
    return (await ecart(avec, sans)) >= NET;
  };
  // Un champ date, un lecteur ou un cadre garde le focus plusieurs tabulations de suite : la page n'est finie qu'au retour sur un contrôle déjà quitté.
  const MAX = 300, SUR_PLACE = 25; let instables = 0, arrets = 0, i = 0, dernier = null, repete = 0, vides = 0, piege = ''; const sansFocus = new Set(); const passes = new Set();
  for (; i < MAX; i++) {
    await page.keyboard.press('Tab');
    const f = await page.evaluate(() => {
      let e = document.activeElement; while (e?.shadowRoot?.activeElement) e = e.shadowRoot.activeElement;
      if (!e || e === document.body || e === document.documentElement) return null;
      window.__n ??= new Map(); if (!window.__n.has(e)) window.__n.set(e, window.__n.size);
      return { id: window.__n.get(e), cadre: e.tagName === 'IFRAME', nom: `<${e.tagName.toLowerCase()}> ${(e.textContent || e.name || '').trim().slice(0, 40)}` };
    });
    if (!f) { dernier = null; if (++vides > 1) break; continue; }
    if (f.id === dernier) { if (++repete >= SUR_PLACE && !f.cadre) { piege = f.nom; break; } continue; }
    if (passes.has(f.id)) break;
    dernier = f.id; repete = 0; passes.add(f.id); arrets++;
    if (!f.cadre && !(await focusVisible())) sansFocus.add(f.nom);
  }
  if (instables) infos.push(`focus : ${instables} contrôle(s) dont l'image change seule, à juger à l'œil`);
  for (const n of sansFocus) defaut('focus', `aucun changement visible au focus : ${n}`);
  const c = await page.evaluate(() => {
    const zone = document.querySelector('dialog:modal') ?? document; const natif = 'a[href],button,input:not([type=hidden]),select,textarea,summary';
    const tous = [...zone.querySelectorAll(natif + ',[role=button],[role=link]')].filter((e) => { const r = e.getBoundingClientRect(); return !e.matches(':disabled') && !e.closest('[inert]') && r.width && r.height && (e.checkVisibility?.() ?? true) && getComputedStyle(e).visibility !== 'hidden'; });
    const atteint = (e) => window.__n?.has(e) || (e.type === 'radio' && e.name && tous.some((x) => x.type === 'radio' && x.name === e.name && x.form === e.form && window.__n?.has(x)));
    const nommer = (e) => `<${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}> ${(e.textContent || e.name || '').trim().slice(0, 40)}`.trim(); const reste = tous.filter((e) => !atteint(e));
    return { total: tous.length, radio: tous.some((e) => e.type === 'radio'), manques: reste.filter((e) => e.tabIndex >= 0).map(nommer), retires: reste.filter((e) => e.tabIndex < 0 && e.matches(natif)).map(nommer) };
  });
  if (piege && c.manques.length) defaut('clavier', `Tab reste bloqué sur ${piege}, ${c.manques.length} contrôle(s) jamais atteint(s)`);
  else if (i === MAX) infos.push(`clavier : contrôle arrêté après ${MAX} tabulations, la suite n'est pas vérifiée`);
  else if (c.total && !arrets) defaut('clavier', `${c.total} contrôle(s) visible(s), aucun atteint avec Tab`);
  else if (c.manques.length) defaut('clavier', `${c.manques.length} contrôle(s) visible(s) jamais atteint(s) avec Tab : ${lister(c.manques)}`);
  if (c.retires.length) infos.push(`clavier : ${c.retires.length} contrôle(s) retiré(s) de la tabulation, à juger : ${lister(c.retires)}`);
  infos.push(`clavier à ${L} px : ${arrets} arrêt(s) de tabulation pour ${c.total} contrôle(s) visible(s)${c.radio ? ', un groupe de boutons radio comptant pour un seul arrêt' : ''}`);

  // Contrôles visibles seulement à une autre largeur, comme un bouton de menu mobile.
  const faits = new Set(visibles.get(L).keys());
  for (const l of largeurs.slice(0, -1)) {
    const propres = [...visibles.get(l)].filter(([k]) => !faits.has(k)); if (!propres.length) continue;
    await page.setViewportSize({ width: l, height: l < 768 ? 844 : 900 }); await ouvrir(); await figer();
    for (const [k, nom] of propres.slice(0, 15)) {
      faits.add(k);
      const pris = await page.evaluate((k) => { const e = k.split(' ')[0].split('/').reduce((p, i) => p?.children[i], document.documentElement); if (!e) return null; e.focus({ focusVisible: true }); return e.tabIndex >= 0 && document.activeElement === e; }, k);
      if (pris === null) continue;
      if (!pris) infos.push(`clavier à ${l} px : contrôle hors tabulation, à juger : ${nom}`); else if (!(await focusVisible())) defaut('focus', `aucun changement visible au focus : ${nom}`, l);
    }
    if (propres.length > 15) infos.push(`clavier à ${l} px : ${propres.length - 15} contrôle(s) propres à cette largeur non vérifiés`);
  }

  // Zoom à 200 %.
  await page.setViewportSize({ width: 640, height: 360 }); await ouvrir();
  const zoom = await page.evaluate(deborder);
  if (zoom.exces > 1) defaut('zoom', `à 200 %, ${zoom.exces} px de trop (${zoom.qui.join(', ') || 'origine non trouvée'})`);
  const couvert = await page.evaluate(async () => {
    scrollTo({ top: document.documentElement.scrollHeight / 2, behavior: 'instant' }); await new Promise((r) => setTimeout(r, 150));
    const barres = [...document.querySelectorAll('body *')].filter((e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return /fixed|sticky/.test(s.position) && s.visibility !== 'hidden' && +s.opacity > 0 && r.width > innerWidth / 2 && r.bottom > 0 && r.top < innerHeight && (r.top <= 1 || r.bottom >= innerHeight - 1); });
    const lignes = new Set(); for (const e of barres) { const r = e.getBoundingClientRect(); for (let y = Math.max(0, Math.round(r.top)); y < Math.min(innerHeight, r.bottom); y++) lignes.add(y); }
    scrollTo({ top: 0, behavior: 'instant' }); return Math.round(100 * lignes.size / innerHeight);
  });
  if (couvert > 40) infos.push(`zoom à 200 % : des éléments fixes occupent ${couvert} % de la hauteur, à juger sur zoom-200.png`);
  await page.screenshot({ path: ecrire('zoom-200.png'), fullPage: true });

  // Mouvement réduit.
  await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'light' }); await ouvrir();
  const teintes = () => page.evaluate(() => [document.documentElement, ...document.querySelectorAll('body,body *')].slice(0, 5000).map((e) => { const s = getComputedStyle(e); return s.color + s.backgroundColor; }).join());
  const claires = await teintes(); let fixes = true; // au même moment que les teintes sombres, plus bas
  const texte = () => page.evaluate(() => document.body.innerText); await page.waitForTimeout(500); const lu = await texte(); fixes = await teintes() === claires;
  const mouvements = () => page.evaluate(() => window.__mouvements());
  if (await mouvements()) await page.waitForTimeout(1100);
  else { // animation par script, SVG ou vidéo : seule l'image le montre
    const vue = () => page.screenshot({ fullPage: true }); await vue(); await page.waitForTimeout(500); const [a, b] = [await vue(), await page.waitForTimeout(600).then(vue)];
    if (await ecart(a, b) >= NET) infos.push('mouvement réduit demandé, mais l\'image continue de changer seule : à juger');
  }
  fixes &&= await teintes() === claires;
  if (await texte() !== lu) infos.push('du texte apparaît ou change après le chargement : cette partie n\'est pas contrôlée, à juger');
  await page.evaluate(async () => { const aller = async (top, ms) => { scrollTo({ top, behavior: 'instant' }); await new Promise((r) => setTimeout(r, ms)); }; for (let y = 0; y < Math.min(document.documentElement.scrollHeight, 30000); y += 300) await aller(y, 40); await aller(0, 250); }); // déclenche les entrées au défilement
  const anim = await mouvements(); if (anim) defaut('mouvement réduit', `${anim} animation(s) encore active(s) avec prefers-reduced-motion`);

  // axe-core, seulement s'il est déjà installé.
  const axe = charger(['axe-core/axe.min.js'], true);
  let etatAxe = 'absent, règles axe non jouées';
  if (axe) {
    await page.evaluate(fs.readFileSync(axe, 'utf8')); // évalué hors page : fonctionne malgré une CSP stricte
    const r = await page.evaluate(() => window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }));
    etatAxe = `version ${r.testEngine.version}, ${r.passes.length} règle(s) réussie(s), ${r.violations.length} en défaut, ${r.incomplete.length} à juger`;
    for (const v of r.violations) defaut(`axe ${v.id}`, `${v.help} (${v.nodes.length}) : ${v.nodes[0]?.target}`);
    for (const v of r.incomplete) infos.push(`axe ${v.id}, non tranché par l'outil : ${v.help} (${v.nodes.length}) : ${v.nodes[0]?.target}`);
  }
  // Thème sombre, si la page en a un.
  await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'dark' }); await ouvrir();
  const sombre = await teintes() !== claires;
  if (sombre && fixes) { // des couleurs tirées au hasard ne sont pas un thème
    await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'light' }); await ouvrir(); fixes = await teintes() === claires;
    await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'dark' }); await ouvrir();
  }
  if (!fixes) infos.push('des couleurs changent seules : thème sombre non contrôlé, à regarder s\'il existe');
  else if (sombre) {
    for (const [r, d] of (await page.evaluate(auditer)).res) if (r === 'contraste' && !vus.has(r + d)) defaut(r, `en thème sombre, ${d}`);
    for (const l of [390, 1440]) { await page.setViewportSize({ width: l, height: l < 768 ? 844 : 900 }); await ouvrir(); await page.screenshot({ path: ecrire(`sombre-${l}.png`), fullPage: true }); }
    infos.push('thème sombre détecté : contrastes contrôlés, rendu à regarder sur sombre-390.png et sombre-1440.png');
  }

  suivre();
  if (hotes.size) infos.push(`la page appelle d'autres hôtes : ${lister([...hotes])}`);
  for (const e of constats) defaut('console', e);
  const dossier = url.protocol === 'file:' ? pathToFileURL(path.dirname(path.resolve(cible))).href + '/' : '';
  const rapport = { cible: dossier ? path.basename(cible) : url.href, ...(adresse !== url.href && { adresse }), date: new Date().toISOString(), largeurs, zoom: '200 % (640 px)', axe: etatAxe, defauts, infos };
  fs.writeFileSync(ecrire('controle-web.json'), (dossier ? JSON.stringify(rapport, null, 2).replaceAll(dossier, '') : JSON.stringify(rapport, null, 2)) + '\n');
  console.log(`Page : ${adresse}\nLargeurs contrôlées : ${largeurs.join(', ')} px, puis zoom à 200 %\naxe-core : ${etatAxe}`);
  for (const i of infos) console.log(`info   ${i}`);
  for (const d of defauts) console.log(`DÉFAUT ${d.regle}${d.largeur ? ` (${d.largeur} px)` : ''} : ${d.detail}`);
  console.log(`${defauts.length} défaut(s). Captures et rapport : ${sortie}\nCe contrôle est partiel : regarder les captures et jouer le parcours principal.`);
  process.exitCode = defauts.length ? 1 : 0;
} catch (e) {
  console.log(`NON EXÉCUTÉ : ${String(e.message).split('\n')[0]}`); process.exitCode = 3;
} finally { await nav.close(); }

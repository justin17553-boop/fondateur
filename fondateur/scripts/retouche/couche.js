// Couche de retouche. Le programme la charge en premier dans la page montrée ; elle n'est jamais écrite dans le projet.
// Elle repère ce que l'on touche, montre un changement pendant qu'on le fait, et parle à la fenêtre. Elle ne peut rien écrire dans le code.
(() => {
  'use strict';
  if (window === window.parent || window.__retouche) return;
  Object.defineProperty(window, '__retouche', { value: true });
  const ORIGINE = '__ORIGINE__', REPERE = 'data-fdr', doc = document, structure = doc.currentScript?.dataset.structure || '', seule = ORIGINE === '*';
  const dire = (type, x = {}) => window.parent.postMessage({ retouche: type, ...x }, ORIGINE);
  const LIGNE = new Set('b strong i em span small sub sup mark u s code abbr time br wbr bdi kbd q cite data ins del font'.split(' '));
  const SAUTES = new Set('script style noscript template svg iframe object video audio canvas'.split(' '));
  const vide = t => !/\S/.test(t), net = t => t.replace(/\s+/g, ' ').trim();
  const fichier = el => { const u = el.getAttribute('src') || ''; try { return /^data:/.test(u) ? '' : decodeURIComponent(u.split(/[?#]/)[0].split('/').pop()); } catch { return ''; } };   // une image sans description se reconnaît à son fichier
  let retoucher = true, regles = [], noms = {}, choisi = null, survole = null, bouts = [], liste = [];

  // La page garde sa mémoire à elle : un service worker montrerait l'ancienne version après chaque changement.
  try { if (navigator.serviceWorker) Object.defineProperty(navigator.serviceWorker, 'register', { value: () => new Promise(() => {}) }); } catch { /* navigateur sans service worker */ }

  // --- Cadres dessinés par-dessus la page
  const hote = doc.createElement('div'), racine = hote.attachShadow({ mode: 'closed' });
  Object.assign(hote.style, { position: 'fixed', inset: '0', width: '100%', height: '100%', margin: '0', padding: '0', border: '0', background: 'none', overflow: 'visible', pointerEvents: 'none', zIndex: '2147483647', display: 'block' });
  hote.setAttribute('aria-hidden', 'true');
  const cadre = trait => {
    const c = doc.createElement('div'), n = doc.createElement('span');
    Object.assign(c.style, { position: 'absolute', display: 'none', boxSizing: 'border-box', border: `2px ${trait} #1f4fd8`, borderRadius: '3px', boxShadow: '0 0 0 1px rgba(255,255,255,.95)' });
    Object.assign(n.style, { position: 'absolute', left: '-2px', bottom: '100%', marginBottom: '3px', padding: '3px 8px', borderRadius: '4px', background: '#1f4fd8', color: '#fff', font: '600 12px/1.3 system-ui, sans-serif', whiteSpace: 'nowrap', boxShadow: '0 0 0 1px rgba(255,255,255,.95)' });
    c.append(n); racine.append(c);
    return { c, n };
  };
  const pointille = cadre('dashed'), plein = cadre('solid');
  const placer = ({ c, n }, el) => {
    if (!el || !el.isConnected) { c.style.display = 'none'; return; }
    const r = el.getBoundingClientRect(), m = 3;
    if (!r.width && !r.height) { c.style.display = 'none'; return; }
    Object.assign(c.style, { display: 'block', left: `${r.left - m}px`, top: `${r.top - m}px`, width: `${r.width + 2 * m}px`, height: `${r.height + 2 * m}px` });
    const haut = r.top >= 28, bas = !haut && r.bottom + 28 < innerHeight;   // le nom se pose hors de ce qu'il désigne, sauf s'il n'y a pas la place
    Object.assign(n.style, { bottom: haut ? '100%' : 'auto', top: haut ? 'auto' : bas ? '100%' : '3px', marginTop: bas ? '3px' : '0', left: r.left < 0 ? `${-r.left}px` : '-2px' });
    n.textContent = noms[genre(el)] || noms.bloc || '';
  };
  let boucle = 0;
  const suivre = () => {
    placer(pointille, retoucher && survole !== choisi ? survole : null);
    placer(plein, retoucher ? choisi : null);
    boucle = (survole || choisi) && retoucher ? requestAnimationFrame(suivre) : 0;
  };
  const relancer = () => { if (!boucle) boucle = requestAnimationFrame(suivre); };
  const poserHote = () => {
    if (!hote.isConnected) doc.documentElement.append(hote);
    if (doc.querySelector('dialog[open], [popover]') && hote.showPopover) {   // une boîte de dialogue passe devant tout le reste : les cadres aussi
      try { hote.popover = 'manual'; if (hote.matches(':popover-open')) hote.hidePopover(); hote.showPopover(); } catch { /* reste dans la page */ }
    }
  };

  // --- Ce que l'on touche
  const genre = el => {
    const b = el.localName, role = el.getAttribute('role'), p = el.parentElement;
    if (p && /^h[1-6]$/.test(p.localName) && net(p.textContent) === net(el.textContent)) return genre(p);   // une étiquette de champ écrite en titre
    if (b === 'h1') return 'grandTitre';
    if (/^h[2-6]$/.test(b)) return 'titre';
    if (b === 'button' || role === 'button' || b === 'input' && /^(button|submit|reset|image)$/.test(el.type)) return 'bouton';
    if (b === 'img' || b === 'picture') return 'image';
    return { a: 'lien', p: 'texte', svg: 'dessin', input: 'champ', textarea: 'champ', select: 'champ', label: 'etiquette', legend: 'etiquette', li: 'ligne', ul: 'liste', ol: 'liste', nav: 'menu', header: 'entete', footer: 'pied', section: 'partie', article: 'partie', main: 'partie', aside: 'partie', table: 'tableau', td: 'case', th: 'case', figure: 'figure', figcaption: 'legende', form: 'formulaire', blockquote: 'citation', summary: 'question', video: 'video', body: 'page' }[b] || (texteDirect(el) ? 'texte' : 'bloc');
  };
  const texteDirect = el => [...el.childNodes].some(n => n.nodeType === 3 && !vide(n.data));
  const propre = e => { const s = getComputedStyle(e), p = getComputedStyle(e.parentElement); return rgba(s.backgroundColor)[3] > 0 || s.color !== p.color || s.fontSize !== p.fontSize; };
  const cible = x => {
    let e = x.nodeType === 1 ? x : x.parentElement;
    const dessin = e.closest('svg');
    if (dessin) e = dessin;
    while (LIGNE.has(e.localName) && e.parentElement && (/^(a|button|label|summary)$/.test(e.parentElement.localName) || !propre(e)) && (texteDirect(e.parentElement) || /^(a|button|label|summary|h[1-6]|p|li|td|th|dt|dd|legend|figcaption)$/.test(e.parentElement.localName) && estTexte(e.parentElement))) e = e.parentElement;   // seulement vers un parent qui sait montrer son texte
    if (e.localName === 'source' && e.parentElement.localName === 'picture') e = e.parentElement.querySelector('img') || e;
    if (dessin && /^(a|button)$/.test(e.parentElement?.localName) && !texteDirect(e)) return e;
    return e === doc.documentElement ? doc.body : e;
  };
  const numero = el => el.hasAttribute(REPERE) ? Number(el.getAttribute(REPERE)) : null;

  /** Textes d'un élément, dans l'ordre. Des bouts de texte voisins (« 3 » puis « colis ») n'en font qu'un. */
  const textes = el => {
    const sortie = [];
    const parcourir = e => {
      let suite = [], rang = 0;
      const poser = () => {
        const texte = suite.map(n => n.data).join('');
        if (suite.length && !vide(texte)) sortie.push({ noeuds: suite, parent: e, i: rang++, texte });
        suite = [];
      };
      for (const n of e.childNodes) {
        if (n.nodeType === 3) suite.push(n);
        else if (n.nodeType === 8 && !e.hasAttribute(REPERE)) continue;
        else { poser(); if (n.nodeType === 1 && !SAUTES.has(n.localName)) parcourir(n); }
      }
      poser();
    };
    parcourir(el);
    return sortie;
  };
  const estTexte = el => texteDirect(el) || el.children.length > 0 && el.children.length < 12 && [...el.children].every(c => LIGNE.has(c.localName) || c.localName === 'svg' || c.localName === 'a') && !vide(el.textContent) || /^(select|a|button|summary|label)$/.test(el.localName);

  // --- Couleurs : quelle règle du projet l'emporte pour cet élément
  const couper = s => { const p = []; let n = 0, d = 0; for (let i = 0; i <= s.length; i++) { const c = s[i]; if (c === '(' || c === '[') n++; else if (c === ')' || c === ']') n--; else if ((c === ',' && !n) || i === s.length) { p.push(s.slice(d, i).trim()); d = i + 1; } } return p; };
  const poids = s => { const t = s.replace(/:where\([^)]*\)/g, ''); return (t.match(/#[\w-]+/g) || []).length * 10000 + (t.match(/\.[\w-]+|\[[^\]]*\]|(?<!:):(?!is|not|where|has)[\w-]+/g) || []).length * 100 + (t.match(/(?:^|[\s>+~(])[a-z][\w-]*/gi) || []).length; };
  const vraies = conditions => conditions.every(c => {
    const m = /^@(\w+)\s*(.*)$/s.exec(c);
    try { return !m ? false : m[1] === 'media' ? matchMedia(m[2]).matches : m[1] === 'supports' ? CSS.supports(m[2]) : m[1] === 'layer' || m[1] === 'container'; } catch { return false; }
  });
  /** Feuille « module » : .titre y devient page_titre__Ab1Cd (Next), page-module__Ab1Cd__titre (Turbopack) ou _titre_1x2y3_4 (Vite, 4 : sa ligne). Deux classes possibles : aucune n'est sûre, la règle ne sert pas. */
  const selecteurDe = r => {
    if (!r.module || r.lu) return r.lu || r.selecteur;
    const [noms, lignes] = r.module, classes = [...new Set([...doc.querySelectorAll('[class]')].flatMap(e => [...e.classList]))];
    let sur = true;
    const lu = r.selecteur.replace(/\.(-?[a-z_][\w-]*)/gi, (tout, c) => {
      const m = new RegExp(`^(?:(?:${noms})_${c}__[\\w-]+|(?:${noms})-module__[\\w-]+__${c}|_${c}_[\\w-]{5,}_${lignes[c]})$`), l = classes.filter(x => m.test(x));
      if (l.length !== 1) sur = false;
      return l.length === 1 ? '.' + CSS.escape(l[0]) : tout;
    });
    if (sur) r.lu = lu;
    return lu;
  };
  const correspond = (el, s) => { try { return el.matches(s); } catch { return false; } };
  const gagnante = (el, proprietes) => {
    if (proprietes.some(p => el.style?.getPropertyValue(p))) return { ici: true, el };   // écrit sur l'élément lui-même : aucune règle ne passe devant
    let mieux = null;
    regles.forEach((r, ordre) => {
      const p = proprietes.find(n => r.proprietes[n]);
      if (!p || !vraies(r.conditions)) return;
      for (const s of couper(selecteurDe(r))) if (correspond(el, s)) {
        const n = poids(s) * 1e5 + ordre;
        if (!mieux || n >= mieux.n) mieux = { n, r, p, x: r.proprietes[p] };
      }
    });
    return mieux;
  };
  /** La même chose, héritée d'un parent. « rendu » : la valeur calculée doit être la même en bas et en haut, sinon c'est le navigateur qui l'a choisie. */
  const enRemontant = (el, proprietes, rendu) => { for (let e = el; e; e = e.parentElement) { const g = gagnante(e, proprietes); if (g && !/^(?:inherit|unset)$/i.test(g.x?.valeur || '')) return !rendu || getComputedStyle(e)[rendu] === getComputedStyle(el)[rendu] ? { ...g, el: e } : null; } return null; };
  /** Suit var(--x) jusqu'à la valeur écrite en clair : c'est elle que l'on change. */
  const source = (el, g, tours = 0) => {
    if (!g || tours > 6) return null;
    if (g.ici) return { ici: true, n: numero(g.el) };
    const m = /var\(\s*(--[\w-]+)/.exec(g.x.valeur);
    const c = g.x.couleurs?.[0];
    if (m && (!c || c.de > m.index)) {   // une couleur après « var(--x, » n'est que la valeur de repli
      const v = enRemontant(el, [m[1]]);
      if (v || !c) return v && (source(el, v, tours + 1) || null);
    }
    return { nom: g.p, selecteur: g.r.selecteur, conditions: g.r.conditions, valeur: g.x.valeur, cle: c?.cle || g.x.cle || null, de: c?.de ?? 0, a: c?.a ?? g.x.valeur.length };
  };
  const rgba = t => { const m = /rgba?\(([^)]*)\)/.exec(t); if (m) { const v = m[1].split(/[\s,/]+/).filter(Boolean).map(parseFloat); return [v[0], v[1], v[2], v.length > 3 ? (m[1].includes('%') && v[3] > 1 ? v[3] / 100 : v[3]) : 1]; } return toile(t); };
  const pinceau = doc.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const toile = t => { if (!pinceau) return [0, 0, 0, 1]; pinceau.clearRect(0, 0, 1, 1); pinceau.fillStyle = '#000'; pinceau.fillStyle = t; pinceau.fillRect(0, 0, 1, 1); const d = pinceau.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const hexa = c => '#' + c.slice(0, 3).map(x => Math.round(x).toString(16).padStart(2, '0')).join('');
  const fondDe = el => {
    const couches = [];
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage !== 'none') return { el: e, image: true, couleur: null };
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) couches.push([c, e]);
      if (c[3] >= .99) break;
    }
    let b = [255, 255, 255];
    for (const [c] of couches.reverse()) b = b.map((x, i) => x * (1 - c[3]) + c[i] * c[3]);
    return { el: couches.length ? couches[couches.length - 1][1] : doc.body, couleur: b, image: false };
  };
  const clarte = c => { const [r, v, b] = c.map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * v + .0722 * b; };
  const contraste = el => {
    const f = fondDe(el);
    if (f.image) return null;
    const s = getComputedStyle(el), c = rgba(s.color), t = c.slice(0, 3).map((x, i) => x * c[3] + f.couleur[i] * (1 - c[3]));
    const [a, b] = [clarte(t), clarte(f.couleur)].sort((x, y) => y - x), taille = parseFloat(s.fontSize);
    return { rapport: (a + .05) / (b + .05), voulu: taille >= 24 || taille >= 18.66 && Number(s.fontWeight) >= 700 ? 3 : 4.5 };
  };
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
  const peuLisibles = () => {
    const vus = [];
    for (const el of [...doc.body.querySelectorAll('*')].slice(0, 4000)) {
      if (SAUTES.has(el.localName) || !texteDirect(el) || !visible(el) || el.closest('[disabled],[aria-disabled=true]')) continue;
      const c = contraste(el);
      if (c && c.rapport < c.voulu - .02) vus.push(el);
      if (vus.length > 200) break;
    }
    return vus;
  };

  // --- Description envoyée à la fenêtre
  /** Ce qu'affiche le bloc autour d'un texte : « Acacia 8 € » dit de quelle fiche vient ce « 8 € ». */
  const autour = (e, texte) => {
    for (let i = 0; e && e !== doc.body && i < 6; e = e.parentElement, i++) {
      const mots = [], pas = doc.createTreeWalker(e, NodeFilter.SHOW_TEXT);
      while (mots.length < 40 && pas.nextNode()) if (!SAUTES.has(pas.currentNode.parentElement?.localName)) mots.push(pas.currentNode.data);
      const t = net(mots.join(' '));
      if (/\p{L}{3}/u.test(t.replace(texte, ''))) return t.slice(0, 400);
    }
    return '';
  };
  const decrire = el => {
    const attributs = {}, s = getComputedStyle(el);
    for (const a of ['alt', 'placeholder', 'aria-label', 'title']) if (el.hasAttribute(a)) attributs[a] = el.getAttribute(a);
    if (el.localName === 'input' && /^(button|submit|reset)$/.test(el.type) && el.hasAttribute('value')) attributs.value = el.getAttribute('value');
    bouts = estTexte(el) ? textes(el).slice(0, 24) : [];
    const lien = el.closest('a[href]'), image = el.localName === 'img' ? el : null, fond = fondDe(el), sourceFond = fond.image ? gagnante(fond.el, ['background', 'background-image']) : null;
    const chemin = [];
    for (let e = el.parentElement; e && e !== doc.body && chemin.length < 6; e = e.parentElement) if (!LIGNE.has(e.localName)) chemin.push({ genre: genre(e), n: numero(e), classe: [...e.classList][0] || '' });
    const g = enRemontant(el, ['font-size'], 'fontSize');
    return {
      page: location.pathname, structure, langue: (el.closest('[lang]') || doc.documentElement).lang || '', n: numero(el), balise: el.localName, id: el.id || '', classes: [...el.classList].slice(0, 12), genre: genre(el), extrait: net(el.innerText || el.getAttribute('alt') || fichier(el)).slice(0, 90),
      textes: bouts.map(b => ({ n: numero(b.parent), i: b.i, pre: /^pre|break-spaces/.test(getComputedStyle(b.parent).whiteSpace), texte: b.texte, balise: b.parent.localName, id: b.parent.id || '', classes: [...b.parent.classList].slice(0, 12), genre: b.parent === el ? 'texte' : b.parent.localName, autour: numero(b.parent) === null ? autour(b.parent, b.texte) : '' })),
      attributs, chemin, copies: el.hasAttribute(REPERE) ? doc.querySelectorAll(`[${REPERE}="${numero(el)}"]`).length : 1,
      lien: lien && !lien.closest('svg') ? { n: numero(lien), valeur: lien.getAttribute('href'), texte: net(lien.textContent).slice(0, 300), id: lien.id, classes: [...lien.classList].slice(0, 12) } : null,
      image: image ? { n: numero(image), valeur: image.getAttribute('src') || '', texte: image.alt, id: image.id, classes: [...image.classList].slice(0, 12), largeur: image.naturalWidth, hauteur: image.naturalHeight, boite: Math.round(image.getBoundingClientRect().width), vue: image.currentSrc } : el.localName === 'svg' ? { n: numero(el), valeur: '', dessin: true, boite: Math.round(el.getBoundingClientRect().width) } : null,
      fondImage: sourceFond?.x?.image ? { ...sourceFond.x.image, vue: getComputedStyle(fond.el).backgroundImage } : null,
      couleurs: {
        texte: bouts.length || el.localName === 'svg' ? { valeur: hexa(rgba(s.color)), source: source(el, enRemontant(el, ['color'], 'color')) } : null,
        fond: fond.image || image ? null : { valeur: hexa(fond.couleur), source: source(fond.el, gagnante(fond.el, ['background', 'background-color'])), n: numero(fond.el), lui: fond.el === el },
        trait: parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== 'none' ? { valeur: hexa(rgba(s.borderTopColor)), source: source(el, gagnante(el, ['border', 'border-color'])) } : null,
      },
      taille: bouts.length ? { valeur: s.fontSize, racine: parseFloat(getComputedStyle(doc.documentElement).fontSize), source: g ? source(el, g) : null } : null,
      contraste: bouts.length ? contraste(el) : null,
    };
  };
  /** De quoi reconnaître un élément une fois la page relue ou redessinée : son texte, sinon sa place quand les balises de même nom sont restées aussi nombreuses. */
  const semblables = balise => [...doc.getElementsByTagName(balise)];
  const dit = el => net(el.textContent) || el.getAttribute('src') || '', memes = (l, texte) => l.filter(x => dit(x) === texte);
  const signe = el => { const l = semblables(el.localName), t = dit(el); return [structure, el.localName, t, l.indexOf(el), l.length, memes(l, t).length]; };
  const reconnaitre = ([, balise, texte, place, nombre, fois]) => { const l = semblables(balise), m = memes(l, texte), e = l.length === nombre ? l[place] : null; return fois === 1 && m.length === 1 ? m[0] : e && (dit(e) === texte || m.length < fois) ? e : null; };
  let repere = null, absent = 0, tour = Math.floor(Math.random() * 1e9);
  const touches = new Map();   // chaque élément touché garde son numéro : un texte tapé pour l'un ne s'affiche jamais dans un autre
  /** « suite » : la page a bougé toute seule, la personne n'a rien touché. Le panneau ne doit pas changer sous ses yeux. */
  const choisir = (el, montrer, suite = false) => {
    choisi = el; survole = null; absent = 0; repere = el && signe(el);
    if (!suite) tour++;
    if (!el) { bouts = []; suivre(); return dire('rien', { suite }); }
    poserHote();
    if (montrer) el.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    relancer();
    const d = decrire(el);
    touches.set(tour, { el, bouts }); touches.delete(tour - 8);
    dire('choisi', { d, suite, t: tour });
  };

  // --- Gestes : en mode retouche, toucher choisit ; la page ne réagit pas. En mode essai, elle vit sa vie.
  let appui = null;
  const fige = doc.createElement('style');
  fige.textContent = 'iframe{pointer-events:none!important}';
  const integre = e => [...doc.querySelectorAll('iframe')].find(f => { const r = f.getBoundingClientRect(); return e.clientX > r.left && e.clientX < r.right && e.clientY > r.top && e.clientY < r.bottom; });
  const arreter = e => { e.preventDefault(); e.stopImmediatePropagation(); };
  const ecouter = (nom, faire) => window.addEventListener(nom, e => { if (retoucher && e.isTrusted) faire(e); }, { capture: true, passive: false });
  ecouter('pointermove', e => { if (e.pointerType === 'touch') return; const x = e.composedPath()[0]; if (x.nodeType !== 1) return; const c = cible(x); if (c !== survole) { survole = c === doc.body ? null : c; poserHote(); relancer(); } });
  ecouter('pointerdown', e => { appui = { x: e.clientX, y: e.clientY }; if (e.pointerType !== 'touch') arreter(e); else e.stopImmediatePropagation(); });
  ecouter('pointercancel', () => { appui = null; });
  ecouter('pointerup', e => {
    e.stopImmediatePropagation();
    if (!appui || e.button || Math.hypot(e.clientX - appui.x, e.clientY - appui.y) > 8) return;
    appui = null;
    const x = e.composedPath()[0], c = integre(e) || cible(x.nodeType === 1 ? x : doc.elementFromPoint(e.clientX, e.clientY) || doc.body);
    choisir(c === doc.body ? null : c);
  });
  for (const n of ['mousedown', 'mouseup', 'click', 'dblclick', 'auxclick', 'submit', 'dragstart', 'mouseover', 'mouseenter', 'focusin']) ecouter(n, e => { if (n === 'focusin' || /mouse(over|enter)/.test(n)) e.stopImmediatePropagation(); else arreter(e); });
  window.addEventListener('dragover', e => { if (retoucher && e.dataTransfer?.types.includes('Files')) e.preventDefault(); }, true);
  window.addEventListener('drop', e => { const f = retoucher && e.dataTransfer?.files[0]; if (!f) return; arreter(e); choisir(cible(e.composedPath()[0])); dire('depot', { fichier: f }); }, true);
  for (const n of ['touchstart', 'touchend']) window.addEventListener(n, e => { if (retoucher) e.stopImmediatePropagation(); }, { capture: true, passive: true });
  window.addEventListener('pointerout', e => { if (!e.relatedTarget) survole = null; }, true);
  window.addEventListener('keydown', e => {
    const m = e.metaKey || e.ctrlKey;
    if (m && !e.altKey && /^[zy]$/i.test(e.key) && (retoucher || !/^(input|textarea)$/.test(doc.activeElement?.localName))) { arreter(e); dire('touche', { nom: e.shiftKey || /y/i.test(e.key) ? 'refaire' : 'annuler' }); }
    else if (retoucher && e.key === 'Escape') { arreter(e); choisir(null); }
    else if (retoucher && (e.key === 'Enter' || e.key === ' ') && doc.activeElement && doc.activeElement !== doc.body) { arreter(e); choisir(cible(doc.activeElement)); }
    else if (retoucher && !m && e.key.length === 1) arreter(e);
  }, true);

  // --- Un texte écrit par l'application revient à chaque écran redessiné : tant que la page n'est pas rechargée, la nouvelle version est remise.
  // Chaque nœud garde le texte qu'il avait d'abord : deux textes échangés entre eux ne tournent pas en rond.
  const remplaces = new Map(), adresses = new Map(), poses = new WeakMap();
  const origine = n => { const p = poses.get(n); return p && p.pose === n.data ? p.origine : net(n.data); };
  const ecrire = (n, v) => { const o = origine(n); n.data = n.data.replace(/^(\s*)[\s\S]*?(\s*)$/, (_, a, b) => a + v + b); poses.set(n, { origine: o, pose: n.data }); };
  const place = n => { const p = n.parentElement; return p ? p.localName + semblables(p.localName).indexOf(p) : ''; };
  /** « n » : le texte que la personne change. S'il vient d'être redessiné, son double à l'écran prend la nouvelle version tout de suite. */
  const remplacer = (o, v, n) => { remplaces.set(o, { v: net(v), ou: n?.isConnected ? place(n) : null }); veiller(); if (n && !n.isConnected) remettre(doc.documentElement); };
  const remettre = n => {
    if (n.nodeType === 3) {
      const t = net(n.data);
      // Le serveur du projet a relu le code : l'application dit elle-même le nouveau texte à cet endroit. Il n'y a plus rien à remettre, et l'ancien texte peut revenir.
      if (t && poses.get(n)?.pose !== n.data) for (const [o, x] of remplaces) if (x.v === t && x.ou === place(n)) remplaces.delete(o);
      const x = remplaces.get(origine(n));
      if (x && t !== x.v) ecrire(n, x.v);
    }
    else if (n.nodeType === 1) { if (n.localName === 'img' && adresses.has(n.getAttribute('src'))) n.setAttribute('src', adresses.get(n.getAttribute('src'))); for (const e of n.childNodes) remettre(e); }
  };
  const veille = new MutationObserver(lot => { for (const m of lot) { if (m.type === 'childList') m.addedNodes.forEach(remettre); else remettre(m.target); } });

  // Un décor qui bouge sans fin gêne pour viser : il s'arrête pendant les retouches.
  const figer = oui => { for (const a of doc.getAnimations?.() || []) if (a.effect?.getComputedTiming().iterations === Infinity) { if (oui) a.pause(); else if (a.playState === 'paused') a.play(); } };
  const veiller = () => veille.observe(doc.documentElement, { childList: true, characterData: true, subtree: true }), parNumero = n => doc.querySelector(`[${REPERE}="${Number(n)}"]`);

  const essai = doc.createElement('style');
  const relireStyles = async () => {
    try {
      const page = new DOMParser().parseFromString(await (await fetch(location.href, { cache: 'no-store' })).text(), 'text/html'), neufs = [...page.querySelectorAll('style')];
      [...doc.querySelectorAll('style')].filter(s => s !== essai && s.hasAttribute(REPERE) || s.parentElement === doc.head && s !== essai).slice(0, neufs.length).forEach((s, i) => { if (s.textContent !== neufs[i].textContent) s.textContent = neufs[i].textContent; });
    } catch { /* la page se rechargera */ }
    await Promise.all([...doc.querySelectorAll('link[rel~=stylesheet][href]')].filter(l => new URL(l.href).origin === location.origin).map(l => new Promise(fini => {
      const n = l.cloneNode(), u = new URL(l.href);
      u.searchParams.set('fdr', Date.now()); n.href = u; n.onload = n.onerror = () => { l.remove(); fini(); }; l.after(n);
    })));
    essai.textContent = '';
  };

  // --- Numéros et e-mails : leurs autres endroits dans la page se montrent changés aussi, chacun dans sa forme. Mêmes règles que reperer, noyau, meme et redire dans retoucher.py.
  const MAIL = /[\w.+%-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}(?![\w@-])/g, TEL = /(^|[^\w.,/+&#-]|wa\.me\/|phone=)((?:\+[\s.()/-]?)?\(?\d(?:[\s.()/-]{0,3}\d){6,15})(?!\w|[.,/-]\d)/g, PAYS = /^(?:1|7|2[07]|3[0-469]|4[013-9]|5[1-8]|6[0-6]|8[1246]|9[0-58]|\d{3})/;
  const reperer = t => [...[...t.matchAll(MAIL)].map(m => ({ d: m.index, x: m[0], mail: true })), ...[...t.matchAll(TEL)].map(m => ({ d: m.index + m[1].length, x: m[2] }))].sort((a, b) => a.d - b.d);
  const noyau = (n, pays = '') => { let c = n.replace(/\(0\)|\D/g, ''); if (n.includes('+') || c.startsWith('00')) { if (!n.includes('+')) c = c.slice(2); pays = PAYS.exec(c)?.[0] || ''; } return [pays, c.slice(pays.length).replace(/^0+/, '')]; };
  const meme = (a, b) => {
    if (a.mail || b.mail) return a.mail && b.mail && a.x.toLowerCase() === b.x.toLowerCase() ? '' : null;
    const [p, x] = noyau(a.x), [q, y] = noyau(b.x), devant = x && !q && y.endsWith(x) ? y.slice(0, -x.length) : '';
    return x === y && (p === q || !p || !q) ? q : devant && PAYS.exec(devant)?.[0] === devant && (!p || p === devant) ? devant : null;
  };
  const redire = (forme, neuf, deja) => {
    const [pays, vieux] = noyau(forme, deja), [autre, n] = noyau(neuf), colle = !/[^\d+]/.test(forme), nu = forme.replace(/\(0\)|\D/g, '');
    let c;
    if (n.length < (!autre || autre === (pays || '33') ? vieux.length : 7)) return null;
    if (pays) c = (forme.startsWith('00') ? '00' : '') + (autre || pays) + (nu.startsWith(`00${pays}0`) || nu.startsWith(`${pays}0`) ? '0' : '') + n;
    else if (autre && !(autre === '33' && /^\(*0/.test(forme))) return colle ? `+${autre}${n}` : neuf.trim();
    else c = autre ? '0' + n : neuf.replace(/\D/g, '');
    const bouts = forme.split(/(\(0\)|\d)/);
    if (bouts.filter(x => /^\d$/.test(x)).length === c.length) { let i = 0; return bouts.map(x => /^\d$/.test(x) ? c[i++] : x).join(''); }
    return colle ? (forme.includes('+') ? '+' : '') + c : !autre === !pays ? neuf.trim() : pays ? `+${autre || pays} ${neuf.trim().replace(/^\(?0/, '')}` : c;
  };
  const suivis = new Map();   // pour chaque champ : où se trouvait l'ancien numéro, et ce qui y était écrit

  const recevoir = {
    coordonnees(m) {
      const anciens = reperer(m.de), neufs = reperer(m.vers), lien = touches.get(m.t)?.el.closest('a[href]');
      if (!suivis.has(m.cle)) {
        const siens = touches.get(m.t)?.bouts[m.k]?.noeuds || [], l = [], v = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT), dedans = t => reperer(t).some(x => anciens.some(y => meme(y, x) !== null));
        while (v.nextNode()) { const n = v.currentNode; if (!siens.includes(n) && !SAUTES.has(n.parentElement?.localName) && dedans(n.data)) l.push([n, n.data]); }
        for (const e of doc.querySelectorAll('a[href]')) { const h = e.getAttribute('href'); if (/^(?:tel|mailto|https:\/\/wa\.me)/i.test(h) && dedans(h)) l.push([e, h]); }
        suivis.set(m.cle, l);
      }
      if (neufs.length !== anciens.length) return;   // pas encore tapé en entier
      for (const [n, avant] of suivis.get(m.cle)) {
        let apres = avant;
        for (const x of reperer(avant).reverse()) {
          const i = anciens.findIndex(y => meme(y, x) !== null), v = i < 0 ? x.x : x.mail ? neufs[i].x : redire(x.x, neufs[i].x, meme(anciens[i], x));
          if (v === null) return;
          apres = apres.slice(0, x.d) + v + apres.slice(x.d + x.x.length);
        }
        if (n.nodeType === 3) ecrire(n, apres.trim()); else { n.setAttribute('href', apres); if (n === lien) dire('lien', { t: m.t, valeur: apres }); }
      }
    },
    mode(m) { if ('retoucher' in m) retoucher = m.retoucher; if (m.regles) regles = m.regles; if (m.noms) noms = m.noms; if (!retoucher) { survole = null; fige.remove(); } else (doc.head || doc.documentElement).append(fige); figer(retoucher); suivre(); relancer(); },
    texte(m) {
      const b = touches.get(m.t)?.bouts[m.k];
      if (!b) return;
      const [avant, apres] = [/^\s*/.exec(b.texte)[0], /\s*$/.exec(b.texte)[0]], n = b.noeuds[0], o = b.noeuds.length === 1 ? origine(n) : net(m.ancien || '');
      n.data = avant + m.valeur + apres;
      b.noeuds.slice(1).forEach(x => { x.data = ''; });
      if (m.ancien) { poses.set(n, { origine: o, pose: n.data }); remplacer(o, m.valeur, n); }
    },
    /** Un texte à trous, montré tel qu'il sera ; l'application le recalcule quand la page est relue. */
    parties(m) {
      const b = touches.get(m.t)?.bouts[m.k], poser = (n, v) => { remplacer(origine(n), v, n); ecrire(n, v); };
      if (!b) return;
      if (b.noeuds.length === 1) {
        let i = 0, s = '', t = b.noeuds[0].data;
        for (const [k, a] of m.anciens.entries()) { const j = t.indexOf(a, i); if (j < 0) return; s += t.slice(i, j) + m.valeurs[k]; i = j + a.length; }
        poser(b.noeuds[0], net(s + t.slice(i)));
      } else for (const [k, a] of m.anciens.entries()) { const n = b.noeuds.find(x => net(x.data) === net(a)); if (n && a !== m.valeurs[k]) poser(n, net(m.valeurs[k])); }
    },
    attribut(m) { const el = touches.get(m.t)?.el; if (el && /^(alt|placeholder|title|aria-label|value|href)$/.test(m.nom)) (m.nom === 'href' ? el.closest('a') : el)?.setAttribute(m.nom, m.valeur); },
    // Un changement déjà fait, remis sur un élément désigné par son numéro
    poser(m) {
      if (m.ancien) { remplacer(net(m.ancien), m.valeur); return remettre(doc.documentElement); }
      const e = parNumero(m.n);
      if (!e) return;
      if (m.attribut) return e.setAttribute(m.attribut, m.valeur);
      const b = textes(e).find(t => t.parent === e && t.i === m.i);
      if (b) { b.noeuds[0].data = /^\s*/.exec(b.texte)[0] + m.valeur + /\s*$/.exec(b.texte)[0]; b.noeuds.slice(1).forEach(n => { n.data = ''; }); }
    },
    poserStyle(m) { parNumero(m.n)?.style.setProperty(m.nom, m.valeur); essai.textContent = ''; recevoir.redire(); },
    poserImage(m) { const e = parNumero(m.n); if (e?.localName === 'img') { for (const x of [e, ...e.closest('picture')?.querySelectorAll('source') || []]) x.removeAttribute('srcset'); e.src = m.url; if (!seule) recevoir.redire(); } },
    retirer(m) { parNumero(m.n)?.remove(); },
    nom(m) { const v = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT); while (v.nextNode()) if (v.currentNode.data.includes(m.ancien)) v.currentNode.data = v.currentNode.data.split(m.ancien).join(m.neuf); },
    morceaux(m) {   // « Martin<br>Dupont » : le nom se lit d'une traite, mais aucun texte ne le contient en entier
      const colle = t => t.replace(/\s+/g, '').replaceAll('’', "'"), nom = colle(m.nom), e = [...doc.body.querySelectorAll('*')].filter(x => x.children.length && x.textContent.length < 600 && !SAUTES.has(x.localName) && colle(x.textContent) === nom && !x.closest('[hidden]'));
      dire('morceaux', { nombre: e.filter(x => ![...x.children].some(y => colle(y.textContent) === nom) && ![...x.childNodes].some(y => y.nodeType === 3 && colle(y.data) === nom)).length });
    },
    image(m) { if (m.ancienne) { adresses.set(m.ancienne, m.neuve); remettre(doc.documentElement); veiller(); } },
    essai(m) { if (!essai.isConnected) (doc.head || doc.documentElement).append(essai); essai.textContent = m.css; },
    async styles(m) { if (m.css === null || m.css === undefined) await relireStyles(); else recevoir.essai(m); dire('lisibilite', { nombre: peuLisibles().length }); if (choisi) dire('choisi', { d: decrire(choisi), meme: true }); },
    lisibilite() { dire('lisibilite', { nombre: peuLisibles().length }); },
    montrerPeuLisible() { const l = peuLisibles(); if (l.length) choisir(cible(l[0]), true); },
    choisir(m) {
      if ('parent' in m) { let e = choisi, k = -1; while (e && k < m.parent) { e = e.parentElement; if (e && !LIGNE.has(e.localName)) k++; } if (e) choisir(e); }
      else if ('n' in m) { choisir(parNumero(m.n), true); }
      else if ('rang' in m) choisir(liste[m.rang] || null, true);
      else choisir(null);
    },
    reprendre() { if (choisi) choisir(choisi, false, true); else dire('rien', { suite: true }); },
    redire() { if (choisi) dire('choisi', { d: decrire(choisi), meme: true }); },
    lister() {
      liste = [];
      const vus = new Set(), sortie = [];
      for (const el of [...doc.body.querySelectorAll('*')].slice(0, 6000)) {
        if (SAUTES.has(el.localName) && el.localName !== 'svg' || !(texteDirect(el) || el.localName === 'img' || el.localName === 'svg' || /^(input|textarea)$/.test(el.localName))) continue;
        const c = cible(el);
        if (vus.has(c) || !visible(c)) continue;
        const extrait = net(c.innerText || c.getAttribute('alt') || c.getAttribute('placeholder') || c.getAttribute('aria-label') || fichier(c)).slice(0, 90);
        if (!extrait && genre(c) === 'champ') continue;   // un champ sans exemple n'a rien à changer : son étiquette est déjà dans la liste
        vus.add(c); liste.push(c);
        sortie.push({ genre: genre(c), extrait });
        if (liste.length >= 400) break;
      }
      dire('liste', { liste: sortie });
    },
    la() { dire('la'); },
    /** L'application a-t-elle rangé dans le navigateur des données que le code a changées depuis ? Elle les montre alors encore. */
    async garde(m) {
      if (!m.vieux.length) return dire('garde', { extrait: null });
      await new Promise(r => setTimeout(r, 500));   // l'application se dessine
      const nombres = (x, p = 0) => typeof x === 'number' ? [x] : x && typeof x === 'object' && p < 6 ? Object.values(x).flatMap(y => nombres(y, p + 1)) : [];
      let reste = 40000, trouve = null;
      const chercher = (x, p = 0) => {
        if (trouve || !x || p > 12 || --reste < 0) return;
        if (typeof x === 'string') x = [x]; else if (typeof x !== 'object') return;
        const enfants = Object.values(x), mots = new Set(enfants.filter(v => typeof v === 'string').map(net));
        const v = mots.size && m.vieux.find(([t, n]) => t.every(y => mots.has(y)) && (!n.length || (l => n.every(y => l.includes(y)))(nombres(x))) && (t.length + n.length > 1 || doc.body.innerText.includes(t[0])));
        if (v) trouve = v[0][0]; else for (const y of enfants) if (y && typeof y === 'object') chercher(y, p + 1);
      };
      try { for (const r of [localStorage, sessionStorage]) for (let i = 0; i < r.length; i++) { const v = r.getItem(r.key(i)); try { chercher(JSON.parse(v)); } catch { chercher(v); } } } catch { /* page sans mémoire */ }
      try {
        for (const { name } of trouve ? [] : await indexedDB.databases()) await new Promise(fini => {
          const o = indexedDB.open(name); o.onerror = o.onblocked = fini; o.onupgradeneeded = () => o.transaction.abort();
          o.onsuccess = () => { const b = o.result, noms = [...b.objectStoreNames], fermer = () => { b.close(); fini(); }; b.onversionchange = fermer; if (!noms.length) return fermer(); const t = b.transaction(noms); for (const n of noms) t.objectStore(n).getAll(null, 500).onsuccess = e => chercher(e.target.result); t.oncomplete = t.onabort = fermer; };
        });
      } catch { /* navigateur sans IndexedDB */ }
      dire('garde', { extrait: trouve });
    },
    aller(m) { location.href = m.url; },
    recharger(m) { try { sessionStorage.setItem('fdr-place', JSON.stringify([scrollX, scrollY, m.n ?? null, m.suite && choisi ? choisi.isConnected ? signe(choisi) : repere : null])); } catch { /* page sans mémoire */ } location.reload(); },
  };
  window.addEventListener('message', e => {
    if (e.source !== window.parent || !seule && e.origin !== ORIGINE || !e.data || !Object.hasOwn(recevoir, e.data.fenetre)) return;
    e.stopImmediatePropagation();
    recevoir[e.data.fenetre](e.data);
  }, true);
  // En mode « Utiliser », un lien vers un autre site s'ouvre à côté : ici, il laisserait un cadre vide. Dans la page à emporter, un lien vers une autre page passe par la fenêtre.
  window.addEventListener('click', e => {
    const a = !retoucher && !e.defaultPrevented && e.composedPath().find(x => x.localName === 'a' && x.hasAttribute('href')), href = a && a.getAttribute('href');
    if (!href || a.target === '_blank') return;
    if (/^(?:https?:)?\/\//i.test(href)) { if (a.origin !== location.origin) { e.preventDefault(); window.open(a.href, '_blank', 'noopener'); } return; }
    if (!seule || /^[a-z][\w+.-]*:/i.test(href)) return;
    e.preventDefault();
    if (href[0] === '#') location.hash = href; else dire('ouvrir', { href });
  });
  // Le panneau s'ouvre sous le doigt, sur un téléphone : ce que l'on vient de toucher reste en vue, même derrière une barre fixe.
  window.addEventListener('resize', () => { if (!choisi || !retoucher) return; const r = choisi.getBoundingClientRect(); if (r.bottom > innerHeight * .72 || r.top < 40) choisi.scrollIntoView({ block: r.height > innerHeight * .6 ? 'start' : 'center' }); });
  window.addEventListener('error', e => { if (e.message) dire('erreur', { message: String(e.message).slice(0, 200) }); });

  const pret = () => {
    let garde = null;
    try { garde = JSON.parse(sessionStorage.getItem('fdr-place')); sessionStorage.removeItem('fdr-place'); } catch { /* première visite */ }
    dire('prete', { page: location.pathname, titre: doc.title });
    if (garde) setTimeout(() => {
      const [x, y, n, s] = garde;
      let fois = 12;
      scrollTo(x, y);
      const reprendre = () => {
        if (choisi) return;   // la personne a déjà touché autre chose
        const e = s ? reconnaitre(s) : n !== null && parNumero(n);
        if (!e && s && fois--) return setTimeout(reprendre, 120);   // l'application n'a pas fini de se dessiner
        const r = e && e.getBoundingClientRect();
        if (e && visible(e)) choisir(e, !s || r.bottom < 0 || r.top > innerHeight, !!s); else if (e) dire('cache'); else if (s) choisir(null, false, true);   // « cache » : l'application est revenue à son premier écran
      };
      reprendre();
    }, 60);
    dire('lisibilite', { nombre: peuLisibles().length, depart: true });
  };
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', () => setTimeout(pret, 0)); else pret();
  let ici = location.href;
  setInterval(() => {
    if (location.href !== ici) { ici = location.href; dire('adresse', { page: location.pathname }); }
    if (!choisi) return;
    if (choisi.isConnected) { repere = signe(choisi); absent = 0; return; }
    // React, Vue ou Svelte ont remplacé l'élément par son double : c'est toujours lui que la personne regarde
    const e = reconnaitre([structure, choisi.localName, dit(choisi), repere[3], repere[4], repere[5]]);
    if (e && visible(e)) choisir(e, false, true); else if (++absent > 3) choisir(null, false, true);
  }, 400);
})();

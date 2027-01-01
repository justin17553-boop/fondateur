// Mémoire de remplacement, pour la page à emporter seulement. Son cadre est fermé : le navigateur y refuse à l'application
// localStorage, IndexedDB, les cookies et le service worker. Sans remplaçants, elle s'arrêterait dès son démarrage.
// Rien n'est gardé après la fermeture : la personne essaie l'application vide, pas avec ses vraies données.
(() => {
  'use strict';
  const poser = (sur, nom, value) => { try { Object.defineProperty(sur, nom, { configurable: true, writable: true, value }); } catch { /* le navigateur garde le sien */ } };
  const jamais = () => new Promise(() => {});

  for (const nom of ['localStorage', 'sessionStorage']) {
    const m = new Map(), outils = {
      getItem: k => m.get(String(k)) ?? null, setItem: (k, v) => { m.set(String(k), String(v)); }, removeItem: k => { m.delete(String(k)); },
      clear: () => m.clear(), key: i => [...m.keys()][i] ?? null, get length() { return m.size; },
    };
    poser(window, nom, new Proxy(outils, {   // « localStorage.theme = 'sombre' » marche aussi
      get: (o, k) => k in o ? o[k] : m.get(k), set: (o, k, v) => { m.set(k, String(v)); return true; }, has: (o, k) => k in o || m.has(k),
      deleteProperty: (o, k) => { m.delete(k); return true; }, ownKeys: () => [...m.keys()],
      getOwnPropertyDescriptor: (o, k) => m.has(k) ? { value: m.get(k), writable: true, enumerable: true, configurable: true } : undefined,
    }));
  }
  const biscuits = new Map();
  try {
    Object.defineProperty(document, 'cookie', {
      configurable: true, get: () => [...biscuits].map(x => x.join('=')).join('; '),
      set: v => { const [n, ...x] = String(v).split(';')[0].split('='); if (/max-age=(0|-)|expires=thu, 01 jan 1970/i.test(v)) biscuits.delete(n.trim()); else biscuits.set(n.trim(), x.join('=').trim()); },
    });
  } catch { /* le navigateur garde les siens */ }
  poser(navigator, 'serviceWorker', { register: jamais, ready: jamais(), controller: null, getRegistration: async () => undefined, getRegistrations: async () => [], addEventListener() {}, removeEventListener() {}, startMessages() {} });
  const tiroir = { match: async () => undefined, put: async () => {}, add: async () => {}, addAll: async () => {}, delete: async () => false, keys: async () => [] };
  poser(window, 'caches', { open: async () => tiroir, match: async () => undefined, has: async () => false, delete: async () => false, keys: async () => [] });
  for (const nom of ['pushState', 'replaceState']) {   // l'adresse de la page à emporter ne change pas : l'application change d'écran quand même
    const vrai = history[nom].bind(history);
    poser(history, nom, (etat, titre, url) => { try { vrai(etat, titre, url); } catch { try { vrai(etat, titre); } catch { /* cadre sans historique */ } } });
  }

  // --- IndexedDB en mémoire. Une réponse par tour, dans l'ordre du vrai : l'application a le temps de poser la question suivante dans sa réponse.
  const faute = (nom, texte) => new DOMException(texte, nom), copie = v => structuredClone(v), bases = new Map(), attente = [], canal = new MessageChannel();
  canal.port1.onmessage = () => attente.shift()();
  const tour = f => { attente.push(f); canal.port2.postMessage(0); };
  const rang = k => typeof k === 'number' ? 1 : k instanceof Date ? 2 : typeof k === 'string' ? 3 : k instanceof ArrayBuffer || ArrayBuffer.isView(k) ? 4 : Array.isArray(k) ? 5 : 0;
  const octets = k => [...new Uint8Array(k.buffer || k, k.byteOffset || 0, k.byteLength)];
  const bonne = k => { const r = rang(k); return r === 5 ? k.every(bonne) : r > 0 && !(r < 3 && Number.isNaN(+k)); };
  const enCle = k => { if (!bonne(k)) throw faute('DataError', 'Clé refusée'); return copie(k); };
  const comparer = (a, b) => {
    const r = rang(a), s = rang(b);
    if (r !== s) return r < s ? -1 : 1;
    if (r === 4) return comparer(octets(a), octets(b));
    if (r === 5) { for (let i = 0; i < a.length && i < b.length; i++) { const c = comparer(a[i], b[i]); if (c) return c; } return Math.sign(a.length - b.length); }
    return +(r === 2 ? +a > +b : a > b) - +(r === 2 ? +a < +b : a < b);
  };
  const lire = (v, chemin) => Array.isArray(chemin) ? (l => l.includes(undefined) ? undefined : l)(chemin.map(c => lire(v, c))) : chemin === '' ? v : chemin.split('.').reduce((o, c) => o === null || o === undefined ? undefined : o[c], v);
  const injecter = (v, chemin, k) => { const l = chemin.split('.'), fin = l.pop(); l.reduce((o, c) => o[c] ??= {}, v)[fin] = k; };
  const voulue = q => q === undefined || q === null ? () => true : q instanceof IDBKeyRange ? k => q.includes(k) : (c => k => comparer(k, c) === 0)(enCle(q));
  const noms = l => Object.assign([...l].sort(), { contains(x) { return this.includes(x); }, item(i) { return this[i] ?? null; } });
  const place = (lignes, k) => { let a = 0, b = lignes.length; while (a < b) { const m = (a + b) >> 1; if (comparer(lignes[m].cle, k) < 0) a = m + 1; else b = m; } return a; };
  const clesDe = (index, v) => { const k = lire(v, index.chemin); return index.multiple && Array.isArray(k) ? k.filter((x, i) => bonne(x) && k.findIndex(y => rang(y) && comparer(x, y) === 0) === i) : bonne(k) ? [k] : []; };

  class Cible extends EventTarget {
    static reponses(...l) {
      for (const n of l) Object.defineProperty(this.prototype, 'on' + n, { configurable: true, get() { return this['_on' + n] || null; }, set(f) { this.removeEventListener(n, this['_on' + n]); this['_on' + n] = typeof f === 'function' ? f : null; if (this['_on' + n]) this.addEventListener(n, this['_on' + n]); } });
    }
    annoncer(e, de) { if (de) Object.defineProperty(e, 'target', { value: de }); return this.dispatchEvent(e); }
  }
  class Demande extends Cible {
    constructor(source, transaction) { super(); Object.assign(this, { source, transaction, readyState: 'pending', _r: undefined, _e: null }); }
    get result() { if (this.readyState === 'pending') throw faute('InvalidStateError', 'Réponse pas encore arrivée'); return this._r; }
    get error() { if (this.readyState === 'pending') throw faute('InvalidStateError', 'Réponse pas encore arrivée'); return this._e; }
    finir(r, e = null) { this._r = e ? undefined : r; this._e = e; this.readyState = 'done'; }
  }
  Demande.reponses('success', 'error');
  class Ouverture extends Demande {}
  Ouverture.reponses('blocked', 'upgradeneeded');

  class Transaction extends Cible {
    constructor(db, choix, mode) {
      super();
      const b = db._b;
      Object.assign(this, { db, mode, durability: 'default', error: null, objectStoreNames: noms(choix), _file: [], _vus: new Map(), _finie: false, _avant: null });
      b.file.push(this);
      if (b.file.length === 1) tour(() => this._partir());
    }
    _partir() {
      if (this._partie) return;
      this._partie = true;
      if (this.mode !== 'readonly') this._avant = [this.db._b.version, new Map([...this.db._b.magasins].map(([n, m]) => [n, { ...m, lignes: [...m.lignes], index: new Map(m.index) }]))];
      this._avancer();
    }
    _avancer() {
      if (this._finie) return;
      const x = this._file.shift();
      if (!x) return this._clore('complete');
      const [d, agir] = x;
      try { d.finir(agir()); } catch (e) { d.finir(null, e); }
      if (!d.error) { d.annoncer(new Event('success')); return tour(() => this._avancer()); }
      const options = { bubbles: true, cancelable: true }, e = new Event('error', options);
      d.annoncer(e);
      const f = new Event('error', options);
      if (e.defaultPrevented) f.preventDefault();
      if (!e.cancelBubble) this.annoncer(f, d);
      if (e.defaultPrevented || f.defaultPrevented) tour(() => this._avancer()); else this._abandonner(d.error);
    }
    _abandonner(e) {
      if (this._finie) throw faute('InvalidStateError', 'Transaction finie');
      this.error = e; this._finie = true;
      if (this._avant) [this.db._b.version, this.db._b.magasins] = this._avant;
      tour(() => {
        for (const [d] of this._file.splice(0)) { d.finir(null, faute('AbortError', 'Transaction abandonnée')); d.annoncer(new Event('error', { bubbles: true, cancelable: true })); this.annoncer(new Event('error', { bubbles: true, cancelable: true }), d); }
        this._clore('abort');
      });
    }
    _clore(comment) {
      const b = this.db._b;
      this._finie = true; b.file.splice(b.file.indexOf(this), 1);
      this.annoncer(new Event(comment, { bubbles: comment === 'abort' }));
      this._suite?.(comment);
      if (b.file[0]) tour(() => b.file[0]?._partir());
    }
    _demander(source, agir, d = new Demande(source, this)) {
      if (this._finie) throw faute('TransactionInactiveError', 'Transaction finie');
      d.readyState = 'pending'; this._file.push([d, agir]);
      return d;
    }
    objectStore(n) {
      if (this._finie) throw faute('InvalidStateError', 'Transaction finie');
      if (!this.objectStoreNames.includes(n)) throw faute('NotFoundError', `Pas de réserve « ${n} »`);
      if (!this._vus.has(n)) this._vus.set(n, new Magasin(this, n));
      return this._vus.get(n);
    }
    abort() { this._abandonner(null); }
    commit() {}
  }
  Transaction.reponses('complete', 'error', 'abort');

  class Source {   // ce qu'une réserve et un index savent faire tous les deux
    get(q) { return this._lire(q, l => copie(l[0]?.valeur)); }
    getKey(q) { return this._lire(q, l => copie(l[0]?.principale)); }
    getAll(q, n) { return this._lire(q, l => l.slice(0, n || undefined).map(x => copie(x.valeur))); }
    getAllKeys(q, n) { return this._lire(q, l => l.slice(0, n || undefined).map(x => copie(x.principale))); }
    count(q) { return this._lire(q, l => l.length); }
    openCursor(q, sens = 'next') { return this._parcourir(q, sens, CurseurAvecValeur); }
    openKeyCursor(q, sens = 'next') { return this._parcourir(q, sens, Curseur); }
    _lire(q, rendre) { const bon = voulue(q); return this._t._demander(this, () => rendre(this._lignes().filter(x => bon(x.cle)))); }
    _parcourir(q, sens, Genre) { const c = new Genre(this, voulue(q), sens); c.request = this._t._demander(this, () => c._chercher(1)); return c.request; }
  }
  class Magasin extends Source {
    constructor(t, n) { super(); this._t = this.transaction = t; this._n = n; this._vus = new Map(); }
    get _m() { const m = this._t.db._b.magasins.get(this._n); if (!m) throw faute('InvalidStateError', 'Réserve supprimée'); return m; }
    get name() { return this._n; }
    get keyPath() { return this._m.chemin; }
    get autoIncrement() { return this._m.auto; }
    get indexNames() { return noms(this._m.index.keys()); }
    _lignes() { return this._m.lignes; }
    _ecrire(v, k, neuve) {
      if (this._t.mode === 'readonly') throw faute('ReadOnlyError', 'Lecture seule');
      const m = this._m, w = copie(v);
      if (m.chemin !== null) { if (k !== undefined) throw faute('DataError', 'Clé donnée deux fois'); k = lire(w, m.chemin); }
      if (k === undefined ? !m.auto : !bonne(k)) throw faute('DataError', 'Clé manquante ou refusée');
      let cle = k === undefined ? k : copie(k);
      return this._t._demander(this, () => {
        const ici = this._m;
        if (cle === undefined) { cle = ici.suivant++; if (ici.chemin !== null) injecter(w, ici.chemin, cle); } else if (ici.auto && typeof cle === 'number' && cle >= ici.suivant) ici.suivant = Math.floor(cle) + 1;
        const i = place(ici.lignes, cle), la = ici.lignes[i] && comparer(ici.lignes[i].cle, cle) === 0;
        if (la && neuve) throw faute('ConstraintError', 'Cette clé existe déjà');
        for (const x of ici.index.values()) if (x.unique) for (const c of clesDe(x, w)) if (ici.lignes.some(l => comparer(l.cle, cle) && clesDe(x, l.valeur).some(d => comparer(c, d) === 0))) throw faute('ConstraintError', `« ${x.nom} » doit rester unique`);
        ici.lignes.splice(i, la ? 1 : 0, { cle, principale: cle, valeur: w }); ici.tri = {};
        return copie(cle);
      });
    }
    put(v, k) { return this._ecrire(v, k, false); }
    add(v, k) { return this._ecrire(v, k, true); }
    delete(q) {
      if (!arguments.length) throw new TypeError('Clé manquante');
      if (this._t.mode === 'readonly') throw faute('ReadOnlyError', 'Lecture seule');
      if (q === undefined || q === null) throw faute('DataError', 'Clé manquante');
      const bon = voulue(q);
      return this._t._demander(this, () => { const m = this._m; m.lignes = m.lignes.filter(x => !bon(x.cle)); m.tri = {}; });
    }
    clear() { if (this._t.mode === 'readonly') throw faute('ReadOnlyError', 'Lecture seule'); return this._t._demander(this, () => { const m = this._m; m.lignes = []; m.tri = {}; }); }
    index(n) {
      if (!this._m.index.has(n)) throw faute('NotFoundError', `Pas d'index « ${n} »`);
      if (!this._vus.has(n)) this._vus.set(n, new Index(this, n));
      return this._vus.get(n);
    }
    createIndex(n, chemin, { unique = false, multiEntry = false } = {}) {
      if (this._t.mode !== 'versionchange') throw faute('InvalidStateError', 'Hors d’une mise à niveau');
      if (this._m.index.has(n)) throw faute('ConstraintError', `L'index « ${n} » existe déjà`);
      this._m.index.set(n, { nom: n, chemin, unique, multiple: multiEntry });
      return this.index(n);
    }
    deleteIndex(n) { if (!this._m.index.delete(n)) throw faute('NotFoundError', `Pas d'index « ${n} »`); this._vus.delete(n); }
  }
  class Index extends Source {
    constructor(magasin, n) { super(); this._t = magasin._t; this.objectStore = magasin; this._n = n; }
    get _x() { return this.objectStore._m.index.get(this._n); }
    get name() { return this._n; }
    get keyPath() { return this._x.chemin; }
    get unique() { return this._x.unique; }
    get multiEntry() { return this._x.multiple; }
    _lignes() { const m = this.objectStore._m, x = this._x; return (m.tri ??= {})[this._n] ??= m.lignes.flatMap(l => clesDe(x, l.valeur).map(cle => ({ cle, principale: l.cle, valeur: l.valeur }))).sort((a, b) => comparer(a.cle, b.cle) || comparer(a.principale, b.principale)); }
  }
  class Curseur {
    constructor(source, bon, direction) { Object.assign(this, { source, direction, _bon: bon, _ici: null }); }
    get key() { return this._ici.cle; }
    get primaryKey() { return this._ici.principale; }
    _chercher(n, k, p) {
      const sens = this.direction.startsWith('prev') ? -1 : 1, unique = this.direction.endsWith('unique');
      let l = this.source._lignes().filter(x => this._bon(x.cle));
      if (unique) l = l.filter((x, i) => !i || comparer(l[i - 1].cle, x.cle));
      if (sens < 0) l = [...l].reverse();
      const ici = this._ici, apres = x => { const c = comparer(x.cle, ici.cle) || (unique ? 0 : comparer(x.principale, ici.principale)); return c * sens > 0; };
      l = l.filter(x => (!ici || apres(x)) && (k === undefined || (comparer(x.cle, k) || (p === undefined ? 0 : comparer(x.principale, p))) * sens >= 0));
      if (!l[n - 1]) return null;
      this._ici = l[n - 1]; this._v = undefined;
      return this;
    }
    _aller(...x) { this.source._t._demander(this.source, () => this._chercher(...x), this.request); }
    continue(k) { this._aller(1, k === undefined ? k : enCle(k)); }
    continuePrimaryKey(k, p) { this._aller(1, enCle(k), enCle(p)); }
    advance(n) { this._aller(n); }
    update(v) { const m = this.source.objectStore || this.source; return m.keyPath === null ? m.put(v, this.primaryKey) : m.put(v); }
    delete() { return (this.source.objectStore || this.source).delete(this.primaryKey); }
  }
  class CurseurAvecValeur extends Curseur { get value() { return this._v ??= copie(this._ici.valeur); } }

  class Base extends Cible {
    constructor(b) { super(); this._b = b; this._fermee = false; }
    get name() { return this._b.nom; }
    get version() { return this._b.version; }
    get objectStoreNames() { return noms(this._b.magasins.keys()); }
    get _niveau() { const t = this._b.file[0]; if (t?.mode !== 'versionchange' || t._finie) throw faute('InvalidStateError', 'Hors d’une mise à niveau'); return t; }
    createObjectStore(n, { keyPath = null, autoIncrement = false } = {}) {
      const t = this._niveau;
      if (this._b.magasins.has(n)) throw faute('ConstraintError', `La réserve « ${n} » existe déjà`);
      this._b.magasins.set(n, { chemin: keyPath, auto: autoIncrement, suivant: 1, lignes: [], index: new Map() });
      t.objectStoreNames = this.objectStoreNames;
      return t.objectStore(n);
    }
    deleteObjectStore(n) { const t = this._niveau; if (!this._b.magasins.delete(n)) throw faute('NotFoundError', `Pas de réserve « ${n} »`); t._vus.delete(n); t.objectStoreNames = this.objectStoreNames; }
    transaction(l, mode = 'readonly') {
      l = typeof l === 'string' ? [l] : [...new Set(l)];
      if (this._fermee) throw faute('InvalidStateError', 'Base fermée');
      if (!l.length) throw faute('InvalidAccessError', 'Aucune réserve demandée');
      for (const n of l) if (!this._b.magasins.has(n)) throw faute('NotFoundError', `Pas de réserve « ${n} »`);
      return new Transaction(this, l, mode);
    }
    close() { this._fermee = true; this._b.ouvertes.delete(this); }
  }
  Base.reponses('abort', 'close', 'error', 'versionchange');

  const prevenir = (b, voulu) => { for (const o of [...b.ouvertes]) o.annoncer(new IDBVersionChangeEvent('versionchange', { oldVersion: b.version, newVersion: voulu })); };
  class Fabrique {
    open(nom, version) {
      if (version !== undefined && !(Math.floor(version) >= 1)) throw new TypeError('Version refusée');
      const d = new Ouverture(null, null);
      tour(() => {
        const b = bases.get(nom) || { nom, version: 0, magasins: new Map(), file: [], ouvertes: new Set() }, avant = b.version, neuve = version === undefined ? avant || 1 : Math.floor(version);
        if (neuve < avant) { d.finir(null, faute('VersionError', 'Version plus ancienne que celle de la base')); return d.annoncer(new Event('error', { bubbles: true, cancelable: true })); }
        const db = new Base(b), pret = () => { b.ouvertes.add(db); d.finir(db); d.annoncer(new Event('success')); };
        bases.set(nom, b);
        if (neuve === avant) return pret();
        prevenir(b, neuve);
        const t = new Transaction(db, [...b.magasins.keys()], 'versionchange');
        t._suite = comment => {
          d.transaction = null;
          if (comment === 'complete') return tour(pret);
          db.close(); if (!avant) bases.delete(nom);
          d.finir(null, faute('AbortError', 'Mise à niveau abandonnée')); d.annoncer(new Event('error', { bubbles: true, cancelable: true }));
        };
        t._avancer = () => {   // la mise à niveau commence par prévenir l'application, qui crée ses réserves
          delete t._avancer; b.version = neuve; d.transaction = t; d.finir(db);
          d.annoncer(new IDBVersionChangeEvent('upgradeneeded', { oldVersion: avant, newVersion: neuve }));
          tour(() => t._avancer());
        };
      });
      return d;
    }
    deleteDatabase(nom) {
      const d = new Ouverture(null, null);
      tour(() => { const b = bases.get(nom); if (b) prevenir(b, null); bases.delete(nom); d.finir(undefined); d.annoncer(new IDBVersionChangeEvent('success', { oldVersion: b?.version || 0, newVersion: null })); });
      return d;
    }
    async databases() { return [...bases.values()].map(b => ({ name: b.nom, version: b.version })); }
    cmp(a, b) { return comparer(enCle(a), enCle(b)); }
  }
  for (const [nom, valeur] of Object.entries({ indexedDB: new Fabrique(), IDBFactory: Fabrique, IDBRequest: Demande, IDBOpenDBRequest: Ouverture, IDBDatabase: Base, IDBTransaction: Transaction, IDBObjectStore: Magasin, IDBIndex: Index, IDBCursor: Curseur, IDBCursorWithValue: CurseurAvecValeur })) poser(window, nom, valeur);
})();

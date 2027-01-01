# travailler-sans-reseau : la saisie ne se perd jamais, et n'arrive jamais deux fois

**Ouvre ce module quand** le produit sert là où le réseau manque : entrepôt, sous-sol, camion, chantier, salon, campagne ; « ça a perdu ma saisie », « il faut que ça marche hors ligne », « synchroniser ».
**Entrées** : ce qui se saisit sur place, qui modifie la même chose, combien de temps sans réseau, photos ou non. **Livrable** : la file d'envoi, ce que voit la personne, l'essai avec coupures.
**Équipe** : `developpeur` réalise → `casseur` coupe, ferme et double → `auditeur-telephone` contrôle ce qui s'affiche.

## 1. Prendre le niveau le plus bas qui suffit

| Besoin | Réponse |
|---|---|
| ne pas perdre un formulaire | garder la saisie en cours sur l'appareil, et la rendre à la réouverture |
| continuer à travailler, envoyer plus tard | une **file d'envoi** (§2). C'est le cas courant |
| plusieurs personnes modifient les mêmes fiches, longtemps, sans réseau | un moteur de synchronisation, comme PowerSync. Il lit la base **sans passer par ses règles d'accès** : elles se réécrivent chez lui |

Consulter hors ligne demande aussi une copie locale : dis de quand elle date (« liste de 14 h 05 »).

## 2. La file d'envoi

Chaque geste s'écrit d'abord sur l'appareil, avec **une clé créée au moment du geste**. L'envoi rejoue la même clé jusqu'à ce que le serveur réponde ; `unique` sur cette clé, côté serveur, rend le doublon impossible ; une clé déjà reçue obtient la même réponse que la première fois (`insert … on conflict (cle) do nothing`), ni 409 ni 500.

```js file
const db = await new Promise((ok, ko) => { const r = indexedDB.open("file", 1); r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error);
  r.onupgradeneeded = () => r.result.createObjectStore("envois", { keyPath: "cle" }).createIndex("ordre", "ordre"); });
db.onversionchange = () => db.close();                                  // sinon une nouvelle version attend, sans rien dire, que ce vieil onglet se ferme
const agir = (geste, mode = "readwrite") => new Promise((ok, ko) => { const t = db.transaction("envois", mode, { durability: "strict" }), r = geste(t.objectStore("envois")); t.oncomplete = () => ok(r.result); t.onabort = () => ko(t.error); });
export const attente = () => agir((s) => s.index("ordre").getAll(), "readonly");
const noter = (x, plus) => agir((s) => s.put({ ...x, ...plus }));
let ordre = 0;

export const saisir = (objet, quoi, compte) => noter({ cle: crypto.randomUUID(), ordre: ordre = Math.max(ordre + 1, Date.now() * 1000), objet, quoi, compte, etat: "en attente", fait_a: new Date().toISOString() });

export const envoyer = (compte) => navigator.locks.request("envoi", { ifAvailable: true }, async (verrou) => {
  if (!verrou) return "déjà en cours";                                  // un autre onglet s'en charge
  const bloques = new Set(); let panne = false;                         // l'ordre est gardé par objet, pas entre objets
  for (const x of await attente()) {
    if (x.compte !== compte) continue;                                  // jamais la file de l'un avec le compte de l'autre
    if (x.etat === "échec" || x.etat === "à choisir") bloques.add(x.objet);
    if (bloques.has(x.objet)) continue;
    const r = await fetch("/api/evenements", { method: "POST", redirect: "error", signal: AbortSignal.timeout(20000), headers: { "content-type": "application/json", "idempotency-key": x.cle }, body: JSON.stringify(x) }).catch(() => null);
    if (r?.ok) { await agir((s) => s.delete(x.cle)); continue; }
    if (r?.status === 500 && !panne) { panne = true; bloques.add(x.objet); continue; }   // un envoi qui casse le serveur ne retient que son objet ; au second, c'est le serveur
    if (!r || r.status >= 500 || [401, 408, 429].includes(r.status)) return "plus tard";   // on s'arrête, rien n'est perdu
    await noter(x, { etat: r.status === 409 ? "à choisir" : "échec", raison: r.status }); bloques.add(x.objet);
  }
  return panne ? "plus tard" : "fini";
});
```

- **Quand envoyer** : aussitôt après chaque saisie, à l'ouverture, au retour du réseau, au retour au premier plan, puis chaque minute. Après un échec, attends 5 secondes, puis le double, jusqu'à 10 minutes. L'envoi en arrière-plan n'est qu'un plus : l'iPhone et Firefox ne l'offrent pas aux pages web, et une application balayée de l'écran s'arrête.
- **Une photo est un envoi à part**, réduite avant d'être rangée, reliée par la clé du geste. Elle part dans un `FormData`, avec deux minutes de délai : `JSON.stringify` la changerait en `{}`, sans erreur. Depuis Expo 56, elle s'envoie avec `new File(uri)` d'`expo-file-system` ; `{ uri, name, type }` est refusé, sauf avec la variable `EXPO_PUBLIC_USE_RN_FETCH=1`, le temps de changer.
- **Application Expo** : même file, dans `expo-sqlite`, écrite en une transaction.
- **Le serveur** garde l'heure de l'appareil (`fait_a`) et la sienne. Il compare `compte` à la session et répond 401 s'ils diffèrent : un onglet resté ouvert enverrait sinon les gestes de l'un au nom de l'autre. Un événement reçu en retard ne fait pas reculer l'état : la transition se vérifie au serveur (`modules/ecritures-simultanees.md` §2).
- **La page elle-même s'ouvre sans réseau** : un service worker garde la page et son code (§2 bis), sinon un onglet rechargé au sous-sol n'affiche qu'une erreur. Il demande `https` ou `localhost`, comme `crypto.randomUUID` et `navigator.locks`.
- **Un site iPhone peut perdre ses données** après sept jours sans visite : demande `navigator.storage.persist()`, et propose l'application installée à qui travaille avec.

## 2 bis. La page s'ouvre sans réseau

Fichier `sw.js`, à la racine du site. La page l'installe par `navigator.serviceWorker.register("/sw.js")`.

```js ouverture
const COPIE = "page-1", FICHIERS = ["/", "/file.js"];                   // la page et tout ce qu'elle charge : complète la liste
addEventListener("install", (e) => e.waitUntil(caches.open(COPIE).then((c) => c.addAll(FICHIERS)).then(() => skipWaiting())));
addEventListener("activate", (e) => e.waitUntil(clients.claim()));
addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/")) return;   // les données ne viennent jamais d'ici
  const arret = new AbortController(), delai = setTimeout(() => arret.abort(), 4000);                        // quatre secondes pour répondre, pas pour tout envoyer
  e.respondWith(fetch(e.request, { signal: arret.signal })
    .then(async (r) => { clearTimeout(delai); const c = await caches.open(COPIE); if (r.ok) c.put(e.request, r.clone()); return r; })   // le réseau d'abord : une mise à jour se voit tout de suite
    .catch(async () => (await caches.match(e.request, { ignoreSearch: true })) ?? (e.request.mode === "navigate" ? caches.match("/") : Response.error())));
});
```

- La page gardée ne contient **aucune donnée de la personne** : elles viennent de `/api/` ou de la copie locale de son compte. Sinon, le suivant sur le même appareil les lirait.
- Un fichier oublié dans la liste manque le jour où le réseau manque : ouvre la page une fois, coupe, rouvre.

## 3. Dire vrai à l'écran

- « Enregistré sur ce téléphone », puis « Envoyé ». Jamais « Envoyé » avant la réponse du serveur.
- Un compteur toujours visible : « 3 en attente, 1 à revoir ». Il s'ouvre sur la liste, avec la raison et un geste : renvoyer, corriger, abandonner.
- **409** : montre les deux versions, la personne choisit. **401** : fais reconnecter, la file reste ; l'adresse d'envoi répond 401, jamais un renvoi vers la page de connexion.
- Se déconnecter avec des envois en attente : préviens, et garde-les pour ce compte.
- Le mode avion n'est pas une erreur : ni alerte rouge, ni fenêtre qui bloque.

## 4. Couper pour de vrai

`await context.setOffline(true)` coupe le réseau d'une page Playwright. Joue tout, dans cet ordre, puis **compte** : autant de lignes au serveur que de gestes, aucune en double, ordre gardé pour chaque objet.

1. Vingt saisies hors ligne, puis réseau rétabli.
2. Le serveur répond 503 : tout reste en attente, un seul appel. Un seul envoi fait répondre 500 : les autres passent.
3. Le serveur enregistre mais sa réponse se perd (ferme la connexion) : la même clé repart, une seule ligne.
4. La page est fermée en plein envoi, puis rouverte.
5. Deux onglets envoient en même temps.
6. Un autre compte se connecte : la file du premier ne part pas.
7. Un 422 et un 409 : ils s'arrêtent, le reste passe, rien ne tourne en rond.
8. Le réseau est là mais rien ne répond : après vingt secondes, tout est encore en attente et la file repart.
9. Réseau coupé, la page est fermée puis rouverte : elle s'affiche, montre la file et accepte une saisie.

Puis deux cas à part : une mise à jour de l'application avec des envois en attente, et un appareil presque plein (l'écriture échoue : le dire, ne rien effacer).

## Contrôle

- Les neuf coupures sont jouées, avec le compte des lignes avant et après.
- Aucun « Envoyé » n'apparaît avant la réponse du serveur.
- Un refus définitif se voit et se traite ; il ne bloque que son objet.
- La clé est `unique` dans la base du serveur, pas seulement vérifiée par le code.

*File écrite pour Fondateur et essayée dans Chromium. Règles d'envoi reformulées de `field-inspections-mobile` (Tashen Muthayan), de `tapak` (Abi Eka Putra Wulyono) et de `low-bandwidth-app-dev` (Brel Nosse), tous MIT, voir `THIRD_PARTY_NOTICES.md`.*

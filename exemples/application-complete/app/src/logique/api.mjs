// Appels à l'API (docs/api.md). Trois issues : réponse, refus (rien n'est enregistré), sans réponse.
export function creerApi({ base = '', fetch: appeler = (...a) => fetch(...a), delaiMs = 15_000 } = {}) {
  async function demander(chemin, { methode = 'GET', corps, secret } = {}) {
    const controle = new AbortController();
    const minuteur = setTimeout(() => controle.abort(), delaiMs);
    try {
      const entetes = {};
      if (corps) entetes['content-type'] = 'application/json';
      if (secret) entetes.authorization = `Bearer ${secret}`;
      const reponse = await appeler(`${base}/api${chemin}`, {
        method: methode, headers: entetes, body: corps && JSON.stringify(corps),
        signal: controle.signal, cache: 'no-store',
      });
      const contenu = await reponse.json();
      if (reponse.ok) return { ok: true, donnees: contenu };
      // Une erreur du serveur, ou une page d'un relais : on ne sait pas ce qui a été enregistré.
      if (reponse.status >= 500 || !contenu?.erreur?.code) return { ok: false, sansReponse: true };
      return { ok: false, sansReponse: false, statut: reponse.status, ...contenu.erreur };
    } catch {
      return { ok: false, sansReponse: true };
    } finally {
      clearTimeout(minuteur);
    }
  }
  const chemin = (reference) => `/commandes/${encodeURIComponent(reference)}`;
  return {
    async semaine() {
      const r = await demander('/semaine');
      return r.ok && !r.donnees?.vendredi ? { ok: false, sansReponse: true } : r;
    },
    async commander(corps) {
      const r = await demander('/commandes', { methode: 'POST', corps });
      return r.ok && !(r.donnees?.commande && r.donnees.secret) ? { ok: false, sansReponse: true } : r;
    },
    consulter: (reference, secret) => demander(chemin(reference), { secret }),
    annuler: (reference, secret) => demander(`${chemin(reference)}/annulation`, { methode: 'POST', secret }),
  };
}

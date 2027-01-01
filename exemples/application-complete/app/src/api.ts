export const BASE = (process.env.EXPO_PUBLIC_API_URL ?? '').replace(/\/+$/, '');

export type Semaine = {
  vendredi: string; limite: string; capacite: number; restants: number; maxParCommande: number;
  tarifs: { petit: number; grand: number };
  lieux: { id: string; nom: string; horaire: string }[];
};
export type Commande = {
  vendredi: string; petits: number; grands: number; lieu: string; prenom: string; total: number;
  statut: 'confirmee' | 'annulee'; annulableJusqua: string;
};
export type Envoi = {
  prenom: string; telephone: string; petits: number; grands: number; lieu: string; vendredi: string; cle: string;
};

export type Echec = { ok: false; statut: number; erreur: string; message?: string; champ?: string };
export type Reponse<T> = { ok: true; statut: number; corps: T } | Echec;

/** statut 0 : aucune réponse exploitable (réseau coupé, délai dépassé, réponse illisible). */
async function appeler<T>(chemin: string, attendu: keyof T, init: RequestInit = {}): Promise<Reponse<T>> {
  const coupure = new AbortController();
  const delai = setTimeout(() => coupure.abort(), 15_000);
  try {
    const r = await fetch(`${BASE}${chemin}`, { ...init, signal: coupure.signal, cache: 'no-store' });
    const corps = await r.json().catch(() => null);
    if (r.ok && corps && corps[attendu] !== undefined) return { ok: true, statut: r.status, corps };
    if (!r.ok) {
      return { ok: false, statut: r.status, erreur: corps?.erreur ?? 'interne', message: corps?.message, champ: corps?.champ };
    }
    return { ok: false, statut: 0, erreur: 'reseau' };
  } catch {
    return { ok: false, statut: 0, erreur: 'reseau' };
  } finally {
    clearTimeout(delai);
  }
}

const porteur = (jeton: string) => ({ authorization: `Bearer ${jeton}` });

export const lireSemaine = () => appeler<Semaine>('/api/semaine', 'vendredi');
export const envoyerCommande = (envoi: Envoi) =>
  appeler<{ jeton: string; commande: Commande }>('/api/commandes', 'jeton', {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(envoi),
  });
export const lireCommande = (jeton: string) =>
  appeler<{ commande: Commande }>('/api/ma-commande', 'commande', { headers: porteur(jeton) });
export const annulerCommande = (jeton: string) =>
  appeler<{ commande: Commande }>('/api/ma-commande', 'commande', { method: 'DELETE', headers: porteur(jeton) });

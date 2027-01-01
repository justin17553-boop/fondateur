'use strict';
// « Cette semaine » : affiché seulement avec des chiffres reçus du serveur.
(() => {
  const section = document.getElementById('semaine');
  const casier = document.getElementById('casier');

  function phrase(id, avant, date, apres = '') {
    document.getElementById(id).replaceChildren(avant, creer('span', 'insecable', date), apres);
  }

  async function charger() {
    try {
      const reponse = await fetch('/api/semaine', { cache: 'no-store', signal: AbortSignal.timeout(10000) });
      if (!reponse.ok) throw new Error();
      const { vendredi, limite, capacite, restants } = await reponse.json();
      if (!Number.isInteger(capacite) || !Number.isInteger(restants) || capacite < 1 || capacite > 500 ||
          restants < 0 || restants > capacite) throw new Error();

      phrase('retrait', 'Retrait le vendredi ', dateCourte(vendredi));
      phrase('limite', restants === 0 ? 'Les commandes pour le vendredi suivant ouvrent le mercredi ' : 'Commande jusqu’au mercredi ',
        dateCourte(limite), restants === 0 ? ' à 20\u00a0h.' : ' à 20\u00a0h');
      document.getElementById('restants').textContent =
        restants === 0 ? 'Complet pour ce vendredi'
          : `${restants} ${restants === 1 ? 'panier restant' : 'paniers restants'} sur ${capacite}`;
      while (casier.children.length < capacite) casier.append(creer('span'));
      while (casier.children.length > capacite) casier.lastChild.remove();
      [...casier.children].forEach((c, i) => c.classList.toggle('prise', i < capacite - restants));
      section.hidden = false;
    } catch {
      section.hidden = true; // jamais de chiffre périmé ni inventé
    }
  }

  charger();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) charger(); });
})();

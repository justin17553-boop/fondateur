// Accueil : la date visée, sa limite et les paniers libres, tels que le serveur les donne.
// Sans réponse, la page garde son texte général : rien n'est calculé sur l'appareil.
(() => {
  // « 1er janvier », et jamais de retour à la ligne entre le jour et le mois.
  const insecable = (texte) => texte.replace(/ 1 /, ' 1er ').replace(/(\d+(?:er)?) /, '$1\u00a0');
  const format = (timeZone) => new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', timeZone });
  const jourDe = (date) => insecable(format('UTC').format(new Date(`${date}T00:00:00Z`)));
  const jourDeParis = (instant) => insecable(format('Europe/Paris').format(new Date(instant)));

  function afficher(s) {
    const chapeau = document.getElementById('semaine');
    const vendredi = jourDe(s.vendredi);
    const limite = jourDeParis(s.limite);
    chapeau.textContent = s.complet
      ? `Je suis maraîchère à Saint-Aubry-les-Prés. Complet pour ${vendredi}. Les commandes pour le ${jourDe(s.vendrediSuivant)} ouvrent ${limite} à\u00a020\u00a0h.`
      : `Je suis maraîchère à Saint-Aubry-les-Prés. Commandez avant ${limite} à\u00a020\u00a0h. Retrait ${vendredi}. Paiement sur place.`;

    const prises = s.capacite - s.restants;
    document.querySelectorAll('.cases span').forEach((c, i) => c.classList.toggle('prise', i < prises));

    const compte = document.getElementById('compte');
    if (s.restants === 0) {
      const fort = document.createElement('strong');
      fort.textContent = 'Complet';
      compte.replaceChildren(fort);
    } else {
      const fort = document.createElement('strong');
      fort.textContent = `${s.restants}\u00a0${s.restants > 1 ? 'paniers libres' : 'panier libre'}`;
      compte.replaceChildren(fort, ` sur\u00a0${s.capacite}`);
    }
    document.getElementById('legende').hidden = false;
  }

  const valide = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s.vendredi) && /^\d{4}-\d{2}-\d{2}$/.test(s.vendrediSuivant)
    && !Number.isNaN(Date.parse(s.limite)) && s.capacite === 40
    && Number.isInteger(s.restants) && s.restants >= 0 && s.restants <= s.capacite;

  async function charger() {
    try {
      const reponse = await fetch('/api/semaine', { signal: AbortSignal.timeout(10000) });
      if (!reponse.ok) return;
      const semaine = await reponse.json();
      if (valide(semaine)) afficher(semaine);
    } catch {
      // Hors réseau ou serveur arrêté : le texte général reste juste.
    }
  }

  charger();
  // Retour par « Précédent » après une commande : le nombre libre a pu changer.
  window.addEventListener('pageshow', (e) => { if (e.persisted) charger(); });
})();

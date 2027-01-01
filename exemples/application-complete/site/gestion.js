'use strict';
(() => {
  const CLE = 'gestion';
  const INJOIGNABLE = 'Impossible de joindre le serveur.';
  const AUTRE = 'Un problème est survenu. Réessayez.';
  const LIEUX = [['ferme', 'À la ferme'], ['zinc', 'Au Zinc Vert']];
  const $ = (id) => document.getElementById(id);

  let semaineCourante = null; // vendredi renvoyé sans paramètre
  let choix = null;         // null : en cours ; 'suivant' ; ou une date de la liste
  let tour = 0;               // seule la dernière demande a le droit d'afficher
  let envoi = false;
  let aAnnuler = null;        // commande dont la confirmation est ouverte
  let affiche = '';           // vendredi de la liste à l'écran

  const appeler = (chemin, options = {}) =>
    fetch('/api/gestion/' + chemin, { cache: 'no-store', signal: AbortSignal.timeout(10000), ...options });
  const autorisation = () => ({ Authorization: 'Bearer ' + sessionStorage.getItem(CLE) });

  function montrerConnexion(message = '') {
    tour++;
    if ($('confirmation').open) $('confirmation').close();
    aAnnuler = null;
    $('confirmation-titre').textContent = '';
    $('confirmation-detail').textContent = '';
    sessionStorage.removeItem(CLE);
    semaineCourante = null;
    choix = null;
    $('autres').hidden = true;
    $('autre').replaceChildren();
    $('contenu-liste').replaceChildren();
    $('titre-liste').textContent = 'Commandes de la semaine';
    $('etat').textContent = '';
    $('panne').hidden = true;
    $('liste').hidden = true;
    $('connexion').hidden = false;
    $('expiree').textContent = message;
    $('expiree').hidden = !message;
    erreurMdp('');
    $('mdp').value = '';
  }

  function erreurMdp(texte) {
    $('mdp-erreur').textContent = texte ? 'Erreur\u00a0: ' + texte : '';
    $('mdp').setAttribute('aria-invalid', String(Boolean(texte)));
  }

  function montrerListe() {
    $('connexion').hidden = true;
    $('liste').hidden = false;
  }

  $('formulaire').addEventListener('submit', async (evenement) => {
    evenement.preventDefault();
    if (envoi) return;
    const motDePasse = $('mdp').value;
    $('expiree').hidden = true;
    erreurMdp('');
    if (!motDePasse) { erreurMdp('Saisissez le mot de passe.'); $('mdp').focus(); return; }
    envoi = true;
    $('ouvrir').setAttribute('aria-disabled', 'true');
    $('ouvrir').textContent = 'Ouverture…';
    try {
      const reponse = await appeler('session', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ motDePasse }),
      });
      const donnees = await reponse.json().catch(() => ({}));
      if (reponse.status === 201 && donnees.jeton) {
        sessionStorage.setItem(CLE, donnees.jeton);
        $('mdp').value = '';
        montrerListe();
        $('titre-liste').focus();
        await charger();
      } else {
        erreurMdp(reponse.status === 401 ? 'Mot de passe refusé.'
          : reponse.status === 429 ? 'Trop d’essais. Patientez avant de recommencer.'
            : donnees.message || AUTRE);
        $('mdp').focus();
      }
    } catch {
      erreurMdp(INJOIGNABLE);
      $('mdp').focus();
    } finally {
      envoi = false;
      $('ouvrir').removeAttribute('aria-disabled');
      $('ouvrir').textContent = 'Ouvrir la liste';
    }
  });

  // Le serveur donne les vendredis à montrer (fermetures sautées, sauf s'ils ont des commandes).
  function proposer(vendredis, enCours) {
    const suivant = vendredis.find((v) => v > enCours);
    const autres = vendredis.filter((v) => v !== enCours && v !== suivant);
    $('autre').replaceChildren(new Option('Choisir…', ''), ...autres.map((v) => new Option('Vendredi ' + dateCourte(v), v)));
    $('autre').value = autres.includes(choix) ? choix : '';
    $('autres').hidden = !autres.length;
    return suivant;
  }

  async function lire(vendredi) {
    const reponse = await appeler('commandes' + (vendredi ? '?vendredi=' + vendredi : ''), { headers: autorisation() });
    if (reponse.status === 401) return { expire: true };
    const donnees = await reponse.json().catch(() => ({}));
    if (!reponse.ok || !Array.isArray(donnees.commandes)) {
      return { panne: reponse.status === 429 ? 'Trop d’essais rapprochés. Patientez un peu, puis réessayez.' : donnees.message || AUTRE };
    }
    return { donnees };
  }

  async function charger(annonce = '') {
    const moi = ++tour;
    $('ce').setAttribute('aria-pressed', String(choix === null));
    $('suivant').setAttribute('aria-pressed', String(choix === 'suivant'));
    // Rien de périmé à l'écran pendant la demande ni après un échec.
    $('contenu-liste').replaceChildren();
    $('titre-liste').textContent = 'Commandes de la semaine';
    $('panne').hidden = true;
    $('etat').textContent = 'Chargement…';
    let resultat;
    try {
      // La semaine en cours est relue à chaque fois : elle change après le vendredi.
      resultat = await lire();
      if (moi !== tour) return;
      if (resultat.donnees) {
        semaineCourante = resultat.donnees.vendredi;
        const suivant = proposer(resultat.donnees.vendredis || [], semaineCourante);
        const voulu = choix === 'suivant' ? suivant : choix;
        if (voulu && voulu !== semaineCourante) resultat = await lire(voulu);
      }
    } catch {
      resultat = { panne: INJOIGNABLE };
    }
    if (moi !== tour) return;
    if (resultat.expire) {
      montrerConnexion('Votre session a expiré.');
      $('titre-connexion').focus();
      return;
    }
    $('etat').textContent = '';
    if (resultat.panne) {
      $('panne-texte').textContent = resultat.panne;
      $('panne').hidden = false;
      return;
    }
    afficher(resultat.donnees);
    $('etat').textContent = annonce;
  }

  const accord = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
  const somme = (liste, champ) => liste.reduce((t, c) => t + c[champ], 0);
  const euros = (n) => `${n}\u00a0€`;

  function numero(brut) {
    const net = brut.replace(/[^\d+]/g, '');
    const lisible = /^0\d{9}$/.test(net) ? net.match(/\d\d/g).join(' ') : net;
    return { net, lisible };
  }

  function carte(c) {
    const li = creer('li');
    const haut = creer('div', 'ligne');
    const qui = creer('div', 'qui');
    const paniers = [c.petits && accord(c.petits, 'petit'), c.grands && accord(c.grands, 'grand')].filter(Boolean).join(', ');
    const nom = creer('p');
    nom.append(creer('strong', '', c.prenom || 'Coordonnées effacées'));
    qui.append(nom, creer('p', '', paniers));
    haut.append(qui, creer('p', 'montant', euros(c.total)));
    li.append(haut);
    const { net, lisible } = numero(c.telephone || '');
    if (net) {
      const lien = creer('a', 'tel', lisible);
      lien.href = 'tel:' + net;
      li.append(lien);
    }
    // Coordonnées déjà effacées : plus rien à retirer à la main.
    if (c.id !== undefined && c.prenom) {
      const bouton = creer('button', 'bouton secondaire danger', retraitPasse() ? 'Effacer les coordonnées' : 'Annuler');
      bouton.type = 'button';
      bouton.setAttribute('aria-label', retraitPasse() ? `Effacer les coordonnées de ${c.prenom}` : `Annuler la commande de ${c.prenom}`);
      bouton.addEventListener('click', () => demander(c, paniers));
      const rang = creer('div', 'rang');
      rang.append(bouton);
      li.append(rang);
    }
    return li;
  }

  // La liste en cours part d'aujourd'hui : un vendredi affiché avant elle est un retrait passé.
  const retraitPasse = () => affiche < semaineCourante;

  function demander(c, paniers) {
    const passe = retraitPasse();
    aAnnuler = { ...c, passe };
    $('confirmation-titre').textContent = passe
      ? `Effacer les coordonnées de ${c.prenom}\u00a0?`
      : `Annuler la commande de ${c.prenom}\u00a0?`;
    $('confirmation-detail').textContent = `${paniers}, ${euros(c.total)}, vendredi ${dateCourte(affiche)}. `
      + (passe ? 'Le prénom et le téléphone seront effacés. La vente reste dans les totaux.'
        : 'Les paniers seront remis en vente, le prénom et le téléphone effacés. Aucun message n’est envoyé\u00a0: prévenez la personne.');
    $('garder').textContent = passe ? 'Garder les coordonnées' : 'Garder la commande';
    $('confirmer').textContent = passe ? 'Effacer les coordonnées' : 'Oui, annuler';
    $('confirmation').showModal();
  }

  async function annuler({ id, prenom, passe }) {
    $('contenu-liste').replaceChildren();
    $('etat').textContent = passe ? 'Effacement…' : 'Annulation…';
    const moi = ++tour;
    let statut = 0;
    try {
      statut = (await appeler('commandes/' + encodeURIComponent(id), { method: 'DELETE', headers: autorisation() })).status;
    } catch { /* pas de réponse */ }
    if (moi !== tour) return;
    if (statut === 401) {
      montrerConnexion('Votre session a expiré.');
      $('titre-connexion').focus();
      return;
    }
    $('titre-liste').focus();
    if (statut === 204) return charger(passe ? 'Coordonnées effacées.' : `Commande de ${prenom} annulée.`);
    if (statut === 404) return charger('Cette commande n’est plus dans la liste.');
    $('etat').textContent = '';
    $('panne-texte').textContent = `${passe ? 'L’effacement n’a pas été confirmé' : 'L’annulation n’a pas été confirmée'}. Réaffichez la liste avant de recommencer.`;
    $('panne').hidden = false;
  }

  function afficher(d) {
    affiche = d.vendredi;
    const liste = d.commandes;
    $('titre-liste').textContent = 'Vendredi ' + dateCourte(d.vendredi);

    const resume = creer('ul', 'resume');
    const petits = somme(liste, 'petits');
    const grands = somme(liste, 'grands');
    for (const [chiffre, legende] of [
      [d.reserves, `${d.reserves > 1 ? 'paniers' : 'panier'} sur ${d.capacite}`],
      [petits, petits > 1 ? 'petits' : 'petit'],
      [grands, grands > 1 ? 'grands' : 'grand'],
      [euros(d.totalEuros), 'à encaisser'],
    ]) {
      const li = creer('li');
      li.append(creer('strong', '', String(chiffre)), ' ' + legende);
      resume.append(li);
    }
    const etat = creer('p', '', Date.now() < Date.parse(d.limite)
      ? `Commandes ouvertes jusqu’au mercredi ${dateCourte(d.limite)} à 20\u00a0h`
      : 'Commandes closes');
    $('contenu-liste').replaceChildren(resume, etat);

    if (!liste.length) {
      $('contenu-liste').append(creer('p', 'bandeau', 'Aucune commande pour ce vendredi.'));
      return;
    }
    const lieux = creer('div', 'lieux');
    for (const [id, nom] of LIEUX) {
      const ici = liste.filter((c) => c.lieu === id);
      const section = creer('section');
      section.append(creer('h2', '', nom));
      if (ici.length) {
        section.append(creer('p', 'aide', [accord(ici.length, 'commande'),
          accord(somme(ici, 'petits'), 'petit'), accord(somme(ici, 'grands'), 'grand')].join(', ')));
        const ul = creer('ul', 'commandes');
        ul.append(...ici.map(carte));
        section.append(ul);
      } else {
        section.append(creer('p', 'aide', 'Aucun retrait ici.'));
      }
      lieux.append(section);
    }
    $('contenu-liste').append(lieux);
  }

  $('ce').addEventListener('click', () => { choix = null; charger(); });
  $('suivant').addEventListener('click', () => { choix = 'suivant'; charger(); });
  $('autre').addEventListener('change', () => { if ($('autre').value) { choix = $('autre').value; charger(); } });
  $('actualiser').addEventListener('click', () => charger());
  $('garder').addEventListener('click', () => $('confirmation').close());
  $('confirmer').addEventListener('click', () => {
    const commande = aAnnuler;
    aAnnuler = null;
    $('confirmation').close();
    if (commande) annuler(commande);
  });
  $('reessayer').addEventListener('click', () => { $('titre-liste').focus(); charger(); });
  $('sortir').addEventListener('click', () => {
    const entetes = autorisation();
    montrerConnexion(); // l'écran est vidé tout de suite, même sans réseau
    $('titre-connexion').focus();
    appeler('session', { method: 'DELETE', headers: entetes, keepalive: true }).catch(() => {});
  });

  if (sessionStorage.getItem(CLE)) { montrerListe(); charger(); } else montrerConnexion();
})();

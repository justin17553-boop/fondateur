// Page de la maraîchère. La session est un cookie HttpOnly : la page ne garde rien.
// Les prénoms sont une saisie libre : toujours textContent, jamais innerHTML.
(() => {
  const $ = (id) => document.getElementById(id);
  const PAS_DE_REPONSE = 'Le serveur ne répond pas. Réessayez.';
  const NON_ENREGISTREE = 'L’annulation n’a pas été enregistrée. Réessayez.';
  let aAnnuler = null;

  /** Rend { statut, corps } ; statut 0 sans réponse lisible. */
  async function appeler(methode, chemin, corps) {
    try {
      const reponse = await fetch(`/api/gestion/${chemin}`, {
        method: methode,
        headers: corps ? { 'content-type': 'application/json' } : {},
        body: corps ? JSON.stringify(corps) : undefined,
        signal: AbortSignal.timeout(10000),
      });
      return { statut: reponse.status, corps: await reponse.json() };
    } catch {
      return { statut: 0, corps: null };
    }
  }

  const typographie = (texte) => texte.replace(/'/g, '’');
  const messageDe = (r) => (r.statut === 503 && r.corps?.erreur?.message ? typographie(r.corps.erreur.message) : PAS_DE_REPONSE);

  const jour = (date) => new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', timeZone: 'UTC' })
    .format(new Date(`${date}T00:00:00Z`)).replace(/^1 /, '1er ').replace(' ', '\u00a0');
  const euros = (centimes) => `${(centimes / 100).toLocaleString('fr-FR')}\u00a0€`;
  const accord = (n, un, plusieurs) => `${n}\u00a0${n > 1 ? plusieurs : un}`;
  const paniers = (n) => accord(n, 'panier', 'paniers');
  const detail = (petit, grand) => `${accord(petit, 'petit', 'petits')}, ${accord(grand, 'grand', 'grands')}`;
  const heure = (texte) => `${Number(texte.split(':')[0])}\u00a0h`;

  function element(nom, classe, texte) {
    const e = document.createElement(nom);
    if (classe) e.className = classe;
    if (texte !== undefined) e.textContent = texte;
    return e;
  }

  function ligne(c, lieu) {
    const li = element('li');
    const numero = element('a', 'numero', c.telephoneAffiche);
    numero.href = `tel:${c.telephone}`;
    const quantites = [c.petit && accord(c.petit, 'petit', 'petits'), c.grand && accord(c.grand, 'grand', 'grands')]
      .filter(Boolean).join(', ');
    const bouton = element('button', 'bouton secondaire', 'Annuler cette commande');
    bouton.type = 'button';
    bouton.setAttribute('aria-label', `Annuler cette commande de ${c.prenom}, ${c.telephoneAffiche}, ${quantites}, ${lieu.nom}`);
    bouton.addEventListener('click', () => ouvrirFenetre(c, `${c.telephoneAffiche.replace(/ /g, '\u00a0')}, ${quantites}, ${lieu.nom}.`));
    li.append(element('span', 'prenom', c.prenom), numero, element('span', '', quantites),
      element('span', 'somme', euros(c.totalCentimes)), bouton);
    return li;
  }

  function section(lieu) {
    const s = element('section', 'lieu');
    const titre = element('h2', '', `${lieu.nom}, ${heure(lieu.debut)} – ${heure(lieu.fin)}`);
    titre.id = `lieu-${lieu.id}`;
    s.setAttribute('aria-labelledby', titre.id);
    s.append(titre);
    if (!lieu.commandes.length) {
      s.append(element('p', 'sous-total', 'Aucune commande à retirer ici.'));
      return s;
    }
    const nombre = lieu.petit + lieu.grand;
    const liste = element('ul', 'commandes');
    liste.append(...lieu.commandes.map((c) => ligne(c, lieu)));
    s.append(element('p', 'sous-total', `${paniers(nombre)} (${detail(lieu.petit, lieu.grand)}), ${euros(lieu.totalCentimes)} à encaisser`), liste);
    return s;
  }

  function dessiner(s) {
    $('titre-liste').textContent = `Vendredi ${jour(s.vendredi)}`;
    $('etat').textContent = s.ouverte ? 'Commandes ouvertes' : 'Liste arrêtée';
    $('etat').classList.toggle('arretee', !s.ouverte);
    $('resume').replaceChildren(element('strong', '', `${paniers(s.total)} sur ${s.capacite}`), `\u00a0: ${detail(s.petit, s.grand)}`);
    $('suivant').hidden = !(s.suivant.total > 0);
    $('suivant').textContent = `Déjà ${paniers(s.suivant.total)} pour le vendredi ${jour(s.suivant.vendredi)}`;
    $('vide').hidden = s.total > 0;
    $('vide').textContent = `Aucune commande pour vendredi ${jour(s.vendredi)}.`;
    $('lieux').replaceChildren(...s.lieux.map(section));
  }

  function montrerListe(visible) {
    $('liste').hidden = !visible;
    $('actions').hidden = !visible;
  }

  /** Ni prénom ni numéro ne restent dans une fenêtre fermée. */
  function viderFenetre() {
    $('fenetre-titre').textContent = '';
    $('fenetre-laquelle').textContent = '';
    aAnnuler = null;
  }

  /** Retire de la page tout prénom et numéro avant de montrer la connexion. */
  function montrerConnexion(perdue) {
    if ($('fenetre').open) $('fenetre').close();
    $('lieux').replaceChildren();
    viderFenetre();
    montrerListe(false);
    $('statut').textContent = '';
    $('alerte').textContent = '';
    signaler('');
    $('perdue').hidden = !perdue;
    // Le focus arrive sur le champ : la raison est lue avec lui.
    if (perdue) $('mot-de-passe').setAttribute('aria-describedby', 'perdue');
    $('connexion').hidden = false;
    $('mot-de-passe').value = '';
    $('mot-de-passe').focus();
  }

  /** Vrai si la liste affichée est à jour. */
  async function charger({ titre = false } = {}) {
    const dejaAffichee = !$('liste').hidden;
    $('alerte').textContent = '';
    $('chargement').hidden = dejaAffichee;
    const r = await appeler('GET', 'semaine');
    $('chargement').hidden = true;
    if (r.statut === 200) {
      $('connexion').hidden = true;
      dessiner(r.corps);
      montrerListe(true);
      if (titre) $('titre-liste').focus();
      return true;
    }
    if (r.statut === 401) {
      montrerConnexion(dejaAffichee);
    } else {
      // La dernière liste reste à l'écran ; sinon la connexion permet de réessayer.
      if (!dejaAffichee) $('connexion').hidden = false;
      $('alerte').textContent = messageDe(r);
    }
    return false;
  }

  function signaler(message) {
    $('erreur-connexion').textContent = message;
    const champ = $('mot-de-passe');
    if (message) {
      champ.setAttribute('aria-invalid', 'true');
      champ.setAttribute('aria-describedby', 'erreur-connexion');
    } else {
      champ.removeAttribute('aria-invalid');
      champ.removeAttribute('aria-describedby');
    }
  }

  $('formulaire').addEventListener('submit', async (e) => {
    e.preventDefault();
    const motDePasse = $('mot-de-passe').value;
    signaler('');
    $('alerte').textContent = '';
    if (!motDePasse) {
      signaler('Saisissez le mot de passe.');
      $('mot-de-passe').focus();
      return;
    }
    const bouton = $('se-connecter');
    if (bouton.getAttribute('aria-disabled') === 'true') return;
    bouton.setAttribute('aria-disabled', 'true');
    const r = await appeler('POST', 'session', { motDePasse });
    if (r.statut === 200) {
      $('perdue').hidden = true;
      $('mot-de-passe').value = '';
      await charger({ titre: true });
    } else {
      signaler(r.statut === 401 ? 'Mot de passe incorrect.'
        : r.statut === 429 ? 'Trop d’essais. Réessayez dans un quart d’heure.'
          : messageDe(r));
      $('mot-de-passe').focus();
    }
    bouton.removeAttribute('aria-disabled');
  });

  $('actualiser').addEventListener('click', async () => {
    $('statut').textContent = '';
    if (await charger()) $('statut').textContent = 'Liste actualisée.';
  });

  $('deconnecter').addEventListener('click', async () => {
    $('alerte').textContent = '';
    const r = await appeler('DELETE', 'session');
    if (r.statut === 200) montrerConnexion(false);
    else $('alerte').textContent = `La déconnexion n’a pas été confirmée. ${PAS_DE_REPONSE}`;
  });

  function ouvrirFenetre(commande, laquelle) {
    aAnnuler = commande;
    $('fenetre-titre').textContent = `Annuler la commande de ${commande.prenom}\u00a0?`;
    $('fenetre-laquelle').textContent = laquelle;
    $('fenetre-erreur').textContent = '';
    $('statut').textContent = '';
    $('fenetre').showModal();
    $('garder').focus();
  }

  // Une fois la demande partie, la fenêtre reste jusqu'à la réponse (10 s au plus).
  const enCours = () => $('confirmer').getAttribute('aria-disabled') === 'true';
  $('garder').addEventListener('click', () => { if (!enCours()) $('fenetre').close(); });
  $('fenetre').addEventListener('cancel', (e) => { if (enCours()) e.preventDefault(); });
  $('fenetre').addEventListener('close', viderFenetre);

  $('confirmer').addEventListener('click', async () => {
    const bouton = $('confirmer');
    if (!aAnnuler || bouton.getAttribute('aria-disabled') === 'true') return;
    bouton.setAttribute('aria-disabled', 'true');
    $('fenetre-erreur').textContent = '';
    const r = await appeler('POST', `commandes/${encodeURIComponent(aAnnuler.reference)}/annulation`);
    bouton.removeAttribute('aria-disabled');
    if (r.statut === 200) {
      $('fenetre').close();
      // Si la relecture échoue, la ligne annulée ne doit pas rester à l'écran avec son numéro.
      if (!(await charger())) {
        if (!$('liste').hidden) $('lieux').replaceChildren();
      }
      $('statut').textContent = 'Commande annulée.';
      if (!$('liste').hidden) $('titre-liste').focus();
    } else if (r.statut === 401) {
      montrerConnexion(true);
    } else {
      $('fenetre-erreur').textContent = NON_ENREGISTREE;
    }
  });

  charger();
})();

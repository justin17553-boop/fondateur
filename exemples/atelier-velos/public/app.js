"use strict";

// Tout texte venu du serveur ou de la saisie est posé avec textContent.
(() => {
  const $ = (id) => document.getElementById(id);
  const formulaire = $("formulaire");
  const champDate = $("date");
  const grille = $("creneaux");
  const etat = $("etat-creneaux");
  const bouton = $("envoyer");
  const CHAMPS = ["prestation", "date", "heure", "nom", "telephone"];
  const MESSAGE_DATE = "Choisissez une date d’ouverture, du mardi au samedi, dans les 30 jours.";
  const MESSAGE_ECHEC = "La réservation n’a pas abouti. Réessayez.";

  let cle = null;
  let contenuDeLaCle = null;
  let envoiEnCours = false;
  let chargement = 0;
  let attenteAnnonce;

  // Apostrophe courbe ; un numéro écrit par paires ne se coupe pas.
  const typographie = (texte) => texte.replace(/'/g, "’").replace(/(\d) (?=\d)/g, "$1\u00a0");
  const iso = (jour) => [jour.getFullYear(), jour.getMonth() + 1, jour.getDate()]
    .map((n) => String(n).padStart(2, "0")).join("-");

  function enLettres(texte) {
    const [a, m, j] = texte.split("-").map(Number);
    return new Intl.DateTimeFormat("fr-FR", {
      weekday: "long", day: "numeric", month: "long", year: "numeric",
    }).format(new Date(a, m - 1, j)).replace(/ 1 /, " 1er ");
  }

  const coche = (nom) => formulaire.querySelector(`input[name="${nom}"]:checked`);

  function controles(champ) {
    if (champ === "prestation" || champ === "heure") {
      return [...formulaire.querySelectorAll(`input[name="${champ}"]`)];
    }
    return [$(champ)];
  }

  function signaler(champ, message) {
    const zone = $(`erreur-${champ}`);
    zone.textContent = message ? `Erreur : ${typographie(message)}` : "";
    zone.hidden = !message;
    for (const controle of controles(champ)) {
      if (message) controle.setAttribute("aria-invalid", "true");
      else controle.removeAttribute("aria-invalid");
    }
  }

  // Zone toujours présente, lue par le lecteur d'écran quand le focus ne bouge pas.
  // Vidée puis remplie : un message répété est ainsi redit.
  function dire(texte) {
    clearTimeout(attenteAnnonce);
    $("annonce").textContent = "";
    attenteAnnonce = setTimeout(() => { $("annonce").textContent = typographie(texte); }, 100);
  }

  function alerter(message) {
    const zone = $("erreur-generale");
    zone.textContent = message ? typographie(message) : "";
    zone.hidden = !message;
  }

  function focaliserPremiereErreur() {
    for (const champ of CHAMPS) {
      if ($(`erreur-${champ}`).hidden) continue;
      const cible = controles(champ).find((c) => !c.disabled) || champDate;
      cible.focus();
      return true;
    }
    return false;
  }

  // Fiche d'atelier

  function detailsDe(prestation) {
    const choix = formulaire.querySelector(`input[name="prestation"][value="${prestation}"]`);
    if (!choix) return null;
    return {
      nom: choix.parentElement.querySelector(".prestation-nom").textContent,
      prix: `${choix.dataset.prix}\u00a0€`,
    };
  }

  function poser(id, valeur, insecable) {
    const zone = $(id);
    zone.textContent = valeur || "à choisir";
    zone.classList.toggle("insecable", Boolean(insecable));
  }

  function majFiche() {
    const details = detailsDe(coche("prestation")?.value);
    const jour = champDate.value;
    const dateValable = jour && jour >= champDate.min && jour <= champDate.max;
    poser("fiche-prestation", details?.nom);
    poser("fiche-jour", dateValable ? enLettres(jour) : "");
    poser("fiche-heure", coche("heure")?.value, true);
    poser("fiche-prix", details?.prix, true);
  }

  // Créneaux

  function annoncer(texte) {
    etat.textContent = texte;
    etat.hidden = !texte;
    if (texte) dire(texte);
  }

  function dessiner(creneaux, choisi) {
    grille.replaceChildren(...creneaux.map((creneau) => {
      const etiquette = document.createElement("label");
      etiquette.className = "creneau";
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "heure";
      radio.value = creneau.heure;
      radio.disabled = !creneau.disponible;
      radio.checked = creneau.disponible && creneau.heure === choisi;
      radio.setAttribute("aria-describedby", "erreur-heure");
      if (!$("erreur-heure").hidden) radio.setAttribute("aria-invalid", "true");
      const boite = document.createElement("span");
      boite.className = "creneau-boite";
      const heure = document.createElement("span");
      heure.className = "creneau-heure";
      heure.textContent = creneau.heure;
      const places = document.createElement("span");
      places.className = "creneau-etat";
      if (creneau.places === 0) places.textContent = "Complet";
      else if (!creneau.disponible) places.textContent = "Trop tard";
      else places.textContent = creneau.places > 1 ? `${creneau.places} places` : "1 place";
      boite.append(heure, " ", places);
      etiquette.append(radio, boite);
      return etiquette;
    }));
  }

  async function chargerCreneaux() {
    const jour = champDate.value;
    const numero = ++chargement;
    const choisi = coche("heure")?.value;
    $("reessayer").hidden = true;
    grille.replaceChildren();
    majFiche();
    if (!jour) {
      annoncer("Choisissez d’abord une date.");
      return;
    }
    if (jour < champDate.min || jour > champDate.max) {
      annoncer("");
      // Une année en cours de frappe (« 0002 ») n'est pas encore une erreur.
      if (!jour.startsWith("0")) {
        signaler("date", MESSAGE_DATE);
        dire($("erreur-date").textContent);
      }
      return;
    }
    annoncer("Recherche des créneaux…");
    try {
      const reponse = await fetch(`/api/creneaux?date=${encodeURIComponent(jour)}`, {
        signal: AbortSignal.timeout(10000),
      });
      const corps = await reponse.json();
      if (numero !== chargement) return;
      if (reponse.status === 422) {
        annoncer("");
        signaler("date", corps.erreur.champs.date);
        dire($("erreur-date").textContent);
        return;
      }
      if (!reponse.ok) throw new Error(String(reponse.status));
      dessiner(corps.creneaux, choisi);
      if (!corps.ouvert) annoncer("L’atelier est fermé ce jour-là.");
      else if (!corps.creneaux.some((c) => c.disponible)) {
        annoncer("Plus de place ce jour-là, essayez une autre date.");
      } else {
        annoncer("");
        const libres = corps.creneaux.filter((c) => c.disponible).length;
        dire(libres > 1 ? `${libres} créneaux disponibles.` : "1 créneau disponible.");
      }
      majFiche();
    } catch {
      if (numero !== chargement) return;
      annoncer("Les créneaux n’ont pas pu être chargés.");
      $("reessayer").hidden = false;
    }
  }

  // Envoi

  function saisie() {
    return {
      prestation: coche("prestation")?.value ?? "",
      date: champDate.value,
      heure: coche("heure")?.value ?? "",
      nom: $("nom").value.trim(),
      telephone: $("telephone").value.trim(),
    };
  }

  // R5 : même contenu, même clé ; contenu changé ou succès, nouvelle clé.
  function cleEnvoi(contenu) {
    const signature = JSON.stringify(contenu);
    if (signature !== contenuDeLaCle) {
      cle = crypto.randomUUID();
      contenuDeLaCle = signature;
    }
    return cle;
  }

  function occuper(occupe) {
    envoiEnCours = occupe;
    bouton.textContent = occupe ? "Envoi en cours…" : "Réserver ce créneau";
    if (occupe) bouton.setAttribute("aria-disabled", "true");
    else bouton.removeAttribute("aria-disabled");
  }

  function confirmer(reservation) {
    const details = detailsDe(reservation.prestation);
    $("confirmation-reference").textContent = reservation.reference;
    poser("confirmation-prestation", details.nom);
    poser("confirmation-jour", enLettres(reservation.date));
    poser("confirmation-heure", reservation.heure, true);
    poser("confirmation-prix", details.prix, true);
    contenuDeLaCle = null;
    formulaire.reset();
    formulaire.hidden = true;
    $("confirmation").hidden = false;
    $("titre-confirmation").focus({ preventScroll: true });
    $("confirmation").scrollIntoView({ block: "nearest" });
  }

  async function traiterRefus(statut, erreur) {
    const champs = erreur.champs || {};
    for (const champ of CHAMPS) signaler(champ, champs[champ]);
    if (erreur.code === "creneau_complet" || champs.heure) await chargerCreneaux();
    if (erreur.code === "cle_reutilisee" || champs.cle_envoi) contenuDeLaCle = null;
    if (statut >= 500) alerter(MESSAGE_ECHEC);
    else if (statut !== 422) alerter(erreur.message);
    else {
      const avant = document.activeElement;
      if (!focaliserPremiereErreur()) alerter(champs.cle_envoi || erreur.message);
      else if (document.activeElement === avant) {
        dire(CHAMPS.filter((c) => champs[c]).map((c) => $(`erreur-${c}`).textContent).join(" "));
      }
    }
  }

  async function envoyer(evenement) {
    evenement.preventDefault();
    if (envoiEnCours) return;
    occuper(true);
    alerter("");
    const contenu = saisie();
    try {
      const reponse = await fetch("/api/reservations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...contenu, cle_envoi: cleEnvoi(contenu) }),
        signal: AbortSignal.timeout(10000),
      });
      const corps = await reponse.json();
      if (reponse.ok) confirmer(corps);
      else await traiterRefus(reponse.status, corps.erreur);
    } catch {
      alerter(MESSAGE_ECHEC);
    } finally {
      occuper(false);
    }
  }

  function preparerDates() {
    const jour = new Date();
    champDate.min = iso(jour);
    jour.setDate(jour.getDate() + 30);
    champDate.max = iso(jour);
  }

  // Page restée ouverte après minuit : les bornes de la date suivent le jour.
  function rafraichirDates() {
    const avant = champDate.min;
    preparerDates();
    if (champDate.min !== avant && champDate.value) {
      signaler("date", "");
      chargerCreneaux();
    }
  }

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) rafraichirDates();
  });
  champDate.addEventListener("focus", rafraichirDates);
  formulaire.addEventListener("submit", envoyer);
  formulaire.addEventListener("input", (evenement) => {
    const nom = evenement.target.name;
    if (CHAMPS.includes(nom)) signaler(nom, "");
    alerter("");
    majFiche();
  });
  champDate.addEventListener("change", () => {
    signaler("date", "");
    signaler("heure", "");
    chargerCreneaux();
  });
  $("reessayer").addEventListener("click", () => {
    champDate.focus();
    chargerCreneaux();
  });
  $("nouveau").addEventListener("click", () => {
    $("confirmation").hidden = true;
    formulaire.hidden = false;
    for (const champ of CHAMPS) signaler(champ, "");
    preparerDates();
    chargerCreneaux();
    $("titre-reserver").focus();
  });

  preparerDates();
  // Après un retour en arrière, le navigateur rétablit la saisie après ce script :
  // pageshow arrive ensuite, au premier chargement comme au retour.
  window.addEventListener("pageshow", () => {
    if (champDate.value) chargerCreneaux();
    else majFiche();
  });
  bouton.disabled = false;
})();

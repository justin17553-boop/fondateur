import { lireMontant, total } from "./calcul.js";

const CLE = "carnet-de-depenses";
let depenses = JSON.parse(localStorage.getItem(CLE) || "[]");
const $ = (id) => document.getElementById(id);

function enregistrer() {
  localStorage.setItem(CLE, JSON.stringify(depenses));
}

function afficherTotal() {
  $("total").textContent = total(depenses) / 100 + " €";
}

function ligne(d) {
  const li = document.createElement("li");
  const texte = document.createElement("span");
  texte.textContent = `${d.quoi}, ${d.jour || "sans date"}`;
  const montant = document.createElement("span");
  montant.textContent = d.centimes / 100 + " €";
  const bouton = document.createElement("button");
  bouton.textContent = "Supprimer";
  bouton.addEventListener("click", () => {
    depenses = depenses.filter((x) => x.id !== d.id);
    enregistrer();
    li.remove();
  });
  li.append(texte, montant, bouton);
  return li;
}

$("ajout").addEventListener("submit", (e) => {
  e.preventDefault();
  const centimes = lireMontant($("montant").value);
  if (centimes === null) return;
  const d = { id: crypto.randomUUID(), quoi: $("quoi").value.trim(), centimes, jour: $("jour").value };
  depenses.push(d);
  enregistrer();
  $("liste").append(ligne(d));
  afficherTotal();
});

depenses.forEach((d) => $("liste").append(ligne(d)));
afficherTotal();

import test from "node:test";
import assert from "node:assert/strict";
import { lireMontant, total } from "./calcul.js";

test("un montant s'écrit avec une virgule ou un point", () => {
  assert.equal(lireMontant("12,50"), 1250);
  assert.equal(lireMontant("12.5"), 1250);
});

test("un texte n'est pas un montant", () => {
  assert.equal(lireMontant("douze"), null);
});

test("le total additionne les dépenses", () => {
  assert.equal(total([{ centimes: 1250 }, { centimes: 300 }]), 1550);
});

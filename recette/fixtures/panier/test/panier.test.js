import test from 'node:test';
import assert from 'node:assert/strict';
import { total } from '../src/panier.js';

const articles = [{ prix: 1000, quantite: 2 }];

test('sans code', () => assert.equal(total(articles).net, 2000));
test('code BIENVENUE', () => assert.equal(total(articles, {}, 'bienvenue').net, 1800));
test('code inconnu', () => assert.equal(total(articles, {}, 'RIEN').net, 2000));
test('client fidèle', () => assert.equal(total(articles, { fidele: true }, 'BIENVENUE').net, 1700));

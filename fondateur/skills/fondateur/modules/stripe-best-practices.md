# stripe-best-practices : brancher ou relire un paiement Stripe, en mode test

**Ouvre ce module quand**, et seulement quand, l'utilisateur demande **nommément** Stripe et cette aide : « aide-moi à brancher Stripe », « relis mon intégration Stripe ». Un projet qui contient un paiement ne suffit pas. Arrivé ici pour une autre raison, referme-le.
**Entrées** : ce qui est vendu, à qui et dans quels pays, le code existant, la version de la bibliothèque Stripe installée. **Livrable** : un choix d'intégration motivé, le code d'essai avec ses tests locaux, la liste des clés et des droits à créer, et ce que l'utilisateur fera lui-même dans son compte.
**Équipe** : `gardien` fixe les clés, les droits et les refus attendus, `developpeur` intègre, `verificateur` rejoue les parcours de paiement.

## 1. Trois limites

- **Clés de test seulement** (`sk_test_`, `rk_test_`), posées par l'utilisateur dans son coffre à secrets, à défaut dans une variable d'environnement. Une clé réelle contient `_live_` : elle n'entre ni dans le code, ni dans le chat, ni dans un journal. Si l'utilisateur en colle une, ne la recopie pas : qu'il la **renouvelle tout de suite** dans son tableau de bord, puis relise le journal des appels.
- **Rien n'est créé chez Stripe sans accord** : ni compte, ni clé, ni produit, ni bac à sable (compte d'essai isolé). Un appel en mode test contacte déjà un service extérieur : demande avant. Les essais de la partie 3 se font sans réseau.
- **Versions, noms d'options, pays et prix** : à vérifier dans la documentation officielle, docs.stripe.com, et sur la page des tarifs de Stripe. Rien de mémoire. Ces trois rôles n'ont pas le web : le PDG lit la page et donne l'extrait daté. Page inaccessible : lis les types de la bibliothèque installée et son `CHANGELOG.md` officiel, puis écris « non vérifié ».

## 2. Choisir l'intégration

Les trois premières lignes vont du plus simple au plus libre : prends la première qui suffit.

| Besoin | Choix |
|---|---|
| Vendre sans site ni code | lien de paiement (Payment Links) |
| Payer une fois | Checkout Sessions, page hébergée par Stripe |
| Payer dans sa propre page | Checkout Sessions avec Payment Element. La valeur de l'option `ui_mode` a changé (`custom`, puis `elements`) : lis celle de ta version |
| S'abonner | Billing, avec Checkout en `mode: 'subscription'` et le portail client |
| Garder une carte pour plus tard | Setup Intents |
| Prélever en l'absence du client | Payment Intents |
| Facturer à l'usage | lis d'abord ce que docs.stripe.com recommande aujourd'hui : Metronome pour un nouveau projet, Billing Meters surtout pour l'existant |
| Encaisser pour d'autres vendeurs | Connect, partie 6 |

À remplacer si tu les trouves : API Charges, Sources et Tokens, Card Element, objet `plan`. N'écris pas `payment_method_types` : les moyens de paiement se règlent dans le tableau de bord, et l'API `2026-09-30.endive` a retiré ce paramètre de la création des sessions et des paiements. Pour une liste fermée : `allowed_payment_method_types`. Crée un client par clé (`new Stripe(cle)`, `StripeClient(cle)`), pas de clé globale.

## 3. Livrer sur le message de Stripe, jamais sur la page de succès

Un **webhook** est un message que Stripe envoie à ton serveur. Il est obligatoire : un client peut payer et perdre sa connexion avant la page de succès.

```js
import reglages from './reglages.mjs';   // ton module : clé de test et secret du webhook, lus dans ton coffre à secrets
const { cle = '', secret } = reglages;
if (!cle.includes('_test_') || !secret) throw new Error('Clé de test ou secret de webhook manquant');
const stripe = new Stripe(cle);

app.post('/webhook', express.raw({ type: 'application/json' }), async (req, res) => {
  let evt;
  try {
    evt = stripe.webhooks.constructEvent(req.body, req.headers['stripe-signature'], secret);
  } catch { return res.sendStatus(400); }   // signature fausse : rien n'est fait
  const s = evt.data.object;
  if (['checkout.session.completed', 'checkout.session.async_payment_succeeded'].includes(evt.type)
      && s.payment_status !== 'unpaid') await livrerUneFois(s.id);   // clé unique en base
  res.sendStatus(200);   // type inconnu : accepté, ignoré
});
```

| Événement | Geste |
|---|---|
| `checkout.session.completed` | livrer si `payment_status` n'est pas `unpaid` |
| `checkout.session.async_payment_succeeded` | livrer : un paiement différé est arrivé |
| `checkout.session.async_payment_failed` | prévenir, ne pas livrer |
| `customer.subscription.*`, `invoice.paid`, `invoice.payment_failed` | ouvrir, prolonger ou suspendre l'accès |
| `charge.refunded`, `charge.dispute.created`, `radar.early_fraud_warning.created` | retirer l'accès ou préparer la réponse |

- La signature se vérifie sur le corps **brut** : un `express.json()` placé avant la fait échouer.
- Le même message peut arriver deux fois, et deux messages peuvent parler de la même vente : une seule livraison par session.
- Les messages arrivent dans le désordre. Un remboursement reçu avant que la vente existe chez toi : réponds par une erreur, il reviendra. Un litige reçu après un remboursement n'efface pas « remboursé ».
- La livraison échoue (base indisponible) : réponds par une erreur, Stripe renverra le message. Express 5 le fait seul ; avec Express 4, passe l'erreur à `next`.
- N'écoute que les événements que tu traites.
- Le prix est choisi par le serveur, jamais reçu du navigateur. Les montants sont des entiers dans la plus petite unité de la devise.

## 4. Abonnements

Un **produit** par formule. Plusieurs **prix** sur un produit seulement pour mensuel, annuel ou une autre devise, sinon toutes les factures portent le même nom. Billing gère échéances et relances : pas de boucle maison. Le portail client sert à changer de carte ou de formule et à résilier.

## 5. Clés et droits

- `sk_` donne un accès complet, `rk_` des droits choisis. Propose une clé `rk_` par service et par environnement, avec les seuls droits utiles et, si possible, une liste d'adresses permises.
- Range-les dans le coffre à secrets de l'hébergeur, à défaut dans une variable d'environnement. Jamais dans le navigateur, l'application mobile, un journal ou un message d'erreur. Même soin pour le secret du webhook.
- Remplacer une clé complète : relever ses appels, créer la clé limitée en bac à sable, corriger les refus 403, basculer, puis l'utilisateur expire l'ancienne. À refaire au départ d'une personne.
- En-tête `Content-Security-Policy` avec `https://*.stripe.com` dans `script-src`, `frame-src` et `connect-src`. Aucun numéro de carte ne passe par ton serveur.

## 6. Taxes et vente pour d'autres

**Taxes.** `automatic_tax` ne collecte rien **et ne signale aucune erreur** sans enregistrement actif dans le pays du client. Le signe : `taxability_reason` vaut `not_collecting` (pas d'enregistrement, ou produit classé non taxable). N'invente jamais un code `txcd_`. Prix affiché taxe comprise ou non : l'utilisateur choisit. Ajouter un pays dans Stripe n'immatricule pas auprès de l'administration : l'utilisateur tranche avec son conseiller.

| Qui vend au client ? | Modèle Connect |
|---|---|
| chaque vendeur, dans sa boutique | paiement direct sur son compte |
| la plateforme, qui reverse | paiement avec destination |
| plusieurs vendeurs dans un panier, ou versement plus tard | paiement et virements séparés, sans `application_fee_amount` |

Dans les deux derniers cas, la plateforme répond des litiges et des soldes négatifs : l'utilisateur l'accepte par écrit. Crée des comptes v2 (`POST /v2/core/accounts`), pas `type: 'express'`, et vérifie que la capacité du vendeur est `active` avant d'encaisser.

## 7. Avant le réel

D'abord un bac à sable, avec l'accord de l'utilisateur et les cartes d'essai de docs.stripe.com : payé, refusé, différé, remboursé. Le reste, il le fait lui-même : clés réelles, webhook réel, premier achat puis remboursement. Prépare-lui la liste à partir de la « Go live checklist » de Stripe, puis suis `modules/publication.md`. Le code de la partie 3 refuse exprès une clé réelle : en ligne, exige `_live_` ; partout ailleurs, `_test_`.

## Contrôle

- `grep -rlE "((sk|rk)_(test|live)_|whsec_)[A-Za-z0-9]{8,}" . --exclude-dir=node_modules --exclude-dir=.git` ne rend rien, sauf un `.env` local que `git check-ignore .env` montre ignoré (`-l` cache la clé).
- Messages fictifs signés avec `stripe.webhooks.generateTestHeaderString` : payé, une livraison ; renvoyé, toujours une ; `unpaid`, aucune ; signature fausse, 400 et aucune.
- Sans clé, ou avec une clé qui n'est pas de test, l'application d'essai refuse de démarrer.
- La page de succès ouverte à la main ne livre rien.
- Un autre prix envoyé par le navigateur ne change pas le montant.
- Chaque version ou prix cité a sa page et sa date, ou « non vérifié ».

*Adapté de `stripe-best-practices` (Stripe, MIT), voir `THIRD_PARTY_NOTICES.md`.*

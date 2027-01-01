# analytics : plan de mesure et chiffres fiables

**Ouvre ce module quand** la demande dit « est-ce que mon site marche ? », « d'où viennent mes clients ? », « mets-moi des statistiques », « que faut-il suivre ? » ou « ce chiffre est-il juste ? ».
**Entrées** : la décision à prendre, le site ou l'application, ce qui est déjà mesuré, la fiche `contexte-produit.md` si elle existe. **Livrable** : `plan-de-mesure.md`, une page avec questions, seuils et événements ; puis la pose et son contrôle, si on les demande.
**Équipe** : `analyste` décide quoi mesurer, `developpeur` pose la mesure, `verificateur` compare ce qui part avec ce qui est prévu.

Mesure pour décider. Un chiffre qui ne changerait aucune décision ne se mesure pas. Aucun traceur (cookie, pixel, script d'un autre service qui suit la visite) n'est ajouté sans l'accord explicite de la personne qui porte le projet.

## 1. Partir des décisions

Écris trois à cinq questions. Pour chacune : la décision qu'elle éclaire, le seuil qui ferait agir, la date du bilan. Exemple : « Refaire la page Services ? Oui, si elle amène moins de 2 devis pour 100 visiteurs en 30 jours. » Prends ensuite le moyen le plus sobre qui répond :

| Question | Moyen, du plus sobre au plus lourd |
|---|---|
| Combien de commandes, de comptes, de devis ? | Compter dans ta base, tes messages ou ton outil de paiement. Aucun traceur. |
| D'où viennent les clients ? | Liens étiquetés (section 4) et question facultative « Comment nous avez-vous connus ? » |
| Quelles pages sont lues ? | Outil de mesure d'audience réglé pour se passer du consentement |
| Que fait chaque personne, quelle publicité a payé ? | Traceur soumis au consentement |

## 2. Respecter le choix du visiteur

- **Sans consentement (France)** : la mesure sert la seule audience de ce site, pour toi seul, en statistiques anonymes, sans croisement ni suivi d'un site à l'autre, et les visiteurs en sont informés. Repères : 13 mois pour le traceur, 25 mois pour les données. À vérifier à la source officielle : CNIL, « Cookies : solutions pour les outils de mesure d'audience ». Ce repère n'est pas un avis juridique : avant de te passer du consentement, fais-le confirmer par la personne chargée des données ou par un professionnel. Dans le doute, demande le consentement.
- **Avec consentement** (en général Google Analytics, pixels publicitaires, outils qui filment les gestes du visiteur) : rien ne se charge avant l'accord, refuser est aussi simple qu'accepter, le choix se modifie à tout moment, le site marche sans.
- **Jamais dans une mesure** : e-mail, nom, téléphone, adresse, texte saisi, santé. Un identifiant interne seulement s'il est indispensable et annoncé.

## 3. Écrire le plan

Un événement est une action que l'on compte. Une ligne par événement ; ce qui n'est pas dans le plan ne part pas.

| Événement | Déclenché quand | Propriétés | Question servie | Consentement |
|---|---|---|---|---|
| `devis_envoye` | le serveur a enregistré la demande | `service`, `page` | refaire la page Services ? | non, compté dans la base |
| `video_lue` | la lecture dépasse 10 s | `video` | garder la vidéo ? | oui |

Points de départ, à réduire :

- **Site vitrine** : `bouton_principal_clique`, `formulaire_envoye`, `telephone_clique`.
- **Boutique** : `produit_vu`, `panier_ajoute`, `commande_commencee`, `paiement_reussi`, `remboursement_fait`.
- **Application, abonnement** : `inscription_commencee`, `compte_cree`, `premiere_action_reussie`, `abonnement_commence`, `paiement_echoue`, `resiliation_confirmee`.

Règles de pose :

- Nom : objet puis action, minuscules, sans accent, tirets bas. Le contexte va dans les propriétés (`emplacement: "entete"`). Garde les noms imposés par l'outil (`page_view`, `sign_up`, `purchase`) et note la correspondance.
- Une réussite se déclenche sur la réponse du serveur, pas sur le clic. Écris si l'événement compte à chaque fois ou une seule fois par visite.
- Un montant est un nombre et une devise donnés par l'application, jamais lus dans le texte affiché : « 1 234,56 € » y devient vite 1. Montant absent : n'envoie rien. Zéro signifie gratuit.

```js
const PLAN = { compte_cree: ["methode"], formulaire_envoye: ["formulaire", "page"] };
function mesurer(nom, proprietes = {}) {
  const intrus = Object.keys(proprietes).filter((p) => !PLAN[nom]?.includes(p));
  if (!PLAN[nom] || intrus.length) return console.error("hors plan", nom, intrus); // sans casser la page
  if (choixVisiteur() === "accepte") envoyer(nom, proprietes); // sans réponse, rien ne part
}
```

`choixVisiteur()` lit la réponse au bandeau. `envoyer()` appelle l'outil, dont le script ne se charge qu'après l'accord. Pour un outil dispensé de consentement, garde le contrôle du plan et retire seulement la condition d'accord.

## 4. Étiqueter les liens

Trois étiquettes s'ajoutent à la fin de l'adresse (`?utm_source=lettre&utm_medium=email`) : `utm_source` dit qui envoie la visite, `utm_medium` par quel moyen, `utm_campaign` pour quelle opération. L'outil d'audience les lit, ou le formulaire de la page d'arrivée les enregistre avec la demande.

| Lien | source | medium | campaign |
|---|---|---|---|
| Lettre de mars | `lettre` | `email` | `2026-03-atelier` |
| Publication gratuite | `linkedin` | `social` | `lancement` |
| Annonce payée | `google` | `cpc` | `lancement` |
| QR code d'un dépliant | `depliant` | `papier` | `marche-de-mai` |

Minuscules, tirets entre les mots, une seule orthographe par source : `LinkedIn` et `linkedin` comptent pour deux. Garde la liste des valeurs permises dans un tableau. Aucune donnée personnelle. N'étiquette pas les liens internes du site : ils effaceraient la vraie provenance. Clique le lien final : un raccourcisseur peut perdre les étiquettes.

## 5. Calculer sans se tromper

- Un taux divise deux nombres de la **même période terminée**. Jamais les dépenses d'un mois entier par les ventes de deux semaines.
- Une personne dont le délai court encore est « en attente », pas perdue. Pour un essai de 14 jours, ne compte que les inscrits d'il y a plus de 14 jours et montre les autres à part.
- Calcule sur les lignes, avec un script ou un tableur, puis par un second chemin (`references/donnees.md` §3). Dénominateur nul : « non défini », pas 0 %.
- Entre deux provenances, compare le **revenu par visiteur** autant que le taux d'achat :

| Provenance (fictif, 30 jours après la première visite) | Visiteurs | Acheteurs | Taux | Revenu net | Par visiteur |
|---|---:|---:|---:|---:|---:|
| A | 1 000 | 50 | 5 % | 2 500 € | 2,50 € |
| B | 1 000 | 20 | 2 % | 4 000 € | 4,00 € |

B convertit moins et rapporte plus. Avant de trancher, regarde la marge, les remboursements, le coût d'une visite et le poids d'un ou deux gros achats.

- L'outil et ta base ne disent pas pareil ? Refus, bloqueurs, doublons, remboursements ou fuseau horaire peuvent l'expliquer. Pour l'argent, la base fait foi.
- Les visites envoyées par des assistants IA sont sous-comptées : beaucoup arrivent sans provenance. Ce nombre est un minimum.
- Ce que tu peux montrer (un lien, une ligne, un réglage) est un **constat**. La cause d'une baisse reste une **hypothèse** : écris « compatible avec », et ce qui la confirmerait.

## Contrôle

- Première visite, journal réseau ouvert (la liste des requêtes, dans les outils du navigateur) : avant tout choix, puis après « Tout refuser », aucune requête vers un outil soumis au consentement.
- Chaque événement du plan, provoqué une fois à la main sur ordinateur et sur téléphone (réel ou émulé, dis lequel), arrive une seule fois avec les propriétés prévues. Aucun événement hors plan.
- L'e-mail et le nom de test, cherchés dans les requêtes enregistrées, n'y sont pas.
- Un lien étiqueté, cliqué, garde ses étiquettes à l'arrivée.
- Chaque question du plan a son seuil et sa date, chaque événement sert une question.
- Chaque taux cite numérateur, dénominateur et période ; un second calcul donne le même nombre.
- Après une correction, toute la liste est rejouée. Plan livré sans la pose : les quatre premiers constats sont écrits « non vérifié ».

*Adapté de `analytics` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

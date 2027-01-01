# writing-error-messages : dire ce qui se passe et quoi faire

**Ouvre ce module quand** on dit « les gens ne comprennent pas ce message », « ça affiche juste erreur », ou quand un écran, un formulaire, une connexion, une commande ou une automatisation peut échouer devant quelqu'un. Sert aussi aux écrans vides et aux messages de contrôle d'un tableau.
**Entrées** : les cas d'échec réels du produit, les libellés à l'écran, l'adresse d'aide. **Livrable** : la table des messages (cas, texte, geste), branchée, chaque message vu au moins une fois.
**Équipe** : `developpeur` relève les cas et branche les textes, `designer` les écrit, `relecteur` les contrôle sur captures.

## 1. Relever les cas

`git grep --untracked -nE "throw |reject\(|catch|status\((4|5)[0-9]{2}\)|alert\(|toast" -- '*.js' '*.ts' '*.jsx' '*.tsx'` donne les points de départ. Une ligne par cas :

| Code | Quand | Qui lit | Ce qui est intact | Geste possible |
|---|---|---|---|---|
| `FICHIER_TROP_LOURD` | dépôt de plus de 10 Mo | client | le formulaire | choisir un autre fichier |
| `PAIEMENT_INCONNU` | pas de réponse du service de paiement | client | on ne sait pas | attendre, **ne pas** recommencer |

« Mets une erreur générale » cache presque toujours une information. Demande d'abord : quelle action a échoué ? Quelque chose a-t-il été enregistré, envoyé, débité ? Recommencer est-il sans danger ? Qui peut réparer ?

## 2. Assembler le message

```
[Ce qui a échoué]. [Ce qui est intact]. [La cause, si elle est connue et sans risque]. [Le geste suivant]. [L'aide et la référence]
```

Garde seulement les morceaux utiles : une ou deux phrases à l'écran, le détail technique dans le journal. Relis avec les questions du lecteur : que s'est-il passé ? Ai-je perdu quelque chose, ou payé deux fois ? Que faire ? Et si je ne fais rien ? Qui peut m'aider ?

**Quand deux règles s'opposent**, dans cet ordre :

1. La sécurité passe avant la précision.
2. L'accessibilité et la reprise passent avant le ton de la marque.
3. Les faits connus passent avant une cause supposée. Cause inconnue : ne l'invente pas.
4. Argent, santé, droit, perte de données : ni humour, ni familiarité.
5. Sous un champ, plus court que pour une panne.
6. À un développeur, donne le détail technique s'il peut s'en servir.

## 3. Écrire

| Avant | Après |
|---|---|
| Oups ! Un problème est survenu. | Le site n'a pas été publié. Votre brouillon est conservé. Relancez la publication. |
| Erreur 500 | Le tableau de bord ne s'affiche pas. Rechargez la page. Si cela continue, écrivez-nous avec la référence 7F3A-21. |
| Le service amont n'a pas répondu | La connexion à votre agenda a échoué. Reconnectez votre compte d'agenda. |
| Échec du paiement (issue inconnue) | Nous ne savons pas encore si votre paiement est passé. Ne payez pas une seconde fois. Nous vérifions. |
| E-mail invalide | Écrivez l'adresse sous la forme nom@example.com. |
| Champ obligatoire | Écrivez le nom du projet. |
| Date illégale | Choisissez une date passée. |
| Vous avez oublié de choisir une formule | Choisissez une formule. |
| Erreur : aucun résultat | Aucune facture sur cette période. Élargissez les dates. |
| Impossible de charger les tâches (liste vide) | Pas encore de tâche. Créez la première. |
| ENOENT | Fichier `./schema.sql` introuvable. Vérifiez le chemin, puis relancez la commande. |
| Bad request | Projet non créé : le champ `nom` manque. Ajoutez-le au corps de la demande. |

- **Un vide n'est pas une erreur**, et une erreur n'est pas un vide : « Aucune facture » alors que le chargement a échoué est un mensonge.
- « Réessayez » est une promesse : recommencer ne crée ni doublon, ni second débit. C'est faux, ou tu n'as pas pu le vérifier : écris un texte vrai dans les deux cas (« Avant de recommencer, regardez si votre réservation est enregistrée »), pas « réessayez » suivi d'une réserve dans ta réponse.
- « Conservé », « non débité », « nous vérifions » s'écrivent seulement si c'est vrai dans le code.
- Voix active, présent, un verbe par geste, le même que sur le bouton. Le libellé du champ est repris tel quel. Les limites sont chiffrées : « 12 caractères au moins », « moins de 10 Mo ».
- Le même « vous » (ou « tu ») partout. Ni « Oups », ni point d'exclamation, ni reproche, ni mot de métier : invalide, illégal, requête, serveur, exception.
- À l'écran, la typographie française de `references/web.md` : apostrophes courbes, espaces insécables.

## 4. Ne pas en dire trop

| Moment | Texte | Ce qu'il évite de révéler |
|---|---|---|
| Connexion refusée | Adresse e-mail ou mot de passe incorrect. | que l'adresse a un compte |
| Compte bloqué | Connexion impossible. Suivez la récupération du compte ou écrivez-nous. | l'état du compte |
| Mot de passe oublié | Si un compte existe pour cette adresse, un message vient de partir. Regardez aussi les indésirables. | que l'adresse est inconnue |
| Page d'un autre | Cette page n'existe pas ou n'est pas accessible avec ce compte. | qu'elle existe |

Le texte ne suffit pas : statut, longueur et délai doivent être les mêmes pour une adresse connue et inconnue. L'inscription est un cas à part, voir `modules/signup.md`. Un message vague propose toujours une issue. Jamais de pile d'appels, de requête SQL, de chemin de fichier ni de nom de service interne.

## 5. Brancher

```js
const MESSAGES = {                                   // code stable du serveur : texte
  FICHIER_TROP_LOURD: 'Choisissez un fichier de moins de 10 Mo.',
  SESSION_EXPIREE: 'Reconnectez-vous pour continuer. Votre texte est conservé.',
};
const messagePour = (code, reference) => MESSAGES[code] ??
  `La demande n'a pas abouti. Rechargez la page. Si cela continue, écrivez-nous avec la référence ${reference}.`;

// <label for="montant">Montant</label> <input id="montant" name="montant" aria-describedby="montant-erreur"> <p id="montant-erreur" role="alert"></p>
function montrerErreurs(formulaire, erreurs) {       // { montant: 'Écrivez un montant, par exemple 1250,00.' }
  for (const champ of formulaire.querySelectorAll('[name]')) {
    const zone = document.getElementById(`${champ.name}-erreur`), texte = erreurs[champ.name] ?? '';
    if (!zone) continue;                             // bouton, champ caché
    champ.setAttribute('aria-invalid', String(texte !== ''));
    zone.textContent = texte;                        // textContent : aucun HTML reçu n'est exécuté
  }
  formulaire.querySelector('[aria-invalid="true"]')?.focus(); // la saisie n'est pas touchée
  return Object.keys(erreurs).filter(n => !document.getElementById(`${n}-erreur`)); // sans place : à dire en tête du formulaire
}
```

- Le message est là où l'œil se trouve déjà : sous le champ, près du bouton, sur l'élément en échec. Une bulle qui disparaît ne porte jamais une erreur importante.
- La couleur est doublée d'un texte. Le contrôle se fait en quittant le champ ou à l'envoi, pas à chaque lettre.
- Formulaire long : un résumé en tête, chaque ligne menant à son champ, et le curseur sur ce résumé.
- Une panne sans rechargement s'annonce dans une zone `role="alert"` déjà présente et vide.

## 6. Provoquer chaque message

Sur la copie locale, le `developpeur` déclenche chaque cas : champ vide, fichier trop lourd, réseau coupé, session expirée, serveur en panne. Il range une capture ou le texte obtenu dans `.fondateur/preuves/`. Le `relecteur` les lit sans connaître le code et dit, pour chacun, ce qu'il ferait ensuite. S'il hésite, le texte est à reprendre.

## Contrôle

- La liste des codes du code et celle des messages sont comparées : aucun code n'est sans texte, le message de secours ne sert qu'aux cas inconnus.
- Chaque message a été provoqué et vu ; les autres sont nommés « non vérifiés ».
- Compte existant et compte inconnu donnent la même réponse : texte, statut, longueur.
- Après chaque erreur, la saisie est toujours là.
- Chaque « réessayez » a été suivi : aucun doublon.
- Au clavier, le curseur arrive sur le premier champ en erreur et le message est relié à ce champ.
- Aucun message ne cite une cause non constatée, ni ne reproche quoi que ce soit au lecteur.

*Adapté de `writing-error-messages` (Josh Thomas, MIT), voir `THIRD_PARTY_NOTICES.md`.*

# signup : créer un compte sans perdre personne en route

**Ouvre ce module quand** la demande dit « les gens abandonnent l'inscription », « fais-moi une page de création de compte », « se connecter avec Google », « quels champs garder ? » ou « faut-il confirmer l'e-mail ? ».
**Entrées** : le parcours actuel (adresse locale, captures ou code), ce que l'application fait de chaque information, le taux de réussite s'il est connu. **Livrable** : le tableau des champs, les écrans avec leurs textes et leurs erreurs, puis le code. Pour un audit : des constats classés.
**Équipe** : `designer` décide, `developpeur` construit, `client-mystere` s'inscrit comme un vrai visiteur et note ce qui bloque.

## 1. Faut-il un compte, et à quel moment ?

Montre d'abord, laisse essayer, puis propose le compte quand il y a quelque chose à garder.

| Situation | Choix par défaut |
|---|---|
| Boutique | achat sans compte, compte proposé après la commande |
| Outil en ligne | premier résultat visible sans compte, compte pour l'enregistrer |
| Liste d'attente | e-mail seul |
| Service entre professionnels | e-mail et mot de passe, ou compte existant ; l'entreprise ensuite |
| Application mobile | utilisable sans compte si le compte n'apporte rien |

Un compte créé doit pouvoir se supprimer. Dans une application mobile, c'est une exigence des magasins ; Google Play demande en plus un lien web pour le faire sans l'application. À vérifier à la source officielle : Apple, App Review Guidelines, 5.1.1 ; Google Play, exigences de suppression de compte.

Les trois rôles de cette équipe n'ont pas le web. Ce qui est noté « à vérifier » ici et plus bas passe par `juriste` (CNIL), puis par un professionnel du droit, ou par `deployeur` (magasins).

## 2. Trier les champs

Pour chaque champ : « Qu'en fait l'application pendant la première visite ? » Rien : il attend, ou il disparaît.

| Champ | Par défaut | Détail |
|---|---|---|
| E-mail | garder | un seul champ, pas de double saisie ; une faute courante se propose (« gmial.com : gmail.com ? »), sans correction d'office |
| Mot de passe | garder, ou lien de connexion, ou clé d'accès (le déverrouillage du téléphone) | règle affichée **avant** la saisie, bouton « Afficher », collage permis |
| Nom | facultatif | un seul champ, accents, tirets et apostrophes acceptés |
| Téléphone | plus tard | obligatoire : dis pourquoi à côté |
| Entreprise, fonction, effectif, « comment nous avez-vous connus ? » | plus tard | une question à la fois, facultative |
| Carte bancaire | seulement si c'est décidé (`modules/pricing.md`) | montant et date du premier prélèvement juste à côté |
| Âge | seulement s'il est nécessaire | en France, accord d'un parent sous 15 ans : à vérifier, CNIL |
| Conditions d'utilisation | acceptation claire | lien qui s'ouvre sans perdre la saisie |
| E-mails commerciaux | case à part, décochée | refuser n'empêche pas l'inscription |

Repères pour le mot de passe : 12 caractères avec majuscules, minuscules, chiffres et signes ; ou 14 sans les signes ; ou une phrase de 7 mots. Pas de changement imposé tous les trois mois. À vérifier à la source officielle : CNIL, recommandation sur les mots de passe.

## 3. Une étape ou plusieurs

- Jusqu'à trois champs : un seul écran. Au-delà : e-mail, puis mot de passe et nom, puis questions facultatives.
- « Étape 2 sur 3 », retour possible, saisie conservée au rechargement, sauf le mot de passe.
- Annonce la durée seulement si tu l'as mesurée.
- Le bouton dit ce qui arrive : « Créer mon compte », pas « Valider ». « Sans carte bancaire » s'écrit seulement si c'est vrai.

## 4. Se connecter avec un compte existant

- Deux propositions au plus, à côté de l'e-mail : Google et Apple pour des particuliers, Google et Microsoft pour des professionnels. Texte « Continuer avec Google », séparé par « ou ».
- La même adresse existe déjà avec un mot de passe : fais d'abord prouver qu'on en est le titulaire (connexion ou lien reçu), puis relie les deux. Ne fusionne jamais en silence.
- Sur iPhone, proposer Google oblige en général à offrir un équivalent plus discret. À vérifier : App Review Guidelines, 4.8.
- Sans compte d'essai chez ce fournisseur, la connexion reste « non vérifiée ».

## 5. Erreurs et attentes

- Contrôle en quittant le champ, pas à chaque lettre, puis tout à l'envoi. Une erreur corrigée disparaît aussitôt. Le serveur contrôle aussi.
- Le message dit quoi faire : « Il manque le signe @. » Rien ne s'efface, le curseur va au premier champ en erreur (`modules/writing-error-messages.md`).
- Pendant l'envoi, le bouton l'indique et ignore le second clic ; le serveur refuse le doublon.
- **Adresse déjà inscrite** : « Cette adresse a déjà un compte. Se connecter, ou recevoir un lien. » Cette phrase révèle qu'une personne est cliente. Pour un sujet sensible (santé, rencontre, argent), affiche la même réponse dans tous les cas et explique la suite par e-mail.
- Essais de mot de passe limités, mots de passe hachés (illisibles même pour toi), sessions protégées : `references/securite.md`.

## 6. Sur téléphone

Une colonne, commandes de 44 px de haut, texte des champs à 16 px, clavier adapté, remplissage automatique, bouton visible clavier ouvert. Attributs exacts dans `modules/mobile-native.md`.

## 7. Juste après

- Une confirmation et **une seule** suite : la première action utile (`modules/onboarding.md`).
- E-mail à confirmer : laisse entrer tout de suite, et ne bloque que ce qui exige une adresse sûre (envoyer, payer, inviter). L'écran rappelle l'adresse, propose « Renvoyer » et « Modifier l'adresse », parle des indésirables. Un lien expiré en propose un autre.
- Pendant les essais : boîte de réception simulée et adresses en `.example`.

## 8. Mesurer, puis conclure

- Commencé ÷ arrivé, terminé ÷ commencé, erreurs par champ, durée, téléphone et ordinateur séparés. Événements `inscription_commencee` et `compte_cree` (`modules/analytics.md`), jamais le contenu des champs.
- Sans ces chiffres, « ce champ fait fuir » est une hypothèse. Écris-le.
- Un constat : ce qui ne va pas, son effet, la correction, la priorité. Range-les en trois lots : aujourd'hui, cette semaine, à essayer.

## Contrôle

- Inscription réussie au clavier seul, puis au doigt à 390 px. Le `client-mystere` note champs, écrans et durée.
- Chaque champ obligatoire est relié à l'écran qui s'en sert dès la première visite. Sinon, c'est un défaut.
- Quatre échecs provoqués (e-mail sans @, mot de passe trop court, adresse déjà inscrite, réseau coupé) : message à côté du champ ou de la commande, saisie intacte.
- Recharger et revenir en arrière à l'étape 2 : rien n'est perdu, sauf le mot de passe.
- Deux clics rapides : un seul compte dans la base d'essai.
- Case commerciale laissée vide : le compte se crée.
- Aucun message n'est parti vers une adresse réelle.

*Adapté de `signup` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

# security-audit : qui peut faire quoi, et ce qui l'en empêche

**Ouvre ce module quand** on demande « fais un audit de sécurité », « qui a accès à quoi ? », « un client peut-il voir les données d'un autre ? », ou avant d'ouvrir au public un projet qui a des comptes, des paiements ou des données personnelles.
**Entrées** : le code que l'utilisateur possède ou est autorisé à examiner, la version exacte, ce qui est déjà en ligne, le temps accepté. **Livrable** : la carte des entrées et de leurs contrôles, des constats prouvés avec leur correction, une liste « à confirmer », et la couverture réelle.
**Équipe** : `securite` lit et juge, `developpeur` corrige et écrit les essais, `gardien` les joue sur la copie locale, `contre-verificateur` rejuge chaque constat en cherchant à le faire tomber. Le PDG annonce le coût.

Une **frontière de confiance** est l'endroit où une demande passe d'une personne ou d'un système moins fiable vers un plus fiable. Un constat sans frontière franchie, sans personne touchée et sans effet concret est un conseil, pas une faille. Pour une seule modification, prends `modules/differential-review.md` ; pour les réglages, `modules/insecure-defaults.md` ; pour les paquets, `modules/supply-chain-risk-auditor.md`.

## 1. Annoncer le coût

Compte les fichiers de production, sans les tests, les exemples, le code généré ni les paquets installés. Un relecteur lit bien environ **12 fichiers**.

| Formule | Quand | Agents | Durée |
|---|---|---|---|
| Zone précise | « cette page est-elle protégée ? » | 1, plus 1 s'il y a un constat | quelques minutes |
| **Proportionnée**, par défaut | jusqu'à une centaine de fichiers | fichiers ÷ 12, plus 1 pour la carte, plus 1 par tranche de 10 constats | selon le calcul |
| Complète par unités | 50 000 à 80 000 lignes | 50 à 65, plus la contre-vérification | 1 h à 1 h 30 |
| Complète en six phases, avec essais isolés | demande explicite, enjeu fort | 120 à 150 | 6 à 9 h |

Les deux dernières lignes sont les mesures de l'auteur d'origine, avec quatre agents à la fois. Exemple : 60 fichiers, donc 5 relectures, 1 carte, 1 ou 2 contre-vérifications. Donne le nombre et la durée. Les deux premières formules partent sans attendre ; les deux formules complètes demandent l'accord de l'utilisateur. Projet plus gros : commence par les comptes, l'argent et les données personnelles, et écris « partiel » dans le titre. Sans agents, lis par paquets de 12 et dis que la relecture n'est pas indépendante.

## 2. Écrire la fiche de menaces

Une demi-page, relue par l'utilisateur :

- **Système** : public ou interne, un seul client ou plusieurs, ce qui est livré.
- **Personnes**, de la moins fiable à la plus fiable : visiteur, compte ordinaire, compte d'un autre client, employé, administrateur, service extérieur. Pour chacune : ce qu'elle contrôle, ce qu'elle a le droit de faire.
- **Biens** : données, argent, actions, clés.
- **Ce qui doit rester vrai** : 3 à 8 phrases vérifiables. « Un client ne lit que ses factures, appliqué par `factures.py:42`. »
- **Risques acceptés** par l'utilisateur, avec la raison.

Marque « (supposé) » ce que le code ne dit pas. Ni secret, ni nom de client, ni défaut ouvert dans cette fiche.

## 3. Dresser la carte des entrées

Une ligne par porte : page, route d'API, formulaire, import de fichier, message reçu d'un service (webhook), tâche planifiée, commande, écran d'installation. Dans chaque case : `fichier:ligne`, « absent » ou « sans objet ».

| Contrôle | Question |
|---|---|
| Identité | faut-il être connecté ? |
| Droit | a-t-on le droit sur **cette** ressource précise ? |
| Cloisonnement | la recherche est-elle limitée à ce client ? |
| Origine | un autre site peut-il déclencher l'action à la place de l'utilisateur (CSRF) ? |
| Limite | nombre d'essais, y compris avant la connexion ? |
| Forme | type, taille et valeurs permises, vérifiés côté serveur ? |
| Rejeu | la même demande reçue deux fois agit-elle deux fois ? |
| État | l'objet permet-il encore l'action (déjà payé, annulé) ? |

Compare les portes de même famille : celle à qui il manque un contrôle que ses sœurs ont est ta première piste. Un contrôle absent partout peut aussi être nécessaire.

## 4. Interroger le code

- Un autre chemin mène-t-il au même effet avec un contrôle plus faible : export, lot, import, ancienne route ?
- Un champ reçu peut-il remplacer ce que la session sait déjà : `client_id`, `role`, `prix` ?
- Dans un lot, le droit est-il vérifié **pour chaque élément** ?
- En cas d'erreur, de délai dépassé ou de valeur vide, le code refuse-t-il ou laisse-t-il passer ?
- Une étape d'achat peut-elle être sautée, rejouée ou lancée deux fois ensemble ? Que deviennent zéro, un montant négatif, un arrondi ?
- Une donnée en cache peut-elle servir à la mauvaise personne ?
- Requêtes à la base paramétrées, texte échappé à l'affichage, noms de fichiers et adresses reçus limités à une liste permise ?
- Réponses et journaux en disent-ils plus que nécessaire ?
- L'écran de première installation est-il fermé ensuite ?

**Droits qui se terminent.** Pour chaque session, jeton, invitation, rôle ou lien de partage : où naît-il, où est-il vérifié, où finit-il (déconnexion, mot de passe changé, départ, suppression, expiration, usage unique) ? Un droit terminé est-il encore accepté quelque part, par une copie en cache par exemple ?

**Cadre logiciel.** Il ne protège pas de tout sans réglage. Lis sa version dans le verrou, puis sa documentation officielle (`securite` n'a pas le web : le PDG lui donne l'extrait daté) : protection CSRF (absente par défaut dans Express et Flask), cookie de session `Secure`, `DEBUG` de Django, taille maximum d'un envoi.

## 5. Garder ou écarter

Garde un candidat si tu nommes cinq choses : **qui** agit, **l'entrée** qu'il contrôle, **le chemin** en `fichier:ligne`, **le contrôle** absent ou faux, **le résultat** concret.

| Bonne raison d'écarter | Mauvaise raison |
|---|---|
| un contrôle que tu cites donne la même garantie | « c'est connu », un commentaire « à faire » |
| seule une personne déjà de confiance peut le faire | « le cadre logiciel s'en occupe sûrement » |
| la même personne obtient déjà ce résultat normalement | « je ne peux pas le lire » : c'est « à confirmer » |
| ce code n'est pas livré | « il y en a déjà beaucoup » |

« À confirmer » donne le fait exact qui manque et qui peut le fournir. Pas de gravité avant la réponse.

## 6. Contre-vérifier et noter

**D'abord la passe entre les morceaux.** Un relecteur qui suit une donnée hors de ses fichiers note où elle part. Reprends ces pistes d'un bloc : un défaut se cache souvent entre deux lots de lecture, chacun croyant que l'autre vérifie.

`contre-verificateur` reçoit le constat et le code, pas tes certitudes. Il répond : qui contrôle l'entrée, que peut-il déjà faire, qu'ajoute le défaut, qui est touché, à quelles conditions ? Puis il conclut : **confirmé** ; **à nuancer**, par exemple une faiblesse sans effet tant qu'un autre défaut ne s'y ajoute pas ; **écarté**, avec la ligne qui protège ; **non tranché**, avec l'essai qui trancherait.

| Gravité | Repère |
|---|---|
| Critique | un visiteur ou un compte ordinaire atteint toute la base, n'importe quel compte ou le serveur |
| Haute | une protection prévue est entièrement franchie : données d'un autre client, accès gardé après retrait |
| Moyenne | vraie frontière, mais portée limitée ou conditions rares |
| Basse | information non secrète, limite absente, effet mineur |

Tu ne sais pas dire le dommage concret : baisse d'un cran.

## 7. Essayer sans danger

- Sur une copie locale, avec des comptes et des données fictifs. Jamais le site en ligne, un service partagé ni un tiers.
- Quatre conditions pour lancer le code : pas de réseau extérieur, aucun secret réel, écriture limitée au dossier d'essai, durée et mémoire bornées. S'il en manque une, ne lance pas : « à confirmer », avec le plan d'essai.
- Un essai est une demande ordinaire : « le compte B demande la facture de A, attendu 403 ». Joue aussi la demande permise : un refus partout ne prouve rien. Arrête-toi au premier résultat qui tranche. Aucun essai de charge.
- L'essai reste dans le projet comme test de non-régression.

## 8. Rendre le rapport

1. Périmètre, version, date, « complet » ou « partiel ».
2. Confirmés, par gravité : `fichier:ligne`, condition, résultat, plus petite correction, essai.
3. À confirmer, groupés par fait manquant.
4. Protections vérifiées qui tiennent.
5. Couverture : portes examinées sur portes recensées, fichiers non lus, et ce que le code ne montre pas (réglages en ligne, hébergeur).

Zéro constat est un résultat valable. Mais une seule passe trouve à peu près la moitié de ce que plusieurs passes trouvent, d'après l'auteur d'origine : n'écris jamais « c'est sécurisé ». Ce rapport décrit des faiblesses ouvertes : range-le dans `.fondateur/`, jamais en ligne ni dans un dépôt public.

## Contrôle

- Le coût a été annoncé avant la première lecture ; une formule complète a l'accord de l'utilisateur.
- Chaque porte recensée a ses huit cases remplies.
- Chaque constat confirmé nomme les cinq éléments et porte le verdict de `contre-verificateur`.
- Chaque essai montre la demande, l'attendu et l'obtenu, sur la copie locale.
- Après correction, l'essai passe et l'usage normal fonctionne encore.
- Le rapport compte les portes et les fichiers non examinés.

*Adapté de `security-audit` (Cloudflare, Inc., MIT), voir `THIRD_PARTY_NOTICES.md`.*

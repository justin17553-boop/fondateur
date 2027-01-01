# lead-magnets : une ressource utile et sa collecte loyale

**Ouvre ce module quand** l'utilisateur dit « je veux récupérer des e-mails », « quoi offrir en échange d'une adresse ? », « fais-moi un guide à télécharger », « une liste à cocher pour mes clients » ou « un quiz pour mon site ».
**Entrées** : l'activité, le client visé, la question qu'il pose le plus avant d'acheter, les documents déjà faits, l'outil d'e-mails s'il existe. **Livrable** : la ressource finie, la page qui la propose, le formulaire, la fiche de collecte. Tout reste en local, rien n'est envoyé.
**Équipe** : `redacteur` choisit le sujet et écrit, `developpeur` fabrique le fichier (PDF, tableau), construit le parcours et joue les essais, `juriste` contrôle la collecte sur la page, le code et les traces de ces essais.

## 1. Choisir un problème et un format

Le bon sujet règle **un** problème précis, voisin de ce que l'entreprise vend. « Douze points à vérifier avant d'accepter un devis de toiture » sert ; « Tout savoir sur la toiture » non.

| Le client… | Format | Règles de fabrication |
|---|---|---|
| découvre son problème | liste à cocher | 1 ou 2 pages, un verbe d'action par ligne, groupes au-delà de 10 points |
| a besoin d'un rappel | fiche mémo | 1 page, tableaux, l'essentiel en gras |
| compare des solutions | tableau ou modèle à remplir | utilisable en 5 minutes, onglet « Mode d'emploi », exemple fictif déjà rempli, formules protégées |
| veut comprendre | guide | 10 à 25 pages, 3 à 7 chapitres, une idée par chapitre, un résumé à la fin de chacun |
| veut apprendre pas à pas | mini-cours par e-mail | 3 à 5 messages sur 5 à 7 jours, chacun utile seul : leçon, exemple, exercice |
| veut se situer | questionnaire | 5 à 10 questions fermées, avancement visible, 3 à 5 résultats |
| a des questions | atelier en ligne | 30 à 45 minutes, puis 15 minutes de questions |

Un seul format à la fois, lisible sur téléphone, sans logiciel à installer. Vise dix minutes d'usage, trente au plus. Pars d'un document que l'entreprise utilise déjà. Le contenu suit les règles de preuve de `modules/copywriting.md`.

## 2. Décider s'il faut un formulaire

| Choix | Quand |
|---|---|
| **Accès libre** | par défaut : ressource courte, ou but de se faire connaître. Une inscription facultative vient après |
| **Aperçu, puis version complète sur demande** | ressource longue ou modèle travaillé |
| **Sur demande** | atelier en ligne, mini-cours : l'adresse est nécessaire pour livrer |

Un questionnaire annonce **avant la première question** s'il demandera une adresse. Au mieux, le résultat s'affiche à l'écran. Pas de question sur la santé, l'argent personnel ou les opinions.

## 3. Collecter loyalement

Remettre la ressource et écrire ensuite pour vendre sont **deux buts différents**. Repères pour la France, à vérifier sur cnil.fr ; ce n'est pas un avis juridique. Avant la mise en ligne, un professionnel du droit, ou la personne chargée des données dans l'entreprise, valide le formulaire, la base légale et les mentions : dis-le dans la livraison. Décisions par défaut :

| Point | Décision par défaut |
|---|---|
| Champs | l'e-mail seul. Tout autre champ a une ligne « sert à … », sinon il disparaît. Obligatoires marqués d'un astérisque |
| Case « recevoir la lettre ou les offres » | séparée, **décochée**, facultative. Elle dit qui écrit, quoi et à quelle fréquence |
| Case laissée vide | la ressource arrive quand même. Pour des particuliers, la CNIL refuse un accord obtenu en échange d'un lot, d'une réduction ou d'un service |
| Professionnels | sollicitation possible sans accord préalable si elle concerne leur métier, à condition de les informer et de permettre un refus simple dès la collecte |
| Sous le formulaire | responsable et contact, buts, base légale (accord, contrat, intérêt légitime), destinataires, durée, droits (dont retrait de l'accord) ; puis le lien vers la page de confidentialité |
| Preuve de l'accord | date, page, texte exact de la case. Un e-mail de confirmation à valider prouve en plus que l'adresse est la sienne |
| Durée | pour un prospect, trois ans après la collecte ou son dernier contact ; ouvrir un e-mail ne compte pas |
| Désinscription | un lien dans chaque message, aussi simple que l'inscription |
| Suivi des ouvertures | désactivé, ou soumis à un accord demandé dès la collecte (CNIL, recommandation du 12 mars 2026 sur les pixels de suivi) |

Texte de départ, exemple fictif :

- « Votre e-mail * : il sert à vous envoyer la liste. »
- « ☐ Je veux aussi recevoir la lettre d'Atelier Brume, une fois par mois. Facultatif, désinscription en un clic. »

Tiens une **fiche de collecte** : but, champs, base légale proposée, outil qui reçoit les données et pays, durée, personne qui répond aux demandes. Elle nourrit le registre des traitements, la liste de ce que l'entreprise fait des données personnelles. Hors de France, vérifie la règle auprès de l'autorité du pays.

## 4. Écrire la page

Dans l'ordre : ce qu'on obtient et à quoi ça sert ; un aperçu réel (sommaire, première page) ; trois à cinq points du contenu ; le formulaire ; quatre questions (« Est-ce vraiment gratuit ? », « Quel format ? », « Que faites-vous de mon adresse ? », « Comment me désinscrire ? »).

- Le bouton nomme ce qu'on reçoit : « Recevoir la liste », pas « Envoyer ».
- « Gratuit » seulement s'il n'y a rien d'autre à payer (Code de la consommation, L121-4, à vérifier sur Légifrance).
- Aucun « déjà téléchargé 5 000 fois » sans compteur réel, aucun compte à rebours inventé.
- Page de confirmation : le fichier est là, tout de suite, avec copie par e-mail si l'envoi existe. Puis **un seul** prochain pas.

## 5. Construire et éprouver le parcours

- Sans serveur ni outil d'e-mails : donne le lien direct vers le fichier et dis-le. N'affiche jamais « c'est envoyé » si rien ne part.
- Avec serveur : contrôle l'adresse côté serveur, limite les demandes répétées, garde les adresses hors des journaux et des liens, permets d'exporter et d'effacer les données d'une personne.
- Joue ces cas avec des adresses en `.example` : case vide, case cochée, adresse mal écrite, double clic, service d'envoi en panne. Chaque erreur dit quoi faire (`modules/writing-error-messages.md`) et garde la saisie.

## 6. Mesurer

Trois nombres suffisent : visites de la page (`modules/analytics.md`), demandes, contacts devenus utiles (réponse, rendez-vous, achat). Compare une version à la précédente, pas à une moyenne trouvée en ligne. Beaucoup d'adresses et aucun rendez-vous : le sujet est mauvais, pas le bouton.

## Contrôle

- Case vide : la ressource arrive et l'adresse n'entre pas dans la liste de la lettre, constaté dans le fichier ou la base d'essai.
- Au chargement, la case est décochée ; après envoi, l'enregistrement contient date, page et texte exact.
- Le formulaire passe avec les seuls champs marqués d'un astérisque.
- Les six mentions de la section 3 se lisent sous le formulaire, et le lien de confidentialité répond.
- Après une désinscription d'essai, l'adresse n'est plus dans la liste.
- La ressource se lit à 390 px de large sans zoomer, et quelqu'un qui la découvre l'utilise dans le temps annoncé ; sans essai humain, le rapport le dit.
- Aucun e-mail réel envoyé, aucun chiffre ni témoignage sans source.

*Adapté de `lead-magnets` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*

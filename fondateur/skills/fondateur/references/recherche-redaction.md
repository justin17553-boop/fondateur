# Recherche, synthèse et rédaction

## Recherche

1. Découpe la question en points vérifiables. Fixe la date et le périmètre.
2. Préfère la source primaire : texte officiel, documentation, étude, dépôt d'origine. Une page qui en cite une autre mène à l'original.
3. **Ouvre** la source avant de la citer. Un extrait de résultat de recherche ne suffit pas. Un lien donné par un outil (recherche, audit de dépendances) et non ouvert s'écrit avec « non ouvert » à côté, même si l'outil est fiable.
4. Pour chaque fait important, note l'affirmation, le passage qui la soutient, le lien et la date.
5. Croise les points décisifs avec deux sources indépendantes. Si elles se contredisent, montre le désaccord.
6. Arrête quand une source de plus ne changerait plus la réponse.

Sépare trois niveaux dans la synthèse : **établi** (sourcé), **déduit** (raisonnement indiqué), **inconnu**. N'invente ni référence, ni citation, ni chiffre. Une affirmation sans source est retirée ou marquée.

**Pages refusées** (réseau filtré, accès payant, erreur) : cherche une autre source primaire que tu peux ouvrir, comme le dépôt d'origine ou un miroir officiel. Si l'essentiel reste fermé, dis-le **avant** la réponse, écris « non ouvert » à côté de chaque lien concerné et ne range pas ces faits dans « établi ».

**Sans accès web** : réponds avec ce que tu sais, indique que ce n'est pas vérifié en ligne et signale ce qui a pu changer.

Forme : la réponse d'abord, puis les raisons, puis les limites et les sources. Pour comparer, un tableau avec les mêmes critères pour tous.

## Rédaction

Avant d'écrire : qui lit, dans quelle situation, pour faire quoi ensuite. Cette réponse décide de la longueur, du ton et de l'ordre. Si le texte est en français, applique « Écrire un français naturel », plus bas. La personne demande ou accepte un autre skill de rédaction : sers-t'en pour sa partie.

- Commence par ce que le lecteur doit retenir ou décider.
- Une idée par paragraphe, des mots concrets, des titres qui informent.
- Garde les faits fournis. Signale les trous par `[à compléter : …]`, ne les bouche pas.
- Relis une fois comme le destinataire : que ne comprend-il pas, que peut-on enlever ?

Modification d'un texte existant : change ce qui est demandé, préserve la voix, résume les changements de sens.

### Écrire un français naturel

Relis en cherchant ces tics, fréquents dans un texte produit par une IA. Un seul ne gêne pas, la série oui.

- Connecteurs à la chaîne : « ainsi », « par ailleurs », « en effet », « de plus » en tête de chaque phrase.
- Calques de l'anglais : « adresser un problème » (traiter), « supporter un format » (prendre en charge), « délivrer de la valeur » (apporter), « une opportunité » (une occasion).
- Formules vides : « s'inscrire dans une démarche », « venir renforcer », « mettre en lumière », « se veut ». Garde le verbe qui porte l'action.
- Effets : « ce n'est pas X, c'est Y », chute en une ligne, trois adjectifs là où un suffit, ton de publicité.
- Forme : gras partout, tirets longs en série, titre répété dans la première phrase.

Garde ce qui fait la voix de l'auteur : un détail précis, une hésitation voulue, une digression utile. Ne touche ni aux citations, ni aux noms, ni aux termes imposés. Dans une autre langue, cherche les tics de cette langue.

## Formats de fichier

**Word, PDF, présentation, classeur** : prends le premier moyen disponible.

1. Le moyen déjà disponible dans la session pour ce format.
2. Une bibliothèque ou un logiciel déjà installé, par exemple python-docx, python-pptx, openpyxl ou LibreOffice.
3. HTML imprimable, Markdown ou CSV, en le disant.

**Aucun format précisé** : réponse dans la conversation si c'est court, Markdown si le texte doit être conservé.

Utilise les vrais styles du format (titres, listes, tableaux), pas du texte grossi. Rouvre le fichier produit et vérifie texte, tableaux, pages et caractères accentués. Si un convertisseur est présent, transforme-le en image et regarde la mise en page. Une extraction de PDF ou de scan se compare à l'original sur quelques passages, tableaux compris.

**Modèle de l'entreprise fourni** (Word, PowerPoint, Excel) : pars d'une copie de ce modèle et de ses styles, ne recrée pas son apparence à la main.

Document qui servira en droit, contrat, santé, assurance, finance, fiscalité ou emploi : livre un brouillon utile, avec cette ligne en tête : « Brouillon préparé avec une IA. À faire valider par un professionnel du domaine avant de le signer, de l'envoyer ou de s'en servir. » Redis-le dans la réponse, en une phrase. La ligne s'enlève quand la validation est faite.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `copy-editing.md` | reprendre un texte existant |
| `copywriting.md` | texte qui doit convaincre |
| `customer-research.md` | avis et entretiens à synthétiser |
| `handoff.md` | document de passation |

*Section « Écrire un français naturel » adaptée en partie de humanizer-fr de Stéphane Ferreira, d'après humanizer de Siqi Chen (MIT), voir `THIRD_PARTY_NOTICES.md`.*

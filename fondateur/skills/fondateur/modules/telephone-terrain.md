# telephone-terrain : le parcours mobile dans la vraie vie

**Ouvre ce module quand** un site ou une application sera utilisé debout, dehors, d'une main, avec un mauvais réseau ou entre deux interruptions, ou quand on dit « sur téléphone c'est pénible ».
**Entrées** : l'adresse locale ou l'application, le parcours principal, le contexte d'usage. **Livrable** : une fiche d'essai avec, pour chaque condition, ce qui a été essayé, comment, et le résultat.
**Équipe** : `auditeur-telephone` éprouve, `developpeur` corrige, `client-mystere` rejoue le parcours corrigé.

## 1. Écrire la scène

Qui, où, avec quoi en main, pressé par quoi, sur quel téléphone. « Une cliente au marché, un sac dans une main, soleil, deux barres de réseau, veut payer sa commande. » Les conditions à éprouver sortent de cette phrase.

## 2. Éprouver, condition par condition

| Condition | Essai possible en local | Ce qui doit tenir | Demande un vrai téléphone |
|---|---|---|---|
| Une main, le pouce | zones tactiles mesurées, action principale dans la moitié basse à 390 × 844 | cible de 44 px, 8 px entre deux cibles, rien d'essentiel en haut à gauche | confort réel |
| Petit écran | 320 × 568 et 360 × 640 | aucun défilement horizontal, action visible | non |
| Plein soleil | contraste de l'action et du texte principal | 7:1 visé pour ce qui se lit dehors | lisibilité réelle |
| Texte agrandi | taille de base à 200 % | rien de coupé ni recouvert | réglage du système |
| Réseau lent | bridage : 400 kb/s, latence 400 ms | retour visible en moins d'une seconde, double appui sans double effet | réseau réel |
| Coupure en plein geste | passage hors ligne pendant l'envoi | saisie conservée, message clair, nouvel essai possible | tunnel, ascenseur |
| Interruption | page cachée, horloge avancée de 5 minutes (`page.clock`), puis reprise ; retour arrière, rotation | même écran, saisie intacte | appel entrant, vraie durée |
| Clavier ouvert | champ actif et bouton dans la zone restante (hauteur réduite à 45 %) | les deux visibles | clavier réel |
| Batterie, vieux téléphone | processeur ralenti six fois | geste suivi sans blocage de plus de 200 ms | chauffe, mémoire |

Avec Playwright, le réseau et le processeur se brident par le protocole de Chrome :

```js
const c = await page.context().newCDPSession(page);
await c.send('Network.emulateNetworkConditions', { offline: false, latency: 400, downloadThroughput: 50000, uploadThroughput: 25000 });
await c.send('Emulation.setCPUThrottlingRate', { rate: 6 });
```

Pour la coupure, renvoie `Network.emulateNetworkConditions` avec `offline: true` : après ce bridage, `context.setOffline(true)` ne coupe plus rien (constaté avec Playwright 1.63).

## 3. Jouer le parcours entier

Du premier écran au résultat, **sans retour en arrière pour aider** : compte les écrans, les appuis, les champs, le temps. Note chaque hésitation. Puis rejoue-le avec la pire combinaison crédible de la scène : petit écran, réseau lent, une coupure.

## 4. Préparer l'essai réel

Tu n'as pas de téléphone en main. Donne à l'utilisateur une fiche d'un quart d'heure : adresse à ouvrir, cinq gestes numérotés, ce qu'il doit voir, quoi noter (modèle, système, navigateur, capture). Précise ce que cet essai doit trancher.

## Contrôle

- Chaque condition de la scène a une ligne : essayée (avec la mesure ou la capture) ou « non essayée, demande un vrai téléphone ».
- Le parcours complet a été joué à 390 px, puis dans la pire combinaison.
- La coupure en plein envoi ne perd pas la saisie et ne crée pas de doublon : l'état du serveur le montre.
- Aucune phrase ne dit « marche sur iPhone » ou « sur Android » après une émulation.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé.*

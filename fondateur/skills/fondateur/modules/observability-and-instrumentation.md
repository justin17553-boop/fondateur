# observability-and-instrumentation : voir les pannes sans exposer de données

**Ouvre ce module quand** on dit « ça plante parfois et on ne sait pas pourquoi », « préviens-moi si ça tombe », « ajoute des journaux », ou quand un programme va tourner sans surveillance : service, tâche planifiée, paiement, envoi, appel à un service extérieur.
**Entrées** : le code, ce que le service promet, qui sera prévenu en cas de panne. **Livrable** : les questions de panne, les signaux dans le code, les fiches d'alerte, et la preuve qu'une panne provoquée se retrouve sans qu'aucune donnée sensible ne sorte.
**Équipe** : `developpeur` choisit les signaux et les écrit, `gardien` contrôle qu'ils n'exposent rien.

## 1. Poser les questions d'abord

Écris les deux à quatre questions qu'on posera le jour de la panne. Chaque signal répond à l'une d'elles ; un signal sans question est du bruit. Exemple, reprise d'un paiement :

1. Quelle part des paiements passe du premier coup, puis après une reprise ?
2. Quand un paiement échoue pour de bon, pourquoi : refus, délai, donnée invalide ?
3. Le service de paiement est-il plus lent que d'habitude ?

| Signal | Répond à | Exemple |
|---|---|---|
| **Mesure** : un compteur, une durée | y a-t-il un problème, à quelle fréquence ? | part d'échecs par route |
| **Trace** : le trajet d'une demande entre services | où le temps passe-t-il ? | une commande lente, étape par étape |
| **Journal** : une ligne par événement | pourquoi, dans ce cas précis ? | `paiement_refuse`, avec son code |

Petit projet : un journal structuré et une alerte sur l'absence de signal suffisent. La trace devient utile à partir de deux services. OpenTelemetry est la norme ouverte pour les deux autres signaux ; un outil hébergé reçoit tes données : demande l'accord avant d'en brancher un.

## 2. Écrire un journal qui se cherche

Une ligne est un objet JSON : un nom d'événement **stable** et des champs, pas une phrase.

| Niveau | Sens |
|---|---|
| `error` | une promesse est rompue, quelqu'un devra peut-être agir |
| `warn` | dégradé mais rattrapé : reprise réussie, solution de secours |
| `info` | événement utile au métier : commande passée, tâche finie |
| `debug` | détail de recherche, éteint en service |

Deux champs sur **chaque** ligne : `requete`, l'identifiant qui relie toutes les lignes d'une même demande, transmis à chaque appel sortant et à chaque file d'attente ; `origine`, la porte d'entrée (web, tâche planifiée, relance manuelle), posée au départ et jamais devinée ensuite.

```js
import { randomUUID } from 'node:crypto';
const CHAMPS = ['evenement', 'requete', 'origine', 'methode', 'route', 'statut', 'duree_ms', 'code', 'ou', 'essai'];
const journal = (niveau, faits) => {                       // liste blanche : tout autre champ est jeté
  const ligne = { date: new Date().toISOString(), niveau };
  for (const c of CHAMPS) if (faits[c] !== undefined) ligne[c] = typeof faits[c] === 'number' ? faits[c] : String(faits[c]).slice(0, 300);
  console.log(JSON.stringify(ligne));
};
app.use((req, res, next) => {                              // Express, avant tout le reste
  const debut = performance.now(), recu = req.get('x-request-id') ?? '';
  req.id = /^[\w-]{8,64}$/.test(recu) ? recu : randomUUID(); // forme bornée ; ignore-le si l'appelant n'est pas à toi
  req.journal = (niveau, faits) => journal(niveau, { ...faits, requete: req.id, origine: 'web' });
  res.set('x-request-id', req.id);
  res.on('close', () => req.journal(res.statusCode >= 500 ? 'error' : 'info', {
    evenement: res.writableFinished ? 'requete_finie' : 'requete_coupee', methode: req.method, statut: res.statusCode,
    route: req.route ? (req.base ?? '') + req.route.path : 'inconnue', duree_ms: Math.round(performance.now() - debut) }));
  next();
});
const garderBase = (req, res, next) => { req.base = req.baseUrl; next(); }; // perdu après une erreur. app.use('/api/devis', garderBase, routeurDevis)
app.use((err, req, res, next) => {                         // tout à la fin
  const statut = err.status ?? 500;                        // « ou » garde le lieu, pas le message, qui peut citer une valeur
  req.journal(statut >= 500 ? 'error' : 'warn', { evenement: 'erreur', statut, code: err.code ?? err.type ?? err.name,
    ou: (err.stack ?? '').split('\n').map(l => l.trim()).filter(l => l.startsWith('at ')).slice(0, 3).join(' ') });
  if (res.headersSent) return res.destroy();
  res.status(statut).json({ error: { code: statut >= 500 ? 'ERREUR_INTERNE' : 'REQUETE_REFUSEE', message: `Demande non traitée. Référence : ${req.id}` } });
});
```

## 3. Ne rien exposer

| À écrire | Jamais |
|---|---|
| code d'erreur, durée, numéro d'essai, version | mot de passe, jeton, cookie, clé, en-tête `Authorization` |
| route modèle `/devis/:id` | adresse complète : elle peut porter un jeton ou un e-mail |
| **nom** du champ refusé, taille reçue | valeur refusée, corps entier d'une demande ou d'une réponse |
| identifiant interne du compte | nom, e-mail, téléphone, adresse, IBAN, santé |
| type et lieu de l'erreur | objet d'erreur entier |

- Liste **blanche** : on nomme ce qui sort. Une liste de mots à masquer oublie toujours le prochain champ.
- Une erreur transporte des valeurs. PostgreSQL met la donnée en double dans `detail`. Sans gestionnaire d'erreur à toi, Express 5 écrit l'erreur entière dans la console, corps illisible compris, même en production (constaté avec la 5.3.0).
- Un journal qui désigne une personne est une donnée personnelle : accès restreint, durée fixée. `juriste` prépare la durée et la base légale à partir de la source officielle (en France, la CNIL) ; la personne chargée des données ou un professionnel du droit les valide.

## 4. Mesurer sans se noyer

Pour chaque route et chaque service extérieur : le débit, la part d'erreurs, la durée. Pour une ressource limitée (file, connexions, disque) : occupation, attente, erreurs.

- Une durée se lit en p50, p95, p99 (la valeur que 50, 95 ou 99 % des demandes ne dépassent pas). Une moyenne cache les pires cas.
- Une étiquette de mesure prend ses valeurs dans une petite liste fermée : route modèle, classe de statut `5xx`, nom du service. Jamais un compte, une adresse ni un texte d'erreur : chaque valeur crée une série de plus.

## 5. Alerter sur ce que l'utilisateur subit

| Alerte | Tableau de bord, pas d'alerte |
|---|---|
| plus de 1 % d'erreurs pendant 5 min | processeur à 85 % |
| 1 % des demandes au-delà de 2 s | un redémarrage |
| rien écrit par la sauvegarde de 2 h avant 3 h | disque à 70 % |

Ces seuils sont des exemples : tire les tiens de tes mesures. **L'absence de signal est une alerte** : une tâche planifiée morte n'écrit aucune erreur.

Deux niveaux seulement : « agir maintenant » et « traiter cette semaine ». Si la réponse est « ça se répare tout seul », supprime l'alerte. Chacune a sa fiche de trois lignes, corrigée après chaque panne où elle a servi :

```
Signifie : [cause probable]
Premier geste : [une commande ou un écran, et ce qu'on doit y lire]
Sinon, prévenir : [rôle ou canal]
```

## 6. Éprouver les signaux

Sur la copie locale :

1. **Sonde.** Envoie une valeur reconnaissable, `SONDE-7f3a`, dans l'en-tête `Authorization`, l'adresse, le corps, un JSON coupé, et une erreur provoquée. Puis `grep -c "SONDE-7f3a" sortie.log` : attendu `0`, sortie d'erreur comprise.
2. **Panne provoquée.** Fais échouer un appel. Une personne qui n'a pas lu le code retrouve la cause avec la référence affichée et les seuls journaux.
3. **Client qui part.** Coupe une demande en cours : la ligne `requete_coupee` existe.
4. **Alerte.** Déclenche chacune une fois vers un canal d'essai, seuil abaissé, puis remets le seuil.

## Contrôle

- Chaque question du §1 a son signal et une vraie ligne de sortie qui y répond.
- Chaque ligne se lit comme du JSON et porte un événement, une référence et une origine.
- La sonde n'apparaît dans aucune sortie, console comprise.
- La panne provoquée a été retrouvée par sa référence, sans ouvrir le code ; la ligne est citée.
- Aucune étiquette de mesure ne prend une valeur libre.
- Chaque alerte a été déclenchée une fois et sa fiche dit le premier geste ; sinon « non vérifié ».

*Adapté de `observability-and-instrumentation` (Addy Osmani, MIT), voir `THIRD_PARTY_NOTICES.md`.*

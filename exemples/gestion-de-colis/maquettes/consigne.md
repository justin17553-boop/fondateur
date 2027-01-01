# Consigne commune aux trois maquettes

## Le produit
Application d'une entreprise qui **garde des colis** : ils arrivent, on les range, on les remet à leur destinataire. Plusieurs personnes s'en servent, debout, sur téléphone (390 px) ou sur l'ordinateur de l'accueil (1280 px). Plus de 50 colis arrivent par jour.
**Ce qui coince : retrouver le bon colis.** Le premier écran règle cela : il dit où est le colis.
Langue : français.

## Les deux écrans (les mêmes pour les trois)
1. **Retrouver et remettre** (écran d'ouverture) : on cherche « Martin », on voit qu'il y en a deux, on choisit Julie Martin, on voit **où il est rangé**, on touche « Remis », la confirmation apparaît. C'est le geste principal balisé (`data-geste`).
2. **Noter une arrivée** : nom du destinataire (avec suggestions), emplacement, transporteur facultatif, enregistrer. On enchaîne le colis suivant sans revenir en arrière. Doit aller très vite (plus de 50 par jour).

## Contenu exact (tout est fictif, le dire discrètement à l'écran : « Exemples »)
Stock de démonstration : 120 colis en attente. Les 8 ci-dessous, puis 112 fabriqués par ce code :

```js
const colis = [
 {nom:"Julie Martin", place:"B3", transporteur:"Colissimo", jours:2, suivi:"4821"},
 {nom:"Paul Martin", place:"D1", transporteur:"Chronopost", jours:0, suivi:"0937"},
 {nom:"Marie-Charlotte de La Rochefoucauld-Delaunay", place:"A2", transporteur:"UPS", jours:1, suivi:"7714"},
 {nom:"Karim Benali", place:"C4", transporteur:"DHL", jours:23, suivi:"1150"},
 {nom:"Sophie Nguyen", place:"A1", transporteur:"Colissimo", jours:0, suivi:"6602"},
 {nom:"Lucas Bernard", place:"E2", transporteur:"Mondial Relay", jours:4, suivi:"3389"},
 {nom:"Fatou Diallo", place:"B1", transporteur:"Amazon", jours:0, suivi:"5246"},
 {nom:"Émile Roux", place:"C2", transporteur:"GLS", jours:16, suivi:"9013"}
];
const P=["Alice","Hugo","Nora","Théo","Inès","Marc","Léa","Yanis"],N=["Petit","Moreau","Garcia","Leroy","Faure","Mercier","Blanc","Girard","Chevalier","Robin","Morel","Fontaine","Henry","Perrin"];
for(let i=0;i<112;i++) colis.push({nom:P[i%8]+" "+N[i%14], place:"ABCDE"[i%5]+(1+i%4), transporteur:["Colissimo","Chronopost","UPS","DHL","Amazon"][i%5], jours:i%7, suivi:String(1000+(i*73)%9000)});
```

- Emplacements : étagères A à E, cases 1 à 4.
- `jours` = jours d'attente. **Plus de 14 jours = en retard** (Karim Benali, Émile Roux) : à signaler.
- Rien trouvé (ex. « Zoé ») : le dire, et proposer de noter une arrivée à ce nom.
- Aucune autre donnée inventée, aucun faux envoi de message.

## Exclu
Comptes, connexion, statistiques, scanner, envoi de messages, ressources extérieures.

## Les trois directions (aucune ne copie les deux autres)
| Lettre | Ce qui passe en premier | En arrivant on voit…, pour agir on… | Allure |
|---|---|---|---|
| **A** | la question (le familier, très bien fait) | un grand champ « Quel nom ? » et les réponses sous les doigts ; on tape trois lettres | fond clair, lettres neutres du système, aéré, signature bleue ; comme les applis de son téléphone |
| **B** | la vue d'ensemble | le plan des étagères A à E et ce que contient chaque case ; on cherche un nom, la bonne case s'allume | fond sombre, caractères massifs et étroits, dense, signature jaune de signalisation |
| **C** | le repère | chaque colis porte un **numéro court** écrit au feutre sur le carton, affiché en énorme (le numéro remplace la recherche d'étagère : on le tape ou on cherche le nom, puis on va au numéro ; colis posés à la suite) | style étiquette et tampon, fond coloré (vert profond ou kraft franc), chiffres très gros, titres à caractère marqué |

Pour C : numéro = rang du colis dans le tableau + 1 (Julie Martin = 1, etc.) ; l'emplacement ne s'affiche pas et on ne le saisit pas à l'arrivée : l'application donne le numéro à écrire.

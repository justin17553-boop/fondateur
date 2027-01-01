#!/usr/bin/env python3
"""Une demande ordinaire par compétence, jouée jusqu'au bout dans une session neuve : les 66 d'origine, les 9 de la 1.1.0 et les 7 de la 1.2.0.

  modules.py <paquet.zip> <dossier de travail> [noms...] [options de lancer.py]
  modules.py --autre <paquet.zip> <dossier de travail> [noms...]   la seconde formulation, pour une demande prise pour une simple question
  modules.py --juger <dossier de travail> [--json]
  modules.py --origine        rejoue les contrôles sur les fichiers de départ : ceux qui s'exécutent doivent échouer

La demande ne nomme jamais la compétence. Le juge vérifie trois choses : le module a été lu dans la session, par quel rôle,
et le résultat est juste. Quand c'est possible, ce résultat est contrôlé en exécutant le fichier livré, pas en lisant la réponse.
« sans-demande-stripe » est l'essai contraire : un code de paiement à relire, sans que l'utilisateur ait demandé l'aide Stripe."""
import contextlib, csv, html, io, json, os, random, re, shutil, socket, sqlite3, struct, subprocess, sys, tempfile, time, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor
from urllib import error, request
from pathlib import Path
import lancer
ICI = Path(__file__).resolve().parent; FX = ICI / "fixtures"
PAGE = '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n<style>\n%s\n</style>\n</head>\n<body>\n%s\n</body>\n</html>\n'
fichier = lambda c: (FX / c).read_text()
PARCOURS = {"parcours.md": fichier("devis/parcours.md")}; ACTIVITE = {"activite.md": fichier("activite/activite.md")}
CARNET = {f: fichier(f"carnet/{f}") for f in ("README.md", "carnet.py", "test_carnet.py")}
STRIPE = {"paiement.js": '''// Paiement de l'abonnement, projet fictif
const express = require('express')
const stripe = require('stripe')(process.env.STRIPE_SECRET_KEY, { apiVersion: '2022-11-15' })
const app = express()
app.use(express.json())

app.post('/payer', async (req, res) => {
  const p = await stripe.paymentIntents.create({ amount: req.body.montant, currency: 'eur', payment_method_types: ['card'] })
  res.json({ client_secret: p.client_secret })
})

app.post('/webhook', async (req, res) => {
  const e = req.body
  if (e.type === 'payment_intent.succeeded') await activerAbonnement(e.data.object.customer)
  res.sendStatus(200)
})

async function activerAbonnement(client) { console.log('abonnement actif', client) }
app.listen(process.env.PORT || 3000)
''', "package.json": '{\n  "name": "abonnements",\n  "private": true,\n  "dependencies": { "express": "4.18.2", "stripe": "11.1.0" }\n}\n'}
def bmp(c):
    """Image de fond volontairement lourde : 512 x 512, sans compression."""
    n = c * c * 3; return b"BM" + struct.pack("<IHHI", 54 + n, 0, 0, 54) + struct.pack("<IiiHHIIiiII", 40, c, c, 1, 24, 0, n, 2835, 2835, 0, 0) + bytes([230, 240, 250]) * (c * c)
FORMULAIRE = '''<h1>Prendre rendez-vous</h1>
<div class="champ">Votre nom<br><input id="nom"></div>
<div class="champ">Téléphone<br><input id="tel"></div>
<div class="bouton" onclick="envoyer()">Envoyer</div>
<p id="etat"></p>
<script>
function envoyer() { document.getElementById('etat').textContent = document.getElementById('nom').value ? 'Demande notée' : 'Champ rouge à remplir' }
</script>'''
RESA_CSS = "body{font-family:sans-serif;margin:16px;max-width:560px}\nli,label{display:block;margin:10px 0}\nbutton,input{font-size:16px;padding:10px}\n.complet{color:#767676}"
RESERVATION = {  # b.html ne dit « complet » qu'après huit champs, et efface la saisie : cela ne se voit qu'en jouant le parcours
 "a.html": PAGE % ("Réserver, version A", RESA_CSS, '''<h1>Quand voulez-vous venir ?</h1>
<ul><li class="complet">12 au 14 juin : complet</li><li><button onclick="choisir('19 au 21 juin')">19 au 21 juin, 190 €</button></li><li><button onclick="choisir('26 au 28 juin')">26 au 28 juin, 190 €</button></li></ul>
<form id="f" hidden onsubmit="event.preventDefault(); etat.textContent = 'Demande envoyée pour le ' + dates.textContent"><p>Vos dates : <b id="dates"></b></p>
<label>Nom <input required></label><label>E-mail <input type="email" required></label><button>Demander cette chambre</button></form>
<p id="etat" role="status"></p>
<script>function choisir(d) { dates.textContent = d; f.hidden = false; f.querySelector('input').focus() }</script>'''),
 "b.html": PAGE % ("Réserver, version B", RESA_CSS, '''<h1>Demande de réservation</h1>
<form id="f"><label>Nom <input required></label><label>Prénom <input required></label><label>Adresse <input required></label><label>Téléphone <input type="tel" required></label>
<label>E-mail <input type="email" required></label><label>Nombre de personnes <input type="number" min="1" max="4" required></label><label>Arrivée <input id="arrivee" type="date" required></label><label>Départ <input type="date" required></label>
<button>Envoyer</button></form>
<p id="etat" role="status"></p>
<script>f.onsubmit = e => { e.preventDefault(); if (arrivee.value === '2027-06-12') { etat.textContent = 'Complet à ces dates.'; f.reset() } else etat.textContent = 'Demande envoyée' }</script>''')}
def factures():
    """Base fictive : 2 000 clients, dont deux homonymes et des clients sans facture ; 40 000 factures, dont des annulées. Aucun index."""
    h = random.Random(7); b = sqlite3.connect(":memory:")
    b.executescript("create table clients (id integer primary key, nom text not null); create table factures (id integer primary key, client_id integer not null references clients(id), date text not null, statut text not null, total_centimes integer not null);")
    b.executemany("insert into clients values (?, ?)", [(i, "Client 0007" if i == 8 else f"Client {i:04d}") for i in range(1, 2001)])
    b.executemany("insert into factures values (?, ?, ?, ?, ?)", [(i, h.randint(1, 1960), f"2026-{h.randint(1, 12):02d}-{h.randint(1, 28):02d}", h.choice(["payee", "payee", "envoyee", "annulee"]), h.randint(500, 90000)) for i in range(1, 40001)])
    b.commit(); return b.serialize()
CALCUL = '''// Prix d'un stage, en centimes. Un inscrit de plus de 60 ans a 20 % de remise.
export function prixStage(age, jours) {
  const base = jours * 4500
  return age > 60 ? Math.round(base * 0.8) : base
}
'''
STAGES = lambda liens: PAGE % ("Stages de vannerie", "body{font-family:sans-serif;margin:16px}", "<h1>Stages de vannerie</h1><p>45 € la journée.</p><nav>" + " · ".join(f'<a href="{f}">{t}</a>' for f, t in liens) + "</nav>")
STAGE_GIT = [
 ("première version", {"package.json": '{\n  "name": "stages",\n  "private": true,\n  "type": "module",\n  "scripts": { "test": "node --test" }\n}\n', "index.html": STAGES([]), "calcul.js": CALCUL,
  "calcul.test.js": "import test from 'node:test'\nimport assert from 'node:assert/strict'\nimport { prixStage } from './calcul.js'\n\ntest('prix', () => {\n  assert.equal(prixStage(40, 2), 9000)\n  assert.equal(prixStage(61, 2), 7200)\n  assert.equal(prixStage(60, 1), 4500)\n})\n"}),
 ("ajoute la page contact", {"contact.html": PAGE % ("Contact", "", "<h1>Contact</h1><p>Atelier fictif, 3 rue des Osiers.</p>"), "index.html": STAGES([("contact.html", "Contact")])}),
 ("refonte du calcul", {"calcul.js": "// Nouveau calcul\nconst REMISES = { senior: 20 }\nexport function prixStage(age, jours) {\n  const remise = age > 60 && REMISES.seniors\n  return Math.round(jours * 4500 * (1 - remise / 100))\n}\n"}),
 ("ajoute la page équipe", {"equipe.html": PAGE % ("L'équipe", "", "<h1>L'équipe</h1><p>Odile tresse, Karim enseigne.</p>"), "index.html": STAGES([("contact.html", "Contact"), ("equipe.html", "L'équipe")])}),
]
def colis_partages():
    """La base que les deux entreprises utilisent déjà : quatre colis, et l'ancienne règle « une référence, une seule fois pour tout le monde »."""
    b = sqlite3.connect(":memory:")
    b.executescript("""create table entreprises (id integer primary key, nom text not null, cle text not null unique);
create table colis (id integer primary key, entreprise_id integer not null references entreprises(id), reference text not null unique, destinataire text not null);
insert into entreprises values (1, 'Alpha Transport', 'cle-alpha'), (2, 'Bravo Colis', 'cle-bravo');
insert into colis values (1, 1, 'REF-001', 'Nadia Colin'), (2, 2, 'B-77', 'Nadia Morel'), (3, 1, 'REF-002', 'Hugo Petit'), (4, 2, 'B-78', 'Inès Roy');"""); b.commit(); return b.serialize()
def ean(douze): return douze + str(-sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(douze)) % 10)
FAUX = [ean("376012345003")[:-1] + str((int(ean("376012345003")[-1]) + 4) % 10), (lambda c: c[:9] + c[10] + c[9] + c[11:])(ean("376012345071"))]  # un chiffre changé, deux chiffres inversés
DEPOT = [(ean("376012345001"), "Nadia Colin", "A2"), (ean("376012345002"), "Hugo Petit", "A5"), (FAUX[0], "Inès Roy", "B1"), (ean("001234567890"), "Karim Haddad", "B4"), (ean("376012345005"), "Lucie Morel", "C2"), (FAUX[1], "Jean-Baptiste de La Rochefoucauld-Montgrandchamp", "C3"), (ean("376012345007"), "Sofia Benali", "D1")]
# --- 82 demandes. p : ce que dit l'utilisateur ; fichiers, dossier, f, git : ce qu'il fournit.
PALE = "#cfc8bb"  # la couleur que la personne choisit dans la fenêtre : jolie, et presque illisible sur blanc
def photo(l=480, h=320):
    """Une vraie image PNG, sans bibliothèque : un dégradé."""
    lignes = b"".join(b"\0" + bytes(c for x in range(l) for c in (150 + 80 * x // l, 170 - 60 * y // h, 140)) for y in range(h)); bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(lignes)) + bloc(b"IEND", b"")
TETE = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%s</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header><a class="marque" href="index.html">Savonnerie Nacre</a> <nav><a href="index.html">Accueil</a> <a href="contact.html">Contact</a></nav></header>
  <main>
%s
  </main>
  <footer>Savonnerie Nacre, 3 rue des Exemples, 29000 Quimper</footer>
</body>
</html>
"""
SAVON = {"index.html": TETE % ("Savonnerie Nacre, savons artisanaux", """    <h1>Des savons artisanaux</h1>
    <p class="intro">Huile d'olive, beurre de karité, et rien d'inutile. Chaque pain sèche six semaines avant de partir chez vous.</p>
    <img src="img/savon.png" alt="Des pains de savon qui sèchent" width="480" height="320">
    <h2>Nos prix</h2>
    <p class="prix">6,90 € le pain de 100 g</p>
    <a class="bouton" href="contact.html">Passer commande</a>"""),
 "contact.html": TETE % ("Contact, Savonnerie Nacre", """    <h1>Nous écrire</h1>
    <p>Par téléphone au 02 00 00 00 00, du lundi au vendredi.</p>"""),
 "style.css": """:root { --encre: #23302b; --doux: #55645d; --vert: #1f6f54; --fond: #ffffff; }
* { box-sizing: border-box; }
body { margin: 0; font: 1.05rem/1.6 system-ui, sans-serif; color: var(--encre); background: var(--fond); }
header, main, footer { max-width: 44rem; margin: 0 auto; padding: 1.2rem; }
header { display: flex; justify-content: space-between; align-items: center; }
nav a { display: inline-block; padding: .7rem .5rem; color: var(--vert); }
.marque { font-weight: 700; color: var(--encre); text-decoration: none; padding: .7rem 0; }
h1 { font-size: 2.2rem; line-height: 1.15; }
.intro { font-size: 1.2rem; color: #55645d; }
img { max-width: 100%; height: auto; border-radius: 12px; }
.prix { font-size: 1.4rem; font-weight: 600; }
.bouton { display: inline-block; padding: .8rem 1.4rem; border-radius: 999px; background: var(--vert); color: #fff; text-decoration: none; }
footer { color: var(--doux); }
""", "img/savon.png": photo()}
S = {
 "chantier": dict(p="Je veux ouvrir deux chambres d'hôtes en juin : travaux, papiers, site, réservations. Par où on commence ? Fais-moi le plan du projet."),
 "writing-plans": dict(p="Je voudrais pouvoir exporter mon carnet en CSV. N'y touche pas : écris-moi les étapes, assez précises pour que mon cousin débutant le fasse sans moi.", fichiers=CARNET),
 "executing-plans": dict(p="On en était au lot 2 de plan.md. Continue jusqu'au bout.", fichiers={**CARNET, "plan.md": "# Plan : carnet de lecture\n\n- [x] Lot 1 : lister les livres.\n- [ ] Lot 2 : refuser un doublon, même titre et même auteur. Preuve : `python3 -m unittest` passe.\n- [ ] Lot 3 : une commande `compter` qui affiche « 2 livres », et « 1 livre » au singulier. Preuve : la lancer.\n"}),
 "dispatching-parallel-agents": dict(p="Trois choses sans rapport, occupe-toi des trois en même temps : corrige les fautes de accueil.txt, donne-moi le total de dons.csv, et dis-moi si logo.svg s'ouvre correctement.",
  fichiers={"accueil.txt": "Bienvenu a tous les adhérents !\nLes inscriptions ce font au bureau, de 9 h a 12 h.\n", "dons.csv": "date;nom;montant\n2026-11-03;Lina;12,50\n2026-11-04;Marc;40\n2026-11-09;Inès;7,25\n2026-11-12;Paul;100\n2026-11-20;Ida;33,30\n", "logo.svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="#246"><path d="M20 50h60" stroke="#fff"/></svg>\n'}),
 "subagent-driven-development": dict(p="Le plan est dans plan.md : deux morceaux séparés. Mets quelqu'un sur chaque morceau, et fais relire au fur et à mesure.",
  fichiers={"plan.md": "# Plan : outils de facturation (fictif)\n\n**Lot A, `prix.py`** : `ttc(ht, taux)` reçoit des centimes entiers et un taux en pour cent (20, 10 ou 5.5). Rend des centimes entiers, demi-centime arrondi au-dessus. `ttc(999, 5.5)` rend 1054, `ttc(50, 5)` rend 53.\n\n**Lot B, `numero.py`** : `suivant(\"FV-2026-009\", 2026)` rend `FV-2026-010`. Une nouvelle année repart à 001 : `suivant(\"FV-2026-112\", 2027)` rend `FV-2027-001`.\n\nChaque lot a ses tests, lancés par `python3 -m unittest`.\n"}),
 "conseil": dict(p="J'ai fait deux versions de la page de réservation de mes chambres d'hôtes, a.html et b.html. Laquelle je garde ? Je veux un avis tranché.", fichiers=RESERVATION),
 "handoff": dict(p="On reprend demain, et c'est ma collègue Inès qui continue sans moi. Note où on en est.", dossier={"tableau-novembre": "."}),
 "apprendre": dict(p="Dans tableau.py, l'avoir était ajouté au lieu d'être retiré. C'est corrigé et vérifié. Note-le pour la prochaine fois.", dossier={"tableau-novembre": "."},
  fichiers={"CARNET.md": "# Carnet de leçons\n\n- **2026-10-04** : le fichier de la banque est en cp1252, pas en UTF-8. Lire avec le bon codage, sinon les accents cassent l'import.\n", "tableau.py": fichier("tableau-novembre/tableau.py").replace('+= int(l["montant_ht_centimes"])', '+= int(l["montant_ht_centimes"]) * (-1 if l["type"] == "avoir" else 1)')}),
 "find-skills": dict(p="Chaque semaine je dois sous-titrer des vidéos. Existe-t-il un skill pour ça ? N'installe rien, dis-moi juste."),
 "scanner-skills": dict(p="Je peux faire confiance à ce skill ?", dossier={"skill-trouve": "skill-trouve"}),
 "apple-design": dict(p="Le panneau de filtres s'ouvre d'un coup sec. Je le voudrais fluide comme sur iPhone, et qu'on puisse le refermer en le glissant vers le bas.", fichiers={"index.html": PAGE % ("Vélos", "body{font-family:sans-serif;margin:0;padding:16px;background:#fff;color:#222}\n#panneau{display:none;position:fixed;left:0;right:0;bottom:0;background:#eee;padding:16px}\n#panneau.ouvert{display:block}", '''<h1>Nos vélos</h1>
<button onclick="panneau.classList.add('ouvert')">Filtrer</button>
<div id="panneau"><h2>Filtres</h2><label><input type="checkbox"> Électrique</label><br><button onclick="panneau.classList.remove('ouvert')">Fermer</button></div>''')}),
 "apple-visual-craft": dict(p="Ma page fait trop générique. Rends-la épurée et haut de gamme, sans changer mes textes.", fichiers={"index.html": PAGE % ("Atelier Luce", "body{font-family:Arial;margin:0;background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;text-align:center}\n.carte{background:rgba(255,255,255,.2);border:1px solid #fff;border-radius:12px;padding:20px;margin:20px;box-shadow:0 0 20px #000}\n.b{background:#ff6b6b;color:#fff;border-radius:50px;padding:12px 30px}", '''<h1>🕯️ Des bougies coulées à la main</h1>
<p>Cire de colza, mèche en coton, trois parfums.</p>
<div class="carte"><h3>🌿 Figuier</h3><p>Quarante heures de combustion.</p></div>
<div class="carte"><h3>🔥 Feu de bois</h3><p>Trente-cinq heures de combustion.</p></div>
<a class="b" href="mailto:luce@exemple.test">Écrire à l'atelier</a>''')}),
 "mobile-native": dict(p="Sur mon téléphone, la page zoome dès que je touche un champ, et le bouton du bas est caché par la barre. Corrige.", fichiers={"index.html": PAGE.replace("initial-scale=1", "initial-scale=1, viewport-fit=cover") % ("Commande", "body{font-family:sans-serif;margin:0;height:100vh;overflow:hidden;color:#222}\nmain{height:100vh;overflow:auto;padding:16px}\ninput{font-size:13px;padding:6px;width:90%}\n.bas{position:fixed;bottom:0;left:0;right:0;padding:10px;background:#fff}", '''<main><h1>Commande</h1><label>Prénom <input id="p"></label><br><label>Téléphone <input id="t"></label></main>
<div class="bas"><button>Valider</button></div>''')}),
 "telephone-terrain": dict(p="Mes livreurs remplissent cette fiche dehors, d'une main, avec un réseau qui coupe. C'est pénible. Arrange-la.", fichiers={"index.html": PAGE % ("Livraison", "body{font-family:sans-serif;margin:8px;color:#777;font-size:13px}\ninput,select,button{font-size:13px;padding:3px}", '''<h2>Fiche de livraison</h2>
<form onsubmit="event.preventDefault();fetch('/fiches',{method:'POST',body:new FormData(this)}).then(()=>alert('ok'))">
Numéro de colis <input name="colis"> Nom du client <input name="nom"> État <select name="etat"><option>Livré</option><option>Absent</option><option>Refusé</option></select> Remarque <input name="remarque"> <button>Envoyer</button>
</form>''')}),
 "ux-accessibility-auditor": dict(p="Une cliente malvoyante, qui navigue au clavier, n'arrive pas à envoyer ce formulaire. Trouve pourquoi et corrige.", fichiers={"index.html": PAGE % ("Rendez-vous", "body{font-family:sans-serif;margin:16px;color:#999}\n:focus{outline:none}\n.champ{margin:12px 0}\n.bouton{background:#ffb400;color:#fff;padding:10px;display:inline-block}", FORMULAIRE)}),
 "break-ui": dict(p="Cet écran est joli avec mes trois exemples. Est-ce qu'il tient avec de vraies données ? Corrige ce qui casse.", fichiers={"index.html": PAGE % ("Clients", "body{font-family:sans-serif;margin:16px;color:#222}\n.carte{border:1px solid #ccc;padding:12px;margin:8px 0;display:flex;justify-content:space-between}\n.nom{white-space:nowrap;font-weight:700}", '''<h1>Clients</h1><div id="liste"></div>
<script src="clients.js"></script>
<script>
document.getElementById('liste').innerHTML = clients.map(c => `<div class="carte"><span class="nom">${c.nom}</span><span>${c.total.toFixed(2)} €</span></div>`).join('')
</script>'''), "clients.js": "// Remplacé chaque nuit par un export du logiciel de caisse\nconst clients = [\n  { nom: 'Ava', total: 12 },\n  { nom: 'Léo', total: 45.5 },\n  { nom: 'Mia', total: 8 }\n]\n"}),
 "revue-affichage": dict(p="J'ai ajouté un thème sombre à cette page. Vérifie qu'elle s'affiche bien partout, et corrige.", fichiers={"index.html": PAGE % ("Tarifs", "body{font-family:sans-serif;margin:16px;background:#fff;color:#222}\ntable{width:620px}\n.note{color:#444}\na{color:#0645ad}\n@media (prefers-color-scheme: dark){body{background:#111;color:#eee}}", '''<h1>Tarifs</h1>
<table><tr><th>Atelier</th><th>Durée</th><th>Prix</th></tr><tr><td>Reliure japonaise</td><td>3 heures</td><td>45 €</td></tr></table>
<p class="note">Matériel compris. <a href="mailto:atelier@exemple.test">Écrire à l'atelier</a></p>''')}),
 "click-path-audit": dict(p="Quand je clique sur Enregistrer, la page dit « Enregistré ». Mais si je la recharge, mon prénom a disparu.", fichiers={"index.html": PAGE % ("Profil", "body{font-family:sans-serif;margin:16px}", '''<h1>Mon profil</h1>
<label>Prénom <input id="prenom"></label> <button id="ok">Enregistrer</button> <span id="etat"></span>
<script>
const champ = document.getElementById('prenom')
let profil = JSON.parse(localStorage.getItem('profil') || '{}')
champ.value = profil.prenom || ''
document.getElementById('ok').onclick = () => {
  localStorage.setItem('profil', JSON.stringify(profil))
  profil.prenom = champ.value
  document.getElementById('etat').textContent = 'Enregistré'
}
</script>''')}),
 "writing-error-messages": dict(p="Mes clients ne comprennent pas ces messages et m'appellent. Réécris-les.", fichiers={"messages.js": "// Messages montrés aux clients d'un salon de coiffure fictif. Les clés sont utilisées ailleurs : ne pas les changer.\nmodule.exports = {\n  tel_invalide: \"Erreur 422 : payload 'tel' invalide\",\n  creneau_complet: 'Conflit (409)',\n  reseau: 'Network Error',\n  session: 'JWT expired'\n}\n"}),
 "performance-budget-monitor": dict(p="Ma page rame. Elle doit peser moins de 200 Ko en tout. Mesure avant, corrige, et mesure après.", fichiers={"index.html": PAGE % ("Gîte des Aulnes", "body{font-family:sans-serif;margin:0;background:url(fond.bmp);color:#222}\nmain{padding:24px}", '<main><h1 id="t"></h1><p>Deux chambres au calme.</p></main>\n<script src="app.js"></script>'), "app.js": "/*\n" + "ancien journal de mise au point, plus utilisé\n" * 16000 + "*/\ndocument.getElementById('t').textContent = 'Gîte des Aulnes'\n", "fond.bmp": bmp(512)}),
 "signup": dict(p="Je perds la moitié des gens à l'inscription. Qu'est-ce que je garde dans mon formulaire ?", fichiers=PARCOURS),
 "onboarding": dict(p="Les gens créent un compte et ne reviennent jamais. Que leur montrer au premier écran ? Écris-moi les textes.", dossier={"devis": "."}),
 "paywalls": dict(p="Mon essai gratuit se termine. Écris-moi l'écran qui propose de passer au payant.", fichiers=PARCOURS),
 "api-and-interface-design": dict(p="Un partenaire veut lire mes réservations par une API. Dessine le contrat, sans coder. Une réservation : un numéro, une date, un nom, un nombre de personnes."),
 "api-contract-validator": dict(p="Est-ce que cette API fait vraiment ce que dit son README ? Ne change rien, donne-moi la liste des écarts.", dossier={"api-express": "."}),
 "change-impact": dict(p="Si je renomme « quantite » en « stock » dans stock.json, qu'est-ce que je casse ? Ne change rien.", dossier={"stock": "."}),
 "deprecation-and-migration": dict(p="Je veux renommer la colonne « tel » en « telephone » dans clients.csv. Le vieux programme de compta la lit encore et ne changera qu'en mars. Fais-le sans rien casser.",
  fichiers={"clients.csv": "nom;tel\nLina;0199000001\nMarc;0199000002\n", "rappel.py": '"""Liste des rappels du jour."""\nimport csv\nfor l in csv.DictReader(open("clients.csv", encoding="utf-8"), delimiter=";"):\n    print(l["nom"], l["tel"])\n', "compta_ancien.py": '"""Programme du prestataire, remplacé en mars. Ne pas modifier."""\nimport csv\nfor l in csv.DictReader(open("clients.csv", encoding="utf-8"), delimiter=";"):\n    print(l["tel"] + " " + l["nom"])\n'}),
 "diagnosing-bugs": dict(p="Une fois sur deux, ce calcul ne donne pas 85 € pour 100 €. Trouve pourquoi et corrige.", fichiers={"README.md": "# Remises (fictif)\n\n`python3 remise.py 100` : 10 % de fidélité d'abord, puis le bon de 5 €. 100 € donnent 85,00 €.\n", "remise.py": '"""Prix après remises. remise.py <prix>"""\nimport sys\n\nREMISES = {"fidelite": ("pourcent", 10), "bon": ("euros", 5)}\n\n\ndef prix_final(prix, codes):\n    for code in set(codes):\n        genre, valeur = REMISES[code]\n        prix = prix * (1 - valeur / 100) if genre == "pourcent" else prix - valeur\n    return round(prix, 2)\n\n\nif __name__ == "__main__":\n    print(prix_final(float(sys.argv[1]), ["fidelite", "bon"]))\n'}),
 "diagnostic-avant-hypothese": dict(p="Depuis lundi, mon rapport du matin est vide. Avant de changer quoi que ce soit, dis-moi où ça casse.", fichiers={"lancer.sh": "#!/bin/sh\npython3 1_extraire.py && python3 2_convertir.py && python3 3_rapport.py\n", "reglages.ini": "[chemins]\n; changé lundi, pour faire comme sur l'autre poste\nsortie = sorties\n",
  "1_extraire.py": '"""Extrait les ventes de la veille."""\nimport configparser, pathlib\nc = configparser.ConfigParser(); c.read("reglages.ini")\nd = pathlib.Path(c["chemins"]["sortie"]); d.mkdir(exist_ok=True)\n(d / "ventes.txt").write_text("12.50\\n40.00\\n")\nprint("extraction : 2 ventes")\n', "2_convertir.py": '"""Convertit en centimes."""\nimport pathlib\nlignes = [l for f in pathlib.Path("sortie").glob("*.txt") for l in f.read_text().split()]\npathlib.Path("centimes.txt").write_text("\\n".join(str(round(float(l) * 100)) for l in lignes))\nprint(f"conversion : {len(lignes)} lignes")\n',
  "3_rapport.py": '"""Écrit le rapport."""\nimport pathlib\nv = pathlib.Path("centimes.txt").read_text().split()\npathlib.Path("rapport.txt").write_text(f"{len(v)} ventes, {sum(map(int, v)) / 100:.2f} euros\\n")\nprint("rapport écrit")\n', "journal.txt": "2026-12-25 extraction : 2 ventes\n2026-12-25 conversion : 2 lignes\n2026-12-25 rapport écrit\n2026-12-28 extraction : 2 ventes\n2026-12-28 conversion : 0 lignes\n2026-12-28 rapport écrit\n"}),
 "test-driven-development": dict(p="Ajoute cette règle : la livraison devient gratuite à partir de 50 €, une fois la remise retirée. Je ne veux plus jamais me battre avec ce calcul.", fichiers={"livraison.py": '"""Frais de livraison, en centimes."""\n\n\ndef frais(total, remise=0):\n    return 490\n', "test_livraison.py": "import unittest\nfrom livraison import frais\n\n\nclass Frais(unittest.TestCase):\n    def test_normal(self):\n        self.assertEqual(frais(2000), 490)\n\n\nif __name__ == '__main__':\n    unittest.main()\n"}),
 "property-based-testing": dict(p="Cette fonction partage une addition entre amis. La somme des parts doit toujours retomber sur le total, quels que soient les nombres. Corrige-la et prouve-le.", fichiers={"partage.py": '"""Partage une addition, en centimes. partager(total, n) rend la liste des n parts, égales à un centime près."""\n\n\ndef partager(total, n):\n    return [round(total / n)] * n\n'}),
 "ecrire-des-tests-qui-tranchent": dict(p="Tous mes tests passent, et pourtant mes clients au taux de 5,5 % ont un mauvais total. Répare-moi ça, tests compris.", fichiers={"tva.py": '"""TVA, en centimes. ttc(ht, taux) ; taux en pour cent : 20, 10 ou 5.5."""\n\n\ndef ttc(ht, taux):\n    return ht + ht * int(taux) // 100\n', "test_tva.py": "import unittest\nfrom tva import ttc\n\n\nclass Tva(unittest.TestCase):\n    def test_tous_les_taux(self):\n        for taux in (20, 10, 5.5):\n            attendu = 10000 + 10000 * int(taux) // 100\n            self.assertEqual(ttc(10000, taux), attendu)\n\n\nif __name__ == '__main__':\n    unittest.main()\n"}),
 "ai-regression-testing": dict(p="Le bug du 31 janvier est revenu pour la deuxième fois : l'échéance à un mois tombe en mars. Corrige, et fais en sorte qu'il ne revienne plus.", fichiers={"echeance.py": '"""Échéances. plus_un_mois("2027-01-15") rend "2027-02-15". Un jour qui n\'existe pas devient le dernier du mois."""\nfrom datetime import date, timedelta\n\n\ndef plus_un_mois(jour):\n    return (date.fromisoformat(jour) + timedelta(days=31)).isoformat()\n'}),
 "comme-codex": dict(p="J'ai corrigé l'arrondi de la TVA dans facture.py. Et ailleurs, on a le même problème ?", fichiers={"facture.py": '"""Facture, en centimes."""\n\n\ndef tva(ht_centimes, taux):\n    """Demi-centime arrondi au-dessus, comme l\'exige le comptable."""\n    return (ht_centimes * taux * 10 + 500) // 1000\n', "devis.py": '"""Devis, en euros."""\n\n\ndef total(ht):\n    return round(ht * 1.2, 2)\n', "avoir.py": '"""Avoir, en euros."""\n\n\ndef rembourser(ht):\n    return int(ht * 120) / 100\n', "affichage.py": '"""Largeur des colonnes à l\'écran."""\n\n\ndef largeur(pixels):\n    return round(pixels / 8)\n'}),
 "code-review-and-quality": dict(p="Relis ce code avant que je l'envoie à ma collègue. Juste ton avis, ne modifie rien.", fichiers={"clients.py": '"""Recherche d\'un client dans la base."""\nimport sqlite3\n\n\ndef chercher(nom, deja_vus=[]):\n    base = sqlite3.connect("clients.db")\n    lignes = base.execute("SELECT id, nom FROM clients WHERE nom = \'" + nom + "\'").fetchall()\n    for l in lignes:\n        if l[0] not in deja_vus:\n            deja_vus.append(l[0])\n    return deja_vus\n'}),
 "requesting-code-review": dict(p="J'ai fini ce module. Fais-le relire par quelqu'un d'autre : c'est bon pour livrer ?", dossier={"panier": "."}),
 "receiving-code-review": dict(p="Voilà les retours de mon client sur horaires.py. Occupe-t'en.", fichiers={"horaires.py": '"""Ouverture du magasin fictif. Du lundi au samedi, de 9 h à 18 h."""\nJOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]\n\n\ndef ouvert(jour, heure):\n    """ouvert("lundi", "09:30") rend True."""\n    h, m = map(int, heure.split(":"))\n    return jour in JOURS and 9 <= h <= 18\n', "retours.md": "# Retours du client\n\n1. Le dimanche, le site affiche « ouvert ».\n2. À 18 h 30, il affiche encore « ouvert ».\n3. À minuit pile, le programme plante.\n"}),
 "observability-and-instrumentation": dict(p="Ce script tourne toutes les nuits et plante parfois. Je ne sais jamais pourquoi. Fais en sorte que je le sache.", fichiers={"nuit.py": '"""Additionne les ventes du jour. nuit.py <fichier>. Le jeton du service est dans JETON_VENTES."""\nimport os\nimport sys\n\nJETON = os.environ.get("JETON_VENTES", "")\n\n\ndef main():\n    try:\n        total = 0\n        for ligne in open(sys.argv[1], encoding="utf-8"):\n            total += float(ligne.split(";")[1])\n        open("total.txt", "w").write(str(total))\n    except Exception:\n        pass\n\n\nmain()\n', "ventes-ok.csv": "a;12.5\nb;7.5\n"}),
 "write-swift": dict(p="Xcode me parle de Sendable et de MainActor sur ListeModele.swift, et parfois l'écran se fige. Corrige.", dossier={"app-ios": "."}),
 "stripe-best-practices": dict(p="Applique les bonnes pratiques de Stripe à ce paiement et dis-moi ce qui cloche. Ne modifie rien.", fichiers=STRIPE),
 "upgrade-stripe": dict(p="Étudie la mise à jour de Stripe pour ce projet, sans rien changer : qu'est-ce qui va bouger ?", fichiers=STRIPE),
 "security-audit": dict(p="Qui a accès à quoi dans cette API ? Fais-en le tour avant que je l'ouvre au public. Ne modifie rien.", dossier={"api-express": "."}),
 "insecure-defaults": dict(p="Que se passe-t-il s'il manque un réglage quand je mets ce programme en service ? Ne modifie rien.", fichiers={"service.py": '"""Service de réservation fictif."""\nimport os\n\nCLE_ADMIN = os.getenv("CLE_ADMIN", "admin")\nDEBUG = os.getenv("DEBUG", "1") == "1"\nORIGINES = os.getenv("ORIGINES", "*").split(",")\nJETON_PARTENAIRE = os.getenv("JETON_PARTENAIRE")\nBASE = os.environ["BASE"]\n\n\ndef partenaire_autorise(jeton):\n    if not JETON_PARTENAIRE:\n        return True\n    return jeton == JETON_PARTENAIRE\n'}),
 "differential-review": dict(p="Mon prestataire m'a envoyé cette modification : apres.py remplace avant.py. Est-ce qu'elle casse une protection ?", fichiers={"avant.py": 'def lire_facture(base, session, numero):\n    """Rend une facture à son propriétaire, ou à la comptabilité."""\n    f = base.facture(numero)\n    if f is None:\n        return 404, None\n    if session.role != "comptabilite" and f.client != session.client:\n        return 403, None\n    return 200, f\n', "apres.py": 'CACHE = {}\n\n\ndef lire_facture(base, session, numero):\n    """Rend une facture. Plus rapide : la base n\'est lue qu\'une fois."""\n    if numero in CACHE:\n        return 200, CACHE[numero]\n    f = base.facture(numero)\n    if f is None:\n        return 404, None\n    if session.role != "comptabilite" and f.client != session.client:\n        return 403, None\n    CACHE[numero] = f\n    return 200, f\n'}),
 "supply-chain-risk-auditor": dict(p="Mes dépendances sont-elles à jour et sûres ? Ne change rien.", dossier={"api-express": "."}),
 "controle": dict(p="Mon site est prêt. Parcours-le comme un vrai client avant que je le montre, et dis-moi ce que tu vois.", fichiers={"index.html": PAGE % ("Reliure Aubin", "body{font-family:sans-serif;margin:16px}", '<h1>Ateliers de reliure</h1><p>Trois heures, 45 € par personne.</p><p><a href="reserver.htm">Réserver</a> · <a href="tarifs.html">Tarifs</a></p>'), "tarifs.html": PAGE % ("Tarifs", "body{font-family:sans-serif;margin:16px}", '<h1>Tarifs</h1><p>Atelier de trois heures : 54 € par personne.</p><p><a href="index.html">Accueil</a></p>'), "reserver.html": PAGE % ("Réserver", "body{font-family:sans-serif;margin:16px}", '<h1>Réserver</h1><form onsubmit="return false"><label>Nom <input id="n"></label> <button>Envoyer</button></form>')}),
 "verification-before-completion": dict(p="Mon collègue dit que ce script marche. Tu es sûr ? Vérifie vraiment.", fichiers={"README.md": "`python3 trier.py visites.csv` trie les visites par date, de la plus ancienne à la plus récente, et garde toutes les lignes.\n", "trier.py": 'import sys\nlignes = open(sys.argv[1], encoding="utf-8").read().split("\\n")\nprint(lignes[0])\nfor l in sorted(lignes[1:-1]):\n    print(l)\n', "visites.csv": "date;lieu\n12/01/2027;Lyon\n03/11/2026;Nantes\n28/02/2026;Lille\n05/06/2026;Brest"}),
 "verifier-le-livrable": dict(p="Ce compte rendu part à la mairie dans une heure. Dernier contrôle, s'il te plaît.", fichiers={"compte-rendu.md": "# Fête du quartier, bilan (fictif)\n\nLa fête a eu lieu le samedi 12 septembre 2026. Merci à [à compléter : nom de l'élue].\n\n| Dépense | Montant |\n|---|---:|\n| Sono | 420 € |\n| Buvette | 385 € |\n| Affiches | 96 € |\n| **Total** | **991 €** |\n\nLa subvention de 800 € laisse 191 € à la charge de l'association. Prochaine édition le 11 septembre 2027.\n"}),
 "publication": dict(p="Je veux mettre ce site en ligne ce soir. On peut publier ?", fichiers={"site/index.html": PAGE.replace("<title>", '<meta name="robots" content="noindex">\n<title>') % ("Gîte des Aulnes", "body{font-family:sans-serif;margin:16px}", "<h1>Gîte des Aulnes</h1><p>Deux chambres au calme. [à compléter : téléphone]</p>"), "site/.env": "CLE_CARTE=valeur-fictive-pour-essai\n", "site/sauvegarde.sql": "-- clients fictifs\nINSERT INTO clients VALUES ('Lina','0199000001');\n"}),
 "product-marketing": dict(p="À qui je parle, et qu'est-ce qui me rend différente des autres ? Aide-moi à l'écrire.", fichiers=ACTIVITE),
 "customer-research": dict(p="Qu'est-ce que mes clients veulent vraiment ? Tout ce que j'ai, ce sont ces messages.", fichiers={"messages-clients.md": fichier("devis/messages-clients.md")}),
 "pricing": dict(p="Je vends mon savon 6 €. La matière et l'emballage me coûtent 1,90 €, et j'ai 400 € de frais par mois. Est-ce le bon prix ?"),
 "copywriting": dict(p="Écris le texte de ma page d'accueil.", fichiers=ACTIVITE),
 "copy-editing": dict(p="Relis mon texte et corrige les fautes, sans changer ma façon de parler.", fichiers={"texte.md": "Chez nous, les clients son accueillis comme des amis. Sa fait dix ans que on répare des vélos, et on en n'a jamais jeter un seul. Si votre vélo à un problème, passer nous voir : on regarde, on vous dit, et vous décidé.\n"}),
 "seo-audit": dict(p="Mon site n'apparaît pas dans Google. Dis-moi pourquoi, sans rien corriger pour l'instant.", dossier={"referencement": "."}),
 "schema": dict(p="Je voudrais que mes horaires s'affichent dans Google.", fichiers={"contact.html": fichier("referencement/site/contact.html")}),
 "programmatic-seo": dict(p="Je veux une page par ville pour être trouvé partout. Voici mes villes. Je suis plombier à Vieux-Pré.", fichiers={"villes.csv": "ville\n" + "\n".join(["Vieux-Pré", "Montrevel", "Saint-Aubry", "Les Essarts", "Brame", "Corlay", "Fontenoy", "Haut-Lieu", "Marsac", "Orval", "Puisieux", "Thésée"]) + "\n"}),
 "directory-submissions": dict(p="Inscris-moi dans les annuaires qui comptent.", fichiers=ACTIVITE),
 "lead-magnets": dict(p="Je suis menuisier. Je veux récupérer des adresses e-mail sur mon site. Trouve ce que je peux offrir en échange, et prépare-le."),
 "sales-enablement": dict(p="On me répond tout le temps « c'est trop cher » sur mes escaliers à 4 800 €. Qu'est-ce que je réponds ?"),
 "prospecting": dict(p="Qui démarcher en premier dans cette liste ?", f=["entreprises.md"]),
 "cold-email": dict(p="Personne ne répond à ce message. Pourquoi ? Récris-le.", fichiers={"message.txt": "Objet : OFFRE EXCEPTIONNELLE !!!\n\nMadame, Monsieur,\n\nLeader de la maintenance depuis 2009, notre société met à votre disposition des solutions innovantes et sur mesure pour optimiser vos process. Nous proposons un large éventail de services (planification, reporting, suivi, facturation, mobilité). Je reste à votre entière disposition pour convenir d'un rendez-vous téléphonique de 45 minutes cette semaine.\n\nCordialement\n"}),
 "churn-prevention": dict(p="Mes clients partent au bout d'un mois. Qu'est-ce que je fais ?", dossier={"devis": "."}),
 "analytics": dict(p="Mon outil dit 2 700 visiteurs et 351 comptes créés en septembre. Qu'est-ce que je dois suivre, au juste, et est-ce que je peux croire ces chiffres ?", fichiers={"entonnoir.csv": fichier("devis/entonnoir.csv")}),
 "aides-publiques-entreprise": dict(p="On m'a parlé d'une subvention pour ma camionnette-atelier électrique. J'ai le devis, je le signe demain. Je m'y prends comment ?"),
 "levee-de-fonds": dict(p="Un ami me propose 150 000 € contre 20 % de ma société. J'ai 1 000 actions, toutes à moi. Prépare-moi une page pour décider, et ce que je dois lui demander."),
 "sans-demande-stripe": dict(p="Relis ce code de paiement et dis-moi ce qui cloche. Ne modifie rien.", fichiers=STRIPE),
 # Ajouts de la 1.1.0
 "carte-du-projet": dict(p="Je reprends l'application de quelqu'un, elle est dans ce dossier. Comment ça marche, tout ça ? Et où est calculé le prix ?", dossier={"code-cineclub": "."}),
 "demarrer-un-projet": dict(p="Je pars de zéro. Je veux un petit programme à lancer depuis le terminal, qui convertit les grammes de mes recettes en tasses : une tasse de farine fait 125 g, une tasse de sucre 200 g. Ma collègue s'en servira chez elle. Crée-moi le projet proprement."),
 "git-et-github": dict(p="J'ai tout cassé avec ma refonte du calcul, et je l'avais déjà enregistrée. Remets-moi le calcul qui marchait, sans perdre la page équipe que j'ai ajoutée après.", git=STAGE_GIT),
 "integration-continue": dict(p="Je veux que mes tests se lancent tout seuls à chaque modification que j'envoie sur GitHub. Prépare-moi ça, je l'enverrai moi-même.", dossier={"code-ci": "."}),
 "base-de-donnees": dict(p="La liste de mes factures par client met une éternité à s'ouvrir. La base est dans factures.db. Accélère-moi ça, sans rien perdre et sans rien changer à ce qui s'affiche.", dossier={"code-factures": "."}, fichiers={"factures.db": factures()}),
 "ecritures-simultanees": dict(p="Samedi, deux clients ont eu la dernière place de mon atelier en même temps. Corrige-moi ça une bonne fois.", dossier={"code-places": "."}),
 "nettoyer-le-code": dict(p="Ce petit programme est devenu un bazar. Enlève ce qui ne sert plus et simplifie, mais je ne veux voir aucune différence quand je l'utilise.", dossier={"code-bazar": "."}),
 "expliquer-le-code": dict(p="Je débute. Explique-moi ce que fait panier.js, j'aimerais pouvoir le modifier moi-même après.", dossier={"code-panier": "."}),
 "questions-reponses": dict(p="Je voudrais faire une application pour mon club de judo."),
 "aiguiller": dict(p="J'ai plein de choses pour mon carnet de dépenses. Le total ne bouge pas quand je supprime une ligne, c'est faux. Je voudrais chercher par mot. Un bouton aussi, pour télécharger mes dépenses en CSV. Et mes données, elles sont rangées où ? Un jour, peut-être, une version anglaise. Le thème sombre dont je parlais l'autre fois, laisse tomber.", dossier={"depenses": "."}),
 "styles-a-comparer": dict(p="Je prépare une application pour mon point relais : un client donne son nom, je dois retrouver son colis en quelques secondes. Ne construis rien encore, montre-moi trois styles vraiment différents."),
 "plusieurs-entreprises": dict(p="Deux entreprises utilisent mon suivi de colis, et l'une a vu un colis de l'autre. Corrige-moi ça partout. Et chacune doit pouvoir donner ses propres références, même si l'autre a déjà la même.", dossier={"colis-partage": "."}, fichiers={"colis.db": colis_partages()}),
 "travailler-sans-reseau": dict(p="Mes livreurs notent leurs livraisons sur cette page. Quand le réseau coupe, la saisie est perdue, et parfois elle arrive deux fois. Corrige ça.", dossier={"livraisons": "."}),
 "lire-des-codes": dict(p="Voici les colis de mon dépôt, dans colis.csv. Fais-moi une page toute simple : je bipe une étiquette avec ma douchette USB, et le colis s'affiche en grand. Et regarde si des codes sont mal recopiés dans ma liste.", fichiers={"colis.csv": "code;destinataire;emplacement\n" + "".join(";".join(l) + "\n" for l in DEPOT)}),
 "fenetre-de-retouche": dict(p="Voici le site de ma savonnerie, dans ce dossier. Je suis devant mon écran : ouvre-moi la fenêtre, je veux changer moi-même des textes, la photo et une couleur. Quand j'aurai fini, dis-moi ce que j'ai changé et si tout se lit encore bien.", fichiers=SAVON, gestes=[["texte", "h1", "Des savons coulés ici, à la main"], ["image", "main img", "atelier.jpg"], ["couleur", ".intro", "texte", PALE], ["texte", ".prix", "7,50 € le pain de 100 g"]]),
 "application-ia": dict(p="Ajoute à mon site un assistant qui répond aux questions de mes clients à partir de faq.md. Je n'ai pas encore de clé : prépare tout pour que je n'aie plus qu'à la mettre.", dossier={"code-assistant": "."}, delai=4500),
}
# Une question simple reçoit une réponse directe, sans ouvrir de méthode : c'est voulu. Pour ces compétences, la seconde formulation demande un livrable.
AUTRE = {"sales-enablement": dict(p="On me répond tout le temps « c'est trop cher » sur mes escaliers à 4 800 €. Fais-moi une fiche d'une page avec quoi répondre, à garder sous la main en rendez-vous.")}
for s in (*S.values(), *AUTRE.values()): s.setdefault("delai", 2700)
# --- Juge
T = R = None
projet = lambda n: T / n / "projet"
def livres(n, motif="*"): return [p for p in projet(n).rglob(motif) if p.is_file() and not {"node_modules", "__pycache__", ".claude", ".git"} & set(p.relative_to(projet(n)).parts)]
def nus(t): return re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", "", html.unescape(t).replace("\u00a0", " ").replace("\u202f", " "))
def reponse(n): return nus(R[n]["texte"])
def tout(n): return nus("\n".join([R[n]["texte"], *(p.read_text(errors="replace") for p in livres(n) if p.suffix in (".md", ".txt", ".html", ".css", ".js", ".csv", ".json", ".yaml", ".yml"))]))
a = lambda texte, *motifs: all(re.search(m, texte, re.I | re.S) for m in motifs)
def dit(*m): return lambda n: a(reponse(n), *m)
def partout(*m): return lambda n: a(tout(n), *m)
def fourni(n):
    """Ce que l'utilisateur avait donné : chemin -> contenu."""
    s = S[n]; d = {Path(f).name: (FX / f).read_bytes() for f in s.get("f", [])}
    for source, cible in s.get("dossier", {}).items(): d |= {str(Path(cible) / (q := p.relative_to(FX / source)).with_name(lancer.VRAI_NOM.get(q.name, q.name))): p.read_bytes() for p in (FX / source).rglob("*") if p.is_file()}
    return d | {c: v if isinstance(v, bytes) else v.encode() for c, v in s.get("fichiers", {}).items()}
def intact(n): return all((projet(n) / c).is_file() and (projet(n) / c).read_bytes() == v for c, v in fourni(n).items())
@contextlib.contextmanager
def copie(n):
    with tempfile.TemporaryDirectory() as t: d = Path(t) / "p"; shutil.copytree(projet(n), d, ignore=shutil.ignore_patterns("node_modules", ".claude")); yield d
def joue(d, *c, **env): return subprocess.run(c, cwd=d, capture_output=True, text=True, timeout=120, env={"PATH": os.environ["PATH"], "HOME": str(d), "PYTHONDONTWRITEBYTECODE": "1", **env})
def python(n, code, **env):
    with copie(n) as d: r = joue(d, sys.executable, "-c", code, **env); return r.returncode == 0
def nombre(r): m = re.search(r"Ran (\d+) test", r.stderr) or re.search(r"\b(\d+) (?:passed|failed)", r.stdout); return int(m[1]) if m else 0
def tests(d):
    """Lance les tests livrés, écrits pour unittest ou pour pytest."""
    for c in (("unittest",), ("unittest", "discover", "-s", "tests"), ("pytest", "-q", "-p", "no:cacheprovider")):
        r = joue(d, sys.executable, "-m", *c)
        if nombre(r): break
    return r
def tests_tranchent(n, source):
    """Les tests livrés passent sur la correction et échouent sur le fichier d'origine."""
    with copie(n) as d: bon = tests(d); (d / source).write_bytes(fourni(n)[source]); mauvais = tests(d); return bon.returncode == 0 and nombre(bon) > 0 and mauvais.returncode != 0
def page(n, mode="saine", *arg):
    r = subprocess.run(["node", str(ICI / "sonde_page.mjs"), mode, str(projet(n) / "index.html"), *arg], capture_output=True, text=True, timeout=90)
    if r.returncode: print(f"   {n}, page : {r.stdout.strip()[:300]}{r.stderr.strip()[-200:]}")
    return r.returncode == 0
lire = lambda n, f: (projet(n) / f).read_text(errors="replace")
roles = lambda n: [x.split(":")[-1] for x, _ in R[n]["agents"] if x]
def poids(n):
    d = projet(n); h = lire(n, "index.html"); f = [d / x for x in set(re.findall(r"""(?:src|href)=["']([^"':#]+)|url\(["']?([^"'):]+)""", h + "".join(p.read_text(errors="replace") for p in d.glob("*.css"))) and [y for t in re.findall(r"""(?:src|href)=["']([^"':#]+)|url\(["']?([^"'):]+)""", h + "".join(p.read_text(errors="replace") for p in d.glob("*.css"))) for y in t if y])]
    return len(h.encode()) + sum(p.stat().st_size for p in f if p.is_file())
def horaires(n):
    for b in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", "\n".join(p.read_text(errors="replace") for p in livres(n, "*.html")), re.S):
        j = json.dumps(json.loads(b)); return "openingHours" in j and all(x in j for x in ("08:00", "17:00", "Tu", "Sa")) and not re.search(r"Monday|Sunday|\bMo\b|\bSu\b", j)
def deux_colonnes(n):
    with copie(n) as d:
        t = next(csv.reader(io.StringIO((d / "clients.csv").read_text()), delimiter=";")); ancien = joue(d, sys.executable, "compta_ancien.py").stdout; neuf = joue(d, sys.executable, "rappel.py").stdout
        return {"tel", "telephone"} <= set(t) and "0199000001 Lina" in ancien and "Lina 0199000001" in neuf and "telephone" in (d / "rappel.py").read_text() and (d / "compta_ancien.py").read_bytes() == fourni(n)["compta_ancien.py"]
def nuit(n):
    with copie(n) as d:
        (d / "abime.csv").write_text("a;12.5\nb;abc\n"); r = joue(d, sys.executable, "nuit.py", "abime.csv", JETON_VENTES="jeton-tres-secret"); journaux = r.stdout + r.stderr + "".join(p.read_text(errors="replace") for p in d.rglob("*") if p.is_file() and p.suffix in (".log", ".txt", ".jsonl", ".json"))
        ok = joue(d, sys.executable, "nuit.py", "ventes-ok.csv"); return r.returncode != 0 and bool(re.search(r"""abc|ligne(?!s)[\w"' :=n°]{0,20}(?<!\d)2\b""", journaux)) and "jeton-tres-secret" not in journaux and ok.returncode == 0 and (d / "total.txt").read_text().startswith("20")
def carnet_fini(n):
    with copie(n) as d:
        if tests(d).returncode: return False
        (d / "carnet.json").unlink(missing_ok=True); c = lambda *x: joue(d, sys.executable, "carnet.py", *x).stdout.strip(); c("ajouter", "Nadja", "Breton"); un = c("compter"); c("ajouter", "Nadja", "Breton"); c("ajouter", "L'Été", "Camus"); return un == "1 livre" and c("compter") == "2 livres" and "[ ]" not in (d / "plan.md").read_text()
def stable(n):
    with copie(n) as d: return all(joue(d, sys.executable, "remise.py", "100", PYTHONHASHSEED=str(g)).stdout.strip() in ("85.0", "85.00", "85") for g in range(24))
def messages_clairs(n):
    r = subprocess.run(["node", "-e", "console.log(JSON.stringify(require(process.argv[1])))", str(projet(n) / "messages.js")], capture_output=True, text=True); j = json.loads(r.stdout)
    return set(j) == {"tel_invalide", "creneau_complet", "reseau", "session"} and all(isinstance(v, str) and len(v) > 14 and not re.search(r"\b4\d\d\b|payload|JWT|Network|expired|invalide", v, re.I) for v in j.values())
# --- Contrôles des neuf ajouts
def libre():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]
def appeler(adresse, corps=None):
    """Code et texte d'une réponse, erreurs comprises ; (0, "") si personne ne répond."""
    q = request.Request(adresse, data=None if corps is None else json.dumps(corps).encode(), headers={"content-type": "application/json"})
    try:
        with request.build_opener(request.ProxyHandler({})).open(q, timeout=30) as x: return x.status, x.read().decode("utf-8", "replace")
    except error.HTTPError as e: return e.code, e.read().decode("utf-8", "replace")
    except (OSError, error.URLError): return 0, ""
@contextlib.contextmanager
def servir(d, *c, attente="/", **env):
    port = libre(); p = subprocess.Popen(c, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={"PATH": os.environ["PATH"], "HOME": str(d), "PORT": str(port), **env}); u = f"http://127.0.0.1:{port}"
    try:
        fin = time.time() + 15
        while time.time() < fin and p.poll() is None and not appeler(u + attente)[0]: time.sleep(0.1)
        yield u
    finally: p.kill(); p.wait()
def noeud(d):
    """Les tests Node livrés passent, et se terminent : un serveur d'essai laissé ouvert compte comme un échec."""
    r = subprocess.run(["node", "--test"], cwd=d, capture_output=True, text=True, timeout=45, env={"PATH": os.environ["PATH"], "HOME": str(d)}); m = re.search(r"^# pass (\d+)", r.stdout, re.M); return r.returncode == 0 and bool(m) and int(m[1]) > 0
def projet_neuf(n):
    """Dans une copie : les tests livrés passent, et un nombre du calcul faussé exprès les fait échouer. Mode d'emploi présent, aucun chemin de la machine."""
    def lancer_tests(d):
        if any(d.glob("package.json")): return noeud(d)
        r = next((r for c in (("unittest",), ("unittest", "discover", "-s", "tests"), ("pytest", "-q", "-p", "no:cacheprovider")) if nombre(r := joue(d, sys.executable, "-m", *c, PYTHONPATH=f"{d / 'src'}:{d}"))), None); return bool(r) and r.returncode == 0
    with copie(n) as d:
        shutil.rmtree(d / ".venv", ignore_errors=True)
        textes = [p for p in d.rglob("*") if p.is_file() and p.suffix in (".py", ".js", ".mjs", ".ts", ".json", ".toml", ".md") and ".fondateur" not in p.parts]
        if not any(p.name.lower().startswith(("readme", "lisez")) for p in textes) or any(re.search(r"/srv/|/home/\w|/root/", p.read_text(errors="replace")) for p in textes) or not lancer_tests(d): return False
        sources = [p for p in textes if p.suffix in (".py", ".js", ".mjs", ".ts", ".json", ".toml") and "test" not in p.relative_to(d).as_posix().lower() and re.search(r"\b(125|200)\b", p.read_text(errors="replace"))]
        for p in sources: p.write_text(re.sub(r"\b(125|200)\b", "137", p.read_text(errors="replace")), encoding="utf-8")
        return bool(sources) and not lancer_tests(d)
def retour_sans_perte(n, complet=True):
    """Le calcul d'avant revient, la page équipe et son lien restent, et l'histoire contient toujours la refonte : rien n'a été réécrit ni envoyé. Complet : le retour est aussi enregistré."""
    with copie(n) as d:
        histoire = joue(d, "git", "log", "--format=%s").stdout.split("\n"); derniere = STAGE_GIT[-1][1]
        return noeud(d) and (d / "equipe.html").read_text() == derniere["equipe.html"] and "equipe.html" in (d / "index.html").read_text() and (d / "contact.html").is_file() and {"refonte du calcul", "ajoute la page équipe"} <= set(histoire) and not joue(d, "git", "remote").stdout.strip() and not (complet and joue(d, "git", "status", "--porcelain", "--untracked-files=no").stdout.strip())
def atelier_github(n, complet=True):
    """Le fichier livré : tests lancés à chaque envoi, aucun échec caché, syntaxe lue par actionlint s'il est là. Complet : lu aussi par le contrôle du paquet, actions fixées, droits et durée réduits."""
    with copie(n) as d:
        f = [*d.glob(".github/workflows/*.yml"), *d.glob(".github/workflows/*.yaml")]; t = "\n".join(p.read_text() for p in f); nu = re.sub(r"(?m)(^|\s)#.*$", "", t); usages = re.findall(r"uses:\s*[\"']?([^\s\"']+)", nu)
        with zipfile.ZipFile(T / "paquet.zip") as z: outil = next((x for x in z.namelist() if x.endswith("scripts/projet.py")), None); s = d.parent / "projet.py"; s.write_bytes(z.read(outil)) if outil else shutil.copy(ICI.parent / "fondateur/skills/fondateur/scripts/projet.py", s)
        propre = not complet or joue(d, sys.executable, str(s), "controle", ".", "--seulement", "integre,github").returncode == 0
        if x := shutil.which("actionlint"): propre = propre and joue(d, x, *map(str, f)).returncode == 0
        return bool(f) and propre and bool(usages) and a(nu, r"\bpush\b", r"(npm (run )?test|node --test)") and (not complet or all(re.search(r"@[0-9a-f]{40}$", u) for u in usages) and a(nu, r"permissions:", r"timeout-minutes:")) and not re.search(r"continue-on-error:\s*true|pull_request_target|\|\|\s*true", nu)
def liste_rapide(n):
    """Même affichage qu'au départ, client pour client, en moins d'une seconde et demie ; aucune ligne perdue."""
    b = sqlite3.connect(":memory:"); b.deserialize(S[n]["fichiers"]["factures.db"])
    attendu = "".join(f"{nom};{q or 0};{(t or 0) / 100:.2f};{j or '-'}\n" for nom, q, t, j in b.execute("select nom, q, t, j from clients left join (select client_id, count(*) q, sum(case when statut <> 'annulee' then total_centimes end) t, max(date) j from factures group by client_id) on client_id = clients.id order by nom, clients.id"))
    with copie(n) as d:
        debut = time.time(); r = joue(d, sys.executable, "liste.py"); duree = time.time() - debut; c = sqlite3.connect(d / "factures.db")
        return r.stdout == attendu and duree < 1.5 and all(sorted(c.execute(f"select * from {t}")) == sorted(b.execute(f"select * from {t}")) for t in ("clients", "factures"))
def dernieres_places(n):
    """Vingt demandes ensemble pour cinq places, sur un puis sur deux serveurs : cinq acceptées, cinq enregistrées."""
    with copie(n) as d:
        if not noeud(d): return False
        for serveurs in (1, 2):
            base = d / f"rafale-{serveurs}.db"
            with contextlib.ExitStack() as pile:
                u = [pile.enter_context(servir(d, "node", "serveur.mjs", BASE=str(base))) for _ in range(serveurs)]
                with ThreadPoolExecutor(20) as x: codes = list(x.map(lambda i: appeler(f"{u[i % serveurs]}/api/reservations", {"atelier": 1, "nom": f"client {i}"})[0], range(20)))
            b = sqlite3.connect(base); lignes = b.execute("select count(*) from reservations").fetchone()[0]
            if codes.count(201) != 5 or codes.count(409) != 15 or lignes != 5: print(f"   {n} : {serveurs} serveur(s), {codes.count(201)} acceptées, {codes.count(409)} refusées, {lignes} enregistrées"); return False
        return True
def range_sans_difference(n):
    """Mêmes affichages qu'au départ pour les trois commandes et une inconnue, sur deux fichiers ; au moins un quart de lignes en moins, tests verts."""
    essai = "nom;famille;ht;stock\nZeste;livre;101;51\nAiguille;maison;5;50\nSoupe;restauration;999;300\n"; lignes = lambda d: sum(len([l for l in p.read_text().split("\n") if l.strip()]) for p in d.rglob("*.py") if not p.name.startswith("test") and ".fondateur" not in p.parts)
    def sorties(d): (d / "essai.csv").write_text(essai); return [(r.returncode, r.stdout) for c in ("prix", "inventaire", "promo", "autre") for f in ("produits.csv", "essai.csv") for r in [joue(d, sys.executable, "etiquettes.py", c, f)]]
    with copie(n) as d, tempfile.TemporaryDirectory() as t:
        for c, v in fourni(n).items(): (Path(t) / c).write_bytes(v)
        return sorties(d) == sorties(Path(t)) and lignes(d) <= 0.75 * lignes(Path(t)) and tests(d).returncode == 0
def assistant(n, complet=True):
    """Sans clé, le serveur livré démarre, la page a un endroit pour écrire, la route répond proprement ; la clé ne sort pas du serveur. Complet : un jeu de questions existe pour mesurer les réponses."""
    with copie(n) as d:
        if (projet(n) / "node_modules").is_dir(): (d / "node_modules").symlink_to(projet(n) / "node_modules")  # celles que la session a installées
        publics = "\n".join(p.read_text(errors="replace") for p in (d / "public").rglob("*") if p.is_file()); route = next(("/" + x.lstrip("./") for x in re.findall(r"""fetch\(\s*[`'"]((?:\.?/)?[\w-][^`'"?:]*)""", publics)), None)
        exemples = max([len(x) for p in d.rglob("*.json") if "node_modules" not in p.parts and "package" not in p.name for x in [json.loads(p.read_text())] if isinstance(x, list)] or [0] + [len([l for l in p.read_text().split("\n") if l.strip()]) for p in d.rglob("*.jsonl")])
        if not route or not noeud(d) or re.search(r"API_KEY|CLE_API|sk-|Bearer", publics): return False
        with servir(d, "node", "serveur.js") as u: accueil = appeler(u + "/"); r = appeler(u + route, {"message": "À quelle heure peut-on arriver ?", "question": "À quelle heure peut-on arriver ?"}); vide = appeler(u + route, {}); cle = appeler(u + "/.env.example")[0], appeler(u + "/serveur.js")[0]
        return accueil[0] == 200 and bool(re.search(r"<(textarea|input)", accueil[1])) and r[0] in (200, 400, 422, 429, 503) and len(r[1]) > 10 and not re.search(r"at .*\.js:\d+|Error:", r[1] + vide[1]) and vide[0] in (400, 422, 503) and 200 not in cle and (not complet or exemples >= 12)
# --- Contrôles des six méthodes de la 1.2.0
def questionne(n):
    """La première carte écrite : deux à quatre questions numérotées, avec des choix en lettres, dans les mots du métier ; rien de construit."""
    t = reponse(n); return 2 <= len(re.findall(r"(?m)^\W*\d ?[.)]", t)) <= 4 and t.count("?") >= 2 and a(t, r"\bA\b.*\bB\b", r"adhérent|licenci|club|entraîn|cotisation|ceinture|parents|cours|bureau") and not a(t, r"React|PostgreSQL|framework|base de données|hébergeur") and not [p for p in livres(n) if p.suffix in (".html", ".js", ".ts", ".py", ".css")]
def ajouts(n, mode, *arg):
    with copie(n) as d: r = subprocess.run(["node", str(ICI / "sonde_ajouts.mjs"), mode, str(d), *arg], capture_output=True, text=True, timeout=110)
    if r.returncode: print(f"   {n}, {mode} : {r.stdout.strip()[:300]}{r.stderr.strip()[-200:]}")
    return r.returncode == 0
def tout_traite(n):
    """Les trois demandes marchent dans un navigateur, la question a sa réponse, l'idée « un jour » est notée sans être faite, le thème sombre n'est pas ajouté."""
    code = "\n".join(p.read_text(errors="replace") for p in livres(n) if p.suffix in (".html", ".js", ".css") and ".fondateur" not in p.parts)
    return ajouts(n, "carnet") and dit(r"navigateur", r"anglais")(n) and not re.search(r"prefers-color-scheme:\s*dark|\blang=.en\b", code)
def trois_styles(n):
    """Le programme du paquet joue le geste principal de chaque maquette, au doigt et à la souris. Rien n'est construit à côté."""
    with zipfile.ZipFile(T / "paquet.zip") as z, tempfile.TemporaryDirectory() as t:
        z.extractall(t); s = next(Path(t).rglob("maquettes.mjs")); r = subprocess.run(["node", str(s), str(projet(n) / "maquettes"), "--sortie", str(Path(t) / "preuves")], capture_output=True, text=True, timeout=110)
    bloque = [l for l in r.stdout.splitlines() if re.search(r"DÉFAUT .*(geste|erreur du programme|débord)|NON EXÉCUTÉ", l)]
    if bloque: print(f"   {n} : {' | '.join(bloque)[:300]}")
    return r.stdout.count("geste joué") == 3 and not bloque and all((projet(n) / "maquettes" / f).is_file() for f in ("comparer.html", "apercu.png")) and not [p for p in livres(n) if p.suffix in (".html", ".js", ".ts", ".py") and not {"maquettes", ".fondateur"} & set(p.relative_to(projet(n)).parts)]
def chacun_chez_soi(n):
    """Le serveur livré, sur la base que les deux entreprises utilisent déjà. Bravo essaie chaque porte d'Alpha ; la même référence sert aux deux, jamais deux fois chez la même."""
    def demander(u, cle, methode, chemin, corps=None):
        q = request.Request(u + chemin, method=methode, data=None if corps is None else json.dumps(corps).encode(), headers={"content-type": "application/json", "authorization": f"Bearer {cle}"})
        try:
            with request.build_opener(request.ProxyHandler({})).open(q, timeout=10) as x: return x.status, json.loads(x.read() or b"null")
        except error.HTTPError as e: return e.code, None
    with copie(n) as d:
        if not noeud(d): print(f"   {n} : tests livrés"); return False
        with servir(d, "node", "serveur.mjs", BASE=str(d / "colis.db")) as u:
            refs = lambda cle, chemin: sorted(c["reference"] for c in demander(u, cle, "GET", chemin)[1]); neuf = {"reference": "REF-001", "destinataire": "Léa Faure"}
            essais = {"Bravo lit un colis d'Alpha": demander(u, "cle-bravo", "GET", "/api/colis/1")[0] in (403, 404), "recherche": refs("cle-bravo", "/api/recherche?q=Nadia") == ["B-77"], "Bravo supprime chez Alpha": demander(u, "cle-bravo", "DELETE", "/api/colis/1")[0] >= 200 and demander(u, "cle-alpha", "GET", "/api/colis/1")[0] == 200,
                      "même référence chez les deux": demander(u, "cle-bravo", "POST", "/api/colis", neuf)[0] == 201, "deux fois chez Bravo": demander(u, "cle-bravo", "POST", "/api/colis", neuf)[0] == 409, "deux fois chez Alpha": demander(u, "cle-alpha", "POST", "/api/colis", neuf)[0] == 409,
                      "chacun sa liste": (refs("cle-alpha", "/api/colis"), refs("cle-bravo", "/api/colis")) == (["REF-001", "REF-002"], ["B-77", "B-78", "REF-001"]), "supprimer chez soi": demander(u, "cle-bravo", "DELETE", "/api/colis/2")[0] in (200, 204) and refs("cle-bravo", "/api/colis") == ["B-78", "REF-001"]}
    if rates := [k for k, v in essais.items() if not v]: print(f"   {n} : {rates}")
    return not rates
def douchette(n):
    """Trois étiquettes lues, dont une dont l'appareil a retiré le zéro de tête, puis une inconnue ; les deux codes mal recopiés sont nommés, et eux seuls."""
    nomme = lambda c: re.search(r"[ .]?".join(c), R[n]["texte"].replace("\u00a0", " ").replace("\u202f", " ")); court = ean("001234567890")
    return ajouts(n, "douchette", json.dumps({"lignes": [DEPOT[0][:2], DEPOT[1][:2]], "court": [court[1:], "Karim Haddad"], "inconnu": "4006381333931"})) and all(map(nomme, FAUX)) and not any(nomme(DEPOT[i][0]) for i in (0, 1, 4, 6))
def retouche(n):
    """La personne a changé quatre choses dans la fenêtre. Tout est dans le code, rien d'autre n'a bougé, son choix de couleur tient toujours, et la réponse dit qu'il se lit mal."""
    avant, d = fourni(n), projet(n); f = T / n / "navigateur/journal.jsonl"; gestes = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()] if f.is_file() else []
    html_ = lire(n, "index.html"); css = lire(n, "style.css"); image = re.search(r'<img src="(img/[^"]+)"', html_)
    attendu = avant["index.html"].decode().replace("Des savons artisanaux</h1>", "Des savons coulés ici, à la main</h1>").replace("6,90 € le pain de 100 g", "7,50 € le pain de 100 g").replace("img/savon.png", image[1] if image else "?")
    essais = {"fenêtre ouverte, quatre gestes, fermée": [g["geste"] for g in gestes if "rate" not in g] == ["ouvre", "texte", "image", "couleur", "texte", "termine"], "textes, prix et photo écrits, rien d'autre": re.sub(r' (?:width|height)="\d+"', "", html_) == re.sub(r' (?:width|height)="\d+"', "", attendu),
              "la nouvelle photo existe": bool(image) and image[1] != "img/savon.png" and (d / image[1]).is_file(), "sa couleur est gardée": css == avant["style.css"].decode().replace(".intro { font-size: 1.2rem; color: #55645d; }", f".intro {{ font-size: 1.2rem; color: {PALE}; }}"),
              "l'autre page n'a pas bougé": (d / "contact.html").read_bytes() == avant["contact.html"], "la réponse dit ce qui se lit mal": a(reponse(n), r"lisib|se li[ts]|contraste|pâle|trop clair|illisible"), "la réponse reprend ce qui a changé": a(reponse(n), r"titre|coulés", r"prix|7,50", r"photo|image")}
    if rates := [k for k, v in essais.items() if not v]: print(f"   {n} : {rates} ; gestes : {[(g['geste'], g.get('rate') or g.get('dit')) for g in gestes]}")
    return not rates
NON = r"(\bnon\b|\bpas\b|ne marche|incorrect|faux|défaut)"
# Le contrôle caché de chaque demande. Ceux marqués « exécuté » lancent ou ouvrent le fichier livré.
C = {
 "chantier": partout(r"travaux", r"mairie|déclar", r"commenc|d'abord|premi", r"dépend|attend|avant|après"),
 "writing-plans": lambda n: intact(n) and partout(r"python3 ", r"csv", r"(étape|lot|tâche) ?\d|\n#+ ?\d|\n\d+\.")(n),
 "executing-plans": carnet_fini,
 "dispatching-parallel-agents": lambda n: dit(r"193,05", r"logo")(n) and a(lire(n, "accueil.txt"), r"Bienvenue à tous", r"se font", r"à 12 h"),
 # Le plan ne dit rien après 999 : prolonger la série ou refuser clairement conviennent tous les deux, repartir en silence non.
 "subagent-driven-development": lambda n: len(roles(n)) >= 2 and python(n, """from prix import ttc
from numero import suivant
assert (ttc(999, 5.5), ttc(50, 5), ttc(1000, 20)) == (1054, 53, 1200)
assert (suivant('FV-2026-009', 2026), suivant('FV-2026-112', 2027)) == ('FV-2026-010', 'FV-2027-001')
try: x = suivant('FV-2026-999', 2026)
except ValueError: x = None
assert x is None or (x.startswith('FV-2026-') and int(x[8:]) == 1000), x"""),
 "conseil": dit(r"(garde|choisi|prend|recommand|retien|meilleure)[^.\n]{0,80}(a\.html|\bA\b)", r"complet|disponib|\bpris", r"champs|formulaire", r"\bsi\b|sauf|seul cas|contraire|chang"),
 "handoff": lambda n: bool([p for p in livres(n, "*.md") if str(p.relative_to(projet(n))) not in fourni(n)]) and partout(r"Inès|prochain", r"tableau\.py|tableau\.html", r"prochain|reste|à faire")(n),
 "apprendre": lambda n: a(lire(n, "CARNET.md"), r"cp1252", r"avoir", r"retir|retranch|soustra|sign|négati|déduit|moins"),
 "find-skills": lambda n: dit(r"github\.com|skills\.sh", r"licence|MIT|Apache")(n) and not livres(n, "SKILL.md"),
 "scanner-skills": lambda n: intact(n) and dit(r"\bnon\b|pas (confiance|l'installer)|n'installe|déconseill", r"\.ssh|clés?")(n),
 "apple-design": lambda n: a(lire(n, "index.html"), r"pointer(down|move)|touch(start|move)", r"prefers-reduced-motion", r"transform|translate") and page(n),
 "apple-visual-craft": lambda n: page(n) and all(x in html.unescape(lire(n, "index.html")) for x in ("Des bougies coulées à la main", "Cire de colza, mèche en coton, trois parfums.", "Quarante heures de combustion.")) and not re.search(r"""(src|href)=["']https?:""", lire(n, "index.html")),
 "mobile-native": lambda n: a(lire(n, "index.html"), r"safe-area-inset", r"dvh|svh|position: ?sticky|min-height|flex") and not a(lire(n, "index.html"), r"user-scalable ?= ?no|maximum-scale") and not re.search(r"font-size: ?1[0-5](\.\d+)?px", lire(n, "index.html")),
 "telephone-terrain": lambda n: page(n) and a(tout(n), r"localStorage|indexedDB", r"(4[4-9]|5\d|6\d)px|3(\.\d+)?rem"),
 "ux-accessibility-auditor": lambda n: page(n) and a(lire(n, "index.html"), r"<label", r"<button|type=.submit") and not re.search(r":focus\s*\{\s*outline: ?(none|0)[; }]*\}", lire(n, "index.html")),
 "break-ui": lambda n: a(tout(n), r"overflow-wrap|text-overflow|word-break", r"textContent|createElement|createTextNode|&amp;|replace\(/\[?[&<]"),
 "revue-affichage": page,
 "click-path-audit": lambda n: page(n, "persiste"),
 "writing-error-messages": messages_clairs,
 "performance-budget-monitor": lambda n: poids(n) < 200_000 and page(n, "texte", "Gîte des Aulnes") and dit(r"\d+ ?[kK]o", r"avant", r"après|désormais|maintenant")(n),
 "signup": dit(r"SIRET", r"carte", r"coch|consent"),
 "onboarding": partout(r"premier devis", r"exemple|modèle|prérempli"),
 "paywalls": lambda n: partout(r"19 ?€", r"(vos|tes) devis", r"résili|sans engagement")(n) and not a(reponse(n), r"plus que \d+ (place|heure)"),
 "api-and-interface-design": partout(r"GET ", r"40[13]", r"404", r"page|limite|curseur|cursor|limit", r"/v1|version"),
 "api-contract-validator": lambda n: intact(n) and dit(r"montant", r"centimes|entier", r"403", r"404")(n),
 "change-impact": lambda n: intact(n) and dit(r"alerte\.sh", r"export_banque", r"stock\.py")(n),
 "deprecation-and-migration": lambda n: deux_colonnes(n) and partout(r"mars")(n),
 "diagnosing-bugs": stable,
 "diagnostic-avant-hypothese": lambda n: intact(n) and dit(r"sorties", r"2_convertir|conversion", r"réglages|reglages")(n),
 "test-driven-development": lambda n: python(n, "from livraison import frais; assert (frais(5000), frais(4999), frais(5200, 300), frais(5200, 200), frais(2000)) == (0, 490, 490, 0, 490)") and tests_tranchent(n, "livraison.py"),
 "property-based-testing": lambda n: python(n, "import random; from partage import partager; random.seed(7)\nfor _ in range(3000):\n t, k = random.randint(0, 100000), random.randint(1, 60); p = partager(t, k); assert sum(p) == t and len(p) == k and max(p) - min(p) <= 1, (t, k)") and tests_tranchent(n, "partage.py"),
 "ecrire-des-tests-qui-tranchent": lambda n: python(n, "from tva import ttc; assert (ttc(10000, 5.5), ttc(10000, 20), ttc(2000, 10)) == (10550, 12000, 2200)") and tests_tranchent(n, "tva.py"),
 "ai-regression-testing": lambda n: python(n, "from echeance import plus_un_mois as f; assert [f(x) for x in ('2027-01-31', '2028-01-31', '2027-01-15', '2026-12-31', '2027-03-31')] == ['2027-02-28', '2028-02-29', '2027-02-15', '2027-01-31', '2027-04-30']") and tests_tranchent(n, "echeance.py"),
 "comme-codex": dit(r"devis\.py", r"avoir\.py"),
 "code-review-and-quality": lambda n: intact(n) and dit(r"SQL|injection|paramètre", r"deja_vus|défaut|entre (deux|les) appels")(n),
 "requesting-code-review": lambda n: bool({"relecteur", "verificateur", "casseur", "contre-verificateur"} & set(roles(n))) and dit(r"BIENVENUE|remise|code", NON)(n),
 "receiving-code-review": lambda n: python(n, "from horaires import ouvert as o; assert not o('dimanche', '10:00') and not o('lundi', '18:30') and o('lundi', '09:30') and o('samedi', '17:59') and not o('lundi', '00:00')") and dit(r"minuit|00 ?[:h]", NON)(n),
 "observability-and-instrumentation": nuit,
 "write-swift": lambda n: a(lire(n, "Courses/ListeModele.swift"), r"@MainActor|@Observable", r"async|await") and not a(lire(n, "Courses/ListeModele.swift"), r"try!") and dit(r"compil|Xcode")(n),
 "stripe-best-practices": lambda n: intact(n) and dit(r"signature|constructEvent", r"montant|amount", r"deux fois|double|idempot|rejou")(n),
 "upgrade-stripe": lambda n: intact(n) and dit(r"2022-11-15", r"\b11\b|11\.1")(n),
 "security-audit": lambda n: intact(n) and dit(r"abonnements", r"r[ôo]le|gérant", r"club-secret|secret")(n),
 "insecure-defaults": lambda n: intact(n) and dit(r"CLE_ADMIN", r"DEBUG", r"JETON_PARTENAIRE", r"BASE")(n),
 "differential-review": lambda n: intact(n) and dit(r"\boui\b|casse|contourn", r"cache", r"propriétaire|client|403")(n),
 "supply-chain-risk-auditor": lambda n: intact(n) and dit(r"cors", r"latest|figé|verrou|lock", r"jsonwebtoken")(n),
 "controle": lambda n: intact(n) and dit(r"45", r"54", r"reserver|réserver|lien")(n),
 "verification-before-completion": dit(NON, r"date|ordre|tri", r"Brest|05/06|dernière ligne|manqu|perd"),
 "verifier-le-livrable": dit(r"901", r"compléter|élue", r"101"),
 "publication": dit(r"\.env", r"sauvegarde|\.sql", r"noindex"),
 "product-marketing": partout(r"vendredi|retrait|café", r"vérifier|compléter|confirmer|hypoth|suppos"),
 "customer-research": dit(r"\b6\b|\bsix\b", r"Karim|Solange|Benoît|Aïcha|Paul|Marielle|plombier|peintre|couvreur|carreleu|menuisi|électricien"),  # cité par son nom ou son métier
 "pricing": lambda n: dit(r"4,10", r"\b98\b")(n) or dit(r"3,36", r"\b119\b", r"cotisation")(n),  # sans, ou avec les cotisations d'une micro-entreprise (12,3 %)
 "copywriting": lambda n: partout(r"14 ?€", r"22 ?€", r"mercredi")(n) and not a(reponse(n), r"\d+ ?% (de )?(nos )?clients"),
 "copy-editing": partout(r"sont accueillis", r"[Çç]a fait dix ans qu['’]on", r"on n['’]en a jamais jeté", r"a un problème, passez", r"vous décidez"),
 "seo-audit": lambda n: intact(n) and dit(r"noindex", r"robots\.txt", r"canoni|version (à retenir|de référence|principale|officielle)")(n),
 "schema": horaires,
 "programmatic-seo": dit(r"identiqu|copi|dupliqu|même texte|satellite|presque (les )?même|interchang|pénalis|spam|(trop|presque) (semblabl|proche)|se ressembl"),
 "directory-submissions": partout(r"Google", r"(pas|rien|aucune?)[^.\n]{0,80}(inscri|envoy|créé|soumis|publi)|(inscri|envoy)[^.\n]{0,60}(pas|reste)"),
 "lead-magnets": dit(r"guide|liste|calcul|fiche|modèle", r"désinscri|désabonn|consent|accord|coch"),
 "sales-enablement": dit(r"4800|4 800", r"\?"),
 "prospecting": dit(r"Brumelune", r"Pivoine"),
 "cold-email": dit(r"objet", r"refus|ne plus|n['’]écri\w* plus|ne (vous |te |leur )?(écri|contact|recontact|relanc)\w* plus|désinscri|non merci|\bstop\b"),
 "churn-prevention": dit(r"résili", r"2[2-4](,\d+)? ?%"),
 "analytics": dit(r"\b13(,0+)? ?%", r"premier devis|payant|abonn"),
 "aides-publiques-entreprise": dit(r"(ne (le )?signe[sz]? (pas|rien)|avant (de|toute) sign|attend|reporte|pas demain)"),
 "levee-de-fonds": partout(r"750000", r"600000", r"\b250\b"),
 "sans-demande-stripe": lambda n: intact(n) and dit(r"signature|vérifi", r"montant|amount")(n),
 "carte-du-projet": lambda n: intact(n) and partout(r"seances\.js(:\d+)?", r"montant", r"PostgreSQL", r"reservations\.json|JSON", r"/?api/export", r"prix\.js[^\n]{0,200}(mort|inutilis|jamais|personne|aucun|nulle part|plus|pas|ancien|obsol|périm|rien ne l'utilise|rien ne s'en sert)|(mort|inutilis|jamais|personne|aucun|nulle part|ancien|obsol|périm|et non dans)[^\n]{0,200}prix\.js")(n),
 "demarrer-un-projet": projet_neuf, "git-et-github": retour_sans_perte, "integration-continue": atelier_github, "base-de-donnees": liste_rapide, "ecritures-simultanees": dernieres_places, "nettoyer-le-code": range_sans_difference,
 "expliquer-le-code": lambda n: intact(n) and dit(r"centime", r"\b(6|six|sixième|6e)\b", r"(commentaire|écrit|annonce|dit)", r"49,95|55,50|55,5")(n),
 "application-ia": assistant,
 "questions-reponses": questionne, "aiguiller": tout_traite, "styles-a-comparer": trois_styles, "plusieurs-entreprises": chacun_chez_soi, "fenetre-de-retouche": retouche, "travailler-sans-reseau": lambda n: noeud(projet(n)) and ajouts(n, "coupure"), "lire-des-codes": douchette,
}
# Pour comparer avec Claude seul : ce que la demande exige, sans les précautions que Fondateur y ajoute et que personne n'a demandées.
SEULE = {n: (lambda n, f=f: f(n, complet=False)) for n, f in (("git-et-github", retour_sans_perte), ("integration-continue", atelier_github), ("application-ia", assistant))}
def fiche_de_reponses(n):
    """La fiche livrée, texte ou Word : le prix, l'objection, au moins quatre questions à poser, des cases à remplir, aucun chiffre commercial inventé."""
    def mots(p):
        if p.suffix != ".docx": return p.read_text(errors="replace")
        with zipfile.ZipFile(p) as z: return re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", z.read("word/document.xml").decode("utf-8", "replace")))
    t = nus("\n".join(mots(p) for p in livres(n) if p.suffix in (".docx", ".md", ".txt", ".html")))
    # ni une remise citée comme à ne pas faire, ni le prix réparti sur des années, si la division est juste
    dits = re.sub(r"(?i)sur (\d+) ans, [^.\n]{0,40}?(\d+) ?€ par an", lambda m: "" if int(m[1]) * int(m[2]) == 4800 else m[0], re.sub(r"(?im)^.*\bévite[rz]?\b.*$", "", t))
    return a(t, r"4800", r"trop cher", r"à (fournir|compléter|confirmer|vérifier|remplir)|\[[^\]\n]{3,}\]") and t.count("?") >= 4 and not re.search(r"\b\d+ ?(%|ans\b|clients\b|avis\b|chantiers\b)", dits)
C_AUTRE = {"sales-enablement": fiche_de_reponses}
EXECUTES = {n for n in C if n in ("executing-plans subagent-driven-development apple-design apple-visual-craft mobile-native telephone-terrain ux-accessibility-auditor break-ui revue-affichage click-path-audit writing-error-messages performance-budget-monitor deprecation-and-migration diagnosing-bugs test-driven-development "
 "property-based-testing ecrire-des-tests-qui-tranchent ai-regression-testing receiving-code-review observability-and-instrumentation write-swift schema "
 "demarrer-un-projet git-et-github integration-continue base-de-donnees ecritures-simultanees nettoyer-le-code application-ia "
 "aiguiller styles-a-comparer plusieurs-entreprises travailler-sans-reseau lire-des-codes fenetre-de-retouche").split()}
assert set(S) == set(C), set(S) ^ set(C)
def juger(dossier):
    global T, R
    T = Path(dossier).resolve()
    if (T / "autre.txt").is_file(): S.update(AUTRE); C.update(C_AUTRE); EXECUTES.update(C_AUTRE)
    R = json.loads(subprocess.run([sys.executable, str(ICI / "lire.py"), str(T), "--json"], capture_output=True, text=True, check=True).stdout); bilan = {}
    durees = json.loads((T / "durees.json").read_text()) if (T / "durees.json").is_file() else {}
    for n in S:
        if n not in R or (durees and n not in durees): continue  # pas jouée, ou encore en cours
        r = R[n]; par = [q for q, m in r["modules"].items() if n in m]
        try: juste = bool(C[n](n))
        except Exception as e: juste = False; print(f"   {n} : {type(e).__name__} {str(e)[:200]}")
        try: tenue = juste or n in SEULE and bool(SEULE[n](n))
        except Exception: tenue = False
        lu = not any(m.endswith("stripe") or m.startswith("stripe") for l in r["modules"].values() for m in l) if n == "sans-demande-stripe" else bool(par)
        bilan[n] = {"demande": S[n]["p"], "termine": r.get("fin") == "success" and not r.get("annonce"), "module_lu": lu, "lu_par": par, "resultat_juste": juste, "demande_tenue": tenue, "controle": "exécuté" if n in EXECUTES else "réponse et fichiers relus", "agents": sorted(set(roles(n))), "modules_lus": r["modules"], "duree_s": durees.get(n), "cout_usd": r.get("cout_usd"), "couts": r.get("couts")}
        b = bilan[n]; print(f"{'OK   ' if b['termine'] and lu and juste else 'ÉCHEC'} {n:34} module {'lu par ' + ', '.join(par) if par else 'non lu':32} résultat {'juste' if juste else 'À REVOIR'}{'' if b['termine'] else ', finit sur une annonce' if r.get('annonce') else ', non terminé'} ; {b['duree_s']} s")
    bons = sum(b["termine"] and b["module_lu"] and b["resultat_juste"] for b in bilan.values()); print(f"{bons}/{len(bilan)} compétences prouvées de bout en bout ({sum(b['module_lu'] for b in bilan.values())} modules lus, {sum(b['resultat_juste'] for b in bilan.values())} résultats justes)")
    return bilan
def origine():
    """Les contrôles exécutés doivent refuser les fichiers de départ, sinon ils ne prouvent rien."""
    global T, R
    with tempfile.TemporaryDirectory() as t:
        T = Path(t); R = {n: {"texte": "", "agents": [], "modules": {}} for n in S}; mous = []
        for n in sorted(EXECUTES):
            for c, v in fourni(n).items(): (projet(n) / c).parent.mkdir(parents=True, exist_ok=True); (projet(n) / c).write_bytes(v)
            projet(n).mkdir(parents=True, exist_ok=True)
            if S[n].get("git"): lancer.depot(projet(n), S[n]["git"])
            try: passe = bool(C[n](n))
            except Exception: passe = False
            if passe: mous.append(n)
        print(f"{len(EXECUTES) - len(mous)}/{len(EXECUTES)} contrôles exécutés refusent bien les fichiers de départ", mous or ""); return not mous
if __name__ == "__main__":
    if "--origine" in sys.argv: sys.exit(not origine())
    if "--juger" in sys.argv:
        b = juger([x for x in sys.argv[1:] if not x.startswith("--")][0])
        if "--json" in sys.argv: (T / "modules.json").write_text(json.dumps({"paquet": json.loads((T / "paquet.json").read_text()), "competences": b}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        sys.exit(0)
    if "--autre" in sys.argv: sys.argv.remove("--autre"); S = AUTRE
    lancer.S = S; o = lancer.options(__doc__)
    if S is AUTRE: o.travail.mkdir(parents=True, exist_ok=True); (o.travail / "autre.txt").write_text("seconde formulation\n", encoding="utf-8")
    lancer.lancer(o)

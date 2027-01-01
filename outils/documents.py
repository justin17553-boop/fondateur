#!/usr/bin/env python3
"""Fabrique les schémas et le guide à partir des fiches du paquet et des preuves de la recette.

  documents.py                    docs/schemas/ (PNG clair et sombre, SVG), docs/guide-fondateur.pdf et README.md
  documents.py --preuves <dossier>  lit les preuves ailleurs que dans recette/preuves
  documents.py --seulement <nom>…   ne refait que ces schémas, « guide » ou « accueil »

Chaque {{valeur}} des gabarits de docs/source/ est lue dans le paquet ou dans les preuves : aucune n'est recopiée à la main.
S'arrête si une valeur manque, si un texte déborde ou si une page du guide est trop pleine.
Demande Python 3.9, Node, Playwright et Chromium ; pdftocairo (poppler) pour les SVG."""
import html, json, math, re, shutil, subprocess, sys, tempfile
from pathlib import Path

A = Path(__file__).resolve().parent.parent; F = A / "fondateur/skills/fondateur"; SRC = A / "docs/source"
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
P = Path(sys.argv[sys.argv.index("--preuves") + 1]) if "--preuves" in sys.argv else A / "recette/preuves"
SEUL = sys.argv[sys.argv.index("--seulement") + 1:] if "--seulement" in sys.argv else []
lire = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
INV = lire(A / "outils/inventaire.json"); LIBELLES = lire(SRC / "methodes.json")
FONCTIONS = {"d": ["coordinateur", "chef-produit", "designer", "juriste", "aiguilleur"], "r": ["developpeur", "redacteur", "analyste", "comptable", "prospecteur", "materiel", "deployeur"],
             "c": ["verificateur", "testeur", "casseur", "client-mystere", "auditeur-telephone", "relecteur", "gardien", "securite", "contre-verificateur"]}
AGENTS = sorted(p.stem for p in (F / "agents").glob("*.md")); MODULES = sorted(p.stem for p in (F / "modules").glob("*.md") if p.stem != "INDEX"); SCRIPTS = [p for p in (F / "scripts").iterdir() if p.suffix in (".py", ".mjs")]
NOMS = {"chef-produit": "Chef de produit", "developpeur": "Développeur", "redacteur": "Rédacteur", "verificateur": "Vérificateur", "client-mystere": "Client mystère", "auditeur-telephone": "Auditeur téléphone", "securite": "Sécurité", "contre-verificateur": "Contre-vérificateur", "materiel": "Matériel", "deployeur": "Déployeur"}
nom_agent = lambda a: NOMS.get(a, a.capitalize()); fonction = lambda a: next((k for k, v in FONCTIONS.items() if a in v), "p")
SKILL = (F / "SKILL.md").read_text(encoding="utf-8"); VERSION = re.search(r'version: "([\d.]+)"', SKILL)[1]
PARCOURS = [l.split("|")[1].strip() for l in SKILL.split("\n") if l.strip().startswith("| ") and re.search(r"\| `[a-z-]+` \|", l)]
assert sorted(sum(FONCTIONS.values(), [])) == AGENTS, "les fonctions ne couvrent pas exactement les agents"
assert sorted(LIBELLES) == MODULES == sorted(c["nom"] for c in INV["competences"]), "docs/source/methodes.json ne couvre pas exactement les modules"

sys.path.insert(0, str(A / "recette")); import rapport  # lit les mêmes preuves, avec la même option
R = {**rapport.MOD, **rapport.D, **{"1.1/" + n: x for d in (rapport.ANCIEN[7], rapport.ANCIEN[6]) for n, x in d.items()}}  # une session par demande, la première réussie : méthodes, puis demandes complètes ; « 1.1/… » pour celles de la version précédente
def piece(n, dossier, suffixe):
    """Le fichier de preuves d'une session, de cette version ou de la précédente."""
    a, n = ("1.1/", n[4:]) if n.startswith("1.1/") else ("", n); return P / f"{a}{dossier}/{n}{suffixe}"
def duree(s): s = round(s); return f"{s} s" if s < 60 else f"{s // 60} min {s % 60:02d}" if s < 600 and s % 60 else f"{round(s / 60)} min"
def tableau(entetes, lignes, classe=""): return f'<table class="{classe}"><thead><tr>' + "".join(f"<th>{e}</th>" for e in entetes) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in lignes) + "</tbody></table>"
def md(t):
    """Le peu de Markdown des fiches : code, gras, liens réduits à leur texte."""
    t = html.escape(t, quote=False); t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t); t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t); return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)

def nombre(quoi):
    code = sum(c["domaine"] in ("Code et API", "Projet de code", "Sécurité défensive") for c in INV["competences"])
    return str({"parcours": len(PARCOURS), "methodes": len(MODULES), "agents": len(AGENTS), "controleurs": len(FONCTIONS["c"]), "scripts": len(SCRIPTS), "references": len(list((F / "references").glob("*.md"))), "code": code}[quoi])
def total(cle):
    """Un total du rapport de recette, calculé par rapport.py sur les mêmes preuves."""
    return str(rapport.valeurs()[cle])
def correctif(cle):
    """Une valeur du rapport de la version en cours, calculée par rapport_correctif.py sur preuves/<version>/. « total » lit la recette complète, celle de la 1.2.0."""
    import rapport_correctif; return str(rapport_correctif.valeurs()[cle])
def parcours():
    l = []
    for nom, n, demande, recu in lire(SRC / "parcours.json"):
        if demande not in R[n]["demande"]: sys.exit(f"documents.py : « {demande} » n'est pas la demande jouée dans {n}")
        l.append([f"<b>{nom}</b>", f"« {demande[0].upper() + demande[1:]} »", recu])
    if len(l) != len(PARCOURS): sys.exit(f"documents.py : {len(l)} parcours décrits, {len(PARCOURS)} dans SKILL.md")
    return tableau(["Pour", "Une demande jouée pendant les essais", "Ce qui est livré"], l, "parcours")
def sommaire():
    """Titres repérés par un id, avec leur page. Le numéro écrit en pied de page doit être le vrai."""
    pages = re.findall(r'<section class="page.*?</section>', (SRC / "guide.html").read_text(encoding="utf-8"), re.S); l = []
    for i, s in enumerate(pages, 1):
        pied = re.search(r"<span>(\d+)</span></footer>", s)
        if pied and int(pied[1]) != i: sys.exit(f"documents.py : la page {i} du guide porte le numéro {pied[1]}")
        l += [f'<li><a href="#{a}"><span>{re.sub(r"{{nombre ([a-z]+)}}", lambda m: nombre(m[1]), titre)}</span><b>{i}</b></a></li>' for a, titre in re.findall(r'<h1 id="([a-z]+)">(.*?)</h1>', s)]
    return f'<ol class="sommaire">{"".join(l)}</ol>'
def renvoi(ancre):
    """Le numéro de la page du guide qui porte ce repère : un renvoi ne se recopie pas à la main."""
    return str(next(i for i, x in enumerate(re.findall(r'<section class="page.*?</section>', (SRC / "guide.html").read_text(encoding="utf-8"), re.S), 1) if f'id="{ancre}"' in x))
DEMO = {}
def sortie(quoi):
    """Sortie réelle de projet.py sur le projet de démonstration, dans une copie enregistrée par git. Une coupe se voit : « […] »."""
    if not DEMO:
        t = Path(tempfile.mkdtemp()) / "velos"; shutil.copytree(SRC / "demo/velos", t); git = ["git", "-C", str(t), "-c", "user.name=Fondateur", "-c", "user.email=exemple@exemple.invalid", "-c", "commit.gpgsign=false"]
        for a in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "Première version"]): subprocess.run(git + a, check=True)
        for k, a in (("carte", ["carte", t]), ("impact", ["impact", t, "prix.js"]), ("controle", ["controle", t])):
            s = subprocess.run([sys.executable, "-B", str(F / "scripts/projet.py"), *map(str, a)], capture_output=True, text=True).stdout; DEMO[k] = s.replace(str(t) + "/", "")
        shutil.rmtree(t.parent)
    retenu = {"carte": ("# ", "Lue le", "## Commandes", "## Routes", "## À savoir")}.get(quoi); l, dedans = [], True
    for x in DEMO[quoi].rstrip().split("\n"):
        if retenu and x.startswith(("#", "Lue", "README")): dedans = x.startswith(retenu)
        if not x: continue
        if quoi == "controle" and re.search(r"location:|failureType|code: '|name: '|error: |Expected values|permissions:", x): x = "            […]"
        if not dedans: x = "[…]"
        if x.strip() != "[…]" or l[-1] != x: l.append(re.sub(r" ; code 1, sortie entière : \S+", " ; […]", x))
    return "\n".join(l)
def programme(quoi):
    s = html.escape(sortie(quoi), quote=False)
    s = re.sub(r"^(#+ .*)$", r"<b>\1</b>", s, flags=re.M); s = re.sub(r"^(ÉCHEC.*)$", r'<span class="faux">\1</span>', s, flags=re.M); return f"<pre>{s}</pre>"
def methodes(*domaines):
    s = ""
    for d in dict.fromkeys(c["domaine"] for c in INV["competences"]):
        if domaines and d not in " ".join(domaines).split(" / "): continue
        l = [c["nom"] for c in INV["competences"] if c["domaine"] == d]
        s += f'<section class="famille"><h3>{d} <small>{len(l)}</small></h3><dl>' + "".join(f"<dt><code>{n}</code></dt><dd>{md(LIBELLES[n])}</dd>" for n in l) + "</dl></section>"
    return s
UNE_VERSION = ("bandeau", "partage")  # le fond est déjà sombre : une seule image pour les deux thèmes
def image(nom, *texte):
    """Un schéma dans la page d'accueil, en version claire et sombre."""
    if not (SRC / f"schemas/{nom}.html").is_file(): sys.exit(f"documents.py : schéma inconnu {nom}")
    if nom in UNE_VERSION: return f'<img alt="{html.escape(" ".join(texte))}" src="docs/schemas/{nom}.png">'
    return f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="docs/schemas/{nom}-sombre.png">\n  <img alt="{html.escape(" ".join(texte))}" src="docs/schemas/{nom}.png">\n</picture>'
def mesuree(n): return instant(n.split()[1], "essai") if n.startswith("conversation ") else duree(R[n]["duree_s"])
def mesuree_en(*n): return re.sub(r"^(\d+ min \d\d)$", r"\1 s", mesuree(" ".join(n)))  # « 8 min 50 » s'écrit « 8 min 50 s » en anglais
def demandes(): return "<table><thead><tr><th>Vous écrivez</th><th>Vous recevez</th><th>Mesuré</th></tr></thead><tbody>" + "".join(f'<tr><td>« {q} »</td><td>{r}</td><td class="n">{mesuree(n)}</td></tr>' for q, r, n in lire(SRC / "demandes.json")) + "</tbody></table>"
def demandes_md(): return "| Vous écrivez | Vous recevez | Mesuré |\n|---|---|---|\n" + "\n".join(f"| « {q} » | {r} | {mesuree(n)} |" for q, r, n in lire(SRC / "demandes.json"))
def replier(titre, corps): return f"<details>\n<summary>{titre}</summary>\n\n{corps}\n\n</details>"
def liste_methodes():
    s = []
    for d in dict.fromkeys(c["domaine"] for c in INV["competences"]):
        l = [c["nom"] for c in INV["competences"] if c["domaine"] == d]
        s.append(replier(f"<b>{d}</b>, {len(l)}", "| Méthode | Elle sert à |\n|---|---|\n" + "\n".join(f"| [`{n}`](fondateur/skills/fondateur/modules/{n}.md) | {LIBELLES[n]} |" for n in l)))
    return "\n".join(s)
def lignes_outils():
    t = (F / "references/outils-code.md").read_text(encoding="utf-8"); t = t[t.index("## 2."):t.index("## 3.")]
    return [[c.strip() for c in re.split(r"(?<!\\)\|", x)[1:-1]] for x in t.split("\n") if x.startswith("| ") and not x.startswith("| Besoin")]
def liste_outils():
    l = lignes_outils(); return replier(f"<b>Un besoin, un outil</b> : {len(l)} commandes", "| Besoin | Commande |\n|---|---|\n" + "\n".join(f"| {x[0]} | {x[1]} |" for x in l))
def outils():
    """Le tableau « Un besoin, un outil » de la fiche, sans ses mises en garde."""
    return tableau(["Besoin", "Commande"], [[md(x[0]), md(x[1])] for x in lignes_outils()], "outils")
def longueur(n): return (R.get(n) or rapport.CONV[n])["duree_s"]
def evenements(n):
    e = lire(piece(n, "echanges", ".json"))
    if longueur(n) < e[-1]["s"]: sys.exit(f"documents.py : {n} durerait {longueur(n)} s, mais ses échanges vont jusqu'à {e[-1]['s']} s")
    return e
def passages(n):
    """(rôle, début, fin, rang, agent) de chaque passage d'un agent, lus dans les échanges. « agent » distingue deux agents du même rôle : developpeur#1, developpeur#2."""
    ouverts, sortie, rangs = {}, [], {}
    for e in evenements(n):
        qui = e.get("agent") or (e["de"] if e["nature"].startswith("rapport") else e["a"]) + "#1"; role = qui.split("#")[0]
        if role not in AGENTS: continue
        if e["nature"].startswith("rapport"):
            if qui in ouverts: rangs[role] = rangs.get(role, 0) + 1; sortie.append((role, ouverts.pop(qui), e["s"], rangs[role], qui))
        else: ouverts.setdefault(qui, e["s"])
    return sortie
def chronologie(n, *mots):
    """Une ligne par agent, une barre par passage, à l'échelle du temps réel. Les mots disent ce que chacun rend : « developpeur#1 = le serveur / developpeur#2 = le site »."""
    b = sorted(passages(n), key=lambda x: x[1]); fin = longueur(n); rend = dict(x.split(" = ", 1) for x in " ".join(mots).split(" / ") if " = " in x); qui = list(dict.fromkeys(x[4] for x in b))
    if set(qui) != set(rend): sys.exit(f"documents.py : {n}, agents sans texte {[a for a in qui if a not in rend]}, textes sans agent {[a for a in rend if a not in qui]} ; dans l'ordre : {', '.join(qui)}")
    ligne = lambda f, nom, texte, barres: f'<div class="ligne"><i class="f {f}"></i><p><b>{nom}</b><small>{texte}</small></p><div class="piste">{barres}</div></div>'
    s = ligne("p", "PDG", "cadre, transmet, conclut", '<div class="barre p" style="left:0;width:100%"></div>')
    if n not in R:  # une conversation : la personne y est aussi, avec ses réponses, puis le moment où elle a de quoi essayer
        m, essai = entretien(n), instant(n, "essai", False); gestes = [x["s"] for x in m if x["quoi"] in ("demande", "reponse", "ajout") and x["s"] < essai]
        s = ligne("v", "Vous", "vos réponses, votre choix, puis l'essai", "".join(f'<div class="barre v" style="left:{t / fin * 100:.2f}%;width:.9%"></div>' for t in gestes) + f'<div class="barre v essai" style="left:{essai / fin * 100:.2f}%;width:{(1 - essai / fin) * 100:.2f}%"></div>') + s
    for a in qui:
        f = fonction(a.split("#")[0]); s += ligne(f, nom_agent(a.split("#")[0]), rend[a], "".join(f'<div class="barre {f}" style="left:{x[1] / fin * 100:.2f}%;width:{max((x[2] - x[1]) / fin * 100, .5):.2f}%"></div>' for x in b if x[4] == a))
    pas = next(p for p in (30, 60, 120, 300, 600, 900, 1200, 1800) if fin / p <= 8)
    return s + '<div class="axe">' + "".join(f'<span style="left:min({t / fin * 100:.2f}%, calc(100% - 28px))">{duree(t) if t else "0"}</span>' for t in range(0, int(fin) + 1, pas)) + "</div>"
def fichier(chemin): return (SRC / chemin).read_text(encoding="utf-8")
def agents_de(n):
    """Agents différents d'une session, dans l'ordre où ils sont entrés, sans le préfixe du plug-in."""
    return list(dict.fromkeys((a[0] if isinstance(a, list) else a).split(":")[-1] for a in R[n]["agents"]))
def troupe(n): return "".join(f'<i class="f {f}"></i>' for f in ["p"] + sorted((fonction(a) for a in agents_de(n)), key="drcp".index))
def arche(largeur, piles, cote, quoi="", hauteur=0):
    """L'arche de l'icône, dessinée : « piles » pierres droites et « cote » pierres courbes de chaque côté, la clef au milieu. « agents » : une pierre par agent, marquée de sa fonction ; l'aiguilleur, qui trie pour le PDG, est sur la clef avec lui."""
    piles, cote = int(piles), int(cote); R1, r1, g = 366, 214 if cote < 5 else 252, 9 if cote < 5 else 7
    clef = 180 / (2 * cote + 1) if cote < 5 else 17; pas = (180 - clef) / (2 * cote); xy = lambda ray, a: (ray * math.cos(math.radians(a)), -ray * math.sin(math.radians(a)))
    def secteur(a1, a2, R, r):
        e = lambda ray: math.degrees(math.asin(g / 2 / ray)); A, B, C, D = xy(R, a1 - e(R)), xy(R, a2 + e(R)), xy(r, a2 + e(r)), xy(r, a1 - e(r))
        return f"M{A[0]:.1f} {A[1]:.1f}A{R} {R} 0 0 1 {B[0]:.1f} {B[1]:.1f}L{C[0]:.1f} {C[1]:.1f}A{r} {r} 0 0 0 {D[0]:.1f} {D[1]:.1f}Z"
    ep = R1 - r1; h = int(hauteur) or (172 if cote < 5 else 92); pierres, centres = [], []
    for i in range(piles): pierres.append(f"M{-R1} {g / 2 + (piles - 1 - i) * (h + g):.1f}h{ep}v{h}h{-ep}z"); centres.append((-R1 + ep / 2, g / 2 + (piles - 1 - i) * (h + g) + h / 2))
    for i in range(cote): a = 180 - i * pas; pierres.append(secteur(a, a - pas, R1, r1)); centres.append(xy((R1 + r1) / 2, a - pas / 2))
    droite = []
    for i in range(cote): a = 90 - clef / 2 - i * pas; pierres.append(secteur(a, a - pas, R1, r1)); centres.append(xy((R1 + r1) / 2, a - pas / 2))
    for i in range(piles): pierres.append(f"M{r1} {g / 2 + i * (h + g):.1f}h{ep}v{h}h{-ep}z"); centres.append((r1 + ep / 2, g / 2 + i * (h + g) + h / 2))
    bas = piles * (h + g) - g / 2; saillie = 58 if cote < 5 else 40; H = R1 + saillie + bas; s = f'<svg viewBox="{-R1} {-R1 - saillie} {2 * R1} {H:.0f}" width="{largeur}" height="{int(largeur) * H / (2 * R1):.0f}" aria-hidden="true">'
    s += f'<path fill="var(--pierre)" stroke="var(--contour,none)" stroke-width="5" d="{"".join(pierres)}"/><path fill="var(--clef)" stroke="var(--contour,none)" stroke-width="5" d="{secteur(90 + clef / 2, 90 - clef / 2, R1 + saillie, r1)}"/>'
    if quoi:
        ordre = [f for f in "drc" for a in FONCTIONS[f] if a != "aiguilleur"]; ordre.append("d"); centres.append((0, -(R1 + saillie + r1) / 2))
        if len(ordre) != len(centres): sys.exit(f"documents.py : {len(centres)} pierres pour {len(ordre)} agents")
        for f, (x, y) in zip(ordre, centres):
            c = {"d": "#2a55a3", "r": "#a33f27", "c": "#1a6a4b"}[f]; s += {"d": f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="{c}"/>', "r": f'<rect x="{x - 17:.1f}" y="{y - 17:.1f}" width="34" height="34" rx="3" fill="{c}"/>', "c": f'<rect x="{x - 16:.1f}" y="{y - 16:.1f}" width="32" height="32" rx="2" fill="{c}" transform="rotate(45 {x:.1f} {y:.1f})"/>'}[f]
    return s + "</svg>"
def recueil(n):
    registre = piece(n, "registres", ".md")  # la liste des défauts tenue par l'équipe, copiée de .fondateur/corrections.md
    return (registre.read_text(encoding="utf-8") if registre.is_file() else "") + "\n".join([e["texte"] for e in evenements(n)] + [json.dumps(R[n]["defauts"], ensure_ascii=False), R[n].get("reponse", "")])
def cite(n, *mots):
    """La phrase, seulement si elle se trouve telle quelle dans les preuves de la session."""
    p = " ".join(mots); net = lambda t: re.sub(r"[\s*`]+", " ", t.replace("\u00a0", " ").replace("\u202f", " ").replace('\\"', '"'))
    if net(p) not in net(recueil(n)): sys.exit(f"documents.py : « {p} » n'est pas dans les preuves de {n}")
    return p
def moment(n, a, rang):
    x = [p for p in passages(n) if p[0] == a and p[3] == int(rang)][0]; return f"de {duree(x[1])} à {duree(x[2])}"
def entretien(n): return lire(P / "conversations" / f"{n}.json")["moments"]
def instant(n, quoi, lisible=True):
    """Quand cela arrive dans une conversation jouée : la première question, le choix du style, le moment où la première version s'essaie, celui où elle est livrée."""
    m = entretien(n); q = [x["s"] for x in m if x["quoi"] == "question"]; debut = next((x["s"] for x in m if x["quoi"] == "construction"), None)
    s = {"question": lambda: q[0], "styles": lambda: q[-1], "essai": lambda: next(x["s"] for x in m if debut and x["quoi"] == "dit" and x["s"] > debut and re.search(r"index\.html|double-clic|ouvre", x["texte"], re.I)),
         "livraison": lambda: [x["s"] for x in m if x["quoi"] == "dit" and x["s"] < next(y["s"] for y in m if debut and y["s"] > debut and y["quoi"] in ("réponse écrite", "fini"))][-1]}[quoi]()
    return duree(s) if lisible else s
def carte(n, rang, numero):
    """Une question posée dans une conversation jouée, avec la réponse choisie."""
    m = entretien(n); cartes = [x for x in m if x["quoi"] == "question"]; x = cartes[-1 if rang == "derniere" else int(rang) - 1]; q = x["questions"][int(numero) - 1]
    pris = next(y["reponses"] for y in m if y["quoi"] == "reponse" and y["s"] >= x["s"])[q["question"]]; net = lambda t: re.sub(r"\s*\(.*?\)", "", t)
    return f'<div class="carte"><b>{html.escape(re.sub(r"[?].*", "?", net(q["question"])))}</b><ul class="choix">' + "".join(f'<li{" class=pris" if net(c) in net(str(pris)) else ""}>{html.escape(net(c))}</li>' for c in q["choix"]) + "</ul></div>"
def defauts(n): return str(len(R[n]["defauts"]))
def lignes_vitesse():
    """Les mêmes demandes sans Fondateur, avec lui sans agents, et avec lui tel quel : voir « Avec et sans Fondateur » dans le rapport."""
    c, l, a = lire(P / "comparaison.json")["TOTAL"], lire(P / "comparaison-longues.json")["api-ouverture"], lire(P / "aveugle.json")
    g, q = ("seul", "rapide", "défaut"), ("seul", "rapide", "equipe"); moyenne = lambda s: duree(sum(s) / len(s)); court = lambda s: f"{s} s" if s < 90 else duree(s)
    return [["Neuf petites demandes de code, en moyenne"] + [court(c[x]["duree_moyenne_s"]) for x in g], ["Elles sont faites avec toutes les précautions"] + [f"{c[x]['justes']} fois sur {c[x]['sessions']}" for x in g],
            ["Préparer une API à ouvrir au public"] + [moyenne(l[x]["durees_s"]) for x in g], ["Défauts graves laissés dans cette API, aux deux essais"] + [" et ".join(str(x["grave"]) for x in a["api-ouverture"][y]) for y in q], ["Défauts graves laissés en tout, dans six gros travaux"] + [str(sum(x["grave"] for d in a.values() for x in d[y])) for y in q]]
def moyenne_en(x):
    """Durée moyenne des neuf petites demandes de code, pour la partie anglaise : seul, rapide ou défaut."""
    s = lire(P / "comparaison.json")["TOTAL"][x]["duree_moyenne_s"]; return f"{s} s" if s < 60 else f"{s // 60} min {s % 60:02d} s"
def graves(x): return str(sum(y["grave"] for d in lire(P / "aveugle.json").values() for y in d[x]))  # défauts graves laissés dans les six gros travaux : seul, rapide ou equipe
def vitesse(): return tableau(["", "Claude seul", "Fondateur, « fais simple, sans agents »", "Fondateur, tel quel"], [[f"<b>{x[0]}</b>", *x[1:]] for x in lignes_vitesse()], "vitesse")
def vitesse_md(): return "| | Claude seul | Fondateur, « fais simple, sans agents » | Fondateur, tel quel |\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(x) + " |" for x in lignes_vitesse())
VALEURS = {"total": total, "correctif": correctif, "parcours": parcours, "programme": programme, "sommaire": sommaire, "renvoi": renvoi, "sortie": sortie, "image": image, "demandes": demandes, "demandes-md": demandes_md, "liste-methodes": liste_methodes, "liste-outils": liste_outils, "arche": arche, "cite": cite, "moment": moment, "defauts": defauts, "vitesse": vitesse, "vitesse-md": vitesse_md, "mesuree-en": mesuree_en, "moyenne-en": moyenne_en, "graves": graves, "version": lambda: VERSION, "depot": lambda: INV["depot"], "nombre": nombre, "duree": lambda n: duree(R[n]["duree_s"]), "lancements": lambda n: str(len(agents_de(n))), "troupe": troupe,
           "instant": instant, "carte": carte, "methodes": methodes, "outils": outils, "chronologie": chronologie, "schema": lambda n: remplir(fichier(f"schemas/{n}.html")), "mesure": lambda *c: mesure(*c)}
def mesure(cle):
    m = lire(P / "mesures.json"); return str(m[cle])
def remplir(t):
    if (m := re.search(r"\[À ÉCRIRE[^\]]*\]", t)): sys.exit(f"documents.py : passage encore à écrire, {m[0]}")
    def un(m):
        mots = m[1].split()
        if mots[0] not in VALEURS: sys.exit(f"documents.py : valeur inconnue « {m[1]} »")
        try: return VALEURS[mots[0]](*mots[1:])
        except (KeyError, FileNotFoundError) as e: sys.exit(f"documents.py : « {m[1]} » introuvable dans {P} ({type(e).__name__} {e})")
    return re.sub(r"\{\{([^}]+)\}\}", un, t)
def espaces(t):
    """Espaces insécables du français, dans le texte seulement : ni balises, ni code."""
    def texte(x):
        x = re.sub(r"« ", "«\u00a0", x); x = re.sub(r" (»|:)", "\u00a0\\1", x); x = re.sub(r" ([;?!])", "\u202f\\1", x)
        x = re.sub(r"(\d) (\d{3})(?!\d)", "\\1\u202f\\2", x); x = re.sub(r"(\d) (€|%|s\b|min\b|h\b|px\b|Ko\b|Mo\b|agents?\b|méthodes?\b|parcours\b)", "\\1\u00a0\\2", x); return re.sub(r"(min) (\d\d)\b", "\\1\u00a0\\2", x)
    morceaux = re.split(r"(<style[\s\S]*?</style>|<pre[\s\S]*?</pre>|<code[\s\S]*?</code>|<[^>]+>|^```[\s\S]*?^```|`[^`\n]+`|\]\([^)\s]+\))", t, flags=re.M)
    return "".join(m if i % 2 else texte(m) for i, m in enumerate(morceaux))
def page(corps, theme="clair", style=""): return f'<!doctype html><html lang="fr" data-theme="{theme}"><head><meta charset="utf-8"><title>Fondateur {VERSION}, le guide</title><base href="{SRC.as_uri()}/"><link rel="stylesheet" href="{(SRC / "style.css").as_uri()}"><style>{style}</style></head><body>{espaces(remplir(corps))}</body></html>'
def accueil():
    """README.md du dépôt, depuis docs/source/accueil.md. Les liens sont contrôlés par construire.py."""
    t = espaces(remplir((SRC / "accueil.md").read_text(encoding="utf-8"))); (A / "README.md").write_text(t, encoding="utf-8"); print(f"README.md{' ' * 17}{len(t)} caractères")
def alleger(p):
    """Un schéma n'a que des aplats : 256 couleurs suffisent et divisent son poids par trois."""
    try: from PIL import Image
    except ImportError: return
    i = Image.open(p).convert("RGBA"); q = i.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); q.save(p, optimize=True)
def main():
    schemas = [p.stem for p in sorted((SRC / "schemas").glob("*.html"))]; travaux = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for n in schemas:
            if SEUL and n not in SEUL: continue
            for theme in ("clair",) if n in UNE_VERSION else ("clair", "sombre"):
                f = t / f"{n}-{theme}.html"; f.write_text(page(fichier(f"schemas/{n}.html"), theme, "body{background:transparent}"), encoding="utf-8")
                travaux.append({"page": f.as_uri(), "png": str(A / f"docs/schemas/{n}{'' if theme == 'clair' else '-sombre'}.png"), "pdf": str(t / f"{n}.pdf") if theme == "clair" else None, "svg": str(A / f"docs/schemas/{n}.svg")})
        if (SRC / "guide.html").is_file() and (not SEUL or "guide" in SEUL):
            f = t / "guide.html"; f.write_text(page(fichier("guide.html"), "clair", (SRC / "guide.css").read_text(encoding="utf-8")), encoding="utf-8"); travaux.append({"guide": f.as_uri(), "pdf": str(A / "docs/guide-fondateur.pdf")})
        (t / "travaux.json").write_text(json.dumps(travaux)); (A / "docs/schemas").mkdir(exist_ok=True)
        r = subprocess.run(["node", str(Path(__file__).with_name("documents.mjs")), str(t / "travaux.json")]); 
        if r.returncode: return r.returncode
        for w in travaux:
            if w.get("png"): alleger(w["png"])
            if w.get("svg") and w["pdf"]: subprocess.run(["pdftocairo", "-svg", w["pdf"], w["svg"]], check=True)
    if (SRC / "accueil.md").is_file() and (not SEUL or "accueil" in SEUL): accueil()
    return 0
if __name__ == "__main__": sys.exit(main())

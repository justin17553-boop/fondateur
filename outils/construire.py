#!/usr/bin/env python3
"""Valide fondateur/ et tout ce qui sera publié, puis construit deux ZIP reproductibles et leurs empreintes.

  dist/fondateur-<version>.zip              pour Claude Code : le dossier fondateur/ tel quel, SKILL.md à sa racine
  dist/fondateur-<version>-application.zip  pour l'application Claude : mêmes fichiers, le skill dans skills/fondateur/
  dist/fondateur.plugin                     les fichiers du précédent, sans dossier autour : le format du bouton « Save plugin »

  construire.py [--valider]

outils/inventaire.json décrit les modules et les rôles. modules/INDEX.md en est tiré : construire.py le réécrit, --valider le compare.
Des noms à ne jamais publier (personne, entreprise, client) peuvent être passés par la variable
FONDATEUR_NOMS_PRIVES, séparés par des virgules. Ils ne sont écrits dans aucun fichier.
"""
import hashlib, json, os, re, sys, zipfile
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
R = Path(__file__).resolve().parent.parent
F = R / "fondateur"
defauts = []
def d(m): defauts.append(m)
def lire(p): return (F / p if isinstance(p, str) else p).read_text(encoding="utf-8", errors="replace")
IGNORES = {".git", "__pycache__", "node_modules"}
BINAIRES = {".png", ".jpg", ".woff2", ".zip", ".plugin", ".xlsx", ".docx", ".pptx", ".pdf"}
def lister(racine): return sorted(p for p in racine.rglob("*") if p.is_file() and not IGNORES & set(p.relative_to(racine).parts))
def entete(p):
    m = re.match(r"---\n(.*?)\n---\n", lire(p), re.S)
    return dict(re.findall(r"^([\w-]+): *\"?(.*?)\"?$", m[1], re.M)) if m else {}
# --- Index des modules, tiré de l'inventaire
INV = json.loads((R / "outils/inventaire.json").read_text(encoding="utf-8"))
def index():
    t = ["# Index des modules", "", f"{len(INV['competences'])} modules, un métier précis par fichier. Ouvre celui dont la situation correspond à la demande, un à trois en général. Les trois rôles : qui décide → qui exécute → qui contrôle. « PDG » : toi, la session principale.", ""]
    for domaine in dict.fromkeys(c["domaine"] for c in INV["competences"]):
        t += [f"## {domaine}", "", "| Fichier | Ouvre-le quand | Équipe |", "|---|---|---|"]
        t += [f"| `{c['nom']}.md` | {'**Seulement si l’utilisateur le demande.** '.replace('’', chr(39)) if c.get('manuel') else ''}{c['declencheur'][0].upper() + c['declencheur'][1:]} | {c['specialiste']} → {c['executant']} → {c['controleur']} |" for c in INV["competences"] if c["domaine"] == domaine] + [""]
    return "\n".join(t).rstrip() + "\n"
if "--valider" not in sys.argv: (F / "modules/INDEX.md").write_text(index(), encoding="utf-8")
elif not (F / "modules/INDEX.md").is_file() or lire("modules/INDEX.md") != index(): d("modules/INDEX.md n'est plus celui de l'inventaire : lancer construire.py")
fichiers = lister(F)
s = entete(F / "SKILL.md")
if s.get("name") != F.name: d("name différent du dossier")
if not 0 < len(s.get("description", "")) <= 1024: d(f"description : {len(s.get('description',''))} caractères")
if len(lire("SKILL.md").splitlines()) > 500: d("SKILL.md trop long")
v = json.loads(lire(".claude-plugin/plugin.json"))["version"]
if f'version: "{v}"' not in lire("SKILL.md") or any(f"fondateur-{v}{x}.zip" not in lire("README.md") for x in ("", "-application")): d("versions incohérentes")
# --- Liens entre fichiers : toute mention d'un .md, .py ou .mjs interne doit exister.
noms = {p.name for p in fichiers} | {p.relative_to(F).as_posix() for p in fichiers}
# Fichiers que la méthode fait écrire dans le projet de l'utilisateur, ou exemples cités dans une leçon.
externes = set(INV["fichiers_du_projet"])
for p in fichiers:
    if p.suffix != ".md" or p.name in ("SOURCES.md", "THIRD_PARTY_NOTICES.md"): continue
    for ref in re.findall(r"`(?:<[^>`]*>/)?((?:references/|scripts/|agents/|modules/)?[\w-]+\.(?:md|py|mjs))`", lire(p)):
        if ref not in noms and ref not in externes: d(f"{p.relative_to(F)} : référence cassée {ref}")
# --- Outils téléchargés : la version est écrite dans la commande, la même partout. Sinon, npx et uvx prennent la dernière parue, même piégée.
versions = {}
for p in fichiers:
    for o in re.findall(r"""(?m)(?:^|[`"])(?:npx --yes(?: --package)?|npm create --yes|uvx(?: --from)?) ([^\s`"]+)""", lire(p)) if p.suffix in (".md", ".py", ".mjs") else []:
        x = re.fullmatch(r"((?:@[\w-]+/)?[\w.-]+)(?:@|==)(\d[\w.]*)", o)
        if x: versions.setdefault(x[1], {}).setdefault(x[2], p.relative_to(F).as_posix())
        else: d(f"{p.relative_to(F)} : « {o} » téléchargé sans version fixée")
for n, l in versions.items():
    if len(l) > 1: d(f"{n} : plusieurs versions {l}")
# --- Agents : en-tête, présence dans le tableau des rôles, droits.
agents = {p.stem for p in (F / "agents").glob("*.md")}
droits = {a: entete(F / "agents" / f"{a}.md").get("tools", "") for a in agents}
for a in sorted(agents):
    e = entete(F / "agents" / f"{a}.md")
    if e.get("name") != a or not e.get("description") or not e.get("tools"): d(f"agent {a} : en-tête incomplet")
    if f"| `{a}` |" not in lire("references/relais.md"): d(f"agent {a} absent du tableau de relais.md")
    if len(e.get("description", "")) > 260: d(f"agent {a} : description de {len(e['description'])} caractères")
# --- Modèles : jamais plus que la session, champs connus de Claude Code, et le tableau de modeles.md dit la même chose que les fiches.
NIVEAUX = {"celui de la session, Opus au plus": "", "Sonnet": "sonnet", "Haiku": "haiku"}
tableau = {a.strip(): NIVEAUX[n] for n, noms_ in re.findall(r"(?m)^\| (celui de la session, Opus au plus|Sonnet|Haiku) \| ([\w, -]+) \|", lire("references/modeles.md")) for a in noms_.split(",")}
for a in sorted(agents):
    e = entete(F / "agents" / f"{a}.md")
    if e.get("model", "") not in ("", "sonnet", "haiku"): d(f"agent {a} : modèle « {e['model']} », alors qu'une fiche ne dépasse jamais la session")
    if e.get("effort", "medium") not in ("low", "medium", "high"): d(f"agent {a} : effort « {e['effort']} » au-delà de high")
    if x := set(e) - {"name", "description", "tools", "model", "effort", "maxTurns"}: d(f"agent {a} : champ que Fondateur n'emploie pas : {', '.join(sorted(x))}")
    if tableau.get(a) != e.get("model", ""): d(f"agent {a} : modeles.md dit « {tableau.get(a, 'rien')} », sa fiche « {e.get('model', '')} »")
for a, interdits in INV["droits_interdits"].items():
    if t := re.search(interdits, droits.get(a, "")): d(f"{a} ne doit pas avoir l'outil {t[0]}")
# --- Modules : inventaire complet, forme, équipe connue, atteignables depuis un parcours et un rôle.
modules = {p.stem for p in (F / "modules").glob("*.md")} - {"INDEX"}
comp = {c["nom"]: c for c in INV["competences"]}
if modules != set(comp): d(f"modules sans inventaire : {sorted(modules - set(comp))} ; inventaire sans module : {sorted(set(comp) - modules)}")
if len(comp) != INV["nombre_attendu"]: d(f"{len(comp)} compétences dans l'inventaire, {INV['nombre_attendu']} attendues")
def cites(p): return set(re.findall(r"^\| `([\w-]+)\.md` \|", lire(p), re.M))
par_reference = {p.name: cites(p) & modules for p in (F / "references").glob("*.md")}
par_agent = {a: cites(F / "agents" / f"{a}.md") & modules for a in agents}
for m in sorted(modules & set(comp)):
    t = lire(f"modules/{m}.md"); c = comp[m]
    for quoi, motif in (("titre", rf"\A# {m} : \S"), ("déclencheur", r"^\*\*Ouvre ce module quand\*\*"), ("entrées et livrable", r"^\*\*Entrées\*\*.*\*\*Livrable\*\*"), ("équipe", r"^\*\*Équipe\*\*"), ("contrôle", r"^## Contrôle$"), ("origine", r"^\*[^*].*\*\s*\Z")):
        if not re.search(motif, t, re.M | re.S if quoi == "entrées et livrable" else re.M): d(f"modules/{m}.md : {quoi} absent")
    if not 2500 <= len(t) <= 10500: d(f"modules/{m}.md : {len(t)} caractères")
    if not any(m in x for x in par_reference.values()): d(f"modules/{m}.md : aucun parcours n'y mène")
    equipe = re.findall(r"`([a-z-]+)`", (re.search(r"^\*\*Équipe\*\*.*$", t, re.M) or [""])[0])
    if inconnus := [x for x in equipe if x not in agents]: d(f"modules/{m}.md : rôle inconnu {inconnus}")
    for champ in ("specialiste", "executant", "controleur"):
        if c[champ] not in agents | {"PDG", "utilisateur"}: d(f"inventaire, {m} : {champ} inconnu « {c[champ]} »")
        elif c[champ] in agents and c[champ] not in equipe: d(f"modules/{m}.md : {c[champ]} ({champ} dans l'inventaire) absent de la ligne Équipe")
    if c["controleur"] in (c["specialiste"], c["executant"]) and m not in INV["controle_par_nature"]: d(f"inventaire, {m} : {c['controleur']} contrôle son propre travail")
    if c["specialiste"] in agents and m not in par_agent[c["specialiste"]]: d(f"agents/{c['specialiste']}.md ne cite pas {m}, dont il décide")
# --- Rôles d'origine : tous couverts par un agent qui existe.
if len(INV["roles"]) != INV["roles_attendus"]: d(f"{len(INV['roles'])} rôles d'origine, {INV['roles_attendus']} attendus")
for r in INV["roles"]:
    if not r["agents"] or set(r["agents"]) - agents - {"PDG"}: d(f"rôle d'origine {r['nom']} : non couvert ({r['agents']})")
# --- Parcours : chaque référence est atteignable depuis le catalogue ou SKILL.md, et chaque ligne du catalogue nomme des rôles connus.
acces = lire("references/catalogue.md") + lire("SKILL.md")
for p in (F / "references").glob("*.md"):
    if p.name not in acces and f"`{p.stem}`" not in acces: d(f"référence orpheline : {p.name}")
lignes = lambda f, n: [[c.strip() for c in l.strip().strip("|").split("|")] for l in lire(f).splitlines() if l.strip().startswith("|") and l.count("|") == n]
for l in lignes("references/catalogue.md", 7):
    for r in re.findall(r"\b(?:chef-produit|client-mystere|auditeur-telephone|contre-verificateur|[a-z]{6,})\b", l[3]) if "→" in l[3] else []:
        if r not in agents and r in INV["mots_proches_d_un_role"]: d(f"catalogue, {l[0]} : rôle inconnu {r}")
# --- Composants facultatifs : SKILL.md ne nomme que ceux d'extensions.md, donnés à des rôles connus.
def composants(texte): return set(re.findall(r"\b(?:docx|pdf|pptx|xlsx|[a-z][a-z0-9]*(?:-[a-z0-9]+)+|superpowers|prospecting|copywriting|DuckDB|Mermaid|Remotion|Zephyr|KiCad)\b", texte))
connus = composants(lire("references/extensions.md"))
parcours = [l for l in lignes("SKILL.md", 5) if l[1].startswith("`")]
aiguilles = set()
if len(parcours) != 18: d(f"SKILL.md : {len(parcours)} parcours lus dans le tableau, 18 attendus")
for l in parcours:
    if not (F / f"references/{l[1].strip('`')}.md").is_file(): d(f"SKILL.md : référence {l[1]} introuvable")
    cites = {m for cas in l[2].split(";") for m in re.split(r"[\s,]+", cas.partition("→")[2]) if m}
    if x := cites - set(comp): d(f"SKILL.md, {l[0]} : module inconnu {sorted(x)}")
    if not cites: d(f"SKILL.md, {l[0]} : aucun module nommé")
    aiguilles |= cites
    if composants(l[3]) - connus: d(f"SKILL.md nomme un composant absent d'extensions.md : {sorted(composants(l[3]) - connus)}")
if x := set(comp) - aiguilles: d(f"SKILL.md : modules absents du tableau d'aiguillage {sorted(x)}")
for l in lignes("references/extensions.md", 6)[2:]:
    if l[2] not in ("Rôle", "---") and (x := {r.strip() for r in l[2].split(",")} - agents - {"PDG", "PDG avec accord"}): d(f"extensions.md, {l[0]} : rôle inconnu {sorted(x)}")
# --- Attributions : tout module adapté a sa source dans SOURCES.md et son auteur dans THIRD_PARTY_NOTICES.md.
sources, avis = lire("SOURCES.md"), lire("THIRD_PARTY_NOTICES.md")
for m, c in comp.items():
    for x in c["sources"]:
        if x["depot"] not in sources or x["commit"][:12] not in sources: d(f"SOURCES.md : {x['depot']} ({x['commit'][:12]}) absent, repris par {m}")
        if x["depot"] not in avis: d(f"THIRD_PARTY_NOTICES.md : {x['depot']} absent, repris par {m}")
    if any("BY-SA" in x["licence"] for x in c["sources"]) and "CC BY-SA 4.0" not in lire(f"modules/{m}.md"): d(f"modules/{m}.md : licence CC BY-SA 4.0 non indiquée")
# --- Le README du paquet donne un catalogue minimal : mêmes noms et même dossier que celui du dépôt, qui peut avoir plus de champs pour être trouvé.
bloc = re.search(r"```json\n(.*?)\n```", lire("README.md"), re.S); noyau = lambda c: (c["name"], c["owner"], [(x["name"], x["source"]) for x in c["plugins"]])
if not bloc or noyau(json.loads(bloc[1])) != noyau(json.loads((R / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))): d("README : fichier de catalogue différent de .claude-plugin/marketplace.json")
# --- Le dépôt : page d'accueil, journal des versions et liens suivent la version du paquet.
if f"## {v}" not in lire(R / "CHANGELOG.md"): d(f"CHANGELOG.md : version {v} absente")
if f"marketplace add {INV['depot']}\n" not in lire(R / "README.md"): d(f"README.md de l'atelier : la commande d'installation ne donne pas l'adresse {INV['depot']}")
if f"fondateur-{v}.zip" not in lire(R / "README.md"): d(f"README.md de l'atelier : fondateur-{v}.zip non cité")
for p in [R / n for n in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "RAPPORT-RECETTE.md", "exemples/README.md", "recette/README.md")] + sorted((R / "fondateur").rglob("*.md")):
    for cible in re.findall(r"""\]\((?!https?:|#|mailto:)([^)#\s]+)|(?:src|srcset|href)="(?!https?:|#)([^"#]+)\"""", re.sub(r"```.*?```|`[^`]*`", "", lire(p), flags=re.S)):
        c = p.parent / (cible[0] or cible[1])  # un ZIP au numéro neuf n'existe pas encore quand on le construit
        if not c.exists() and ("--valider" in sys.argv or c not in (R / f"dist/fondateur-{v}.zip", R / f"dist/fondateur-{v}-application.zip")): d(f"{p.relative_to(R)} : lien mort {cible[0] or cible[1]}")
# --- Une barre verticale dans du code coupe la cellule d'un tableau sur GitHub, même entre accents graves.
for p in [R / n for n in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "RAPPORT-RECETTE.md", "exemples/README.md", "recette/README.md")] + sorted(F.rglob("*.md")):
    for i, l in enumerate(re.sub(r"```.*?```", lambda m: "\n" * m[0].count("\n"), lire(p), flags=re.S).splitlines(), 1):
        if l.lstrip().startswith("|") and (x := next((c for c in re.findall(r"`[^`]+`", l) if re.search(r"(?<!\\)\|", c)), None)): d(f"{p.relative_to(R)}, ligne {i} : cellule coupée, barre verticale dans {x[:40]}")
# --- Données privées et secrets, dans le paquet et dans tout ce qui l'accompagne.
prives = [n.strip() for n in os.environ.get("FONDATEUR_NOMS_PRIVES", "").split(",") if n.strip()]
motifs = {"adresse e-mail": r"[\w.+-]+@(?!example|exemple\.|c\.fr\b|[\w.-]*\.(?:example|invalid|test)\b)[\w-]+\.[a-z]{2,}", "chemin privé": r"/(?:home|Users|root)/\w+|/tmp/[c]laude", "secret": r"sk-[A-Za-z0-9]{16,}|gh[pousr]_\w{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|xox[bap]-"}
if prives: motifs["nom privé"] = r"(?i)(?<![a-z])(?:" + "|".join(map(re.escape, prives)) + r")(?![a-z])"  # le mot entier : un identifiant GitHub public qui le contient n'est pas un nom privé
def blocs_png(o):
    trouves, i = set(), 8
    while i + 8 <= len(o): trouves.add(o[i + 4:i + 8]); i += 12 + int.from_bytes(o[i:i + 4], "big")
    return trouves
publies = lister(R)
# Un outil lancé au mauvais endroit laisse un fichier à la racine (un package-lock.json vide, par exemple), qui partirait avec le dépôt.
ATTENDUS = {".claude-plugin", ".gitattributes", ".github", ".gitignore", "CHANGELOG.md", "CONTRIBUTING.md", "LICENSE", "RAPPORT-RECETTE.md", "README.md", "SECURITY.md", "dist", "docs", "exemples", "fondateur", "outils", "recette"}
for n in sorted({p.relative_to(R).parts[0] for p in publies} - ATTENDUS): d(f"{n} : inattendu à la racine, retire-le ou ajoute son nom à ATTENDUS")
if x := [str(p.relative_to(R)) for p in publies if p.name == "SKILL.md" and p != R / "fondateur/SKILL.md"]: d(f"{x} : un seul SKILL.md dans le dépôt, sinon un annuaire publierait l'autre à notre nom")
for p in publies:
    if p.suffix in BINAIRES:
        if p.suffix == ".png" and blocs_png(p.read_bytes()) & {b"tEXt", b"iTXt", b"zTXt", b"eXIf"}: d(f"{p.relative_to(R)} : métadonnées dans l'image")
        continue
    texte = lire(p).replace(INV["depot"], "")  # l'adresse publique du dépôt : le seul endroit où le nom du compte a sa place
    for n, m in motifs.items():
        t = re.search(m, texte)
        if t: d(f"{p.relative_to(R)} : {n} ({t[0][:30]})")
    t = re.search(r"(?<!PLAYWRIGHT \?\? ')/(?:srv|tmp|var|opt)/(?!paniers\b|lib/paniers\b|x\.db\b)[\w.-]+", lire(p)) if p.is_relative_to(R / "exemples") else None  # repli après la variable PLAYWRIGHT : laissé, le livrable reste celui qui a été vérifié
    if t: d(f"{p.relative_to(R)} : chemin de la machine de recette ({t[0][:30]})")
for z in sorted((R / "dist").glob("fondateur-*")):
    if not z.name.startswith((f"fondateur-{v}.zip", f"fondateur-{v}-application.zip")): d(f"dist/{z.name} : une autre version que {v}, à retirer")
print(f"{len(publies)} fichiers à publier contrôlés ; noms privés : {'contrôlés' if prives else 'NON CONTRÔLÉS, FONDATEUR_NOMS_PRIVES est vide'}")
print(f"{len(fichiers)} fichiers, {len(agents)} agents, {len(modules)} modules, {len(INV['roles'])} rôles d'origine couverts, {len(defauts)} défaut(s)")
for x in defauts: print("DÉFAUT", x)
if defauts: sys.exit(1)
if "--valider" in sys.argv: sys.exit(0)
def archiver(nom, entrees):
    z = R / "dist" / nom; z.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as a:
        for chemin, p in entrees:
            i = zipfile.ZipInfo(chemin, (2026, 1, 1, 0, 0, 0)); i.external_attr = 0o100644 << 16; i.compress_type = zipfile.ZIP_DEFLATED
            a.writestr(i, p.read_bytes())
    h = hashlib.sha256(z.read_bytes()).hexdigest()
    (z.parent / (z.name + ".sha256")).write_text(f"{h}  {z.name}\n"); print(z, h)
par_nom = {p.relative_to(F).as_posix(): p for p in fichiers}
archiver(f"fondateur-{v}.zip", [("fondateur/" + n, p) for n, p in par_nom.items()])
# L'application cherche le skill dans skills/<nom>/ et les agents à la racine du plug-in. Le skill garde ses fiches de rôle, lues quand aucun agent ne peut être lancé.
racine = [n for n in par_nom if n.startswith((".claude-plugin/", "agents/")) or n in ("LICENSE", "README.md")]
application = [(n, par_nom[n]) for n in racine] + [("skills/fondateur/" + n, p) for n, p in par_nom.items() if not n.startswith(".claude-plugin/")]
archiver(f"fondateur-{v}-application.zip", [("fondateur/" + n, p) for n, p in application])
archiver("fondateur.plugin", application)

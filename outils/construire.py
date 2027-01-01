#!/usr/bin/env python3
"""Valide fondateur/ et tout ce qui sera publié, puis construit un ZIP reproductible et son empreinte.

  dist/fondateur-<version>.zip  le dossier fondateur/ tel quel, pour l'application Claude comme pour Claude Code
  dist/fondateur.plugin         les mêmes fichiers, sans dossier autour : le format du bouton « Save plugin »

fondateur/ est le plug-in : manifeste, notice, agents. fondateur/skills/fondateur/ est le skill. Les fiches des agents s'écrivent dans
fondateur/agents/ ; construire.py les recopie dans le skill, qui les lit lui-même là où aucun agent ne peut être lancé.

  construire.py [--valider]

outils/inventaire.json décrit les modules et les rôles. modules/INDEX.md en est tiré : construire.py le réécrit, --valider le compare.
Des noms à ne jamais publier (personne, entreprise, client) peuvent être passés par la variable
FONDATEUR_NOMS_PRIVES, séparés par des virgules. Ils ne sont écrits dans aucun fichier.
"""
import ast, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
R = Path(__file__).resolve().parent.parent
F = R / "fondateur"; K = F / "skills/fondateur"  # le plug-in, et le skill qu'il contient
defauts = []
def d(m): defauts.append(m)
def lire(p): return (K / p if isinstance(p, str) else p).read_text(encoding="utf-8", errors="replace")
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
COPIES = {K / "agents" / p.name: p for p in sorted((F / "agents").glob("*.md"))} | {K / "LICENSE": F / "LICENSE"}
if "--valider" not in sys.argv:
    (K / "modules/INDEX.md").write_text(index(), encoding="utf-8")
    for p in (K / "agents").glob("*.md"): p.unlink()
    for copie, source in COPIES.items(): copie.parent.mkdir(exist_ok=True); copie.write_bytes(source.read_bytes())
elif not (K / "modules/INDEX.md").is_file() or lire("modules/INDEX.md") != index(): d("modules/INDEX.md n'est plus celui de l'inventaire : lancer construire.py")
for p in set(COPIES) | set((K / "agents").glob("*.md")):
    if p not in COPIES or not p.is_file() or p.read_bytes() != COPIES[p].read_bytes(): d(f"{p.relative_to(R)} n'est plus la copie de fondateur/agents/ : lancer construire.py")
fichiers = lister(F)
s = entete(K / "SKILL.md")
if s.get("name") != K.name: d("name différent du dossier")
if not 0 < len(s.get("description", "")) <= 1024: d(f"description : {len(s.get('description',''))} caractères")
if len(lire("SKILL.md").splitlines()) > 500: d("SKILL.md trop long")
v = json.loads(lire(F / ".claude-plugin/plugin.json"))["version"]
if f'version: "{v}"' not in lire("SKILL.md") or f"**{v}**" not in lire(F / "README.md"): d("versions incohérentes")
# --- Liens entre fichiers : toute mention d'un .md, .py ou .mjs interne doit exister.
noms = {p.name for p in fichiers} | {p.relative_to(x).as_posix() for x in (F, K) for p in fichiers if p.is_relative_to(x)}
# Fichiers que la méthode fait écrire dans le projet de l'utilisateur, ou exemples cités dans une leçon.
externes = set(INV["fichiers_du_projet"])
for p in fichiers:
    if p.suffix != ".md" or p.name in ("SOURCES.md", "THIRD_PARTY_NOTICES.md"): continue
    for ref in re.findall(r"`(?:<[^>`]*>/)?((?:references/|scripts/|agents/|modules/)?[\w-]+\.(?:md|py|mjs))`", lire(p)):
        if ref not in noms and ref not in externes: d(f"{p.relative_to(F)} : référence cassée {ref}")
# --- Rien ne se télécharge ni ne s'installe par une commande du plug-in : un outil absent se demande à la personne. La version essayée est la même partout.
TELECHARGE = re.compile(r"""\bnpx (?!--no-install\b)[-@\w]|\buvx\b|\buv (?:run|add|tool|pip)\b|\bpip3? install\b|\bnpm (?:create|init|exec|install|i|add|update)\b|\b(?:pnpm|yarn) (?:dlx|add|create)\b|\bbunx\b
    |\bbrew install\b|\bgit clone\b|\bnpm config set\b|\bapt(?:-get)? install\b|\bxcode-select --install\b|\bcurl [^|\n]*\| *(?:ba|z)?sh\b|\bcurl [^|\n]*\| *python""", re.X)
essais = {}
for l in lire("references/outils-code.md").splitlines():
    for o, x in re.findall(r"`(?:npx --no-install )?([\w-]+)[^`]*` \([^()]*?(\d+\.\d+(?:\.\d+)*)\)", l) if l.startswith("|") else []: essais[o] = x
for p in fichiers:
    if p.suffix not in (".md", ".py", ".mjs", ".html", ".json") or p.name in ("SOURCES.md", "THIRD_PARTY_NOTICES.md"): continue
    for i, l in enumerate(lire(p).splitlines(), 1):
        if x := TELECHARGE.search(l): d(f"{p.relative_to(F)}, ligne {i} : « {l[max(0, x.start() - 10):x.end() + 30].strip()} » télécharge ou installe ; nomme l'outil et sa version, et demande")
        for o, v_ in essais.items():
            for x in re.findall(rf"`(?:npx --no-install )?{re.escape(o)}\b[^`]*`[^`|]{{0,90}}?\b(\d+\.\d+(?:\.\d+)+)", l):
                if not (v_ + ".").startswith(x + "."): d(f"{p.relative_to(F)}, ligne {i} : {o} {x}, alors qu'outils-code.md dit {v_}")
if len(essais) < 14: d(f"outils-code.md : {len(essais)} outil(s) avec leur version essayée, 14 au moins attendus")
# --- Une correction laisse parfois l'ancien texte à côté du nouveau : une phrase deux fois de suite, ou un extrait de code qui ne se lit plus. Les extraits de shell contiennent des « <à remplir> » : ils ne sont pas lus.
def illisible(langue, c):
    if langue in ("python", "py"):
        try: ast.parse(c)
        except SyntaxError as e: return f"ligne {e.lineno}, {e.msg}"
    elif langue == "json":
        try: json.loads(c)
        except ValueError as e: return str(e)
    elif langue in ("js", "mjs", "javascript") and shutil.which("node"):
        with tempfile.TemporaryDirectory() as x:
            f = Path(x) / "extrait.mjs"; f.write_text(c, encoding="utf-8"); r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
            return next((l for l in r.stderr.splitlines() if "Error" in l), "refusé par node") if r.returncode else ""
    return ""
for p in sorted(F.rglob("*.md")):
    for retrait, langue, c in re.findall(r"^([ \t]*)```(\w+)\n(.*?)^\1```", lire(p), re.S | re.M):
        if x := illisible(langue, "\n".join(l.removeprefix(retrait) for l in c.split("\n"))): d(f"{p.relative_to(F)} : extrait de code {langue} illisible, {x}")
    for i, l in enumerate(lire(p).splitlines(), 1):
        phrases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", l) if len(x.strip()) > 30]
        if x := next((a for a, b in zip(phrases, phrases[1:]) if a == b), None): d(f"{p.relative_to(F)}, ligne {i} : phrase écrite deux fois, « {x[:60]} »")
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
modules = {p.stem for p in (K / "modules").glob("*.md")} - {"INDEX"}
comp = {c["nom"]: c for c in INV["competences"]}
if modules != set(comp): d(f"modules sans inventaire : {sorted(modules - set(comp))} ; inventaire sans module : {sorted(set(comp) - modules)}")
if len(comp) != INV["nombre_attendu"]: d(f"{len(comp)} compétences dans l'inventaire, {INV['nombre_attendu']} attendues")
def cites(p): return set(re.findall(r"^\| `([\w-]+)\.md` \|", lire(p), re.M))
par_reference = {p.name: cites(p) & modules for p in (K / "references").glob("*.md")}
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
for p in (K / "references").glob("*.md"):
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
    if not (K / f"references/{l[1].strip('`')}.md").is_file(): d(f"SKILL.md : référence {l[1]} introuvable")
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
# --- Le catalogue du dépôt mène au plug-in, et dit la même chose que lui.
CAT = json.loads((R / ".claude-plugin/marketplace.json").read_text(encoding="utf-8")); MAN = json.loads(lire(F / ".claude-plugin/plugin.json"))
if [(x["name"], x["source"]) for x in CAT["plugins"]] != [(MAN["name"], "./" + F.name)]: d("marketplace.json : le plug-in ou son dossier n'est pas celui du dépôt")
for k in ("displayName", "description", "homepage", "repository"):
    if CAT["plugins"][0].get(k) != MAN.get(k): d(f"marketplace.json : {k} différent de plugin.json")
# --- Le dépôt : page d'accueil, journal des versions et liens suivent la version du paquet.
if f"## {v}" not in lire(R / "CHANGELOG.md"): d(f"CHANGELOG.md : version {v} absente")
if f"marketplace add {INV['depot']}\n" not in lire(R / "README.md"): d(f"README.md de l'atelier : la commande d'installation ne donne pas l'adresse {INV['depot']}")
if f"fondateur-{v}.zip" not in lire(R / "README.md"): d(f"README.md de l'atelier : fondateur-{v}.zip non cité")
for p in [R / n for n in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "RAPPORT-RECETTE.md", "exemples/README.md", "recette/README.md")] + sorted((R / "fondateur").rglob("*.md")):
    for cible in re.findall(r"""\]\((?!https?:|#|mailto:)([^)#\s]+)|(?:src|srcset|href)="(?!https?:|#)([^"#]+)\"""", re.sub(r"```.*?```|`[^`]*`", "", lire(p), flags=re.S)):
        c = p.parent / (cible[0] or cible[1])  # un ZIP au numéro neuf n'existe pas encore quand on le construit
        if not c.exists() and ("--valider" in sys.argv or c != R / f"dist/fondateur-{v}.zip"): d(f"{p.relative_to(R)} : lien mort {cible[0] or cible[1]}")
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
ATTENDUS = {".claude-plugin", ".github", ".gitignore", "CHANGELOG.md", "CONTRIBUTING.md", "LICENSE", "RAPPORT-RECETTE.md", "README.md", "SECURITY.md", "dist", "docs", "exemples", "fondateur", "outils", "recette"}
for n in sorted({p.relative_to(R).parts[0] for p in publies} - ATTENDUS): d(f"{n} : inattendu à la racine, retire-le ou ajoute son nom à ATTENDUS")
if x := [str(p.relative_to(R)) for p in publies if p.name == "SKILL.md" and p != K / "SKILL.md"]: d(f"{x} : un seul SKILL.md dans le dépôt, sinon un annuaire publierait l'autre à notre nom")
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
    if not z.name.startswith(f"fondateur-{v}.zip"): d(f"dist/{z.name} : une autre version que {v}, à retirer")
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
archiver("fondateur.plugin", list(par_nom.items()))

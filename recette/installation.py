#!/usr/bin/env python3
"""Contrôle le format du paquet, son installation et les droits réels de ses agents. installation.py <paquet.zip> [--modele NOM] [--validateur quick_validate.py]

Le même ZIP sert à l'application et à Claude Code. fondateur.plugin, rangé à côté, contient les mêmes fichiers sans dossier autour : il est contrôlé aussi.
Claude Code sert de lecteur : l'import dans l'application n'est pas joué. --validateur : script de contrôle du skill-creator d'Anthropic, qui applique ses règles.

Chaque installation part d'une configuration vierge. Ce qui est chargé vient du premier événement de la session, pas du paquet."""
import hashlib, json, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lancer import environnement
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
Z = Path(sys.argv[1]).resolve(); MODELE = ["--model", sys.argv[sys.argv.index("--modele") + 1]] if "--modele" in sys.argv else []
T = Path(tempfile.mkdtemp()); zipfile.ZipFile(Z).extractall(T / "catalogue"); PAQUET = T / "catalogue/fondateur"; SKILL = PAQUET / "skills/fondateur"
ROLES = sorted(p.stem for p in (PAQUET / "agents").glob("*.md"))
APP = Z.with_name("fondateur.plugin"); option = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
def lancer(c, config, cwd): return subprocess.run(c, cwd=cwd, env=environnement(config), capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL)
def ouvrir(nom, *options, avant=None, projet=None):
    """Ouvre une session et rend son événement de démarrage."""
    config, d = T / nom / "config", projet or T / nom / "projet"; config.mkdir(parents=True); d.mkdir(parents=True, exist_ok=True)
    for c in avant(config) if avant else []:
        r = lancer(c, config, d)
        if r.returncode: raise SystemExit(f"{' '.join(c)} : {r.stdout}{r.stderr}")
    r = lancer(["claude", "-p", "Réponds seulement : prêt.", "--output-format", "stream-json", "--verbose", "--strict-mcp-config", *MODELE, *options], config, d)
    for l in r.stdout.splitlines():
        if '"subtype":"init"' in l: return json.loads(l)
    raise SystemExit(f"{nom} : pas de session ({r.stdout[-300:]}{r.stderr[-300:]})")
def resume(i):
    agents = [a.split(":")[-1] for a in i["agents"] if a.startswith("fondateur:")]
    etrangers = [p["name"] for p in i.get("plugins", []) if p["name"] != "fondateur" and not p["name"].startswith("cc-plugin-")]
    return f"skill {[s for s in i['skills'] if 'fondateur' in s]}, {len(agents)} agent(s) sur {len(ROLES)}, autres plug-ins {etrangers}, serveurs MCP {len(i['mcp_servers'])}"
def decompresser(vers):
    def f(config):
        zipfile.ZipFile(Z).extractall(vers or config / "skills"); return []
    return f
def catalogue(config):
    """Le catalogue du dépôt, avec le plug-in du ZIP à sa place."""
    texte = (Path(__file__).resolve().parents[1] / ".claude-plugin/marketplace.json").read_text(encoding="utf-8")
    (T / "catalogue/.claude-plugin").mkdir(exist_ok=True); (T / "catalogue/.claude-plugin/marketplace.json").write_text(texte, encoding="utf-8"); nom = json.loads(texte)["name"]
    return [["claude", "plugin", "marketplace", "add", str(T / "catalogue")], ["claude", "plugin", "install", f"fondateur@{nom}"]]
def une_commande(*options):
    """La commande unique de la notice : elle ajoute le catalogue et installe le plug-in."""
    return lambda config: [["claude", "plugin", "install", "fondateur", "--marketplace", str(T / "catalogue"), *options]]
def valider(titre, *c):
    r = subprocess.run(c, capture_output=True, text=True, env=environnement(T / "validation"))
    lignes = [re.sub(re.escape(str(T)) + r"/?", "", l).strip() for l in (r.stdout + r.stderr).splitlines() if l.strip() and not re.match(r"\s*(>|Provides:|Hosts not read)", l)]
    print(f"{titre} : {'réussi' if r.returncode == 0 else 'ÉCHEC'} | {' | '.join(l for l in lignes if not l.startswith('Validating'))}")
print(f"Paquet : {hashlib.sha256(Z.read_bytes()).hexdigest()}  {Z.name}")
if APP.is_file(): print(f"Paquet : {hashlib.sha256(APP.read_bytes()).hexdigest()}  {APP.name}")
print(f"{subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip()}\n\n== Format")
catalogue(None)
valider("Claude Code, catalogue, mode strict", "claude", "plugin", "validate", "--strict", str(T / "catalogue"))
valider("Claude Code, profil de l'annuaire public, mode strict", "claude", "plugin", "validate", "--profile", "directory", "--strict", str(PAQUET))
if shutil.which("skills-ref"): valider("Agent Skills, skills-ref", "skills-ref", "validate", str(SKILL))
else: print("Agent Skills, skills-ref : non joué, outil absent")
q = option("--validateur")
if q: valider("Import d'un skill dans l'application, quick_validate", sys.executable, q, str(SKILL))
else: print("Import d'un skill dans l'application, quick_validate : non joué, --validateur absent")
if APP.is_file():
    a, b = zipfile.ZipFile(APP), zipfile.ZipFile(Z); memes = {n: a.read(n) for n in a.namelist()} == {n.removeprefix("fondateur/"): b.read(n) for n in b.namelist()}
    print(f"{APP.name} : {'mêmes fichiers' if memes else 'ÉCHEC, fichiers différents'}, {sum(n.endswith('/SKILL.md') for n in a.namelist())} SKILL.md, {sum(n == '.claude-plugin/plugin.json' for n in a.namelist())} manifeste")
print("\n== Installation, configuration vierge")
p = T / "projet-local/projet"
with ThreadPoolExecutor(4) as x:
    essais = {"dossier skills/ personnel": x.submit(ouvrir, "personnel", avant=decompresser(None)), "catalogue, en deux commandes": x.submit(ouvrir, "catalogue-installe", avant=catalogue),
              "catalogue, en une commande": x.submit(ouvrir, "une-commande", avant=une_commande()), "catalogue, pour un seul projet (--scope project)": x.submit(ouvrir, "un-projet", avant=une_commande("--scope", "project")),
              "essai sur une session, --plugin-dir": x.submit(ouvrir, "session", "--plugin-dir", str(Z)), "dossier .claude/skills/ d'un projet": x.submit(ouvrir, "projet-local", projet=p, avant=decompresser(p / ".claude/skills"))}
    if APP.is_file(): shutil.copy(APP, T / "plugin.zip"); essais["fondateur.plugin, --plugin-dir"] = x.submit(ouvrir, "application", "--plugin-dir", str(T / "plugin.zip"))
    for n, f in essais.items(): print(f"{n} : {resume(f.result())}")
    print("\n== Outils réellement accordés à chaque agent")
    droits = {r: x.submit(ouvrir, f"droits-{r}", "--plugin-dir", str(Z), "--agent", f"fondateur:{r}") for r in ROLES}
    for r, f in droits.items(): print(f"{r} : {', '.join(sorted(f.result()['tools']))}")
print("\nGlob et Grep sont déclarés pour tous les rôles. Cette version de Claude Code ne les liste pas quand Bash est accordé.")
shutil.rmtree(T)

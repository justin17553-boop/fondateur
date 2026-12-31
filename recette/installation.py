#!/usr/bin/env python3
"""Contrôle le format du paquet, son installation et les droits réels de ses agents. installation.py <paquet.zip> [--modele NOM] [--validateur quick_validate.py]

Le ZIP de l'application, rangé à côté sous le nom <paquet>-application.zip, est contrôlé aussi. Claude Code sert alors de lecteur : l'import dans l'application n'est pas joué.
--validateur : script de contrôle du skill-creator d'Anthropic, qui applique les règles d'import de l'application.

Chaque installation part d'une configuration vierge. Ce qui est chargé vient du premier événement de la session, pas du paquet."""
import hashlib, json, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lancer import environnement
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
Z = Path(sys.argv[1]).resolve(); MODELE = ["--model", sys.argv[sys.argv.index("--modele") + 1]] if "--modele" in sys.argv else []
T = Path(tempfile.mkdtemp()); zipfile.ZipFile(Z).extractall(T / "catalogue"); PAQUET = T / "catalogue/fondateur"
ROLES = sorted(p.stem for p in (PAQUET / "agents").glob("*.md"))
APP = Z.with_name(Z.stem + "-application.zip"); option = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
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
    """Suit le README du paquet : le fichier de catalogue est celui qu'il donne à recopier."""
    texte = re.search(r"```json\n(.*?)\n```", (PAQUET / "README.md").read_text(), re.S)[1]
    (T / "catalogue/.claude-plugin").mkdir(exist_ok=True); (T / "catalogue/.claude-plugin/marketplace.json").write_text(texte); nom = json.loads(texte)["name"]
    return [["claude", "plugin", "marketplace", "add", str(T / "catalogue")], ["claude", "plugin", "install", f"fondateur@{nom}"]]
def valider(titre, *c):
    r = subprocess.run(c, capture_output=True, text=True, env=environnement(T / "validation"))
    lignes = [re.sub(re.escape(str(T)) + r"/?", "", l).strip() for l in (r.stdout + r.stderr).splitlines() if l.strip() and not re.match(r"\s*(>|Provides:|Hosts not read)", l)]
    print(f"{titre} : {'réussi' if r.returncode == 0 else 'ÉCHEC'} | {' | '.join(l for l in lignes if not l.startswith('Validating'))}")
print(f"Paquet : {hashlib.sha256(Z.read_bytes()).hexdigest()}  {Z.name}")
if APP.is_file(): print(f"Paquet : {hashlib.sha256(APP.read_bytes()).hexdigest()}  {APP.name}")
print(f"{subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip()}\n\n== Format")
catalogue(None)
valider("Claude Code, catalogue, mode strict", "claude", "plugin", "validate", "--strict", str(T / "catalogue"))
valider("Claude Code, profil de l'annuaire public", "claude", "plugin", "validate", "--profile", "directory", str(PAQUET))
if shutil.which("skills-ref"): valider("Agent Skills, skills-ref", "skills-ref", "validate", str(PAQUET))
else: print("Agent Skills, skills-ref : non joué, outil absent")
q = option("--validateur")
if q: valider("Import d'un skill dans l'application, quick_validate", sys.executable, q, str(PAQUET))
else: print("Import d'un skill dans l'application, quick_validate : non joué, --validateur absent")
if APP.is_file():
    a, b = zipfile.ZipFile(APP), zipfile.ZipFile(Z); S = "fondateur/skills/fondateur/"
    memes = all(a.read(n) == b.read("fondateur/" + n.removeprefix(S).removeprefix("fondateur/")) for n in a.namelist())
    complets = {"fondateur/" + n.removeprefix(S) for n in a.namelist() if n.startswith(S)} | {n for n in b.namelist() if "/.claude-plugin/" in n} == set(b.namelist())
    a.extractall(T / "application/x"); (T / "application/x/.claude-plugin").mkdir(); shutil.copy(T / "catalogue/.claude-plugin/marketplace.json", T / "application/x/.claude-plugin")
    print(f"ZIP de l'application : {'mêmes fichiers' if memes and complets else 'ÉCHEC, fichiers différents'}, {sum(n.endswith('/SKILL.md') for n in a.namelist())} SKILL.md, {sum('/.claude-plugin/plugin.json' in n for n in a.namelist())} manifeste")
    valider("ZIP de l'application, mode strict", "claude", "plugin", "validate", "--strict", str(T / "application/x"))
print("\n== Installation, configuration vierge")
p = T / "projet-local/projet"
with ThreadPoolExecutor(4) as x:
    essais = {"dossier skills/ personnel": x.submit(ouvrir, "personnel", avant=decompresser(None)), "catalogue": x.submit(ouvrir, "catalogue-installe", avant=catalogue),
              "essai sur une session, --plugin-dir": x.submit(ouvrir, "session", "--plugin-dir", str(Z)), "dossier .claude/skills/ d'un projet": x.submit(ouvrir, "projet-local", projet=p, avant=decompresser(p / ".claude/skills"))}
    if APP.is_file(): essais["ZIP de l'application, --plugin-dir"] = x.submit(ouvrir, "application", "--plugin-dir", str(APP))
    for n, f in essais.items(): print(f"{n} : {resume(f.result())}")
    print("\n== Outils réellement accordés à chaque agent")
    droits = {r: x.submit(ouvrir, f"droits-{r}", "--plugin-dir", str(Z), "--agent", f"fondateur:{r}") for r in ROLES}
    for r, f in droits.items(): print(f"{r} : {', '.join(sorted(f.result()['tools']))}")
print("\nGlob et Grep sont déclarés pour tous les rôles. Cette version de Claude Code ne les liste pas quand Bash est accordé.")
shutil.rmtree(T)

#!/usr/bin/env python3
"""Joue la mise à jour décrite dans la notice, avec une configuration vierge. mise_a_jour.py <clone de la version installée avant> [dossier de la nouvelle version]
Installe l'ancienne depuis un catalogue, fait passer ce catalogue à la nouvelle, lance les deux commandes de mise à jour, puis retire le plug-in. Contrôle chaque version lue."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
AVANT = Path(sys.argv[1]).resolve(); APRES = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent).resolve()
from lancer import environnement
version = lambda d: json.loads((d / "fondateur/.claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]; ANCIENNE, NOUVELLE = version(AVANT), version(APRES); defauts = 0
SANS = shutil.ignore_patterns(".git", "node_modules", "__pycache__")
def dire(ok, quoi):
    global defauts
    defauts += not ok; print("OK    " if ok else "ÉCHEC ", quoi)
if ANCIENNE == NOUVELLE: sys.exit(f"mise_a_jour.py : les deux dossiers portent la même version, {NOUVELLE}")
with tempfile.TemporaryDirectory() as t:
    t = Path(t); env = environnement(t / "config"); p = t / "projet"; p.mkdir(); catalogue = t / "catalogue"; shutil.copytree(AVANT, catalogue, ignore=SANS)
    def claude(*a):
        r = subprocess.run(["claude", "plugin", *a], cwd=p, env=env, capture_output=True, text=True, timeout=110); return r.returncode, r.stdout + r.stderr
    def installee(): return (re.search(r"fondateur@fondateur-public\s+Version: (\S+)", claude("list")[1]) or [None, None])[1]
    dire(claude("marketplace", "add", str(catalogue))[0] == 0 and claude("install", "fondateur@fondateur-public")[0] == 0 and installee() == ANCIENNE, f"version {ANCIENNE} installée")
    shutil.rmtree(catalogue); shutil.copytree(APRES, catalogue, ignore=SANS)
    dire(claude("marketplace", "update", "fondateur-public")[0] == 0, "claude plugin marketplace update fondateur-public")
    dire(claude("update", "fondateur@fondateur-public")[0] == 0, "claude plugin update fondateur@fondateur-public")
    dire(installee() == NOUVELLE, f"version {NOUVELLE} à la place de la {ANCIENNE}")
    dire(claude("uninstall", "fondateur@fondateur-public")[0] == 0 and installee() is None, "claude plugin uninstall fondateur@fondateur-public : retiré")
print(f"{defauts} échec(s)"); sys.exit(bool(defauts))

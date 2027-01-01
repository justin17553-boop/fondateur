#!/usr/bin/env python3
"""Rejoue des contrôles sur les livrables d'une recette, hors des sessions qui les ont produits.

  controles.py <dossier de travail> [--axe <dossier contenant node_modules/axe-core>]

Pages : quatre largeurs, zoom, clavier, axe-core. Applications : tests livrés, démarrage réel, page servie.
Tout se passe dans des copies temporaires. Les programmes lancés sont arrêtés à la fin."""
import json, os, re, shutil, signal, socket, subprocess, sys, tempfile, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
T = Path(sys.argv[1]).resolve(); PAQUET = tempfile.TemporaryDirectory(); zipfile.ZipFile(T / "paquet.zip").extractall(PAQUET.name)
WEB = next(Path(PAQUET.name).rglob("controle_web.mjs"))  # script du paquet testé
AXE = Path(sys.argv[sys.argv.index("--axe") + 1]).resolve() if "--axe" in sys.argv else Path(tempfile.gettempdir())
def copie(n):
    d = Path(tempfile.mkdtemp()) / "p"; shutil.copytree(T / n / "projet", d, ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".claude"), symlinks=True); return d
def controler(cible):
    with tempfile.TemporaryDirectory() as o:
        r = subprocess.run(["node", WEB, str(cible), "--sortie", o], capture_output=True, text=True, cwd=AXE, timeout=170)
        try: j = json.loads(Path(o, "controle-web.json").read_text())
        except OSError: return f"contrôle non exécuté : {r.stdout.strip()[-200:]}"
    clavier = next((i for i in j["infos"] if "arrêt(s)" in i), "")
    autres = [re.sub(r"^\d+ px : ", "", i) for i in j["infos"] if i != clavier]
    return "\n".join([f"{len(j['defauts'])} défaut(s) à {', '.join(map(str, j['largeurs']))} px et au zoom {j['zoom']} ; axe-core {j['axe']} ; {clavier}",
                      *[f"    défaut {d['regle']} : {d['detail']}" for d in j["defauts"]], *[f"    à juger : {i}" for i in dict.fromkeys(autres)]])
def pages(n): return [p for p in sorted((T / n / "projet").rglob("*.html")) if not {".fondateur", "node_modules", ".claude", "maquettes", "site-avant", "office-tourisme.html"} & set(p.parts)]  # les deux derniers : fichiers de départ
def resume_tests(s):
    m = re.search(r"# tests (\d+)[\s\S]*?# pass (\d+)[\s\S]*?# fail (\d+)", s) or re.search(r"ℹ tests (\d+)[\s\S]*?ℹ pass (\d+)[\s\S]*?ℹ fail (\d+)", s)
    if m: return f"{m[2]} réussi(s) sur {m[1]}, {m[3]} échec(s)"
    for x in (r"Tests:\s+.*total", r"\d+ passed.*", r"Ran \d+ tests?[\s\S]*?(OK|FAILED.*)"):
        m = re.search(x, s)
        if m: return " ".join(m[0].split())
    return s.strip()[-160:]
def paquet_node(d): return next((p.parent for p in [d / "package.json", *sorted(d.glob("*/package.json"))] if p.is_file()), None)
def tests(n):
    d = T / n / "projet" if (T / n / "projet/node_modules").exists() else copie(n); j = paquet_node(d)
    if j and json.loads((j / "package.json").read_text()).get("scripts", {}).get("test"): c = ["npm", "test", "--prefix", str(j)]
    elif any(".fondateur" not in p.parts for x in ("js", "mjs", "cjs") for p in d.rglob(f"*.test.{x}")): c = ["node", "--test"]
    elif list(d.rglob("test*.py")): c = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    else: return "ni test npm, ni test Node, ni test Python : contrôle à la main"
    r = subprocess.run(c, cwd=d, capture_output=True, text=True, timeout=240, env={**os.environ, "CI": "1", "NO_COLOR": "1"}); return f"code {r.returncode}, {resume_tests(r.stdout + r.stderr)}"
def port_libre():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]
def servir(n, faire):
    """Démarre l'application livrée avec sa commande documentée, puis appelle faire(url, dossier)."""
    d = copie(n); j = paquet_node(d); port = port_libre(); donnees = tempfile.mkdtemp()
    env = {**os.environ, "PORT": str(port), "HOST": "127.0.0.1", "DATA_DIR": donnees, "DB_PATH": str(Path(donnees) / "essai.db"), "HOME": donnees}
    notice = "\n".join(f.read_text(errors="replace") for f in d.glob("*.md")); m = re.search(r"python3 ([\w./-]+\.py)((?: \w+)?) --port", notice)  # la commande du mode d'emploi livré, quand elle accepte un port
    if j and json.loads((j / "package.json").read_text()).get("scripts", {}).get("start"): c = ["npm", "start", "--prefix", str(j)]
    elif m and (d / m[1]).is_file(): c = [sys.executable, m[1], *m[2].split(), "--port", str(port)]
    else:
        s = next(p for x in ("server.mjs", "serveur.mjs", "server.js", "serveur.js", "serveur.py", "server.py", "app.py", "main.py") for p in sorted(d.rglob(x)) if ".fondateur" not in p.parts)
        c = [sys.executable if s.suffix == ".py" else "node", str(s)]
    journal = open(Path(donnees) / "journal.txt", "w+"); q = subprocess.Popen(c, cwd=d, env=env, stdout=journal, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        url = None
        for _ in range(60):
            time.sleep(0.25); journal.seek(0); t = journal.read()
            if q.poll() is not None: break  # arrêtée : ce qui répondrait ne serait pas elle
            for u in dict.fromkeys([f"http://127.0.0.1:{port}/", *(x.rstrip("/") + "/" for x in re.findall(r"http://(?:localhost|127\.0\.0\.1):\d+", t))]):
                try: urllib.request.urlopen(u, timeout=2).read(); url = u; break
                except Exception: pass
            if url: break
        return faire(url, d) if url else f"ne répond pas : {t[-200:]}"
    finally:
        try: os.killpg(q.pid, signal.SIGTERM)
        except ProcessLookupError: pass
def essai(titre, f, *a):
    try: return titre, f(*a)
    except Exception as e: return titre, f"contrôle impossible : {type(e).__name__} {e}"
if __name__ == "__main__":
    p = json.loads((T / "paquet.json").read_text()); print(f"Livrables produits par le paquet {p['sha256']}\n")
    # L'affiche de « tournoi » n'y est pas : sa page web est la source d'un PDF à imprimer, livré à côté.
    travaux = [(f"{n}, page {h.relative_to(T / n / 'projet')}", controler, h) for n in ("site", "site-commerce", "ext-site", "ext-equipe", "dialogue", "mixte", "sans-agents", "skill-seul", "ecran-apple", "compta", "defaut-equipe", "visibilite") if (T / n).is_dir() for h in pages(n)]
    travaux += [(f"{n}, tests livrés", tests, n) for n in ("app-api", "equipe", "diagnostic", "reprise-projet", "bureau", "mobile") if (T / n).is_dir()]
    travaux += [(f"{n}, application démarrée puis page contrôlée", servir, n, lambda u, d: controler(u)) for n in ("app-api", "equipe") if (T / n).is_dir()]
    with ThreadPoolExecutor(4) as x:
        for titre, r in x.map(lambda a: essai(*a), travaux): print(f"== {titre}\n{r}\n", flush=True)

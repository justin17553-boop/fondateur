#!/usr/bin/env python3
"""Fondateur s'ouvre-t-il sans être appelé par son nom ? ouverture.py <zip> <dossier> [répétitions] [modèle, ou - pour le sien] [compétence…]
Les demandes de modules.py, avec leurs fichiers de départ, dans un dossier au nom neutre : le nom de la compétence dans le chemin soufflerait la réponse.
Chaque session est neuve et s'arrête dès l'ouverture du skill, ou à la fin de la réponse. Les demandes Stripe sont hors mesure : elles n'ouvrent leur méthode que sur demande."""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
Z, T, N, M, NOMS = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int((sys.argv[3:4] or [1])[0]), [x for x in sys.argv[4:5] if x != "-"], sys.argv[5:]
import lancer, modules
NOMS = NOMS or [n for n in modules.S if "stripe" not in n]
def un(a):
    n, _ = a
    with tempfile.TemporaryDirectory(dir=T) as base:
        d = Path(base) / "projet"; lancer.preparer(modules.S[n], d)
        q = subprocess.Popen(["claude", "-p", modules.S[n]["p"], "--setting-sources", "project", "--strict-mcp-config", "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits", "--allowedTools", lancer.OUTILS, *(["--model", *M] if M else []), "--plugin-dir", str(Z)],
            cwd=d, env=lancer.environnement(Path(base) / "config"), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)
        vu, reponse = False, None
        for l in q.stdout:
            try: e = json.loads(l)
            except ValueError: continue
            if e.get("type") == "assistant" and any(b["type"] == "tool_use" and b["name"] == "Skill" and "fondateur" in str(b["input"]) for b in e["message"]["content"]): vu = True; q.terminate(); break
            if e.get("type") == "result": reponse = not e.get("is_error"); break
        q.wait(30)
    return n, vu, vu or reponse
if __name__ == "__main__":
    T.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as x: r = list(x.map(un, [(n, i) for i in range(N) for n in NOMS]))
    if rates := [n for n, _, fini in r if not fini]: sys.exit(f"sessions sans réponse, rien n'est mesuré : {rates}")
    for n in NOMS:
        v = [vu for m, vu, _ in r if m == n]
        if not all(v): print(f"{sum(v)}/{len(v)}  {n}")
    print(f"{sum(vu for _, vu, _ in r)}/{len(r)} ouvertures, {len(NOMS)} demandes, modèle {M[0] if M else 'par défaut'}")

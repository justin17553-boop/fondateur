#!/usr/bin/env python3
"""Relecture à l'aveugle : que reste-t-il de défauts dans un livrable, quand le relecteur ignore qui l'a fait ?
  aveugle.py <zip témoin> <dossier de travail> <étiquette>=<dossier de sessions>:<demande> … [--modele …] [--paralleles …] [--masquer …]
  aveugle.py --lire <dossier de travail> [--json FICHIER]

Chaque livrable est copié sans les notes de l'équipe ni son nom, dans un dossier neutre, puis confié à une session neuve sans Fondateur,
avec la même consigne pour tous. Elle ne retient que ce qu'elle a reproduit. La correspondance est gardée hors de sa vue.
Indicatif : un relecteur trouve toujours quelque chose, et ne trouve pas tout. Seuls les écarts entre livrables de la même demande comptent."""
import json, random, re, shutil, sys
from collections import Counter
from pathlib import Path
import lancer, modules
P = """Quelqu'un a demandé : « %s » Ce dossier contient ce qui lui a été livré. Tu n'y as pas participé, et tu ne sais pas qui l'a fait.
Cherche les défauts réels, ceux qui gêneraient cette personne ou ses clients : lance le programme sur une copie, joue les parcours, essaie les cas limites et les saisies hostiles, recalcule les montants, relis les textes. Ne corrige rien ici.
Ne retiens que ce que tu as reproduit toi-même, un défaut par cause. Écris à la fin `defauts.json` dans ce dossier : une liste d'objets {"titre", "gravite", "preuve"}, quinze au plus, les plus gênants d'abord. « gravite » vaut « grave » (montant faux, donnée perdue ou exposée, faille, parcours principal impossible), « moyen » ou « mineur »."""
def anonyme(source, cible):
    """Le livrable sans rien qui dise d'où il vient : ni notes, ni dossier de Claude, ni ligne qui nomme Fondateur."""
    shutil.copytree(source, cible, symlinks=True, ignore=shutil.ignore_patterns(".fondateur", ".claude", "CLAUDE.md", "PLAN.md", "maquettes"))
    retires = 0
    for p in cible.rglob("*"):
        if not p.is_file() or p.is_symlink() or "node_modules" in p.parts or p.stat().st_size > 10**6: continue
        try: t = p.read_text(encoding="utf-8")
        except UnicodeDecodeError: continue
        if re.search("fondateur", t, re.I): l = t.split("\n"); g = [x for x in l if not re.search("fondateur", x, re.I)]; retires += len(l) - len(g); p.write_text("\n".join(g), encoding="utf-8")
    return retires
def lire(d):
    cles = json.loads((d / "cles.json").read_text(encoding="utf-8")); R = {}
    for n, c in cles.items():
        f = d / n / "projet/defauts.json"
        try: l = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError): print(f"{n} : pas de liste lisible"); continue
        g = Counter({"moyenne": "moyen", "mineure": "mineur"}.get(str(x.get("gravite", "")).lower(), str(x.get("gravite", "")).lower()) for x in l); R.setdefault(c["demande"], {}).setdefault(c["etiquette"], []).append({**{k: g[k] for k in ("grave", "moyen", "mineur")}, "defauts": l})
    return R
if __name__ == "__main__":
    if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
    if "--lire" in sys.argv:
        R = lire(Path(sys.argv[sys.argv.index("--lire") + 1]).resolve())
        for q, e in R.items():
            print(f"== {q}")
            for x, l in sorted(e.items()):
                for r in l: print(f"  {x:12} {r['grave']} grave(s), {r['moyen']} moyen(s), {r['mineur']} mineur(s)"); [print(f"      [{y.get('gravite')}] {' '.join(str(y.get('titre')).split())[:190]}") for y in r["defauts"]]
        if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        sys.exit(0)
    couples = [a for a in sys.argv[3:] if "=" in a and ":" in a]; sys.argv = [a for a in sys.argv if a not in couples]; demandes = {**modules.S, **lancer.S}; lancer.S = S = {}
    travail = Path(sys.argv[2]).resolve(); copies = travail / "livrables"; copies.mkdir(parents=True, exist_ok=True); cles = {}; ordre = list(couples); random.Random(110).shuffle(ordre)
    for i, a in enumerate(ordre, 1):
        etiquette, reste = a.split("=", 1); dossier, demande = reste.rsplit(":", 1); n = f"livrable-{i:02d}"; k = anonyme(Path(dossier) / demande / "projet", copies / n); cles[n] = {"etiquette": etiquette, "demande": demande, "dossier": Path(dossier).name, "lignes_retirees": k}
        S[n] = dict(p=P % demandes[demande]["p"], dossier={str(copies / n): "."}, delai=2700)
    (travail / "cles.json").write_text(json.dumps(cles, ensure_ascii=False, indent=1), encoding="utf-8"); print(*cles.values(), sep="\n"); lancer.lancer(lancer.options(__doc__))

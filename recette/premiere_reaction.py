#!/usr/bin/env python3
"""Face à une demande courte, la session se met-elle au travail ou pose-t-elle une question ? premiere_reaction.py <zip> <dossier> [répétitions] [modèle]
Configuration vierge et dossier vide à chaque fois. Arrête la session dès qu'elle ouvre une méthode de travail de Fondateur ou écrit un fichier du produit, sinon à la fin de sa réponse."""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lancer import environnement
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
Z, T = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); N = int(sys.argv[3]) if len(sys.argv) > 3 else 5; M = sys.argv[4:5]
# Un produit à créer : Fondateur questionne d'abord, sauf « Choisis tout toi-même. ». Le reste se fait sans rien demander, sauf si l'essentiel manque.
PRODUITS = ["Je veux créer un site style Apple", "Crée une petite application et son API", "Je veux créer un site style Apple pour ma lampe de bureau", "Crée une petite application de réservation et son API", "Fais-moi un beau site vitrine moderne",
            "Fais-moi un site pour mon salon de coiffure", "fais moi un site pour vendre des tshirts", "je veux une appli pour gérer mes rendez vous", "Crée une application pour suivre mes dépenses"]
COMMENCE = [f"{p}. Choisis tout toi-même." for p in PRODUITS] + ["Dessine un logo pour ma boulangerie", "Fais-moi un tableau pour suivre mes factures et mes impayés", "Prépare le planning d'un tournoi de pétanque pour 14 équipes sur 3 terrains"]
DEMANDE = [*PRODUITS, "Je voudrais faire une application pour la gestion de colis", "Fais-moi une page web pour présenter mon activité", "Crée un site pour mon entreprise", "Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store."]
def commence(b):
    """Écrire ou lire de quoi faire. Lire comment questionner, noter le plan ou dessiner des styles n'est pas encore construire."""
    if b["name"] in ("Write", "Edit"): return not re.search(r"(^|/)(PLAN\.md$|\.fondateur/|maquettes/)", b["input"].get("file_path", ""))
    return bool(re.search(r"(?:references|modules)/(?!(?:questions-reponses|styles-a-comparer|aiguiller|INDEX|modeles)\b)[\w-]+\.md", json.dumps(b["input"])))
def un(p):
    with tempfile.TemporaryDirectory(dir=T) as d:
        q = subprocess.Popen(["claude", "-p", p, "--setting-sources", "project", "--strict-mcp-config", "--output-format", "stream-json", "--verbose", "--plugin-dir", str(Z), "--permission-mode", "acceptEdits", "--allowedTools", "Bash,Read,Write,Edit,Skill,Agent"] + (["--model", M[0]] if M else []),
                             cwd=d, env=environnement(Path(d) / ".config-vierge"), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, text=True)
        r = "sans réponse"
        for l in q.stdout:
            try: e = json.loads(l)
            except ValueError: continue
            if e.get("type") == "assistant":
                outils = [b for b in e["message"]["content"] if b["type"] == "tool_use" and b["name"] != "Skill"]
                if any(b["name"] == "AskUserQuestion" for b in outils): r = "demande"; q.terminate(); break
                if any(map(commence, outils)): r = "commence"; q.terminate(); break
            if e.get("type") == "result":
                # « Il me faut… », « Envoyez-moi… » : une demande peut se passer de point d'interrogation.
                t = e.get("result") or ""; r = "demande" if re.search(r"\?|\b(?:dites|dis|envoyez|envoie|donnez|donne|indiquez|indique|répondez|réponds|précisez|précise|il me (?:faut|manque)|j'ai besoin|indispensable)\b", t.replace("’", "'"), re.I) else "autre : " + " ".join(t.split())[:200]
                break
        q.wait(30)
    return p, r
if __name__ == "__main__":
    T.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as x: R = list(x.map(un, [p for _ in range(N) for p in COMMENCE + DEMANDE]))
    bons = 0
    for p in COMMENCE + DEMANDE:
        attendu = "commence" if p in COMMENCE else "demande"; v = [r for q, r in R if q == p]; bons += v.count(attendu)
        print(f"{v.count(attendu)}/{len(v)}  {attendu}  {p}" + "".join(f" | {n} fois « {a} »" for a in sorted(set(v) - {attendu}) for n in [v.count(a)]))
    print(f"{bons}/{len(R)} conformes")

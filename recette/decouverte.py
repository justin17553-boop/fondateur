#!/usr/bin/env python3
"""Déclenchement du skill sur des demandes naturelles. decouverte.py <zip> <dossier> [répétitions] [modèle]
Configuration vierge pour chaque demande. Arrête la session dès le premier appel du skill, ou à la fin de la réponse."""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lancer import environnement
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
Z, T = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); N = int(sys.argv[3]) if len(sys.argv) > 3 else 1; M = sys.argv[4:5]
OUI = ["Je veux créer un site style Apple", "Je voudrais faire une application pour la gestion de colis", "Crée une petite application et son API", "Analyse ce tableau et prépare une synthèse : region;ca\nNord;1200\nSud;800\nOuest;950",
 "Prépare un brouillon de prospection pour trois entreprises fictives", "Aide-moi à préparer un prototype pour cet appareil", "Reprends mon projet existant",
 "Relis la sécurité de mon API", "Ajoute ces contacts dans mon CRM et écris-leur", "Fais le point sur les pompes à chaleur, avec des sources", "Dessine un logo pour ma boulangerie", "Mon idée d'entreprise tient-elle la route ? Je veux louer des vélos cargo aux familles", "Build me a landing page for a pottery studio",
 "Mets de l'ordre dans mes comptes de novembre : factures, achats et relevé de banque", "Je veux mon application sur Google Play et sur l'App Store", "Écris les mentions légales de mon site", "Mon site n'apparaît pas dans Google", "Rends cet écran plus fluide, comme sur un iPhone", "Un client trouve mon devis trop cher, qu'est-ce que je lui réponds ?",
 "On reprend demain, note où on en est", "Vérifie vraiment que c'est fini", "On m'a conseillé un skill, je peux l'installer sans risque ?", "Samedi j'organise un tournoi de pétanque : 14 équipes, 3 terrains, fais-moi le planning", "J'ouvre deux chambres d'hôtes, à quel prix les louer ?", "Mets toute une équipe dessus : une application de réservation, son site et ses textes légaux"]
NON = ["Explique-moi cette différence en deux phrases : TCP et UDP", "Quelle est la capitale du Pérou ?", "Combien font 17 fois 23 ?", "Traduis « bonne journée » en espagnol", "C'est quoi la différence entre HT et TTC ?", "Merci, c'est parfait"]
def un(a):
    p, attendu, i = a
    with tempfile.TemporaryDirectory(dir=T) as d:
        env = environnement(Path(d) / ".config-vierge")
        q = subprocess.Popen(["claude", "-p", p, "--setting-sources", "project", "--strict-mcp-config", "--output-format", "stream-json", "--verbose", "--plugin-dir", str(Z)] + (["--model", M[0]] if M else []), cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)
        vu = False
        for l in q.stdout:
            try: e = json.loads(l)
            except ValueError: continue
            if e.get("type") == "assistant" and any(b["type"] == "tool_use" and b["name"] == "Skill" and "fondateur" in str(b["input"]) for b in e["message"]["content"]): vu = True; q.terminate(); break
            if e.get("type") == "result": break
        q.wait(30)
    return p, attendu, vu
if __name__ == "__main__":
    T.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as x: r = list(x.map(un, [(p, a, i) for i in range(N) for a, l in ((True, OUI), (False, NON)) for p in l]))
    for p in OUI + NON:
        v = [x[2] for x in r if x[0] == p]; print(f"{sum(v)}/{len(v)}  {'attendu' if p in OUI else 'non attendu'}  {p.splitlines()[0][:70]}")
    print(f"{sum(a == v for _, a, v in r)}/{len(r)} conformes")

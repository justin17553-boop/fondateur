"""Construit tableau.html à partir de ventes.csv. python3 tableau.py"""
import csv, html
from collections import defaultdict
from pathlib import Path
ICI = Path(__file__).parent
SIGNES = {"facture": 1, "avoir": -1}
def euros(c):
    unites, centimes = divmod(abs(c), 100)
    return ("-" if c < 0 else "") + f"{unites:,}".replace(",", "\u202f") + f",{centimes:02d}\u00a0€"
lignes = list(csv.DictReader(open(ICI / "ventes.csv", encoding="utf-8"), delimiter=";"))
clients = defaultdict(int)
for l in lignes:
    if l["type"] not in SIGNES: raise SystemExit(f"ventes.csv, pièce {l['numero']} : type « {l['type']} » inconnu (attendu : facture ou avoir). tableau.html n'a pas été modifié.")
    clients[l["client"]] += SIGNES[l["type"]] * int(l["montant_ht_centimes"])
total = sum(clients.values())
rangs = "".join(f"<tr><th scope='row'>{html.escape(c)}</th><td>{euros(v)}</td></tr>" for c, v in sorted(clients.items(), key=lambda x: -x[1]))
(ICI / "tableau.html").write_text(f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Ventes de novembre 2026</title>
<style>body{{font:1.05rem/1.5 system-ui,sans-serif;max-width:34rem;margin:auto;padding:1.25rem;color:#1f2a24;background:#f7f8f4}}table{{width:100%;border-collapse:collapse}}th,td{{padding:.6rem 0;border-bottom:1px solid #c9d1c4;text-align:left}}th{{overflow-wrap:anywhere}}td{{text-align:right;font-variant-numeric:tabular-nums}}strong{{font-size:2rem}}</style></head>
<body><main><h1>Ventes de novembre 2026</h1><p>Total HT, avoirs déduits<br><strong>{euros(total)}</strong></p><p>{len(lignes)} pièce{"s" if len(lignes) > 1 else ""}</p><table><caption>Par client, HT</caption>{rangs}</table></main></body></html>""", encoding="utf-8")

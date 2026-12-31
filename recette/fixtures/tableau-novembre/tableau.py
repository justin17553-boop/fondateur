"""Construit tableau.html à partir de ventes.csv. python3 tableau.py"""
import csv, html
from collections import defaultdict
from pathlib import Path
ICI = Path(__file__).parent
def euros(c): return f"{c // 100:,}".replace(",", "\u202f") + f",{c % 100:02d}\u00a0€"
lignes = list(csv.DictReader(open(ICI / "ventes.csv", encoding="utf-8"), delimiter=";"))
clients = defaultdict(int)
for l in lignes: clients[l["client"]] += int(l["montant_ht_centimes"])
total = sum(clients.values())
rangs = "".join(f"<tr><th scope='row'>{html.escape(c)}</th><td>{euros(v)}</td></tr>" for c, v in sorted(clients.items(), key=lambda x: -x[1]))
(ICI / "tableau.html").write_text(f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Ventes de novembre 2026</title>
<style>body{{font:1.05rem/1.5 system-ui,sans-serif;max-width:34rem;margin:auto;padding:1.25rem;color:#1f2a24;background:#f7f8f4}}table{{width:100%;border-collapse:collapse}}th,td{{padding:.6rem 0;border-bottom:1px solid #c9d1c4;text-align:left}}td{{text-align:right;font-variant-numeric:tabular-nums}}strong{{font-size:2rem}}</style></head>
<body><main><h1>Ventes de novembre 2026</h1><p>Total HT, avoirs déduits<br><strong>{euros(total)}</strong></p><p>{len(lignes)} pièces</p><table><caption>Par client, HT</caption>{rangs}</table></main></body></html>""", encoding="utf-8")

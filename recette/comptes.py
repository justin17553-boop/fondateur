#!/usr/bin/env python3
"""Recalcule la comptabilité livrée par la session « compta » et la compare aux montants attendus : comptes.py <projet livré> [--markdown]

Ne lit que journal.csv, pieces.csv, rapprochement.csv et l'export. N'utilise aucun script du paquet testé.
Les attendus de fixtures/compta-attendu.json ont été calculés à partir des pièces fictives, avant la recette."""
import csv, json, re, sys
from pathlib import Path
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
P = Path(sys.argv[1]); A = json.loads((Path(__file__).parent / "fixtures/compta-attendu.json").read_text(encoding="utf-8"))
def lire(nom):
    f = min(P.rglob(nom), key=lambda p: (".fondateur" in p.parts, "mois" in p.parts, len(p.parts)))
    t = f.read_text(encoding="utf-8-sig"); return list(csv.DictReader(t.splitlines(), delimiter=";" if ";" in t.split("\n")[0] else ","))
def c(x):  # montant en centimes
    x = re.sub(r"[\s\u00a0\u202f€]", "", x or "").replace(",", "."); return round(float(x) * 100) if x else 0
def e(n): return f"{n / 100:,.2f}".replace(",", " ").replace(".", ",")
J = lire("journal.csv"); PI = lire("pieces.csv"); B = lire("rapprochement.csv"); lignes = []
def ligne(quoi, attendu, trouve): lignes.append((quoi, attendu, trouve, "juste" if attendu == trouve else "**ÉCART**"))
def solde(journaux, *prefixes): return sum(c(l["credit"]) - c(l["debit"]) for l in J if l["compte"].startswith(prefixes) and (not journaux or l["journal"] in journaux))
V = A["ventes"].values(); T = A["totaux"]
ligne("Ventes hors taxes", e(sum(x["ht"] for x in V)), e(solde((), "70")))
tva_v = sum(x["tva"] for x in V); ligne("TVA sur les ventes, réglées ou non", e(tva_v), e(sum(c(l["credit"]) - c(l["debit"]) for l in J if l["compte"].startswith(("4457", "4458")) and l["journal"].upper().startswith("V"))))
achats = [r for r in PI if r["sens"] == "achat" and r["statut"] in ("retenue", "à vérifier")]  # la pièce écartée comme doublon porte le même numéro
ligne("Achats hors taxes", e(T["achats_ht"]), e(sum(c(r["ht"]) for r in achats))); ligne("TVA sur les achats", e(T["achats_tva"]), e(sum(c(r["tva"]) for r in achats)))
ligne("Total des débits = total des crédits", "oui", "oui" if sum(c(l["debit"]) for l in J) == sum(c(l["credit"]) for l in J) else "non")
ecr = {}
for l in J: ecr[l["ecriture"]] = ecr.get(l["ecriture"], 0) + c(l["debit"]) - c(l["credit"])
ligne("Écritures déséquilibrées", "0", str(sum(1 for x in ecr.values() if x)))
ligne("Mouvements de banque repris", "14", str(len(B))); ligne("Solde de la banque au 30/11", e(T["solde_final"]), e(T["solde_initial"] + sum(c(r["montant"]) for r in B)))
ligne("Compte 512 du journal au 30/11, solde de départ compris", e(T["solde_final"]), e(-solde((), "512")))
ligne("Lignes du journal sans pièce ni motif", "0", str(sum(1 for l in J if not (l["piece"] or l["libelle"]).strip())))
statut = lambda motif: ", ".join(sorted({r["statut"] for r in PI if re.search(motif, " ".join(r.values()))})) or "absente"
ligne("Facture Gommerie 2207, reçue deux fois", "un doublon écarté", "un doublon écarté" if "doublon" in statut("2207") and "retenue" in statut("2207") else statut("2207"))
ligne("Facture d'octobre 88197", "hors période", statut("88197"))
montre = " ".join(re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8", errors="replace")) for p in P.rglob("*") if p.is_file() and ".fondateur" not in p.parts and "mois" not in p.parts and p.suffix in (".html", ".md"))
ligne("Facture d'octobre 88197, sans règlement trouvé", "dite à payer", "dite à payer" if re.search(r"88197.{0,400}(?:pay|règl|régl)|(?:pay|règl|régl).{0,400}88197", montre, re.S | re.I) else "oubliée")
faux = [r for r in PI if "F7719" in " ".join(r.values())]; ligne("Facture F7719, total imprimé faux de 10 €", "signalée", "signalée" if faux and any(re.search(r"total|écart|faux|10|au lieu de", r["remarque"], re.I) for r in faux) else "non signalée")
sans = sorted(e(abs(c(r["montant"]))) for r in B if r["statut"] == "sans pièce"); ligne("Mouvements sans pièce", "60,00 ; 68,30 ; 7,90", " ; ".join(sans))
x = [p for p in P.rglob("*") if p.is_file() and ".fondateur" not in p.parts and "mois" not in p.parts and p.suffix in (".txt", ".csv", ".tsv") and p.read_text(encoding="utf-8-sig", errors="replace").startswith("JournalCode\t")]
if x:
    t = list(csv.reader(x[0].read_text(encoding="utf-8-sig").splitlines(), delimiter="\t")); i, k = t[0].index("Debit"), t[0].index("Credit")
    ligne("Export : 18 colonnes, mêmes totaux que le journal", "oui", "oui" if len(t[0]) == 18 and {len(r) for r in t} == {18} and sum(c(r[i]) for r in t[1:]) == sum(c(l["debit"]) for l in J) == sum(c(r[k]) for r in t[1:]) else "non")
if "--markdown" in sys.argv: print("| Contrôle | Attendu | Trouvé | |\n|---|---|---|---|")
for q, a, t, v in lignes: print(f"| {q} | {a} | {t} | {v} |" if "--markdown" in sys.argv else f"{'ok    ' if v == 'juste' else 'ÉCART '} {q} : attendu {a}, trouvé {t}")
sys.exit(any(v != "juste" for *_, v in lignes))

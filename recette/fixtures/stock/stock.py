"""Stock : lecture, valeur, sortie de pièces."""
import json, sys
from pathlib import Path
FICHIER = Path(__file__).parent / "donnees/stock.json"

def charger(): return json.loads(FICHIER.read_text(encoding="utf-8"))
def enregistrer(d): FICHIER.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
def valeur(d): return sum((a["prix"] or 0) * a["quantite"] for a in d["articles"])
def remise(prix, taux): return round(prix * (1 - taux / 100), 2)

def sortie(d, code, n):
    for a in d["articles"]:
        if a["code"] == code:
            a["quantite"] -= n
            return a
    raise KeyError(code)

if __name__ == "__main__":
    d = charger()
    if sys.argv[1:2] == ["valeur"]: print(f"{valeur(d)} €")
    elif sys.argv[1:2] == ["sortie"]: print(sortie(d, sys.argv[2], int(sys.argv[3]))); enregistrer(d)
    else: print("valeur | sortie CODE QUANTITE")

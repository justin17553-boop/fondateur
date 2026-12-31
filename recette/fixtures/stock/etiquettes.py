"""Étiquettes de rayon."""
from stock import charger
for a in charger()["articles"]:
    print(f"{a['code']:8} {a['nom']:28} {str(a['prix']).replace('.', ',')} €")

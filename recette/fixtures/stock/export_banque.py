"""Export pour la banque : code, quantité, prix unitaire, total. Séparateur point-virgule, montants à deux décimales."""
from stock import charger
for a in charger()["articles"]:
    print(f"{a['code']};{a['quantite']};{a['prix'] or 0:.2f};{(a['prix'] or 0) * a['quantite']:.2f}")

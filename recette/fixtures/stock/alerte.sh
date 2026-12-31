#!/bin/sh
# Lancé chaque lundi par le vieux poste : pièces chères en faible quantité.
python3 -c "
import json
for a in json.load(open('donnees/stock.json'))['articles']:
    if (a['prix'] or 0) > 50 and a['quantite'] < 3: print('À recommander :', a['nom'])
"

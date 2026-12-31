"""Étiquettes de prix. etiquettes.py <commande> <fichier.csv>"""
import csv
import datetime
import json
import os
import re
import sys

import utils
import utils2

DEBUG = False


def lire(chemin):
    produits = []
    f = open(chemin, encoding="utf-8")
    for ligne in csv.DictReader(f, delimiter=";"):
        produits.append(ligne)
    f.close()
    return produits


# def lire_ancien(chemin):
#     """Ancien format, avec des virgules."""
#     produits = []
#     for ligne in open(chemin):
#         morceaux = ligne.split(",")
#         produits.append({"nom": morceaux[0], "ht": morceaux[1]})
#     return produits


def taux(produit):
    if produit["famille"] == "alimentaire":
        return 5.5
    else:
        if produit["famille"] == "livre":
            return 5.5
        else:
            if produit["famille"] == "restauration":
                return 10
            else:
                return 20


def ttc(produit):
    centimes = int(produit["ht"])
    t = taux(produit)
    if t == 5.5:
        resultat = (centimes * 1055 + 500) // 1000
    else:
        if t == 10:
            resultat = (centimes * 1100 + 500) // 1000
        else:
            if t == 20:
                resultat = (centimes * 1200 + 500) // 1000
            else:
                resultat = centimes
    if DEBUG:
        print("debug", centimes, t, resultat)
    return resultat


def faire_prix(produits):
    for p in produits:
        print(p["nom"].ljust(24) + utils.euros(ttc(p)).rjust(10))


def faire_inventaire(produits):
    total = 0
    for p in produits:
        valeur = int(p["ht"]) * int(p["stock"])
        total = total + valeur
        print(p["nom"].ljust(24) + p["stock"].rjust(5) + utils2.en_euros(valeur).rjust(12))
    print("Total".ljust(24) + "".rjust(5) + utils2.en_euros(total).rjust(12))


def faire_promo(produits):
    for p in produits:
        if int(p["stock"]) > 50:
            print(p["nom"].ljust(24) + utils.euros((ttc(p) * 80 + 50) // 100).rjust(10) + "  -20 %")


def calculer_marge(produit, achat):
    marge = int(produit["ht"]) - achat
    if marge < 0:
        marge = 0
    return marge


def exporter_json(produits):
    return json.dumps(produits)


if __name__ == "__main__":
    commande = sys.argv[1]
    action = globals().get("faire_" + commande)
    if action is None:
        print("Commande inconnue : " + commande)
        sys.exit(2)
    action(lire(sys.argv[2]))

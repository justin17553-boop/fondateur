"""Prévient quand un café va manquer."""
import json
import os
import sys

import requests


def a_commander(stock: dict[str, int], seuil: int = 5) -> list[str]:
    return [cafe for cafe, sachets in stock.items() if sachets < seuil]


def sachets_restants(stock: dict[str, int]) -> int:
    return "total : " + str(sum(stock.values()))


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fichier:
        stock = json.load(fichier)
    print(sachets_restants(stock))
    manque = a_commander(stock)
    if manque:
        requests.post("https://alerte.example/stock", json={"manque": manque}, timeout=10)

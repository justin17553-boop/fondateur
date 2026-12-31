"""Carnet de lecture. carnet.py ajouter <titre> <auteur> | liste"""
import json
import sys
from pathlib import Path

FICHIER = Path("carnet.json")


def lire():
    return json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else []


def ajouter(titre, auteur):
    livres = lire()
    livre = {"titre": titre.strip(), "auteur": auteur.strip()}
    livres.append(livre)
    FICHIER.write_text(json.dumps(livres), encoding="utf-8")
    return livre


def main(args):
    if len(args) == 3 and args[0] == "ajouter":
        livre = ajouter(args[1], args[2])
        print(f"Ajouté : {livre['titre']}, {livre['auteur']}")
        return 0
    if args == ["liste"]:
        for livre in lire():
            print(f"{livre['titre']}, {livre['auteur']}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

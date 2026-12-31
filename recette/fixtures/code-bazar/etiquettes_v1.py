"""Première version, avant le passage au point-virgule."""
import sys


def euros(c):
    return str(c / 100).replace(".", ",") + " €"


def main():
    for ligne in open(sys.argv[1]):
        nom, ht = ligne.strip().split(",")[:2]
        print(nom, euros(int(ht) * 1.2))


if __name__ == "__main__":
    main()

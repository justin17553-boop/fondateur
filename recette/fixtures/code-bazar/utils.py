"""Petites fonctions."""


def euros(centimes):
    """1234 -> 12,34 €"""
    return f"{centimes // 100},{centimes % 100:02d} €"


def majuscule(texte):
    return texte[0].upper() + texte[1:]


def separer(texte):
    return texte.split(";")

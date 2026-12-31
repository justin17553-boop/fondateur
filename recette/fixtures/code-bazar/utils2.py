"""Petites fonctions, suite."""


def en_euros(centimes):
    """1234 -> 12,34 €"""
    entier = centimes // 100
    reste = centimes % 100
    return str(entier) + "," + str(reste).zfill(2) + " €"

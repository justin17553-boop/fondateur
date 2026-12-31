#!/usr/bin/env python3
"""Commandes de l'atelier : servir, lister, supprimer, purger."""

import argparse
import signal
import sqlite3
import sys
import threading
import time
from datetime import date

import regles
import serveur
import stockage


def _date(texte):
    jour = regles.lire_date(texte)
    if jour is None:
        raise argparse.ArgumentTypeError("date attendue sous la forme AAAA-MM-JJ")
    return jour


def _entier(minimum, maximum):
    def lire(texte):
        if not (texte.isdecimal() and minimum <= int(texte) <= maximum):
            raise argparse.ArgumentTypeError(f"nombre attendu entre {minimum} et {maximum}")
        return int(texte)
    return lire


def analyser_arguments(arguments):
    analyseur = argparse.ArgumentParser(
        prog="atelier.py",
        description="Le Rayon Têtu (atelier fictif). Base : variable ATELIER_BASE, "
        f"sinon {stockage.BASE_PAR_DEFAUT}.",
    )
    commandes = analyseur.add_subparsers(dest="commande", required=True)
    servir = commandes.add_parser("servir", help="page et API sur 127.0.0.1")
    servir.add_argument("--port", type=_entier(0, 65535), default=8000,
                        help="8000 par défaut ; 0 : port libre choisi par le système")
    servir.add_argument("--debit", type=_entier(1, 10000), default=60,
                        help="demandes de réservation admises par minute (60 par défaut)")
    lister = commandes.add_parser("lister", help="afficher les réservations")
    lister.add_argument("--date", type=_date, help="un seul jour, AAAA-MM-JJ")
    supprimer = commandes.add_parser("supprimer", help="effacer une réservation")
    supprimer.add_argument("reference", help="RT-XXXXXX")
    commandes.add_parser("purger", help="effacer les rendez-vous de plus de 30 jours")
    return analyseur.parse_args(arguments)


def servir(base, port, debit):
    try:
        atelier = serveur.creer_serveur(base, port=port, debit=debit)
    except OSError as erreur:
        print(f"Impossible de démarrer sur le port {port} : {erreur.strerror}. "
              "Essayez --port avec un autre nombre.", file=sys.stderr)
        return 1
    with atelier:
        print(f"Le Rayon Têtu : http://{serveur.ADRESSE}:{atelier.server_address[1]}/ "
              "(Ctrl+C pour arrêter)", flush=True)
        return 0 if servir_jusqu_a_ctrl_c(atelier) else 1


def servir_jusqu_a_ctrl_c(atelier):
    # Ctrl+C ne fait que lever un drapeau : une exception surgissant au milieu du
    # lancement d'un fil pouvait laisser le serveur tourner.
    # Rend False si le serveur s'est arrêté sans qu'on le lui demande.
    arret = []
    signal.signal(signal.SIGINT, lambda *_: arret.append(True))

    def ecouter():
        try:
            atelier.serve_forever()
        except Exception as erreur:  # au journal, le type seul
            atelier.noter(f"erreur du serveur : {type(erreur).__name__}")

    fil = threading.Thread(target=ecouter, daemon=True)
    fil.start()
    while not arret and fil.is_alive():
        time.sleep(0.2)
    if not arret:
        print("Le serveur s'est arrêté sur une erreur.", file=sys.stderr)
        return False
    atelier.shutdown()
    print("\nArrêt.")
    return True


def main(arguments=None):
    options = analyser_arguments(arguments)
    base = stockage.chemin_base()
    if base.is_relative_to(serveur.PUBLIC):
        print("Refus : la base ne doit pas être dans le dossier public.", file=sys.stderr)
        return 1
    try:
        stockage.preparer(base)  # hors du try du port : une base fautive n'est pas un port pris
        if options.commande == "servir":
            return servir(base, options.port, options.debit)
        if options.commande == "lister":
            stockage.purger(base, date.today())
            lignes = stockage.lister(base, options.date)
            for ligne in lignes:
                print("  ".join(ligne))
            if not lignes:
                print("Aucune réservation.")
        elif options.commande == "supprimer":
            reference = options.reference.strip().upper()
            if not stockage.supprimer(base, reference):
                print(f"Référence inconnue : {reference!r}.", file=sys.stderr)
                return 1
            print(f"Réservation {reference} effacée.")
        else:
            nombre = stockage.purger(base, date.today())
            print(f"{nombre} réservation(s) effacée(s).")
    except (sqlite3.Error, OSError) as erreur:
        print(f"Base inutilisable ({base}) : {type(erreur).__name__}. "
              "Vérifiez le chemin et les droits.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

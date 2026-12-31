"""Base SQLite des réservations. Toutes les requêtes sont paramétrées.

Deux garde-fous contre les demandes simultanées :
- la lecture puis l'écriture se font sous BEGIN IMMEDIATE (un seul écrivain) ;
- la table refuse elle-même une troisième place et une clé d'envoi en double.

Pas de mode WAL : avec secure_delete, une réservation effacée ne reste ainsi
dans aucun fichier annexe.
"""

import contextlib
import os
import secrets
import sqlite3
from datetime import timedelta
from pathlib import Path

import regles

BASE_PAR_DEFAUT = Path("~/.rayon-tetu/reservations.sqlite3")

_SCHEMA = f"""
CREATE TABLE IF NOT EXISTS reservations (
    reference  TEXT    NOT NULL UNIQUE,
    cle_envoi  TEXT    NOT NULL UNIQUE,
    prestation TEXT    NOT NULL,
    date       TEXT    NOT NULL,
    heure      TEXT    NOT NULL,
    place      INTEGER NOT NULL CHECK (place BETWEEN 1 AND {regles.CAPACITE}),
    nom        TEXT    NOT NULL,
    telephone  TEXT    NOT NULL,
    UNIQUE (date, heure, place)
)
"""
_CONTENU = ("prestation", "date", "heure", "nom", "telephone")


def chemin_base(environnement=os.environ):
    return Path(environnement.get("ATELIER_BASE") or BASE_PAR_DEFAUT).expanduser().resolve()


def preparer(chemin):
    """Crée la base au besoin, lisible par son seul propriétaire."""
    chemin = Path(chemin)
    chemin.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with contextlib.suppress(FileExistsError):
        os.close(os.open(chemin, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    with _connexion(chemin) as connexion:
        connexion.execute(_SCHEMA)


@contextlib.contextmanager
def _connexion(chemin):
    # mode=rw : une base disparue en cours de route n'est pas recréée en silence.
    connexion = sqlite3.connect(
        Path(chemin).resolve().as_uri() + "?mode=rw", uri=True, timeout=5, isolation_level=None
    )
    try:
        connexion.row_factory = sqlite3.Row
        connexion.execute("PRAGMA secure_delete = ON")
        yield connexion
    finally:
        connexion.close()  # une transaction non validée est annulée


def _nouvelle_reference(connexion):
    while True:
        reference = "RT-" + "".join(secrets.choice(regles.ALPHABET_REFERENCE) for _ in range(6))
        if not connexion.execute(
            "SELECT 1 FROM reservations WHERE reference = ?", (reference,)
        ).fetchone():
            return reference


def _public(ligne):
    return {champ: ligne[champ] for champ in ("reference", "prestation", "date", "heure")}


def reserver(chemin, donnees, maintenant):
    """Enregistre une demande. Rend (réponse publique, True si une ligne est créée)."""
    purger(chemin, maintenant.date())
    propre, erreurs = regles.analyser(donnees)
    if erreurs:
        erreurs.update(regles.erreurs_agenda(propre, maintenant))
        erreurs.pop("", None)
        raise regles.Refus("saisie_invalide", erreurs)

    with _connexion(chemin) as connexion:
        connexion.execute("BEGIN IMMEDIATE")
        deja = connexion.execute(
            "SELECT * FROM reservations WHERE cle_envoi = ?", (propre["cle_envoi"],)
        ).fetchone()
        if deja:
            if any(deja[champ] != propre[champ] for champ in _CONTENU):
                raise regles.Refus("cle_reutilisee")
            return _public(deja), False

        erreurs = regles.erreurs_agenda(propre, maintenant)
        if erreurs:
            raise regles.Refus("saisie_invalide", erreurs)

        prises = {
            ligne["place"]
            for ligne in connexion.execute(
                "SELECT place FROM reservations WHERE date = ? AND heure = ?",
                (propre["date"], propre["heure"]),
            )
        }
        libres = sorted(set(range(1, regles.CAPACITE + 1)) - prises)
        if not libres:
            raise regles.Refus("creneau_complet")

        ligne = {**propre, "reference": _nouvelle_reference(connexion), "place": libres[0]}
        connexion.execute(
            "INSERT INTO reservations (reference, cle_envoi, prestation, date, heure, place,"
            " nom, telephone) VALUES (:reference, :cle_envoi, :prestation, :date, :heure,"
            " :place, :nom, :telephone)",
            ligne,
        )
        connexion.execute("COMMIT")
        return _public(ligne), True


def places_prises(chemin, jour):
    with _connexion(chemin) as connexion:
        return dict(
            connexion.execute(
                "SELECT heure, count(*) FROM reservations WHERE date = ? GROUP BY heure",
                (jour.isoformat(),),
            ).fetchall()
        )


def lister(chemin, jour=None):
    filtre, valeurs = ("WHERE date = ?", (jour.isoformat(),)) if jour else ("", ())
    with _connexion(chemin) as connexion:
        return connexion.execute(
            "SELECT reference, date, heure, prestation, nom, telephone FROM reservations "
            f"{filtre} ORDER BY date, heure, reference",
            valeurs,
        ).fetchall()


def supprimer(chemin, reference):
    with _connexion(chemin) as connexion:
        return connexion.execute(
            "DELETE FROM reservations WHERE reference = ?", (reference,)
        ).rowcount == 1


def purger(chemin, aujourdhui):
    """R8 : efface les rendez-vous datant de plus de 30 jours. Rend leur nombre."""
    limite = (aujourdhui - timedelta(days=regles.CONSERVATION_JOURS)).isoformat()
    with _connexion(chemin) as connexion:
        return connexion.execute(
            "DELETE FROM reservations WHERE date < ?", (limite,)
        ).rowcount

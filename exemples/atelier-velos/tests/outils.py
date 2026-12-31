"""Outils communs aux tests : horloge figée, base jetable, serveur d'essai."""

import contextlib
import http.client
import io
import json
import sqlite3
import tempfile
import threading
import uuid
from datetime import datetime
from pathlib import Path

# Mardi 5 janvier 2027 à 8 h : tous les créneaux du jour sont ouverts.
MAINTENANT = datetime(2027, 1, 5, 8, 0)


def demande(**changements):
    corps = {
        "prestation": "crevaison",
        "date": "2027-01-05",
        "heure": "10:30",
        "nom": "Camille Exemple",
        "telephone": "06 39 98 00 00",
        "cle_envoi": str(uuid.uuid4()),
    }
    corps.update(changements)
    return corps


def compter(base):
    with contextlib.closing(sqlite3.connect(base)) as connexion:
        return connexion.execute("SELECT count(*) FROM reservations").fetchone()[0]


class BaseJetable:
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.base = Path(dossier.name) / "essai.sqlite3"


class Serveur(BaseJetable):
    """Un vrai serveur sur un port donné par le système, journaux capturés."""

    debit = 1000
    delai = 10

    def setUp(self):
        super().setUp()
        import serveur

        self.maintenant = MAINTENANT
        self.journal = io.StringIO()
        self.serveur = serveur.creer_serveur(
            self.base,
            port=0,
            horloge=lambda: self.maintenant,
            debit=self.debit,
            delai=self.delai,
            journal=self.journal,
        )
        self.port = self.serveur.server_address[1]
        fil = threading.Thread(
            target=self.serveur.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
        )
        fil.start()
        self.addCleanup(self.serveur.server_close)
        self.addCleanup(self.serveur.shutdown)

    def appeler(self, methode, chemin, corps=None, entetes=None):
        connexion = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connexion.request(methode, chemin, body=corps, headers=entetes or {})
            reponse = connexion.getresponse()
            return reponse.status, reponse.headers, reponse.read()
        finally:
            connexion.close()

    def reserver(self, corps, entetes=None):
        if not isinstance(corps, (bytes, str)):
            corps = json.dumps(corps)
        statut, _, contenu = self.appeler(
            "POST",
            "/api/reservations",
            corps,
            {"Content-Type": "application/json", **(entetes or {})},
        )
        return statut, json.loads(contenu)

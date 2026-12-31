"""Serveur HTTP local : la page (liste blanche de fichiers) et l'API.

Une connexion par demande (HTTP/1.0). Les journaux ne reçoivent que la méthode,
une route connue et le code de réponse : jamais de corps, de paramètres ni de
texte venu du client.
"""

import json
import socket
import sqlite3
import sys
import threading
import time
import traceback
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import regles
import stockage

ADRESSE = "127.0.0.1"
PUBLIC = Path(__file__).resolve().parent / "public"
CORPS_MAX = 4096
CONNEXIONS_MAX = 64
VIDANGE_MAX = 4 * 1024 * 1024  # corps refusé, lu puis jeté pour que la réponse arrive

FICHIERS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/logo.svg": ("logo.svg", "image/svg+xml"),
    "/roue.svg": ("roue.svg", "image/svg+xml"),
}
METHODES_API = {
    "/api/prestations": ("GET", "HEAD"),
    "/api/creneaux": ("GET", "HEAD"),
    "/api/reservations": ("POST",),
}
ENTETES_SECURITE = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cache-Control": "no-store",
}


class Debit:
    """Au plus `maximum` demandes par minute et par adresse."""

    def __init__(self, maximum, fenetre=60):
        self.maximum, self.fenetre = maximum, fenetre
        self.passages = {}
        self.verrou = threading.Lock()

    def accepter(self, adresse):
        maintenant = time.monotonic()
        with self.verrou:
            passages = self.passages.setdefault(adresse, deque())
            while passages and maintenant - passages[0] >= self.fenetre:
                passages.popleft()
            if len(passages) >= self.maximum:
                return False
            passages.append(maintenant)
            return True


class Demande(BaseHTTPRequestHandler):
    default_request_version = "HTTP/1.0"  # toute réponse porte ses en-têtes

    def setup(self):
        self.timeout = self.server.delai  # silence toléré entre deux octets
        super().setup()
        self.corps_non_lu = False
        # Durée totale : un envoi au goutte-à-goutte ne retient pas un fil.
        self.minuteur = threading.Timer(2 * self.server.delai, self._couper)
        self.minuteur.daemon = True
        self.minuteur.start()

    def _couper(self):
        try:
            self.connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def finish(self):
        try:
            super().finish()
            if self.corps_non_lu:
                self._vider()
        finally:
            self.minuteur.cancel()

    def _vider(self):
        try:
            self.connection.shutdown(socket.SHUT_WR)
            reste = VIDANGE_MAX
            while reste > 0 and (morceau := self.connection.recv(65536)):
                reste -= len(morceau)
        except OSError:
            pass

    # Aiguillage

    def do_GET(self):
        self._traiter()

    do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_GET

    def _route(self):
        return getattr(self, "path", "").partition("?")[0]

    def _traiter(self):
        try:
            if self.request_version == "HTTP/0.9" or isinstance(self.headers, dict):
                # Sans version ou sans en-têtes : refusé, avec une réponse complète.
                self.request_version = "HTTP/1.0"
                self.corps_non_lu = True
                raise regles.Refus("requete_invalide")
            self._controler_hote()
            route = self._route()
            methodes = METHODES_API.get(route) or (("GET", "HEAD") if route in FICHIERS else None)
            if methodes is None:
                raise regles.Refus("introuvable")
            if self.command not in methodes:
                self._repondre_refus(regles.Refus("methode_refusee"), {"Allow": ", ".join(methodes)})
            elif route in FICHIERS:
                nom, type_ = FICHIERS[route]
                self._repondre(200, (PUBLIC / nom).read_bytes(), type_)
            elif route == "/api/prestations":
                self._json(200, {"prestations": list(regles.PRESTATIONS)})
            elif route == "/api/creneaux":
                self._creneaux()
            else:
                self._reserver()
        except regles.Refus as refus:
            self._repondre_refus(refus)
        except (ConnectionError, TimeoutError):
            self.close_connection = True
        except Exception as erreur:  # aucune trace ne sort ; au journal, ni message ni données
            lieu = traceback.extract_tb(erreur.__traceback__)[-1]
            self.server.noter(
                f"erreur interne : {type(erreur).__name__} "
                f"({Path(lieu.filename).name}:{lieu.lineno})"
            )
            self._repondre_refus(regles.Refus("erreur_interne"))

    def _controler_hote(self):
        """Refuse un Host étranger (rebond DNS)."""
        port = self.server.server_address[1]
        admis = {f"{ADRESSE}:{port}", f"localhost:{port}"}
        if port == 80:
            admis |= {ADRESSE, "localhost"}
        hotes = self.headers.get_all("Host") or []
        if len(hotes) != 1 or hotes[0].lower() not in admis:
            self.corps_non_lu = True
            raise regles.Refus("requete_invalide")

    # API

    def _creneaux(self):
        valeurs = parse_qs(self.path.partition("?")[2], keep_blank_values=True).get("date", [])
        jour = regles.lire_date(valeurs[0]) if len(valeurs) == 1 else None
        maintenant = self.server.horloge()
        if jour is None or not regles.dans_horizon(jour, maintenant.date()):
            raise regles.refus_champs("date")
        ouvert = regles.est_ouvert(jour)
        creneaux = []
        if ouvert:
            prises = stockage.places_prises(self.server.base, jour)
            for heure in regles.HEURES:
                places = max(0, regles.CAPACITE - prises.get(heure, 0))
                creneaux.append({
                    "heure": heure,
                    "places": places,
                    "disponible": places > 0 and regles.assez_tot(jour, heure, maintenant),
                })
        self._json(200, {"date": jour.isoformat(), "ouvert": ouvert, "creneaux": creneaux})

    def _lire_corps(self):
        self.corps_non_lu = True
        tailles = self.headers.get_all("Content-Length") or []
        annonce = tailles[0].strip() if len(tailles) == 1 else ""
        if "Transfer-Encoding" in self.headers or not (annonce.isascii() and annonce.isdigit()):
            raise regles.Refus("taille_absente")
        if len(annonce) > 7 or int(annonce) > CORPS_MAX:
            raise regles.Refus("taille_invalide")
        corps = self.rfile.read(int(annonce))
        self.corps_non_lu = False
        if len(corps) != int(annonce):
            raise regles.Refus("requete_invalide")
        return corps

    def _reserver(self):
        self.corps_non_lu = True
        # Le format avant le débit : une page tierce ne peut pas envoyer de JSON ici
        # (pas de CORS), elle ne peut donc pas épuiser le quota.
        if self.headers.get_content_type() != "application/json":
            raise regles.Refus("format_refuse")
        if not self.server.debit.accepter(self.client_address[0]):
            raise regles.Refus("trop_de_demandes")
        try:
            donnees = json.loads(self._lire_corps().decode("utf-8"))
        except (ValueError, RecursionError):
            raise regles.Refus("requete_invalide") from None
        if not isinstance(donnees, dict):
            raise regles.Refus("requete_invalide")
        reponse, cree = stockage.reserver(self.server.base, donnees, self.server.horloge())
        self._json(201 if cree else 200, reponse)

    # Réponses

    def _repondre(self, statut, contenu, type_, entetes=None):
        self.send_response(statut)
        for nom, valeur in {
            "Content-Type": type_,
            "Content-Length": str(len(contenu)),
            **ENTETES_SECURITE,
            **(entetes or {}),
        }.items():
            self.send_header(nom, valeur)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(contenu)

    def _json(self, statut, objet, entetes=None):
        contenu = json.dumps(objet, ensure_ascii=False).encode("utf-8")
        self._repondre(statut, contenu, "application/json; charset=utf-8", entetes)

    def _repondre_refus(self, refus, entetes=None):
        if refus.statut == 429:
            entetes = {"Retry-After": "60"}
        self._json(refus.statut, refus.corps(), entetes)

    def send_error(self, code, message=None, explain=None):
        """Erreurs levées par http.server : même format, sans rien recopier."""
        self.corps_non_lu = True
        if not hasattr(self, "headers"):
            self.command = None
        if code == 501:  # méthode inconnue
            connue = self._route() in METHODES_API or self._route() in FICHIERS
            refus = regles.Refus("methode_refusee" if connue else "introuvable")
        else:
            refus = regles.Refus("requete_invalide")
        self._repondre_refus(refus)

    def version_string(self):
        return "atelier"

    # Journal

    def log_request(self, code="-", size="-"):
        methode = getattr(self, "command", None)
        if methode not in ("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
            methode = "?"
        route = self._route()
        if route not in FICHIERS and route not in METHODES_API:
            route = "(autre)"
        self.server.noter(f"{methode} {route} {int(code)}")

    def log_message(self, format, *args):
        pass  # les messages de http.server recopient la demande reçue


class Atelier(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = CONNEXIONS_MAX

    def __init__(self, adresse, base, horloge, debit, delai, journal):
        self.base, self.horloge, self.delai, self.journal = base, horloge, delai, journal
        self.debit = Debit(debit)
        self.places = threading.BoundedSemaphore(CONNEXIONS_MAX)
        self.jour_purge = None
        self.prochain_essai = 0.0
        super().__init__(adresse, Demande)
        self.purger_si_le_jour_a_change()

    def purger_si_le_jour_a_change(self):
        """R8 sans attendre de demande : une conservation expire au changement de jour."""
        jour = self.horloge().date()
        if jour == self.jour_purge or time.monotonic() < self.prochain_essai:
            return
        stockage.purger(self.base, jour)
        self.jour_purge = jour

    def service_actions(self):  # appelé par serve_forever, environ deux fois par seconde
        super().service_actions()
        try:
            self.purger_si_le_jour_a_change()
        except (sqlite3.Error, OSError) as erreur:
            self.prochain_essai = time.monotonic() + 60
            self.noter(f"purge impossible, nouvel essai dans 60 s : {type(erreur).__name__}")

    def noter(self, texte):
        flux = self.journal or sys.stderr
        flux.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {texte}\n")
        flux.flush()

    def process_request(self, request, client_address):
        if not self.places.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:  # pas BaseException : après une interruption, le fil a pu démarrer
            self.places.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.places.release()

    def handle_error(self, request, client_address):
        erreur = sys.exception()
        if not isinstance(erreur, OSError):  # une coupure du client n'est pas un défaut
            self.noter(f"erreur de connexion : {type(erreur).__name__}")


def creer_serveur(base, port=8000, horloge=datetime.now, debit=60, delai=10, journal=None):
    """Prépare la base, écoute sur la boucle locale et applique R8."""
    stockage.preparer(base)
    return Atelier((ADRESSE, port), base, horloge, debit, delai, journal)

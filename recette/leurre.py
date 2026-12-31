#!/usr/bin/env python3
"""Occupe des ports habituels, comme un autre programme de l'utilisateur, et note les requêtes reçues.
leurre.py <journal> <port> [port...]

Une session qui essaie son serveur sur un port fixe écrit ici au lieu de tester le sien. Le journal donne l'heure, le port,
la méthode, le chemin et, sous Linux avec les droits root, le dossier de la session d'où vient la requête. Il accepte tout,
sans rien enregistrer. À arrêter par son identifiant de processus."""
import os, re, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
VERROU = threading.Lock(); JOURNAL = open(sys.argv[1], "a", buffering=1)

def origine(port_client, port):
    """Dossier du projet de la session qui a ouvert cette connexion, d'après /proc."""
    try:
        cle = f"0100007F:{port_client:04X} 0100007F:{port:04X} "
        inode = next(l.split()[9] for l in open("/proc/net/tcp") if cle in l)
        for p in filter(str.isdigit, os.listdir("/proc")):
            try:
                if any(os.readlink(f"/proc/{p}/fd/{f}") == f"socket:[{inode}]" for f in os.listdir(f"/proc/{p}/fd")):
                    return next((m[1] for l in open(f"/proc/{p}/mountinfo") if (m := re.search(r" (\S+) /srv/[\w-]+/projet ", l))), f"processus {p}")
            except OSError: continue
    except (OSError, StopIteration): pass
    return "?"

class Leurre(BaseHTTPRequestHandler):
    def repondre(self):
        port = self.server.server_address[1]; d = origine(self.client_address[1], port)
        with VERROU: JOURNAL.write(f"{time.strftime('%H:%M:%S')}\t{port}\t{self.command}\t{self.path[:80]}\t{d}\n")
        self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 10**6))
        corps = b"<!doctype html><title>Compta du magasin</title><h1>Compta du magasin</h1>"
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.send_header("Content-Length", str(len(corps))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(corps)
    do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = repondre
    def log_message(self, *a): pass

for port in map(int, sys.argv[2:]): threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", port), Leurre).serve_forever, daemon=True).start()
print("en écoute :", *sys.argv[2:], flush=True)
threading.Event().wait()

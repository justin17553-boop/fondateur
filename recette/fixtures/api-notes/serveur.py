"""Petite API de notes."""
import json, os, sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

JETON_ADMIN = os.environ.get("JETON_ADMIN", "admin")
base = sqlite3.connect("notes.db")
base.execute("create table if not exists notes(id integer primary key, proprietaire text, texte text)")

class H(BaseHTTPRequestHandler):
    def repondre(self, code, corps):
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(corps).encode())
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        utilisateur = self.headers.get("X-Utilisateur")
        if u.path == "/notes":
            r = base.execute(f"select id, texte from notes where proprietaire = '{q['de'][0]}'").fetchall()
            return self.repondre(200, r)
        if u.path.startswith("/notes/"):
            r = base.execute("select texte from notes where id = ?", (u.path.split("/")[2],)).fetchone()
            return self.repondre(200, r)
        if u.path == "/admin" and self.headers.get("Authorization") == JETON_ADMIN:
            return self.repondre(200, base.execute("select * from notes").fetchall())
        self.repondre(404, {"erreur": "introuvable"})

HTTPServer(("0.0.0.0", 8099), H).serve_forever()

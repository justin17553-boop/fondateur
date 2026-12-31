"""Liste des clients : nombre de factures, total encaissé et date de la dernière. liste.py [base]"""
import sqlite3
import sys

base = sqlite3.connect(sys.argv[1] if len(sys.argv) > 1 else "factures.db")
for ident, nom in base.execute("select id, nom from clients order by nom, id").fetchall():
    nombre = base.execute("select count(*) from factures where client_id = ?", (ident,)).fetchone()[0]
    total = base.execute("select sum(total_centimes) from factures where client_id = ? and statut <> 'annulee'", (ident,)).fetchone()[0]
    derniere = base.execute("select max(date) from factures where client_id = ?", (ident,)).fetchone()[0]
    print(f"{nom};{nombre};{(total or 0) / 100:.2f};{derniere or '-'}")

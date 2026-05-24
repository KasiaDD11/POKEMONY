import sqlite3
from flask import g

DATABASE = "pokedex.db"  # Nowy plik bazy danych

def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db
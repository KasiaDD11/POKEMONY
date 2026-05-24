from flask import Flask, g
import secrets
from db import get_db
from web.routes import web

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_urlsafe(16)
app.register_blueprint(web)

# Tabela pamięta id oraz nazwę pokemona
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS caught_pokemons(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
"""

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.cli.command("init-db")
def init_db_command():
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()
    print("✔ Pokedex (baza danych) zainicjalizowany!")

@app.cli.command("seed-db")
def seed_db_command():
    db = get_db()
    howMany = db.execute("SELECT COUNT(*) FROM caught_pokemons").fetchone()[0]
    if howMany == 0:
        db.executemany("INSERT INTO caught_pokemons(name) VALUES (?)",
                       [["pikachu"], ["bulbasaur"], ["charmander"]])
        db.commit()
        print("✔ Dodano Pokemony startowe!")

if __name__ == "__main__":
    app.run(debug=True)
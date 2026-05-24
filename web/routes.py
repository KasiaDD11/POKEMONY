from flask import Blueprint, render_template, redirect, url_for, flash, request
import requests
from db import get_db

web = Blueprint("web", __name__)

# 1. STRONA GŁÓWNA - TWOJA KOLEKCJA POKEMONÓW
@web.route("/")
def index():
    db = get_db()
    pokemons = db.execute("SELECT id, name FROM caught_pokemons").fetchall()
    
    pokedex_list = []
    
    for pokemon in pokemons:
        name_lower = pokemon["name"].lower().strip()
        api_url = f"https://pokeapi.co/api/v2/pokemon/{name_lower}"
        
        try:
            response = requests.get(api_url, timeout=4)
            if response.status_code == 200:
                data = response.json()
                
                # Wyciągamy potrzebne dane z wielkiego JSON-a:
                image_url = data["sprites"]["front_default"]  # Link do obrazka
                types = [t["type"]["name"].capitalize() for t in data["types"]] # Lista typów
                pokemon_type = ", ".join(types)
                weight = data["weight"] / 10  # API podaje wagę w hektogramach, zamieniamy na kg
                height = data["height"] / 10  # API podaje wzrost w decymetrach, zamieniamy na metry
                
                status = "OK"
            else:
                image_url = None
                pokemon_type = "Nieznany"
                weight, height = 0, 0
                status = "Nie znaleziono w PokeAPI"
        except requests.exceptions.RequestException:
            image_url = None
            pokemon_type = "Błąd sieci"
            weight, height = 0, 0
            status = "Brak połączenia"

        pokedex_list.append({
            "id": pokemon["id"],
            "name": pokemon["name"].capitalize(),
            "image": image_url,
            "type": pokemon_type,
            "weight": weight,
            "height": height,
            "status": status
        })
        
    return render_template("list_pokemons.html", pokedex=pokedex_list)

# 2. ŁAPANIE (DODAWANIE) NOWEGO POKEMONA
@web.route("/catch", methods=["GET", "POST"])
def catch_pokemon():
    if request.method == "POST":
        name = request.form.get("name").strip().lower()
        
        if not name:
            flash("Wpisz nazwę Pokemona!")
            return render_template("catch.html")
            
        # Zanim dodamy do bazy, sprawdzamy SZYBKO czy takie Pokemon w ogóle istnieje w API
        api_url = f"https://pokeapi.co/api/v2/pokemon/{name}"
        try:
            response = requests.get(api_url, timeout=3)
            if response.status_code != 200:
                flash(f"Pokemon o nazwie '{name}' nie istnieje w oficjalnej bazie danych!")
                return render_template("catch.html")
        except:
            flash("Nie można zweryfikować Pokemona (brak internetu), ale dodaję awaryjnie.")

        try:
            db = get_db()
            db.execute("INSERT INTO caught_pokemons(name) VALUES (?)", [name])
            db.commit()
            flash(f"Sukces! Złapałeś nowego Pokemona: {name.capitalize()}!")
            return redirect(url_for("web.index"))
        except:
            flash("Już masz tego Pokemona w swoim Pokedexie!")
            return render_template("catch.html")
            
    return render_template("catch.html")

# 3. WYPUSZCZENIE POKEMONA (USUNIĘCIE Z BAZY)
@web.route("/release/<int:pokemon_id>", methods=["POST"])
def release_pokemon(pokemon_id):
    db = get_db()
    db.execute("DELETE FROM caught_pokemons WHERE id = ?", [pokemon_id])
    db.commit()
    flash("Pokemon został wypuszczony na wolność.")
    return redirect(url_for("web.index"))
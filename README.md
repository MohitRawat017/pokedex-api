# Pokédex API

A small Flask REST API for exploring Pokémon data from two CSV files. It was
built as a learning project for Flask, pandas, and REST endpoint design.

## Files

```text
pokedex-api/
├── main.py                        # Flask routes
├── poke.py                        # Data loading and query helpers
├── All_Pokemon.csv                # Pokémon dataset (types, stats, matchups, ...)
├── Pokemon_Evolution_Database.csv # Evolution chains keyed by Name
├── pokemon.ipynb                  # Data exploration notebook
├── requirements.txt
└── README.md
```

## Requirements and setup

- Python 3.x
- Flask, pandas, requests (see `requirements.txt`)

```bash
git clone https://github.com/MohitRawat017/pokedex-api.git
cd pokedex-api
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The API runs at `http://localhost:5000` in Flask debug mode. `poke.py` loads
`All_Pokemon.csv` and `Pokemon_Evolution_Database.csv` from its own directory,
so you can start the server from any working directory.

## Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/pokedex` | All Pokémon records as JSON: `Name`, `Type 1`, `Type 2`, `Abilities`, `Generation`, `Final Evolution`, `Catch Rate`, `Legendary`, `Mega Evolution` |
| `GET` | `/legendary` | Same fields, only rows where `Legendary == 1` |
| `GET` | `/strength/<pokemon>` | Stats for one Pokémon (`Name`, `Abilities`, `HP`, `Att`, `Spa`, `Spd`, `BST`, `Mean`), case-insensitive; `404` if not found |
| `GET` | `/compare/<poke1>/<poke2>` | `{ "poke1": <stats or null>, "poke2": <stats or null> }` |
| `GET` | `/evolution/<name>` | Evolution record (`Name`, `Evolution`) from the evolution CSV; `404` if not found |
| `GET` | `/weakness/<name>` | `{ "weaknesses": [{Type, Effectiveness}], "counter_pokemons": [{Name, Type 1, Type 2}] }`; types with effectiveness >= 2.0 are listed as weaknesses |
| `GET` | `/leaderboard/` | All Pokémon stats sorted by `Mean` descending (note the trailing slash) |
| `GET` | `/pokemon/<name>/image` | Redirects to the Pokémon sprite URL on the PokeAPI GitHub sprites repo |

### Examples

```bash
curl http://localhost:5000/pokedex
curl http://localhost:5000/legendary
curl http://localhost:5000/strength/Pikachu
curl http://localhost:5000/compare/Pikachu/Charizard
curl http://localhost:5000/evolution/Pikachu
curl http://localhost:5000/weakness/Pikachu
curl http://localhost:5000/leaderboard/
```

Response shapes vary: `/pokedex` and `/leaderboard/` return JSON arrays as
strings (Flask serves strings as `text/html` unless wrapped in `jsonify`),
`/compare` returns a JSON object whose values are stat objects (or `null`), and
the other routes return JSON responses.

## Dataset

`All_Pokemon.csv` includes base stats, types, abilities, generation, legendary
status, and type-effectiveness columns (`Against Fire`, `Against Water`, ...).
`Pokemon_Evolution_Database.csv` has `Name` and an `Evolution` string
representation of the chain. The datasets are committed with the repo.

## Known limitations

- **Learning project:** the code favors clarity over production hardening.
- **Error handling:** `GET /compare/...` returns `null` for an unknown name
  instead of a `404`; `GET /weakness/<name>` returns `200` with empty lists for
  an unknown name.
- **Image redirect:** `GET /pokemon/<name>/image` calls `redirect(None)` when the
  name is not found, which returns a 302 with no external `Location` instead of
  a clean `404`.
- **No tests:** there is no automated test suite.
- **Companion client:** the separate `pokeAPI-consumer-backend-using-flask-` repo
  expects JSON `{ "image_url": ... }` from the image endpoint, while this API
  redirects to the sprite URL.
- **Image route note:** names are matched case-insensitively with `-` replaced
  by spaces.
- **License:** this project is for educational purposes; no license file is
  included.

## Acknowledgments

- Built as a hands-on Flask/pandas API learning project.
- Pokémon data is used for educational demonstration only.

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
├── tests/
│   └── test_pokedex_api.py        # Flask test_client regression tests
├── requirements.txt
└── README.md
```

## Requirements and setup

- Python 3.x
- Flask and pandas (see `requirements.txt`)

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

All JSON endpoints return `application/json`. Unknown Pokémon names return
HTTP `404` with a JSON error payload.

| Method | Path | Description |
|---|---|---|
| `GET` | `/pokedex` | All Pokémon records as a JSON array (`Name`, `Type 1`, `Type 2`, `Abilities`, `Generation`, `Final Evolution`, `Catch Rate`, `Legendary`, `Mega Evolution`) |
| `GET` | `/legendary` | Same fields as `/pokedex`, filtered to rows where `Legendary == 1` |
| `GET` | `/strength/<pokemon>` | Stats for one Pokémon (`Name`, `Abilities`, `HP`, `Att`, `Spa`, `Spd`, `BST`, `Mean`), case-insensitive; `404` if not found |
| `GET` | `/compare/<poke1>/<poke2>` | `{ "poke1": <stats>, "poke2": <stats> }`; `404` with `"error"` and `null` for any missing Pokémon |
| `GET` | `/evolution/<name>` | Evolution record (`Name`, `Evolution`) from the evolution CSV; `404` if not found |
| `GET` | `/weakness/<name>` | `{ "weaknesses": [{Type, Effectiveness}], "counter_pokemons": [{Name, Type 1, Type 2}] }` for types with effectiveness >= `2.0`; `404` if not found |
| `GET` | `/leaderboard/` | All Pokémon stats sorted by `Mean` descending (note the trailing slash) |
| `GET` | `/pokemon/<name>/image` | Redirects (`302`) to the PokeAPI GitHub sprite URL by default, or returns `200` JSON `{"name", "image_url"}` when `?format=json` or `Accept: application/json` is sent; `404` if not found |

### Examples

```bash
curl http://localhost:5000/pokedex
curl http://localhost:5000/legendary
curl http://localhost:5000/strength/Pikachu
curl http://localhost:5000/compare/Pikachu/Charizard
curl http://localhost:5000/evolution/Pikachu
curl http://localhost:5000/weakness/Pikachu
curl http://localhost:5000/leaderboard/
curl -i http://localhost:5000/pokemon/Pikachu/image
curl "http://localhost:5000/pokemon/Pikachu/image?format=json"
```

## Dataset

`All_Pokemon.csv` includes base stats, types, abilities, generation, legendary
status, and type-effectiveness columns (`Against Fire`, `Against Water`, ...).
`Pokemon_Evolution_Database.csv` has `Name` and an `Evolution` string
representation of the chain. The datasets are committed with the repo.

## Tests

Run the Flask test-client regression suite:

```bash
python -m unittest discover -s tests -v
```

## Known limitations

- **Learning project:** the server runs in Flask debug mode when invoked via
  `python main.py`.
- **Image route lookup:** names are matched case-insensitively first, then with
  `-` replaced by spaces as a fallback (so both `Ho-Oh` and `Mr-Mime` work).
- **Evolution payload format:** `Evolution` is returned as the raw string from
  `Pokemon_Evolution_Database.csv` rather than a parsed nested graph.
- **License:** this project is for educational purposes; no license file is
  included.

## Acknowledgments

- Built as a hands-on Flask/pandas API learning project.
- Pokémon data is used for educational demonstration only.

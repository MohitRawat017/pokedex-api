from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
data = pd.read_csv(BASE_DIR / "All_Pokemon.csv")
evolution_data = pd.read_csv(BASE_DIR / "Pokemon_Evolution_Database.csv")

_POKEDEX_COLS = [
    "Name",
    "Type 1",
    "Type 2",
    "Abilities",
    "Generation",
    "Final Evolution",
    "Catch Rate",
    "Legendary",
    "Mega Evolution",
]
_STATS_COLS = ["Name", "Abilities", "HP", "Att", "Spa", "Spd", "BST", "Mean"]
_AGAINST_COLS = [
    "Against Normal",
    "Against Fire",
    "Against Water",
    "Against Electric",
    "Against Grass",
    "Against Ice",
    "Against Fighting",
    "Against Poison",
    "Against Ground",
    "Against Flying",
    "Against Psychic",
    "Against Bug",
    "Against Rock",
    "Against Ghost",
    "Against Dragon",
    "Against Dark",
    "Against Steel",
    "Against Fairy",
]


def _clean_record(row: pd.Series) -> dict[str, Any]:
    """Convert a DataFrame row into a JSON-safe Python dict (NaN -> None)."""
    record: dict[str, Any] = {}
    for key, val in row.items():
        if pd.isna(val):
            record[key] = None
        elif hasattr(val, "item"):
            record[key] = val.item()
        else:
            record[key] = val
    return record


def pokedex() -> str:
    """Return all Pokemon overview records serialized as a JSON array string."""
    return data[_POKEDEX_COLS].to_json(orient="records")


def legends() -> str:
    """Return legendary Pokemon records serialized as a JSON array string."""
    legendary = data.loc[data["Legendary"] == 1, _POKEDEX_COLS]
    return legendary.to_json(orient="records")


def stats(pokemon: str) -> dict[str, Any] | None:
    """Return base stats for one Pokemon by case-insensitive name, or None."""
    clean = (pokemon or "").strip().lower()
    if not clean:
        return None
    row = data.loc[data["Name"].str.lower() == clean, _STATS_COLS]
    if row.empty:
        return None
    return _clean_record(row.iloc[0])


def leaderboard() -> str:
    """Return all Pokemon stats sorted by Mean descending as a JSON array string."""
    ranked = data[_STATS_COLS].sort_values(by="Mean", ascending=False)
    return ranked.to_json(orient="records")


def weakness_and_counters(
    name: str, threshold: float = 2.0, counters_per_type: int = 2
) -> dict[str, Any] | None:
    """Return type weaknesses (>= threshold) and counter Pokemon, or None if unknown."""
    clean = (name or "").strip().lower()
    if not clean:
        return None
    mask = data["Name"].str.lower() == clean
    if not mask.any():
        return None

    row = data.loc[mask].iloc[0]
    type_map = {c: c.replace("Against ", "") for c in _AGAINST_COLS}

    weaknesses = [
        {"Type": type_map[c], "Effectiveness": float(row[c])}
        for c in _AGAINST_COLS
        if row[c] >= threshold
    ]

    weak_types = {d["Type"] for d in weaknesses}
    counters = []
    for t in sorted(weak_types):
        counter_rows = data[(data["Type 1"] == t) | (data["Type 2"] == t)][
            ["Name", "Type 1", "Type 2"]
        ].drop_duplicates()
        for _, counter_row in counter_rows.head(counters_per_type).iterrows():
            counters.append(
                {
                    "Name": counter_row["Name"],
                    "Type 1": counter_row["Type 1"],
                    "Type 2": counter_row["Type 2"]
                    if pd.notna(counter_row["Type 2"])
                    else None,
                }
            )

    return {"weaknesses": weaknesses, "counter_pokemons": counters}


def evolution_chain(name: str) -> dict[str, Any] | None:
    """Return evolution record for a Pokemon by case-insensitive name, or None."""
    clean = (name or "").strip().lower()
    if not clean:
        return None
    poke_data = evolution_data[evolution_data["Name"].str.lower() == clean]
    if poke_data.empty:
        return None
    return _clean_record(poke_data.iloc[0])


def get_image_url(name: str) -> str | None:
    """Return PokeAPI sprite URL for a Pokemon name (exact match, then hyphen->space)."""
    clean = (name or "").strip().lower()
    if not clean:
        return None

    names_lower = data["Name"].str.lower()
    matches = data[names_lower == clean]
    if matches.empty and "-" in clean:
        matches = data[names_lower == clean.replace("-", " ")]

    if matches.empty:
        return None

    number = int(matches.iloc[0]["Number"])
    return f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{number}.png"

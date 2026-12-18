from flask import Flask, Response, jsonify, redirect, request

import poke

app = Flask(__name__)


def _json_response(payload: str, status: int = 200) -> Response:
    """Wrap a pre-serialized JSON string in a properly typed application/json Response."""
    return Response(response=payload, status=status, mimetype="application/json")


@app.route("/pokedex")
def pokedex():
    return _json_response(poke.pokedex())


@app.route("/legendary")
def legends():
    return _json_response(poke.legends())


@app.route("/strength/<pokemon>")
def powers(pokemon):
    if not pokemon or not pokemon.strip():
        return jsonify({"error": "Missing 'Name' parameter"}), 400
    result = poke.stats(pokemon)
    if result is None:
        return jsonify({"error": f"Pokemon '{pokemon}' not found"}), 404
    return jsonify(result), 200


@app.route("/compare/<poke1>/<poke2>")
def compare(poke1, poke2):
    stats1 = poke.stats(poke1)
    stats2 = poke.stats(poke2)
    if stats1 is None or stats2 is None:
        missing = [
            name
            for name, stats_obj in ((poke1, stats1), (poke2, stats2))
            if stats_obj is None
        ]
        return (
            jsonify(
                {
                    "error": f"Pokemon not found: {', '.join(missing)}",
                    "poke1": stats1,
                    "poke2": stats2,
                }
            ),
            404,
        )
    return jsonify({"poke1": stats1, "poke2": stats2}), 200


@app.route("/evolution/<name>")
def evolution_chain(name):
    chain = poke.evolution_chain(name)
    if not chain:
        return jsonify({"error": f"Pokemon '{name}' not found", "chain": []}), 404
    return jsonify(chain), 200


@app.route("/weakness/<name>")
def weakness(name):
    result = poke.weakness_and_counters(name)
    if result is None:
        return (
            jsonify(
                {
                    "error": f"Pokemon '{name}' not found",
                    "weaknesses": [],
                    "counter_pokemons": [],
                }
            ),
            404,
        )
    return jsonify(result), 200


@app.route("/leaderboard/")
def leaderboard():
    return _json_response(poke.leaderboard())


@app.route("/pokemon/<name>/image")
def get_pokemon_image(name):
    url = poke.get_image_url(name)
    if url is None:
        return jsonify({"error": f"Pokemon '{name}' not found"}), 404

    wants_json = request.args.get("format") == "json" or (
        "application/json" in request.headers.get("Accept", "")
        and request.accept_mimetypes["application/json"]
        > request.accept_mimetypes["text/html"]
    )
    if wants_json:
        return jsonify({"name": name, "image_url": url}), 200
    return redirect(url)


if __name__ == "__main__":
    app.run(debug=True)

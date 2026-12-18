import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from main import app


class PokedexApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pokedex_returns_typed_json_list(self):
        resp = self.client.get("/pokedex")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "application/json")
        data = resp.get_json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 1000)
        self.assertIn("Name", data[0])
        self.assertIn("Type 1", data[0])

    def test_legendary_returns_typed_json_list(self):
        resp = self.client.get("/legendary")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "application/json")
        data = resp.get_json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        self.assertTrue(all(item["Legendary"] == 1 for item in data))

    def test_leaderboard_returns_typed_json_sorted_descending(self):
        resp = self.client.get("/leaderboard/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "application/json")
        data = resp.get_json()
        self.assertIsInstance(data, list)
        means = [row["Mean"] for row in data]
        self.assertEqual(means, sorted(means, reverse=True))

    def test_strength_valid_and_invalid(self):
        ok = self.client.get("/strength/pikachu")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.mimetype, "application/json")
        self.assertEqual(ok.get_json()["Name"], "Pikachu")

        missing = self.client.get("/strength/NotARealPokemon")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.mimetype, "application/json")
        self.assertIn("error", missing.get_json())

    def test_compare_valid_and_invalid(self):
        ok = self.client.get("/compare/Pikachu/Charizard")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.mimetype, "application/json")
        payload = ok.get_json()
        self.assertEqual(payload["poke1"]["Name"], "Pikachu")
        self.assertEqual(payload["poke2"]["Name"], "Charizard")

        missing = self.client.get("/compare/Pikachu/NotARealPokemon")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.mimetype, "application/json")
        err_payload = missing.get_json()
        self.assertIn("error", err_payload)
        self.assertEqual(err_payload["poke1"]["Name"], "Pikachu")
        self.assertIsNone(err_payload["poke2"])

    def test_evolution_valid_and_invalid(self):
        ok = self.client.get("/evolution/Pikachu")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.mimetype, "application/json")
        self.assertEqual(ok.get_json()["Name"], "Pikachu")

        missing = self.client.get("/evolution/NotARealPokemon")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.mimetype, "application/json")
        self.assertEqual(missing.get_json()["chain"], [])

    def test_weakness_valid_and_invalid(self):
        ok = self.client.get("/weakness/Pikachu")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.mimetype, "application/json")
        data = ok.get_json()
        self.assertIn("weaknesses", data)
        self.assertIn("counter_pokemons", data)
        self.assertTrue(any(w["Type"] == "Ground" for w in data["weaknesses"]))

        missing = self.client.get("/weakness/NotARealPokemon")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.mimetype, "application/json")
        self.assertIn("error", missing.get_json())

    def test_image_redirect_json_opt_in_and_404(self):
        # Preserves default 302 redirect contract for existing consumers
        redirect_resp = self.client.get("/pokemon/Pikachu/image")
        self.assertEqual(redirect_resp.status_code, 302)
        self.assertEqual(
            redirect_resp.headers["Location"],
            "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png",
        )

        # Hyphenated name lookup still works (Ho-Oh)
        ho_oh = self.client.get("/pokemon/Ho-Oh/image")
        self.assertEqual(ho_oh.status_code, 302)
        self.assertTrue(ho_oh.headers["Location"].endswith("/250.png"))

        # JSON negotiation via ?format=json or Accept: application/json
        json_param = self.client.get("/pokemon/Pikachu/image?format=json")
        self.assertEqual(json_param.status_code, 200)
        self.assertEqual(json_param.mimetype, "application/json")
        self.assertTrue(json_param.get_json()["image_url"].endswith("/25.png"))

        json_header = self.client.get(
            "/pokemon/Pikachu/image", headers={"Accept": "application/json"}
        )
        self.assertEqual(json_header.status_code, 200)
        self.assertTrue(json_header.get_json()["image_url"].endswith("/25.png"))

        # Unknown Pokemon returns 404 JSON instead of 302 Location: None
        missing = self.client.get("/pokemon/NotARealPokemon/image")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.mimetype, "application/json")
        self.assertIn("error", missing.get_json())


if __name__ == "__main__":
    unittest.main()

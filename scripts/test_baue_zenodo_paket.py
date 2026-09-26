"""Tests fuer baue_zenodo_paket.py. Aufruf:
    python3 -m unittest discover -s scripts -p 'test_*.py'
"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import baue_zenodo_paket as bz  # noqa: E402

SPEER = ("54. Ackermann Fahrzeugbau\nFahrzeugbau\n"
         "RWWA 22-33-6, 13.8.1942, Ostarbeiter: 50 (49 M + 1 F) und weitere Angaben")


def geo():
    return {"type": "FeatureCollection", "features": [{
        "type": "Feature", "geometry": None,
        "properties": {
            "nr": "54", "name": "Ackermann Fahrzeugbau", "industriezweigSpeer": "Fahrzeugbau",
            "adresse": "Vohwinkeler Str. 87-93", "ort": "Vohwinkel",
            "verortungHinweis": None, "adresseHeute": None,
            "speerText": SPEER,
            "ruestungsgueter": [{"produkt": "Fahrzeuge und Karosserien fuer die Wehrmacht", "seite": "616"}],
            "records": [],
        }}]}


class Bereinigen(unittest.TestCase):
    def test_geojson_ohne_speerfelder(self):
        aus = bz.geojson_ohne_speer(geo())
        p = aus["features"][0]["properties"]
        self.assertNotIn("speerText", p)
        self.assertNotIn("ruestungsgueter", p)
        self.assertEqual(p["name"], "Ackermann Fahrzeugbau")

    def test_eingabe_bleibt_unveraendert(self):
        g = geo()
        vorher = copy.deepcopy(g)
        bz.geojson_ohne_speer(g)
        self.assertEqual(g, vorher)
        k = {"_hinweis": "x", "297": [{"feld": "SpeerText", "neu": "Text"}]}
        kv = copy.deepcopy(k)
        bz.korrekturen_ohne_speer(k)
        self.assertEqual(k, kv)

    def test_korrekturen_ohne_speertext(self):
        k = {"_hinweis": "x",
             "297": [{"feld": "SpeerText", "neu": "Text"}],
             "251": [{"feld": "quellentextAnmerkung", "neu": "[eigene Anmerkung]"},
                     {"feld": "SpeerText", "neu": "Text"}],
             "74": [{"feld": "geometrie", "neu": [7.2, 51.2]}]}
        aus = bz.korrekturen_ohne_speer(k)
        self.assertNotIn("297", aus)
        self.assertEqual([e["feld"] for e in aus["251"]], ["quellentextAnmerkung"])
        self.assertIn("74", aus)
        self.assertEqual(aus["_hinweis"], "x")


class Selbstpruefung(unittest.TestCase):
    def test_fenster_aus_speertext_und_ruestung(self):
        f = bz.speer_fenster(geo())
        self.assertIn("RWWA 22-33-6, 13.8.1942, Ostarbeiter: 50", f)  # 40 Zeichen
        self.assertIn("Fahrzeuge und Karosserien fuer", f)             # 30 Zeichen
        self.assertFalse(any(x.startswith("Fahrzeugbau") for x in f))  # zu kurz

    def test_bereinigtes_paket_ohne_treffer(self):
        g = geo()
        import json
        texte = {"unternehmen.geojson": json.dumps(bz.geojson_ohne_speer(g), ensure_ascii=False)}
        self.assertEqual(bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g)), [])

    def test_neues_feld_mit_speertext_wird_gefunden(self):
        g = geo()
        import json
        b = bz.geojson_ohne_speer(g)
        b["features"][0]["properties"]["anmerkung"] = SPEER
        texte = {"unternehmen.geojson": json.dumps(b, ensure_ascii=False)}
        treffer = bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g))
        self.assertTrue(treffer)
        self.assertTrue(treffer[0].startswith("unternehmen.geojson: "))

    def test_katalogfelder_sind_erlaubt(self):
        g = geo()
        g["features"][0]["properties"]["name"] = "RWWA 22-33-6, 13.8.1942, Ostarbeiter: 50 (49 M + 1 F) und weitere Angaben"
        texte = {"x.csv": g["features"][0]["properties"]["name"]}
        self.assertEqual(bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g)), [])


if __name__ == "__main__":
    unittest.main()

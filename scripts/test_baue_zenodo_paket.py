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

    def test_anmerkungen_der_meldungen_entfallen(self):
        g = geo()
        g["features"][0]["properties"]["records"] = [
            {"datumVon": "1944-01-31", "art": "Ostarbeiter", "gesamt": 3, "anm": "Ellen Janowska"}]
        r = bz.geojson_ohne_speer(g)["features"][0]["properties"]["records"][0]
        self.assertNotIn("anm", r)
        self.assertEqual(r["gesamt"], 3)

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

    def test_eigene_quellentext_anmerkung_ist_erlaubt(self):
        g = geo()
        eigen = "[Die Meldung vom 31.8.1943 steht im Katalog zweimal. Sie wird hier einmal gezählt.]"
        g["features"][0]["properties"]["speerText"] += "\n" + eigen
        k = {"54": [{"feld": "quellentextAnmerkung", "neu": eigen}]}
        texte = {"korrekturen.json": eigen}
        self.assertEqual(bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g, k)), [])

    def test_gepruefte_stelle_ist_erlaubt(self):
        g = geo()
        stelle = next(iter(bz.GEPRUEFTE_STELLEN))
        g["features"][0]["properties"]["speerText"] += "\n" + stelle + " und noch etwas mehr Text"
        texte = {"korrekturen.json": "zitiert: " + stelle + " und noch etwas mehr Text"}
        self.assertEqual(bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g)), [])

    def test_katalogfelder_sind_erlaubt(self):
        g = geo()
        g["features"][0]["properties"]["name"] = "RWWA 22-33-6, 13.8.1942, Ostarbeiter: 50 (49 M + 1 F) und weitere Angaben"
        texte = {"x.csv": g["features"][0]["properties"]["name"]}
        self.assertEqual(bz.speer_treffer(texte, bz.speer_fenster(g), bz.erlaubte_texte(g)), [])


import csv  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402


class Paket(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ziel = os.path.join(self.tmp, "zenodo-9.9")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_schema_passt_zur_csv(self):
        with open(os.path.join(bz.DATA, "unternehmen.csv"), encoding="utf-8-sig") as f:
            kopf = next(csv.reader(f, delimiter=";"))
        self.assertEqual([s["name"] for s in bz.CSV_SCHEMA], kopf)

    def test_paket_vollstaendig_und_sauber(self):
        self.assertEqual(bz.baue("9.9", self.ziel, "2026-09-26"), 0)
        namen = sorted(os.listdir(self.ziel))
        self.assertEqual(namen, ["LIESMICH.md", "datapackage.json", "korrekturen.json",
                                 "normdaten.json", "unternehmen.csv", "unternehmen.geojson",
                                 "zenodo-metadaten.md"])
        with open(os.path.join(self.ziel, "unternehmen.geojson"), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn('"speerText"', text)
        self.assertNotIn('"ruestungsgueter"', text)
        with open(os.path.join(self.ziel, "datapackage.json"), encoding="utf-8") as f:
            dp = json.load(f)
        self.assertEqual(dp["version"], "9.9")
        self.assertEqual(dp["licenses"][0]["name"], "CC-BY-4.0")
        for res in dp["resources"]:
            with open(os.path.join(self.ziel, res["path"]), "rb") as f:
                self.assertEqual(res["hash"], "sha256:" + hashlib.sha256(f.read()).hexdigest(), res["path"])
        with open(os.path.join(self.ziel, "LIESMICH.md"), encoding="utf-8") as f:
            liesmich = f.read()
        self.assertIn("Version 9.9", liesmich)
        self.assertIn("(DOI folgt)", liesmich)
        self.assertNotIn("$", liesmich)

    def test_doi_wird_eingesetzt(self):
        self.assertEqual(bz.baue("9.9", self.ziel, "2026-09-26", doi="10.5281/zenodo.1"), 0)
        with open(os.path.join(self.ziel, "LIESMICH.md"), encoding="utf-8") as f:
            self.assertIn("https://doi.org/10.5281/zenodo.1", f.read())

    def test_zweiter_lauf_raeumt_auf(self):
        os.makedirs(self.ziel)
        with open(os.path.join(self.ziel, "altlast.txt"), "w") as f:
            f.write("alt")
        self.assertEqual(bz.baue("9.9", self.ziel, "2026-09-26"), 0)
        self.assertNotIn("altlast.txt", os.listdir(self.ziel))

    def test_unstimmige_daten_kein_paket(self):
        echt = bz.pruefe_daten.pruefe
        bz.pruefe_daten.pruefe = lambda *a, **k: ["erfundener Verstoß"]
        try:
            self.assertEqual(bz.baue("9.9", self.ziel, "2026-09-26"), 1)
        finally:
            bz.pruefe_daten.pruefe = echt
        self.assertFalse(os.path.exists(self.ziel))

if __name__ == "__main__":
    unittest.main()

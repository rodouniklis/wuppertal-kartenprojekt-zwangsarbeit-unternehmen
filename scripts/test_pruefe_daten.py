"""Tests fuer pruefe_daten.py. Aufruf:
    python3 -m unittest discover -s scripts -p 'test_*.py'
"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import pruefe_daten as pd  # noqa: E402


def feature(nr="1", snr=1, verortung="hausgenau", coords=(7.15, 51.25), records=None):
    return {
        "type": "Feature",
        "geometry": None if coords is None else {"type": "Point", "coordinates": list(coords)},
        "properties": {
            "nr": nr, "standortNr": snr, "verortung": verortung,
            "industriezweig": "Textil", "stadtteil": "Barmen",
            "records": records if records is not None else [
                {"datumVon": "1943-01-31", "datumBis": "1945-05-08",
                 "art": "Ostarbeiter", "gesamt": 10, "m": 6, "w": 4}],
        },
    }


def meta_zu(geojson):
    P = [f["properties"] for f in geojson["features"]]
    dates = sorted({r["datumVon"] for p in P for r in p["records"] if r.get("datumVon")})
    return {
        "dates": dates,
        "meldungenJeStichtag": [1] * len(dates),
        "meldungenMitZahlJeStichtag": [1] * len(dates),
        "industriezweige": sorted({p["industriezweig"] for p in P if p["industriezweig"]}),
        "zaArten": sorted({r["art"] for p in P for r in p["records"] if r.get("art")}),
        "stadtteile": sorted({p["stadtteil"] for p in P if p["stadtteil"]}),
        "stats": {},
    }


def gut():
    g = {"type": "FeatureCollection", "features": [feature()]}
    return g, meta_zu(g)


class Regeln(unittest.TestCase):
    def test_stimmiger_bestand_ohne_verstoss(self):
        g, m = gut()
        self.assertEqual(pd.pruefe(g, m, None, None), [])

    def test_doppelter_standort(self):
        g, m = gut()
        g["features"].append(copy.deepcopy(g["features"][0]))
        self.assertTrue(any("doppelt" in v for v in pd.pruefe(g, m, None, None)))

    def test_unbekannte_verortung(self):
        g, _ = gut()
        g["features"][0]["properties"]["verortung"] = "irgendwo"
        self.assertTrue(pd.pruefe(g, meta_zu(g), None, None))

    def test_ohne_heisst_keine_geometrie(self):
        g, _ = gut()
        g["features"][0]["properties"]["verortung"] = "ohne"
        self.assertTrue(pd.pruefe(g, meta_zu(g), None, None))
        g["features"][0]["geometry"] = None
        self.assertEqual(pd.pruefe(g, meta_zu(g), None, None), [])

    def test_vertauschte_koordinaten(self):
        g = {"type": "FeatureCollection", "features": [feature(coords=(51.25, 7.15))]}
        self.assertTrue(any("Wuppertal" in v for v in pd.pruefe(g, meta_zu(g), None, None)))

    def test_datum_ungueltig_und_verkehrt(self):
        for von, bis in (("1942-11-38", "1945-05-08"), ("1944-01-31", "1943-01-31")):
            g = {"type": "FeatureCollection", "features": [feature(records=[
                {"datumVon": von, "datumBis": bis, "art": "Ostarbeiter",
                 "gesamt": 1, "m": 1, "w": 0}])]}
            with self.subTest(von=von):
                self.assertTrue(pd.pruefe(g, meta_zu(g), None, None))

    def test_mw_groesser_gesamt_neuer_fall(self):
        g = {"type": "FeatureCollection", "features": [feature(nr="999", records=[
            {"datumVon": "1943-01-31", "datumBis": "1945-05-08", "art": "Ostarbeiter",
             "gesamt": 5, "m": 4, "w": 4}])]}
        self.assertTrue(any("999" in v for v in pd.pruefe(g, meta_zu(g), None, None)))

    def test_mw_bekannter_druckfehler_bleibt_erlaubt(self):
        g = {"type": "FeatureCollection", "features": [feature(nr="54", records=[
            {"datumVon": "1944-03-11", "datumBis": "1944-06-30", "art": "Ostarbeiter",
             "gesamt": 80, "m": 76, "w": 6}])]}
        self.assertEqual(pd.pruefe(g, meta_zu(g), None, None), [])

    def test_teilangaben_ohne_gesamt_sind_kein_verstoss(self):
        g = {"type": "FeatureCollection", "features": [feature(records=[
            {"datumVon": "1943-01-31", "datumBis": "1945-05-08", "art": "Ostarbeiter",
             "gesamt": None, "m": 4, "w": 4}])]}
        self.assertEqual(pd.pruefe(g, meta_zu(g), None, None), [])

    def test_unbekannte_nummer_in_normdaten_und_beispielen(self):
        g, m = gut()
        self.assertTrue(pd.pruefe(g, m, {"unternehmen": {"77": []}}, None))
        self.assertTrue(pd.pruefe(g, m, None, {"nummern": ["77"]}))
        self.assertEqual(pd.pruefe(g, m, {"unternehmen": {"1": []}}, {"nummern": ["1"]}), [])

    def test_meta_passt_nicht_zum_geojson(self):
        g, m = gut()
        m["stadtteile"].append("Vohwinkel")
        self.assertTrue(any("stadtteile" in v for v in pd.pruefe(g, m, None, None)))


class Bericht(unittest.TestCase):
    def test_aenderungen_werden_genannt(self):
        alt = {"totalLocations": 445, "verortung": {"ohne": 19}}
        neu = {"totalLocations": 446, "verortung": {"ohne": 18}}
        zeilen = pd.aenderungsbericht(alt, neu)
        self.assertIn("totalLocations: 445 → 446", zeilen)
        self.assertIn("verortung.ohne: 19 → 18", zeilen)

    def test_ohne_vorstand_kein_absturz(self):
        self.assertEqual(pd.aenderungsbericht(None, {"totalLocations": 1}),
                         ["(kein früherer Stand zum Vergleich)"])

    def test_unveraendert(self):
        self.assertEqual(pd.aenderungsbericht({"a": 1}, {"a": 1}), ["(keine Änderung)"])


if __name__ == "__main__":
    unittest.main()

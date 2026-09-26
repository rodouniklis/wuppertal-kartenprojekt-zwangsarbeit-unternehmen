"""Der Waechter in build_data.py: Bei einer nicht mehr passenden Korrektur
wird nichts geschrieben. Laeuft den echten Build (einige Sekunden)."""
import filecmp
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import build_data as bd  # noqa: E402

DATA = os.path.join(bd.BASE, "data")


class Waechter(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.alt = (bd.KORREKTUREN_PATH, bd.OUT_GEOJSON, bd.OUT_META, bd.OUT_CSV)
        bd.OUT_GEOJSON = os.path.join(self.tmp, "unternehmen.geojson")
        bd.OUT_META = os.path.join(self.tmp, "meta.json")
        bd.OUT_CSV = os.path.join(self.tmp, "unternehmen.csv")
        bd.WAECHTER.clear()

    def tearDown(self):
        bd.KORREKTUREN_PATH, bd.OUT_GEOJSON, bd.OUT_META, bd.OUT_CSV = self.alt

    def test_verdorbene_korrektur_bricht_ab_und_schreibt_nichts(self):
        with open(bd.KORREKTUREN_PATH, encoding="utf-8") as f:
            k = json.load(f)
        k["74"][0]["alt"] = [0.0, 0.0]  # Geometrie, die es nicht gibt
        kaputt = os.path.join(self.tmp, "korrekturen.json")
        with open(kaputt, "w", encoding="utf-8") as f:
            json.dump(k, f, ensure_ascii=False)
        bd.KORREKTUREN_PATH = kaputt

        self.assertEqual(bd.main([]), 1)
        self.assertTrue(any("Nr. 74" in t for t in bd.WAECHTER))
        for pfad in (bd.OUT_GEOJSON, bd.OUT_META, bd.OUT_CSV):
            self.assertFalse(os.path.exists(pfad), pfad)

    def test_trotzdem_baut(self):
        with open(bd.KORREKTUREN_PATH, encoding="utf-8") as f:
            k = json.load(f)
        k["74"][0]["alt"] = [0.0, 0.0]
        kaputt = os.path.join(self.tmp, "korrekturen.json")
        with open(kaputt, "w", encoding="utf-8") as f:
            json.dump(k, f, ensure_ascii=False)
        bd.KORREKTUREN_PATH = kaputt

        self.assertEqual(bd.main(["--trotzdem"]), 0)
        self.assertTrue(os.path.exists(bd.OUT_GEOJSON))

    def test_unstimmige_daten_brechen_ab_und_schreiben_nichts(self):
        echt = bd.pruefe_daten.pruefe
        bd.pruefe_daten.pruefe = lambda *a, **k: ["Nr. 1: erfundener Verstoß"]
        try:
            self.assertEqual(bd.main([]), 1)
        finally:
            bd.pruefe_daten.pruefe = echt
        self.assertEqual(bd.WAECHTER, [])
        for pfad in (bd.OUT_GEOJSON, bd.OUT_META, bd.OUT_CSV):
            self.assertFalse(os.path.exists(pfad), pfad)

    def test_normaler_lauf_byte_identisch(self):
        self.assertEqual(bd.main([]), 0)
        for name in ("unternehmen.geojson", "meta.json", "unternehmen.csv"):
            self.assertTrue(filecmp.cmp(os.path.join(self.tmp, name),
                                        os.path.join(DATA, name), shallow=False), name)


if __name__ == "__main__":
    unittest.main()

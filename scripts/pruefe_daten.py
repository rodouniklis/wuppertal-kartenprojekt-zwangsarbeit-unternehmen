#!/usr/bin/env python3
"""
Prueft die erzeugten Daten auf innere Stimmigkeit und berichtet, was sich
gegenueber dem letzten Commit geaendert hat.

Geprueft werden Regeln, die immer gelten muessen -- keine festen Eckzahlen:
Eine gewollte Datenaenderung soll den Build nicht scheitern lassen, eine
kaputte schon. Was sich an den Eckzahlen verschiebt, zeigt der
Aenderungsbericht; er bricht nie ab.

build_data.py ruft pruefe() auf, BEVOR es schreibt. Einzeln aufgerufen
liest das Skript die Dateien in data/:

    python3 scripts/pruefe_daten.py
"""

import json
import os
import subprocess
import sys
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

VERORTUNGEN = {"hausgenau", "strassengenau", "ungefaehr", "ohne"}

# Laengen und Breiten um das Stadtgebiet, grosszuegig. Faengt vor allem
# vertauschte Koordinaten ab (Breite 7, Laenge 51).
RAHMEN = {"lon": (6.95, 7.40), "lat": (51.12, 51.36)}

# Meldungen, bei denen m + w groesser als gesamt ist -- so gedruckt bei Speer
# 2003 und am OCR-Text bestaetigt (26.9.2026). Die Quelle wird nicht
# stillschweigend berichtigt; eine Korrektur gehoerte nach korrekturen.json.
# Schluessel: (nr, datumVon, art)
BEKANNTE_DRUCKFEHLER_MW = {
    ("54", "1944-03-11", "Ostarbeiter"),   # 80 (76 M + 6 F)
    ("149", "1944-07-31", "Ostarbeiter"),  # 9 (9 M + 9 F)
    ("228", "1942-11-30", "Deutsche"),     # 33 (23 M + 20 F)
    ("300", "1944-06-30", "Deutsche"),     # 56 (25 M + 37 F), Zeile darueber 62
    ("333", "1944-06-30", "Deutsche"),     # 49 (49 M + 4 F), Zeile darueber 53
}


def _iso(wert):
    try:
        date.fromisoformat(wert)
        return True
    except (TypeError, ValueError):
        return False


def pruefe(geojson, meta, normdaten=None, beispiele=None):
    """Liefert die Verstoesse als Klartext; leere Liste = stimmig."""
    verstoesse = []
    features = geojson.get("features", [])
    gesehen = set()
    nummern = set()

    for feat in features:
        p = feat["properties"]
        nr, snr = p.get("nr"), p.get("standortNr")
        wo = f"Nr. {nr}, Standort {snr}"
        nummern.add(nr)

        if (nr, snr) in gesehen:
            verstoesse.append(f"{wo}: doppelt vorhanden")
        gesehen.add((nr, snr))

        verortung = p.get("verortung")
        geom = feat.get("geometry")
        if verortung not in VERORTUNGEN:
            verstoesse.append(f"{wo}: unbekannte Verortung {verortung!r}")
        elif (verortung == "ohne") != (geom is None):
            verstoesse.append(f"{wo}: Verortung {verortung!r} passt nicht zur "
                              f"{'fehlenden' if geom is None else 'vorhandenen'} Geometrie")

        if geom is not None:
            lon, lat = geom["coordinates"][:2]
            if not (RAHMEN["lon"][0] <= lon <= RAHMEN["lon"][1]
                    and RAHMEN["lat"][0] <= lat <= RAHMEN["lat"][1]):
                verstoesse.append(f"{wo}: Koordinate {lon}, {lat} liegt nicht im Raum Wuppertal")

        for r in p.get("records", []):
            von, bis = r.get("datumVon"), r.get("datumBis")
            for name, wert in (("datumVon", von), ("datumBis", bis)):
                if wert is not None and not _iso(wert):
                    verstoesse.append(f"{wo}: {name} {wert!r} ist kein gültiges Datum")
            if _iso(von) and _iso(bis) and not bis > von:
                verstoesse.append(f"{wo}: datumBis {bis} liegt nicht nach datumVon {von}")
            g, m, w = r.get("gesamt"), r.get("m"), r.get("w")
            if (None not in (g, m, w) and m + w > g
                    and (nr, von, r.get("art")) not in BEKANNTE_DRUCKFEHLER_MW):
                verstoesse.append(f"{wo}: {von} {r.get('art')}: {m} M + {w} F > {g} gesamt")

    if normdaten:
        for nr in normdaten.get("unternehmen", {}):
            if nr not in nummern:
                verstoesse.append(f"normdaten.json: Nr. {nr} gibt es nicht")
    if beispiele:
        for nr in beispiele.get("nummern", []):
            if nr not in nummern:
                verstoesse.append(f"beispiele.json: Nr. {nr} gibt es nicht")

    P = [f["properties"] for f in features]
    erwartet = {
        "industriezweige": {p["industriezweig"] for p in P if p.get("industriezweig")},
        "stadtteile": {p["stadtteil"] for p in P if p.get("stadtteil")},
        "zaArten": {r["art"] for p in P for r in p.get("records", []) if r.get("art")},
    }
    for schluessel, soll in erwartet.items():
        ist = set(meta.get(schluessel, []))
        if ist != soll:
            verstoesse.append(f"meta.json: {schluessel} weicht vom GeoJSON ab "
                              f"(zu viel: {sorted(ist - soll)}, fehlt: {sorted(soll - ist)})")
    daten = sorted({r["datumVon"] for p in P for r in p.get("records", []) if r.get("datumVon")})
    if meta.get("dates") != daten:
        verstoesse.append("meta.json: dates weicht von den Stichtagen im GeoJSON ab")
    for liste in ("meldungenJeStichtag", "meldungenMitZahlJeStichtag"):
        if len(meta.get(liste, [])) != len(meta.get("dates", [])):
            verstoesse.append(f"meta.json: {liste} ist nicht so lang wie dates")

    return verstoesse


def _flach(d, praefix=""):
    aus = {}
    for k, v in d.items():
        if isinstance(v, dict):
            aus.update(_flach(v, f"{praefix}{k}."))
        else:
            aus[f"{praefix}{k}"] = v
    return aus


def aenderungsbericht(alt, neu):
    """Vergleicht meta['stats'] zweier Staende. Bricht nie ab."""
    if alt is None:
        return ["(kein früherer Stand zum Vergleich)"]
    a, n = _flach(alt), _flach(neu)
    zeilen = [f"{k}: {a.get(k)} → {n.get(k)}"
              for k in sorted(set(a) | set(n)) if a.get(k) != n.get(k)]
    return zeilen or ["(keine Änderung)"]


def stats_im_letzten_commit():
    """meta['stats'] aus HEAD, oder None (frischer Klon ohne Historie, neue Datei)."""
    try:
        roh = subprocess.run(["git", "-C", BASE, "show", "HEAD:data/meta.json"],
                             capture_output=True, text=True, check=True).stdout
        return json.loads(roh).get("stats")
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def _lade(name, pflicht=True):
    pfad = os.path.join(DATA, name)
    if not os.path.exists(pfad):
        if pflicht:
            raise FileNotFoundError(pfad)
        return None
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def berichte(verstoesse, stats_neu):
    """Gibt Pruefergebnis und Aenderungsbericht aus; liefert den Exit-Code."""
    print("Prüfe Daten...")
    if verstoesse:
        print(f"  {len(verstoesse)} Verstoß/Verstöße:")
        for v in verstoesse:
            print(f"  - {v}")
    else:
        print("  stimmig")
    print("Änderungen gegenüber dem letzten Commit:")
    for zeile in aenderungsbericht(stats_im_letzten_commit(), stats_neu):
        print(f"  {zeile}")
    return 1 if verstoesse else 0


def main(argv=None):
    meta = _lade("meta.json")
    verstoesse = pruefe(_lade("unternehmen.geojson"), meta,
                        _lade("normdaten.json", pflicht=False),
                        _lade("beispiele.json", pflicht=False))
    return berichte(verstoesse, meta.get("stats", {}))


if __name__ == "__main__":
    sys.exit(main())

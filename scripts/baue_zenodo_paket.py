#!/usr/bin/env python3
"""
Baut das Datenpaket fuer Zenodo -- ohne die Texte aus Speer 2003.

Fuer die Katalogtexte gibt es keine Zustimmung von Autor oder Verlag; sie
stehen deshalb nicht unter der offenen Lizenz des Datensatzes. Das Paket
enthaelt die eigenen Daten: Zaehlungen, Standorte, Koordinaten, Verortung,
Korrekturen und Normdaten-Zuordnungen, dazu datapackage.json und LIESMICH.md.

Am Ende prueft das Skript das Paket selbst auf Speer-Text: Textstuecke aus
den speerText-Feldern und der Ruestungstabelle duerfen in keiner Datei
vorkommen -- ausser in den Katalogangaben, die ohnehin Tabellenfelder sind
(Firmenname, Branche laut Speer, Adresse, Ort).

    python3 scripts/baue_zenodo_paket.py                 # Version 1.0
    python3 scripts/baue_zenodo_paket.py --version 1.1 --doi 10.5281/zenodo.NNN
"""

import argparse
import copy
import hashlib
import json
import os
import shutil
import sys
from datetime import date
from string import Template

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pruefe_daten  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

DIST = os.path.join(BASE, "dist")
VORLAGEN = os.path.join(BASE, "docs", "zenodo")

# Spaltenschema der CSV. Namen und Reihenfolge muessen build_data.CSV_SPALTEN
# entsprechen -- test_schema_passt_zur_csv haelt das fest.
CSV_SCHEMA = [
    {"name": "nr", "type": "string", "description": "Nummer des Unternehmens im Katalog bei Speer (z. B. 54, 363a, 448.1)"},
    {"name": "unternehmen", "type": "string", "description": "Name des Unternehmens wie im Katalog"},
    {"name": "industriezweig", "type": "string", "description": "Branche, vom Projekt vereinheitlicht; xxx und unbekannt = ohne Angabe"},
    {"name": "industriezweigSpeer", "type": "string", "description": "Branchenangabe, wie sie im Katalog steht"},
    {"name": "existiertHeute", "type": "string", "constraints": {"enum": ["ja", "nein", "unbekannt"]}, "description": "Besteht das Unternehmen heute noch? Eigene Recherche"},
    {"name": "standortNr", "type": "integer", "description": "Laufende Nummer des Standorts innerhalb des Unternehmens"},
    {"name": "adresse", "type": "string", "description": "Adresse wie im Katalog"},
    {"name": "ort", "type": "string", "description": "Ortsangabe wie im Katalog"},
    {"name": "stadtteil", "type": "string", "description": "Stadtteil, vom Projekt zugeordnet"},
    {"name": "adresseHeute", "type": "string", "description": "Heutige Adresse, nur bei belegter Umbenennung"},
    {"name": "laenge", "type": "number", "description": "Geografische Länge, WGS 84"},
    {"name": "breite", "type": "number", "description": "Geografische Breite, WGS 84"},
    {"name": "verortung", "type": "string", "constraints": {"enum": ["hausgenau", "strassengenau", "ungefaehr", "ohne"]}, "description": "Genauigkeit der Koordinate"},
    {"name": "verortungHinweis", "type": "string", "description": "Wie ein berichtigter Punkt zustande kam"},
    {"name": "speerSeite", "type": "string", "description": "Seite bei Speer 2003, z. B. 514 oder 514–515"},
    {"name": "datum", "type": "string", "description": "Datum der Meldung wie im Katalog; Berichtigungen in eckigen Klammern"},
    {"name": "datumVon", "type": "date", "description": "Datum der Meldung, ISO 8601"},
    {"name": "datumBis", "type": "date", "description": "Konvention des Projekts: nächste Meldung derselben Gruppe im selben Unternehmen, sonst 1945-05-08"},
    {"name": "zwangsarbeiterart", "type": "string", "description": "Gemeldete Gruppe, Bezeichnung der Quelle"},
    {"name": "gesamt", "type": "integer", "description": "Zahl der gemeldeten Personen"},
    {"name": "maennlich", "type": "integer", "description": "davon männlich"},
    {"name": "weiblich", "type": "integer", "description": "davon weiblich"},
]

QUELLEN = [
    {"title": "Speer, Florian: Ausländer im „Arbeitseinsatz“ in Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im Zweiten Weltkrieg, Wuppertal 2003, Katalog S. 509–566"},
    {"title": "OpenStreetMap / Nominatim (Geokodierung)", "path": "https://nominatim.openstreetmap.org/"},
    {"title": "Gemeinsame Normdatei (GND) über lobid-gnd", "path": "https://lobid.org/gnd"},
    {"title": "Wikidata", "path": "https://www.wikidata.org/"},
    {"title": "Wikipedia (deutschsprachig)", "path": "https://de.wikipedia.org/"},
    {"title": "Pressemappe 20. Jahrhundert (PM20), ZBW", "path": "https://pm20.zbw.eu/"},
]

SPEER_FELDER = ("speerText", "ruestungsgueter")

# Anmerkungen zu einzelnen Meldungen (XLSX-Spalte "Anmerkungen"). Sie mischen
# woertliche Katalogzitate, Namen einzelner Zwangsarbeiterinnen und
# Zwangsarbeiter und interne Arbeitsnotizen -- nichts davon gehoert in einen
# offen lizenzierten Datensatz. Die CSV enthaelt das Feld ohnehin nicht.
RECORD_FELDER_ENTFERNT = ("anm",)

# Stellen, an denen eigener Text ein kurzes Katalogzitat enthaelt, von Hand
# geprueft: Es handelt sich um Adressangaben, also Tatsachen.
GEPRUEFTE_STELLEN = {
    # korrekturen.json, Nr. 355, Feld "grund": zitiert die Adresse aus dem Katalog
    "Dornap und Wuppertal-Elberfeld, In der B",
    "heute: 42327 Wuppertal, Dornaper Str. 16",
}
KATALOGFELDER = ("name", "industriezweigSpeer", "adresse", "ort",
                 "verortungHinweis", "adresseHeute")


def geojson_ohne_speer(geojson):
    """Kopie ohne speerText, ruestungsgueter und die Anmerkungen der Meldungen."""
    aus = copy.deepcopy(geojson)
    for feat in aus.get("features", []):
        p = feat["properties"]
        for feld in SPEER_FELDER:
            p.pop(feld, None)
        for r in p.get("records", []):
            for feld in RECORD_FELDER_ENTFERNT:
                r.pop(feld, None)
    return aus


def korrekturen_ohne_speer(korrekturen):
    """Kopie ohne Eintraege, die Katalogtext setzen (feld == SpeerText)."""
    aus = {}
    for nr, eintraege in korrekturen.items():
        if not isinstance(eintraege, list):
            aus[nr] = copy.deepcopy(eintraege)
            continue
        rest = [copy.deepcopy(e) for e in eintraege if e.get("feld") != "SpeerText"]
        if rest:
            aus[nr] = rest
    return aus


def speer_fenster(geojson, laenge=40):
    """Textstuecke, an denen sich Speer-Text im Paket verraten wuerde."""
    fenster = set()
    for feat in geojson.get("features", []):
        p = feat["properties"]
        for zeile in (p.get("speerText") or "").splitlines():
            zeile = zeile.strip()
            if len(zeile) >= laenge:
                fenster.add(zeile[:laenge])
        for e in p.get("ruestungsgueter") or []:
            produkt = (e.get("produkt") or "").strip()
            if len(produkt) >= 30:
                fenster.add(produkt[:30])
    return fenster


def erlaubte_texte(geojson, korrekturen=None):
    """Was ein Fenster treffen darf: Katalogangaben, die ohnehin Tabellenfelder
    sind, die eigenen Anmerkungen, die build_data.py an speerText anhaengt
    (feld quellentextAnmerkung), und die von Hand geprueften Stellen."""
    erlaubt = [p[f] for feat in geojson.get("features", [])
               for p in [feat["properties"]] for f in KATALOGFELDER if p.get(f)]
    for nr, eintraege in (korrekturen or {}).items():
        if isinstance(eintraege, list):
            erlaubt += [e["neu"] for e in eintraege
                        if e.get("feld") == "quellentextAnmerkung" and e.get("neu")]
    erlaubt += sorted(GEPRUEFTE_STELLEN)
    return erlaubt


def speer_treffer(texte, fenster, erlaubt):
    """Fenster, die in einer Paketdatei vorkommen und keine Katalogangabe sind."""
    treffer = []
    for w in sorted(fenster):
        if any(w in e for e in erlaubt):
            continue
        for datei, text in sorted(texte.items()):
            if w in text:
                treffer.append(f"{datei}: {w}")
    return treffer


def _sha256(pfad):
    with open(pfad, "rb") as f:
        return "sha256:" + hashlib.sha256(f.read()).hexdigest()


def datapackage(version, datum, doi, dateien):
    """dateien: Paketname -> Pfad der fertigen Datei (fuer Groesse und Hash)."""
    beschreibung = {
        "unternehmen.csv": ("Meldungen je Standort (Tabelle)", "text/csv"),
        "unternehmen.geojson": ("Standorte mit Meldungen (GeoJSON)", "application/geo+json"),
        "normdaten.json": ("Verweise auf Normdaten", "application/json"),
        "korrekturen.json": ("Berichtigungen an den Ausgangsdaten", "application/json"),
    }
    resources = []
    for name, pfad in dateien.items():
        titel, mediatype = beschreibung[name]
        res = {"name": name.split(".")[0] + ("-tabelle" if name.endswith(".csv") else ""),
               "path": name, "title": titel, "mediatype": mediatype,
               "bytes": os.path.getsize(pfad), "hash": _sha256(pfad)}
        if name.endswith(".csv"):
            res.update({
                "profile": "tabular-data-resource", "format": "csv", "encoding": "utf-8-sig",
                "dialect": {"delimiter": ";", "header": True},
                "schema": {"fields": CSV_SCHEMA, "missingValues": [""]},
            })
        resources.append(res)
    dp = {
        "profile": "tabular-data-package",
        "name": "zwangsarbeit-wuppertal-unternehmen",
        "title": "Zwangsarbeit in Wuppertaler Unternehmen 1939–1945",
        "version": version,
        "created": datum,
        "licenses": [{"name": "CC-BY-4.0", "title": "Creative Commons Attribution 4.0",
                      "path": "https://creativecommons.org/licenses/by/4.0/"}],
        "contributors": [{"title": "Christos Rodouniklis", "role": "author",
                          "organization": "Bergische Universität Wuppertal"}],
        "homepage": "https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/",
        "sources": QUELLEN,
        "resources": resources,
    }
    if doi:
        dp["id"] = f"https://doi.org/{doi}"
    return dp


def _schreibe_json(pfad, daten, kompakt=False):
    with open(pfad, "w", encoding="utf-8") as f:
        if kompakt:
            json.dump(daten, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(daten, f, ensure_ascii=False, indent=2)
            f.write("\n")


def baue(version, ziel, datum, doi=None):
    """Baut das Paket nach ziel. Rueckgabe 0 (fertig) oder 1 (abgebrochen)."""
    meta = pruefe_daten._lade("meta.json")
    geojson = pruefe_daten._lade("unternehmen.geojson")
    normdaten = pruefe_daten._lade("normdaten.json")
    korrekturen = pruefe_daten._lade("korrekturen.json")
    verstoesse = pruefe_daten.pruefe(geojson, meta, normdaten,
                                     pruefe_daten._lade("beispiele.json", pflicht=False))
    if verstoesse:
        print("ABBRUCH: Daten nicht stimmig, kein Paket gebaut:")
        for v in verstoesse:
            print(f"  - {v}")
        return 1

    if os.path.exists(ziel):
        shutil.rmtree(ziel)
    os.makedirs(ziel)

    dateien = {
        "unternehmen.csv": os.path.join(ziel, "unternehmen.csv"),
        "unternehmen.geojson": os.path.join(ziel, "unternehmen.geojson"),
        "normdaten.json": os.path.join(ziel, "normdaten.json"),
        "korrekturen.json": os.path.join(ziel, "korrekturen.json"),
    }
    shutil.copyfile(os.path.join(DATA, "unternehmen.csv"), dateien["unternehmen.csv"])
    _schreibe_json(dateien["unternehmen.geojson"], geojson_ohne_speer(geojson), kompakt=True)
    _schreibe_json(dateien["normdaten.json"], normdaten)
    _schreibe_json(dateien["korrekturen.json"], korrekturen_ohne_speer(korrekturen))
    _schreibe_json(os.path.join(ziel, "datapackage.json"),
                   datapackage(version, datum, doi, dateien))

    werte = {"version": version, "datum": datum,
             "doi": f"https://doi.org/{doi}" if doi else "(DOI folgt)"}
    for name in ("LIESMICH.md", "zenodo-metadaten.md"):
        with open(os.path.join(VORLAGEN, name), encoding="utf-8") as f:
            text = Template(f.read()).substitute(werte)
        with open(os.path.join(ziel, name), "w", encoding="utf-8") as f:
            f.write(text)

    texte = {}
    for name in sorted(os.listdir(ziel)):
        if name == "zenodo-metadaten.md":
            continue  # wird nicht hochgeladen
        with open(os.path.join(ziel, name), encoding="utf-8-sig") as f:
            texte[name] = f.read()
    treffer = speer_treffer(texte, speer_fenster(geojson), erlaubte_texte(geojson, korrekturen))
    if treffer:
        shutil.rmtree(ziel)
        print("ABBRUCH: Speer-Text im Paket gefunden, Paket entfernt:")
        for t in treffer:
            print(f"  - {t}")
        return 1

    print(f"Paket fertig: {ziel}")
    for name in sorted(os.listdir(ziel)):
        print(f"  {name:22} {os.path.getsize(os.path.join(ziel, name)) // 1024:>5} KB")
    print("Selbstprüfung: kein Speer-Text gefunden.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Baut das Zenodo-Datenpaket ohne Speer-Texte.")
    parser.add_argument("--version", default="1.0")
    parser.add_argument("--doi", help="reservierte DOI, z. B. 10.5281/zenodo.1234567")
    args = parser.parse_args(argv)
    ziel = os.path.join(DIST, f"zenodo-{args.version}")
    return baue(args.version, ziel, date.today().isoformat(), args.doi)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Baut das Datenpaket fuer Zenodo -- ohne die Texte aus Speer 2003.

Fuer die Katalogtexte gibt es keine Zustimmung von Autor oder Verlag; sie
stehen deshalb nicht unter der offenen Lizenz des Datensatzes. Das Paket
enthaelt die eigenen Daten: Zaehlungen, Standorte, Koordinaten, Verortung,
Korrekturen und Normdaten-Zuordnungen, dazu datapackage.json und README.md.

Am Ende prueft das Skript das Paket selbst auf Speer-Text: Textstuecke aus
den speerText-Feldern und der Ruestungstabelle duerfen in keiner Datei
vorkommen -- ausser in den Katalogangaben, die ohnehin Tabellenfelder sind
(Firmenname, Branche laut Speer, Adresse, Ort).

    python3 scripts/baue_zenodo_paket.py                 # Version 1.0
    python3 scripts/baue_zenodo_paket.py --version 1.1 --doi 10.5281/zenodo.NNN
"""

import argparse
import copy
import csv
import hashlib
import json
import os
import re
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

# Von Hand gepruefte Textstuecke, die ein Fenster treffen duerfen, obwohl sie
# nicht aus einem Tabellenfeld stammen. Derzeit keine: Die Zitate in den
# Korrekturbegruendungen laesst korrekturen_ohne_speer() aus.
GEPRUEFTE_STELLEN = set()

# Wörtliche Zitate in den Begruendungen von korrekturen.json (in "..." oder
# '...', ab 8 Zeichen) werden im Paket ersetzt. Kurze Angaben wie "heute:"
# bleiben stehen.
ZITAT_ERSATZ = "[Katalogzitat ausgelassen]"
_ZITAT = re.compile(r'"[^"]{8,}"|\'[^\']{8,}\'')

PAKET_HINWEIS = ("Berichtigungen an den Ausgangsdaten des Projekts, je Unternehmensnummer. "
                 "feld nennt die berichtigte Angabe, alt den vorgefundenen und neu den "
                 "berichtigten Wert, grund die Begruendung. Woertliche Zitate aus dem "
                 "Katalog bei Speer (2003) sind ausgelassen. Siehe README.md.")

FENSTER = 30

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
    """Kopie ohne Eintraege, die Katalogtext setzen (feld == SpeerText), mit
    ausgelassenen Katalogzitaten in den Begruendungen und eigenem Hinweis."""
    aus = {}
    for nr, eintraege in korrekturen.items():
        if nr == "_hinweis":
            aus[nr] = PAKET_HINWEIS
            continue
        if not isinstance(eintraege, list):
            aus[nr] = copy.deepcopy(eintraege)
            continue
        rest = []
        for e in eintraege:
            if e.get("feld") == "SpeerText":
                continue
            e = copy.deepcopy(e)
            if isinstance(e.get("grund"), str):
                e["grund"] = _ZITAT.sub(f'"{ZITAT_ERSATZ}"', e["grund"])
            rest.append(e)
        if rest:
            aus[nr] = rest
    return aus


def normalisiere(text):
    """Vergleichsform: Trennungen am Zeilenende zusammengezogen, ss fuer ß,
    klein, ohne Anfuehrungszeichen, Leerraum zu einem Leerzeichen."""
    text = re.sub(r"-\s*\n\s*", "", text)
    text = text.replace("ß", "ss").lower()
    text = re.sub(r"[\"„“”«»‚‘’']", "", text)
    return re.sub(r"\s+", " ", text).strip()


def fenster_von(text, laenge=FENSTER):
    """Alle Textstuecke der Laenge laenge, gleitend ueber den ganzen Text."""
    t = normalisiere(text or "")
    return {t[i:i + laenge] for i in range(len(t) - laenge + 1)}


def speer_fenster(geojson, laenge=FENSTER):
    """Textstuecke, an denen sich Speer-Text im Paket verraten wuerde:
    gleitend ueber speerText und die Produkte der Ruestungstabelle."""
    fenster = set()
    for feat in geojson.get("features", []):
        p = feat["properties"]
        fenster |= fenster_von(p.get("speerText"), laenge)
        for e in p.get("ruestungsgueter") or []:
            fenster |= fenster_von(e.get("produkt"), laenge)
    return fenster


def erlaubte_fenster(geojson, korrekturen=None, normdaten=None, laenge=FENSTER):
    """Was ein Fenster treffen darf: Katalogangaben, die ohnehin Tabellenfelder
    sind (Name, Branche laut Speer, Adresse, Ort, die Gruppenbezeichnungen der
    Meldungen), die eigenen Anmerkungen, die build_data.py an speerText
    anhaengt (feld quellentextAnmerkung), Bezeichnungen aus den Normdateien
    und die von Hand geprueften Stellen."""
    texte = list(GEPRUEFTE_STELLEN)
    for feat in geojson.get("features", []):
        p = feat["properties"]
        texte += [p[f] for f in KATALOGFELDER if p.get(f)]
        texte += [r["art"] for r in p.get("records", []) if r.get("art")]
    for eintraege in (korrekturen or {}).values():
        if isinstance(eintraege, list):
            texte += [e["neu"] for e in eintraege
                      if e.get("feld") == "quellentextAnmerkung" and e.get("neu")]
    for verweise in ((normdaten or {}).get("unternehmen") or {}).values():
        texte += [v["label"] for v in verweise if v.get("label")]
    erlaubt = set()
    for t in texte:
        # mit je einem Leerzeichen davor und danach: Steht ein erlaubter Text
        # mitten in einem Satz, beginnen Fenster auch am Wortzwischenraum
        t = " " + normalisiere(t) + " "
        erlaubt |= {t[i:i + laenge] for i in range(len(t) - laenge + 1)}
    return erlaubt


def texte_aus_objekt(name, obj):
    """Alle Zeichenketten eines JSON-Objekts, entschluesselt."""
    werte = []

    def lauf(o):
        if isinstance(o, dict):
            for v in o.values():
                lauf(v)
        elif isinstance(o, list):
            for v in o:
                lauf(v)
        elif isinstance(o, str):
            werte.append(o)
    lauf(obj)
    return {name: werte}


def paket_texte(ziel):
    """Zeichenketten aller hochzuladenden Paketdateien, je Datei."""
    texte = {}
    for name in sorted(os.listdir(ziel)):
        pfad = os.path.join(ziel, name)
        if name == "zenodo-metadaten.md":
            continue  # wird nicht hochgeladen
        if name.endswith((".json", ".geojson")):
            with open(pfad, encoding="utf-8") as f:
                texte.update(texte_aus_objekt(name, json.load(f)))
        elif name.endswith(".csv"):
            with open(pfad, encoding="utf-8-sig", newline="") as f:
                texte[name] = [z for zeile in csv.reader(f, delimiter=";") for z in zeile if z]
        else:
            with open(pfad, encoding="utf-8") as f:
                texte[name] = [f.read()]
    return texte


def speer_treffer(texte, fenster, erlaubt):
    """Treffer als "<datei>: <Auszug>" -- je Zeichenkette hoechstens einmal."""
    verboten = fenster - erlaubt
    treffer = []
    for datei, werte in sorted(texte.items()):
        for wert in werte:
            if fenster_von(wert) & verboten:
                treffer.append(f"{datei}: {wert[:120]}")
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
        "profile": "data-package",
        "name": "zwangsarbeit-wuppertal-unternehmen",
        "title": "Zwangsarbeit in Wuppertaler Unternehmen 1939–1945. Georeferenzierter Datensatz nach Speer (2003)",
        "version": version,
        "created": datum,
        "licenses": [{"name": "CC-BY-4.0", "title": "Creative Commons Attribution 4.0",
                      "path": "https://creativecommons.org/licenses/by/4.0/"}],
        "contributors": [{"title": "Christos Rodouniklis", "role": "author",
                          "organization": "Bergische Universität Wuppertal"}],
        "homepage": "https://rodouniklis.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/",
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
    if os.path.exists(ziel):
        shutil.rmtree(ziel)  # nie ein altes Paket neben einem Abbruch stehen lassen
    if verstoesse:
        print("ABBRUCH: Daten nicht stimmig, kein Paket gebaut:")
        for v in verstoesse:
            print(f"  - {v}")
        return 1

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
    # Die Vorlage der Paket-README heisst anders, damit GitHub sie in
    # docs/zenodo/ nicht als README dieses Ordners anzeigt.
    for name, vorlage in (("README.md", "README-paket.md"),
                          ("zenodo-metadaten.md", "zenodo-metadaten.md")):
        with open(os.path.join(VORLAGEN, vorlage), encoding="utf-8") as f:
            text = Template(f.read()).substitute(werte)
        with open(os.path.join(ziel, name), "w", encoding="utf-8") as f:
            f.write(text)

    treffer = speer_treffer(paket_texte(ziel), speer_fenster(geojson),
                            erlaubte_fenster(geojson, korrekturen, normdaten))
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

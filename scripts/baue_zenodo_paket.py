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

import copy
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

SPEER_FELDER = ("speerText", "ruestungsgueter")
KATALOGFELDER = ("name", "industriezweigSpeer", "adresse", "ort",
                 "verortungHinweis", "adresseHeute")


def geojson_ohne_speer(geojson):
    """Kopie ohne speerText und ruestungsgueter."""
    aus = copy.deepcopy(geojson)
    for feat in aus.get("features", []):
        for feld in SPEER_FELDER:
            feat["properties"].pop(feld, None)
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


def erlaubte_texte(geojson):
    """Katalogangaben, die als Tabellenfelder ohnehin im Paket stehen."""
    return [p[f] for feat in geojson.get("features", [])
            for p in [feat["properties"]] for f in KATALOGFELDER if p.get(f)]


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

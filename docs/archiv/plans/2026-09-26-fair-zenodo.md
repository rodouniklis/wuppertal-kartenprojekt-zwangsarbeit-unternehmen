# FAIR-Dateien und Zenodo-Paket — Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Das Repository bekommt Lizenzdateien und eine `CITATION.cff`. Dazu
kommt ein Skript, das ein Zenodo-Datenpaket **ohne Speer-Texte** baut und sich
selbst darauf prüft. Außerdem entsteht eine Vorlage für die Zenodo-Eingabemaske.

**Architecture:** `scripts/baue_zenodo_paket.py` läuft in vier Schritten:
Es ruft zuerst `pruefe_daten.py` auf, schreibt dann die bereinigten Dateien nach
`dist/zenodo-<version>/`, erzeugt `datapackage.json` mit Prüfsummen und prüft
das Ergebnis am Ende auf Speer-Text. Die Begleittexte (`LIESMICH.md`,
`zenodo-metadaten.md`) liegen als Vorlagen in `docs/zenodo/` und werden mit
`string.Template` gefüllt (`$version`, `$datum`, `$doi`).

**Tech Stack:** Python 3.10+ (Standardbibliothek, `unittest`), Frictionless Data
Package v1 (nur als JSON-Format, ohne Frictionless-Software).

**Spec:** `docs/archiv/specs/2026-09-26-aufraeumen-readme-zenodo-design.md`,
Abschnitt 4. Die Teilprojekte 1–3 sind umgesetzt.

## Global Constraints

- Speer-Texte gehören **nie** ins Paket: kein Feld `speerText`, kein Feld
  `ruestungsgueter`, kein Korrektureintrag mit `feld: SpeerText`. Erlaubt sind
  Katalogangaben, die ohnehin Tabellenfelder sind: `name`/`unternehmen`,
  `industriezweigSpeer`, `adresse`, `ort`, dazu die eigenen Felder
  `verortungHinweis` und `adresseHeute`.
- Urheber: „Rodouniklis, Christos“, Zugehörigkeit „Bergische Universität
  Wuppertal“. Keine Angaben zur Entstehungsgeschichte (Hausarbeit, Seminar,
  Freizeitprojekt).
- Lizenzen: Code MIT, eigene Daten CC BY 4.0. Speer-Texte ausgenommen,
  `data/wuppertal-umriss.geojson` steht unter ODbL, `vendor/` unter eigenen
  Lizenzen.
- **Kein `git push`, kein Upload zu Zenodo.** Den Zenodo-Entwurf legt Christos an.
- Niemals `git add -A` oder `git add .`.
- `dist/` ist git-ignoriert und bleibt es.
- Commit-Nachrichten auf Deutsch, Betreff ohne Umlaute, mit den
  Attribution-Zeilen der Sitzung.

## Review Focus

1. **Ein neues Feld mit Speer-Text** (etwa eine spätere Spalte „Anmerkung“) darf
   nicht unbemerkt ins Paket gelangen. Die Selbstprüfung arbeitet mit
   Textstichproben, nicht mit einer Liste von Feldnamen. Das pinnt
   `test_neues_feld_mit_speertext_wird_gefunden`.
2. **Das Paket darf nicht aus unstimmigen Daten entstehen.** Meldet
   `pruefe_daten` einen Verstoß, wird nichts geschrieben. Das pinnt
   `test_unstimmige_daten_kein_paket`.
3. **Ein erneuter Lauf mit derselben Version** darf keine alten Dateien
   zurücklassen, die im Paket nicht mehr vorkommen. Das Zielverzeichnis wird
   geleert. Das pinnt `test_zweiter_lauf_raeumt_auf`.
4. **Die Spalten in `datapackage.json` müssen genau der CSV entsprechen,**
   in Namen und Reihenfolge. Das pinnt `test_schema_passt_zur_csv`.
5. **Das Bereinigen darf die Daten im Repo nicht verändern.** Die Funktionen
   arbeiten auf Kopien. Das pinnt `test_eingabe_bleibt_unveraendert`.

---

### Task 1: Lizenzdateien und `CITATION.cff`

**Files:**
- Create: `LICENSE`, `LICENSE-DATEN.md`, `CITATION.cff`

- [ ] **Step 1: `LICENSE`**

```text
MIT License

Copyright (c) 2026 Christos Rodouniklis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Diese Lizenz gilt für den Programmcode (HTML, CSS, JavaScript, Python).
Für die Daten siehe LICENSE-DATEN.md.
```

- [ ] **Step 2: `LICENSE-DATEN.md`**

```markdown
# Lizenzen der Daten

**Eigene Daten und Erschließung: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de)**,
Christos Rodouniklis, Bergische Universität Wuppertal.

Darunter fallen die Strukturierung der Zählungen, die Koordinaten und die
Verortungsstufen, die Korrekturen samt Begründungen, die Branchenzuordnung und
die Normdaten-Zuordnungen, also alles in `quellen/` und `data/` mit den unten
genannten Ausnahmen.

## Ausnahmen

| Bestand | Rechte |
|---|---|
| Feld `speerText` in `data/unternehmen.geojson`, `data/ruestungsgueter.csv` und das Feld `ruestungsgueter` | wörtliche Wiedergaben aus Speer, Florian: *Ausländer im „Arbeitseinsatz“ in Wuppertal*, Wuppertal 2003. **Nicht** unter CC BY; die Rechte liegen beim Autor beziehungsweise Verlag. |
| `data/wuppertal-umriss.geojson` | © OpenStreetMap-Mitwirkende, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| `vendor/` | Leaflet (BSD-2-Clause), Chart.js (MIT); Lizenztexte im jeweiligen Ordner |

## Herkunft einzelner Angaben

- Koordinaten: geokodiert über Nominatim, © OpenStreetMap-Mitwirkende. Nach der
  [Geocoding Guideline der OSMF](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Geocoding_-_Guideline)
  lösen einzelne Geokodierungsergebnisse keine Share-alike-Pflicht aus.
- Normdaten-Kennungen: GND und Wikidata stehen unter CC0 1.0. Die Titel der
  Wikipedia-Artikel und die PM20-Kennungen sind bloße Verweise.

Der veröffentlichte Datensatz auf Zenodo enthält die Ausnahmen der ersten
Tabellenzeile nicht.
```

- [ ] **Step 3: `CITATION.cff`**

```yaml
cff-version: 1.2.0
message: "Bitte zitieren Sie das Projekt mit diesen Angaben."
type: dataset
title: "Zwangsarbeit in Wuppertaler Unternehmen 1939–1945"
abstract: >-
  Interaktive Karte und Datensatz zu 431 Wuppertaler Unternehmen, die im
  Zweiten Weltkrieg Zwangsarbeiterinnen und Zwangsarbeiter beschäftigten,
  erschlossen aus dem Katalog bei Speer (2003).
authors:
  - family-names: Rodouniklis
    given-names: Christos
    affiliation: Bergische Universität Wuppertal
license: CC-BY-4.0
repository-code: "https://github.com/rodouc6/wuppertal-kartenprojekt-zwangsarbeit-unternehmen"
url: "https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/"
keywords:
  - Zwangsarbeit
  - Wuppertal
  - Nationalsozialismus
  - Zweiter Weltkrieg
  - Unternehmensgeschichte
  - historische Geodaten
references:
  - type: book
    title: "Ausländer im „Arbeitseinsatz“ in Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im Zweiten Weltkrieg"
    authors:
      - family-names: Speer
        given-names: Florian
    year: 2003
    location:
      name: Wuppertal
```

- [ ] **Step 4: Prüfen**

```bash
python3 -c "
import yaml; c=yaml.safe_load(open('CITATION.cff'))
for k in ('cff-version','message','title','authors'): assert k in c, k
print('cff ok', c['license'])"
head -1 LICENSE
```

Erwartet: `cff ok CC-BY-4.0` und `MIT License`.

- [ ] **Step 5: Commit**

```bash
git add LICENSE LICENSE-DATEN.md CITATION.cff
git commit -q -m "Lizenzen und Zitierangabe

Code unter MIT, eigene Daten unter CC BY 4.0; die Speer-Texte sind
ausdruecklich ausgenommen."
```

---

### Task 2: Bereinigungsfunktionen mit Tests

**Files:**
- Create: `scripts/baue_zenodo_paket.py` (Teil 1: reine Funktionen)
- Test: `scripts/test_baue_zenodo_paket.py`

**Interfaces:**
- Produces:
  - `geojson_ohne_speer(geojson: dict) -> dict`: Kopie ohne `speerText` und `ruestungsgueter`
  - `korrekturen_ohne_speer(korrekturen: dict) -> dict`: Kopie ohne Einträge mit `feld == "SpeerText"`; Nummern, die dadurch leer werden, entfallen
  - `speer_fenster(geojson: dict, laenge: int = 40) -> set[str]`: Textstücke aus `speerText` (je Zeile ab `laenge` Zeichen die ersten `laenge`) und aus `ruestungsgueter[].produkt` (ab 30 Zeichen die ersten 30)
  - `erlaubte_texte(geojson: dict) -> list[str]`: Werte der Katalogfelder `name`, `industriezweigSpeer`, `adresse`, `ort`, `verortungHinweis`, `adresseHeute`
  - `speer_treffer(texte: dict[str, str], fenster: set[str], erlaubt: list[str]) -> list[str]`: Treffer als `"<datei>: <fenster>"`

- [ ] **Step 1: Tests schreiben**

`scripts/test_baue_zenodo_paket.py`:

```python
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
```

- [ ] **Step 2: Tests scheitern**

Run: `python3 -m unittest scripts.test_baue_zenodo_paket 2>&1 | tail -3`
Erwartet: `ModuleNotFoundError: No module named 'baue_zenodo_paket'`

- [ ] **Step 3: Implementierung (Teil 1)**

`scripts/baue_zenodo_paket.py`:

```python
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
```

- [ ] **Step 4: Tests bestehen**

Run: `python3 -m unittest scripts.test_baue_zenodo_paket -v 2>&1 | tail -3`
Erwartet: `OK`

- [ ] **Step 5: Commit**

```bash
git add scripts/baue_zenodo_paket.py scripts/test_baue_zenodo_paket.py
git commit -q -m "Zenodo-Paket: Bereinigung und Selbstpruefung auf Speer-Text"
```

---

### Task 3: Vorlagen für `LIESMICH.md` und die Zenodo-Maske

**Files:**
- Create: `docs/zenodo/LIESMICH.md`, `docs/zenodo/zenodo-metadaten.md`

Beide Dateien sind `string.Template`-Vorlagen. Ersetzt werden `$version`,
`$datum` (ISO) und `$doi`. Fehlt eine DOI, wird `$doi` zu „(DOI folgt)“.
Ein wörtliches Dollarzeichen wäre als `$$` zu schreiben; es kommt nicht vor.

- [ ] **Step 1: Zahlen nachrechnen**

```bash
python3 - <<'EOF'
import json, csv
g=json.load(open('data/unternehmen.geojson')); m=json.load(open('data/meta.json'))
e={}
for f in g['features']: e.setdefault(f['properties']['nr'], f['properties'])
rec=[r for p in e.values() for r in p['records']]
print('Unternehmen',len(e),'Standorte',len(g['features']),'mit Geometrie',m['stats']['withGeometry'])
print('Meldungen',len(rec),'mit Zahl',sum(1 for r in rec if r.get('gesamt')))
print('Stichtage',len(m['dates']),m['dates'][0],m['dates'][-1])
print('CSV-Zeilen',sum(1 for _ in csv.reader(open('data/unternehmen.csv',encoding='utf-8-sig'),delimiter=';'))-1)
print('Normdaten',len(json.load(open('data/normdaten.json'))['unternehmen']))
EOF
```

Erwartet (Stand 26.9.2026): 431 / 445 / 426, 1734 / 1291, 47 Stichtage von
1940-01-01 bis 1945-02-28, 1772 CSV-Zeilen, 70 Normdaten. Weichen die Zahlen
ab, gelten die neuen, und sie werden in beide Vorlagen eingesetzt.

- [ ] **Step 2: `docs/zenodo/LIESMICH.md`**

```markdown
# Zwangsarbeit in Wuppertaler Unternehmen 1939–1945 — Datensatz

Version $version, Stand $datum · DOI: $doi

Christos Rodouniklis, Bergische Universität Wuppertal ·
Lizenz: CC BY 4.0 · Karte: https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/

## Inhalt

Der Datensatz verzeichnet 431 Wuppertaler Unternehmen an 445 Standorten, die
im Zweiten Weltkrieg Zwangsarbeiterinnen und Zwangsarbeiter beschäftigten.
Er enthält 1.734 Meldungen zu 47 Stichtagen zwischen Januar 1940 und Februar
1945, davon 1.291 mit Zahlenangabe.

Grundlage ist der Katalog in: Speer, Florian: *Ausländer im „Arbeitseinsatz“
in Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im
Zweiten Weltkrieg*, Wuppertal 2003, S. 509–566. Die Angaben dort beruhen vor
allem auf den Meldungen der Unternehmen an die IHK Wuppertal
(Rheinisch-Westfälisches Wirtschaftsarchiv, Köln). Die Spalte `speerSeite`
nennt zu jedem Unternehmen die Seite bei Speer.

**Nicht enthalten** sind die Katalogtexte selbst (in der Karte: Feld
`speerText`) und Speers Tabelle der Rüstungsproduktion. Für sie liegt keine
Zustimmung zur Veröffentlichung unter einer offenen Lizenz vor.

## Dateien

| Datei | Inhalt |
|---|---|
| `unternehmen.csv` | eine Zeile je Standort und Meldung; Semikolon, UTF-8 mit BOM |
| `unternehmen.geojson` | ein Punkt je Standort, die Meldungen im Feld `records` |
| `normdaten.json` | geprüfte Verweise auf GND, Wikidata, Wikipedia, PM20 |
| `korrekturen.json` | Berichtigungen an den Ausgangsdaten, je mit altem Wert und Begründung |
| `datapackage.json` | maschinenlesbare Beschreibung (Frictionless Data Package) mit Spaltenschema und Prüfsummen |

## Was eine Zeile ist

Eine Zeile in `unternehmen.csv` ist **eine Meldung eines Unternehmens zu einem
Stichtag für eine Gruppe** (Spalte `zwangsarbeiterart`), an einem Standort.
Unternehmen ohne jede Meldung erscheinen mit einer Zeile und leeren
Meldungsfeldern, damit sie nicht verloren gehen.

> **Beim Summieren beachten:** Speer weist die Meldungen je Unternehmen aus,
> nicht je Standort. Bei den elf Unternehmen mit mehreren Adressen stehen sie
> deshalb nur bei `standortNr` 1; die weiteren Standorte haben leere
> Meldungsfelder. In `unternehmen.geojson` dagegen trägt **jeder** Standort
> die vollständige Liste `records` — dort über Unternehmen (`nr`), nicht über
> Punkte summieren.

## Spalten und ihre Bedeutung

- `datum` gibt das Datum wieder, wie es im Katalog steht. Berichtigte Angaben
  stehen in eckigen Klammern, etwa `[30.]11.1942`.
- `datumVon` ist dasselbe Datum im ISO-Format. `datumBis` ist eine
  **Konvention** des Projekts, kein überlieferter Wert: das Datum der nächsten
  Meldung derselben Gruppe im selben Unternehmen, sonst der 8.5.1945. Bei
  Meldungen ohne Datum hat `datumBis` keine Bedeutung.
- `zwangsarbeiterart` übernimmt die Bezeichnung der Quelle. Begriffe wie
  „Ostarbeiter“ sind Kategorien der NS-Verwaltung.
- `gesamt`, `maennlich`, `weiblich` sind leer, wo die Quelle keine Zahl nennt.
  Fünf Meldungen, bei denen männlich + weiblich die Gesamtzahl übersteigt,
  stehen so im Druck und sind nicht berichtigt.
- `verortung` hat die Werte `hausgenau`, `strassengenau` (nur die Straße ist
  sicher), `ungefaehr` und `ohne` (keine Koordinate).
- `laenge`, `breite` sind WGS 84, geokodiert über Nominatim
  (© OpenStreetMap-Mitwirkende).
- `existiertHeute` ist eine eigene Recherche (`ja`, `nein`, `unbekannt`).

## Grenzen

Der Datensatz gibt wieder, was die Unternehmen gemeldet haben und was
überliefert ist. 42 Meldungen mit Zahl (zusammen 497 Menschen) tragen kein
Datum. 166 Standorte sind nicht hausgenau verortet.

## Zitieren

Rodouniklis, Christos ($datum): Zwangsarbeit in Wuppertaler Unternehmen
1939–1945. Datensatz, Version $version. Zenodo. $doi
```

- [ ] **Step 3: `docs/zenodo/zenodo-metadaten.md`**

```markdown
# Vorlage für die Zenodo-Eingabemaske (Version $version)

Diese Datei wird **nicht** hochgeladen. Sie hält fest, was in welches Feld gehört.

## Ablauf

1. Auf zenodo.org „New upload“ wählen. Das ist ein Entwurf und lässt sich
   bis zur Veröffentlichung löschen.
2. Unter „Digital Object Identifier“ die Frage „Do you already have a DOI?“ mit
   **Nein** beantworten und **„Get a DOI now!“** wählen. Die reservierte DOI
   notieren.
3. Das Paket mit dieser DOI neu bauen, damit sie in `LIESMICH.md` steht:
   `python3 scripts/baue_zenodo_paket.py --version $version --doi <DOI>`
4. Alle Dateien aus dem Paketordner **außer dieser** hochladen.
5. Die Felder unten übernehmen, den Entwurf speichern und gemeinsam
   durchsehen.
6. Erst dann veröffentlichen. Eine DOI lässt sich nicht zurückziehen.

## Felder

- **Resource type:** Dataset
- **Title:** Zwangsarbeit in Wuppertaler Unternehmen 1939–1945. Georeferenzierter Datensatz nach Speer (2003)
- **Publication date:** $datum
- **Creators:** Rodouniklis, Christos — Affiliation: Bergische Universität Wuppertal (ORCID, falls vorhanden)
- **Description:** siehe unten
- **Licenses:** Creative Commons Attribution 4.0 International
- **Keywords:** Zwangsarbeit; forced labour; Wuppertal; Nationalsozialismus; Zweiter Weltkrieg; Unternehmensgeschichte; historische Geodaten; GeoJSON
- **Languages:** German
- **Version:** $version
- **Publisher:** Zenodo
- **Related works:**
  - *Is supplement to* — URL — https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/
  - *Is supplement to* — URL — https://github.com/rodouc6/wuppertal-kartenprojekt-zwangsarbeit-unternehmen
- **References:** Speer, Florian: Ausländer im „Arbeitseinsatz“ in Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im Zweiten Weltkrieg, Wuppertal 2003.

## Description

Der Datensatz verzeichnet 431 Wuppertaler Unternehmen an 445 Standorten, die
im Zweiten Weltkrieg Zwangsarbeiterinnen und Zwangsarbeiter beschäftigten: 1.734
Meldungen zu 47 Stichtagen zwischen Januar 1940 und Februar 1945, davon 1.291 mit
Zahlenangabe, dazu Koordinaten mit ausgewiesener Genauigkeit und geprüfte
Verweise auf GND, Wikidata, Wikipedia und das Pressearchiv PM20. Grundlage ist
der Katalog bei Speer (2003), der aus der gedruckten Fassung erschlossen und
strukturiert wurde. Die Katalogtexte selbst sind nicht enthalten. Die Datei
LIESMICH.md beschreibt Aufbau, Spalten und Grenzen des Datensatzes.

*English:* This dataset lists 431 companies in Wuppertal (Germany) at 445
locations that employed forced labourers during the Second World War: 1,734
reports on 47 reporting dates between January 1940 and February 1945, 1,291 of
them with a headcount, together with geocoordinates of stated precision and
verified links to authority files. It is derived from the catalogue in Speer
(2003); the catalogue texts themselves are not included.
```

- [ ] **Step 4: Commit**

```bash
git add docs/zenodo/LIESMICH.md docs/zenodo/zenodo-metadaten.md
git commit -q -m "Vorlagen fuer Datenbeschreibung und Zenodo-Eingabemaske"
```

---

### Task 4: Paket bauen — `datapackage.json`, `baue()`, `main()`

**Files:**
- Modify: `scripts/baue_zenodo_paket.py` (Teil 2)
- Modify: `scripts/test_baue_zenodo_paket.py` (Integrationstests anhängen)

**Interfaces:**
- Consumes: Funktionen aus Task 2; `pruefe_daten.pruefe(...)`, `pruefe_daten._lade(name, pflicht)` aus Teilprojekt 2
- Produces:
  - `CSV_SCHEMA: list[dict]`: Frictionless-Felder, gleiche Namen und Reihenfolge wie `build_data.CSV_SPALTEN`
  - `datapackage(version: str, datum: str, doi: str | None, dateien: dict[str, str]) -> dict`
  - `baue(version: str, ziel: str, datum: str, doi: str | None = None) -> int` (0 oder 1)
  - `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Integrationstests anhängen** (vor `if __name__ == "__main__":`)

```python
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
```

- [ ] **Step 2: Tests scheitern**

Run: `python3 -m unittest scripts.test_baue_zenodo_paket 2>&1 | tail -3`
Erwartet: `FAILED (errors=5)`, jeweils `AttributeError` (`CSV_SCHEMA` oder `baue` fehlt)

- [ ] **Step 3: Implementierung (Teil 2)**

In `scripts/baue_zenodo_paket.py` die Importe ergänzen:

```python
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
```

Nach `DATA = …` einfügen:

```python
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
```

Am Dateiende (nach `speer_treffer`) anfügen:

```python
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
    treffer = speer_treffer(texte, speer_fenster(geojson), erlaubte_texte(geojson))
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
```

- [ ] **Step 4: Tests bestehen**

Run: `python3 -m unittest discover -s scripts -p 'test_*.py' 2>&1 | grep -E "^(Ran|OK|FAILED)"`
Erwartet: `OK`, alle Tests einschließlich der früheren 18

- [ ] **Step 5: Echter Lauf**

Run: `python3 scripts/baue_zenodo_paket.py; echo "Exit $?"; ls dist/; git status --short`
Erwartet: `Paket fertig: …/dist/zenodo-1.0`, sieben Dateien,
`Selbstprüfung: kein Speer-Text gefunden.`, `Exit 0`. `git status` zeigt
**nichts** aus `dist/`. Meldet die Selbstprüfung Treffer, **nicht** die
Prüfung lockern, sondern abbrechen und die Treffer melden.

- [ ] **Step 6: Stichprobe von Hand**

```bash
python3 -c "
import json; d=json.load(open('dist/zenodo-1.0/datapackage.json'))
print([r['path'] for r in d['resources']], d['version'], d['licenses'][0]['name'])
g=json.load(open('dist/zenodo-1.0/unternehmen.geojson')); print(len(g['features']), sorted(g['features'][0]['properties']))
k=json.load(open('dist/zenodo-1.0/korrekturen.json')); print('297' in k, sum(len(v) for n,v in k.items() if n!='_hinweis'))"
head -5 dist/zenodo-1.0/LIESMICH.md
```

Erwartet: vier Ressourcen, 445 Features ohne `speerText` und `ruestungsgueter`.
Bei `'297' in k` steht `True` nur, wenn Nr. 297 außer dem `SpeerText`-Eintrag
noch weitere Korrekturen hat; sonst `False`. Die Zahl der Korrekturen ist die
des Repos minus die `SpeerText`-Einträge.

- [ ] **Step 7: Commit**

```bash
git add scripts/baue_zenodo_paket.py scripts/test_baue_zenodo_paket.py
git commit -q -m "Zenodo-Paket bauen: datapackage.json, Vorlagen, Selbstpruefung"
```

---

### Task 5: Doku

**Files:**
- Modify: `CLAUDE.md` (neuer Abschnitt nach „Normdaten“), `README.md` (Satz im Abschnitt „Die Daten“)

- [ ] **Step 1: `CLAUDE.md`**, nach dem Normdaten-Abschnitt und vor dem Absatz „Korrekturen an den Quelldaten …“ einfügen:

```markdown
### Zenodo-Datenpaket

```bash
python3 scripts/baue_zenodo_paket.py [--version 1.0] [--doi 10.5281/zenodo.NNN]
# Schreibt: dist/zenodo-<version>/ (git-ignoriert)
```

Das Paket enthält **keine Speer-Texte**: Für sie gibt es keine Zustimmung von
Autor oder Verlag. `geojson_ohne_speer()` entfernt `speerText` und
`ruestungsgueter`, `korrekturen_ohne_speer()` die `SpeerText`-Einträge. Am Ende
sucht das Skript Textstücke aus den Speer-Feldern im fertigen Paket und
entfernt es bei einem Treffer wieder. Ausgenommen sind Katalogangaben, die
ohnehin Tabellenfelder sind (Name, Branche laut Speer, Adresse, Ort). Ein
neues Feld mit Katalogtext fällt dadurch auf, auch wenn niemand daran denkt,
es auszuschließen.

Begleittexte: `docs/zenodo/LIESMICH.md` (geht ins Paket) und
`docs/zenodo/zenodo-metadaten.md` (Vorlage für die Eingabemaske, wird nicht
hochgeladen); Platzhalter `$version`, `$datum`, `$doi`. Die Zahlen darin sind
von Hand eingesetzt und bei einer neuen Version nachzurechnen. Hochgeladen
wird **von Hand**, nicht über die GitHub-Zenodo-Anbindung: Die würde das ganze
Repository samt `speerText` archivieren.
```

(Die inneren Codezäune im eingefügten Text sind echte Zäune in `CLAUDE.md`.)

- [ ] **Step 2: `README.md`**, im Abschnitt „Die Daten“ den Satz
„Ein zitierfähiger Datensatz mit DOI erscheint auf Zenodo.“ ersetzen durch:

```markdown
Ein zitierfähiger Datensatz mit DOI erscheint auf Zenodo. Er enthält alle
Dateien der Tabelle oben, aber nicht die wörtlichen Katalogtexte aus Speer
(2003), für die keine offene Lizenz vorliegt.
```

- [ ] **Step 3: Commit**

```bash
git add CLAUDE.md README.md
git commit -q -m "Doku zum Zenodo-Paket"
```

---

### Task 6: Übergabe an Christos

- [ ] **Step 1:** Volle Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'`, dann `OK`
- [ ] **Step 2:** `git status --short` ist leer, `git log --oneline origin/main..HEAD` zeigt die neuen Commits
- [ ] **Step 3:** Bericht mit:
  - Pfad zum Paket und Liste der Dateien
  - den Schritten aus `dist/zenodo-1.0/zenodo-metadaten.md` (Entwurf anlegen, DOI reservieren, mit `--doi` neu bauen, hochladen, gemeinsam durchsehen)
  - dem Hinweis, dass **nicht gepusht** ist. Push und Veröffentlichung gehören zusammen, damit README, Lizenzdateien und DOI zugleich erscheinen.

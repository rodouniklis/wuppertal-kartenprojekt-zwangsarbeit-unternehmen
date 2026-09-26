# Aufräumen, README und Zenodo-Datensatz — Entwurf

Stand: 26.9.2026. Ziel: Die Daten des Projekts sollen nach den FAIR-Grundsätzen
auffindbar, zitierbar und nachnutzbar werden. Dazu wird das Repository
aufgeräumt, die Datenpipeline abgesichert, eine README für Außenstehende
geschrieben und ein Datensatz auf Zenodo mit DOI veröffentlicht.

## Rahmenbedingungen

- **Das Repository ist öffentlich**, GitHub Pages läuft weiter von `main`.
- **Für die Katalogtexte aus Speer 2003 gibt es keine Zustimmung** des Autors oder
  Verlags. Sie werden deshalb weder offen lizenziert noch auf Zenodo
  veröffentlicht. Betroffen sind das Feld `speerText`, die Datei
  `data/ruestungsgueter.csv` (Abschrift von Speers Tabelle 18.2) und der
  Korrektureintrag `SpeerText` zu Nr. 297.
- **Urheber:** Christos Rodouniklis, Bergische Universität Wuppertal. Die
  Entstehungsgeschichte des Projekts wird in README und Zenodo-Eintrag nicht
  genannt.
- **Nichts wird veröffentlicht, ohne dass Christos es gegengelesen hat.** Das
  gilt für die README, für Website-Texte und für den Zenodo-Eintrag. Die
  Veröffentlichung auf Zenodo nimmt Christos selbst vor.
- **Offener Punkt, außerhalb dieses Vorhabens:** Die Website zeigt die
  Speer-Texte im Quellenfenster an. Ob das vom Zitatrecht (§ 51 UrhG) gedeckt
  ist, ist ungeklärt. Das wäre eine Frage an die Rechtsberatung der Hochschule
  oder an Speer beziehungsweise den Verlag.

## Reihenfolge

1. Aufräumen
2. Pipeline-Prüfungen
3. README-Entwurf, dann Gegenlesen
4. FAIR-Dateien und Zenodo-Paket, dann Zenodo-Entwurf, Veröffentlichung,
   DOI nachtragen
5. Git-Historie bereinigen, als eigener, eigens freigegebener Schritt

## 1. Aufräumen

### 1a. Arbeitsdateien aus dem Checkout

Alle untracked Dateien und Ordner im Wurzelverzeichnis werden **verschoben**,
nicht gelöscht, und zwar in einen Ordner neben dem Checkout, also außerhalb des
Repos. Dazu gehören persönliche Notizen, Überarbeitungsnotizen, Textentwürfe und
Design-Archive. Die genaue Liste wird bei der Umsetzung aus `git status` gebildet
und hier bewusst nicht aufgeführt, weil dieses Dokument öffentlich ist.

Warum verschieben statt nur ignorieren: Untracked im Checkout sind die Dateien
anfällig für ein versehentliches `git add -A`, und der lokale Testserver liefert
sie mit aus.

Nicht angefasst werden die untracked Entwürfe
`docs/superpowers/specs/2026-08-06-about-wovon-die-karte-handelt-*.md`. Sie
gehören womöglich zu einer offenen Arbeit.

### 1b. Versionierte Altlasten

| Datei | Maßnahme |
|---|---|
| `Speer/` (3 OCR-Textdateien) | aus dem Repo nehmen, lokal behalten, in `.gitignore` |
| `Backup/` | aus dem Repo nehmen, lokal behalten, in `.gitignore` |
| `unternehmenGeocodiert.qmd` | entfernen (leere QGIS-Metadatei) |
| `eigenschaften_Karte.md` | nach `docs/archiv/` |
| `docs/superpowers/plans/`, `docs/superpowers/specs/` (versionierte Dateien) | nach `docs/archiv/plans/` und `docs/archiv/specs/`; die Verweise in `CLAUDE.md` und `js/daten.js` nachziehen |
| lokaler Dateipfad in `plans/2026-07-30-kartenteil-ueberarbeitung.md` (Z. 16, 436) | beim Archivieren schwärzen |
| claude.ai-Link in `specs/2026-08-03-karte-und-navigation-design.md` (Z. 31) | entfernen |

### 1c. Ordner `quellen/`

Nach `quellen/` ziehen um: `mainZwangsarbeit.xlsx`,
`unternehmenGeocodiert.geojson`, `geocoding.csv` und
`vorläufige Auswahlbibliographie-v1`. Anzupassen sind:

- `scripts/build_data.py:18`, `:19`, dazu der Docstring in Z. 4
- `scripts/extract_speer_seiten.py:21`
- `scripts/build_bibliographie.py:22`
- `CLAUDE.md` (Build-Befehl, Pipeline-Skizze)
- `data/korrekturen.json`, der Text in `_hinweis`

### 1d. Toter Code und fehlende Lizenztexte

- `hoechststand()` in `js/daten.js` entfernen, `CLAUDE.md` anpassen
- `.popup-nr`, `.popup-records`, `.popup-record` in `style.css` (Z. 1037–1069) entfernen
- `vendor/leaflet-1.9.4/images/marker-icon-2x.png` und `marker-shadow.png`
  entfernen, wie in `vendor/README.md` schon beschrieben
- Lizenztexte ergänzen: Leaflet (BSD-2), Chart.js (MIT)

### 1e. Veraltete Doku

- `docs/verortung-pruefliste.md` mit `scripts/pruefe_verortung.py` neu erzeugen
  (derzeit Stand 1.8.2026, 154 statt 166 unsichere Standorte)
- `CLAUDE.md` berichtigen:
  - Verortung: 279 / 145 / 2 / 19
  - `verortungHinweis`: 36
  - `unternehmen.csv`: 1772 Zeilen einschließlich Kopfzeile
  - undatierte Zählungen: 42 bei 29 Betrieben, 497 Menschen
  - „ohne Angabe“: 39 Betriebe
  - die Angabe „23 Betriebe ohne Zahl“ prüfen und genauer fassen
  - `normdaten_kandidaten.py` und `build_bibliographie.py` nennen
  - erwähnen, dass `nachfolger` in `urteile.json` auf `gehoertZu` abgebildet wird
- Docstring in `scripts/normdaten_kandidaten.py` (Z. 6–7): Die Urteile stehen in
  `urteile.json`
- `docs/normdaten/weiterarbeit.md` (Z. 36, 40): acht Skripte statt sieben

### Prüfung

- `build_data.py` erzeugt eine byte-identische `data/unternehmen.geojson`,
  `meta.json` und `unternehmen.csv`.
- `build_bibliographie.py` erzeugt eine unveränderte `about/bibliographie.html`.
- Die Karte, die Startseite und die Statistikseite laden ohne Konsolenfehler.
  Getestet wird mit einem Baum nur aus versionierten Dateien auf `127.0.0.1`;
  der Server wird danach beendet.

## 2. Pipeline-Prüfungen

### 2a. Der Wächter bricht ab

`build_data.py` sammelt alle Treffer, die heute als `WARNUNG` ausgegeben werden.
Gibt es mindestens einen, werden **keine** Ausgabedateien geschrieben; das
Skript nennt am Ende alle Treffer und endet mit Code 1. Mit `--trotzdem` baut es
wie bisher.

Ausnahme: Der Hinweis, dass eine Korrektur ohne `standortNr` bei einem
Mehrfachstandort auf allen Standorten greift, bleibt eine Warnung ohne Abbruch,
weil er einen womöglich gewollten Fall beschreibt.

### 2b. `scripts/pruefe_daten.py`

Das Skript prüft die fertigen Dateien in `data/`. Es läuft am Ende von
`build_data.py`, lässt sich aber auch einzeln aufrufen, zum Beispiel vor dem
Zenodo-Export.

**Regeln.** Ein Verstoß bricht mit Code 1 ab:

- Jede Kombination `(nr, standortNr)` kommt genau einmal vor.
- `verortung` liegt in `{hausgenau, strassengenau, ungefaehr, ohne}`, und
  `ohne` gilt genau dann, wenn keine Geometrie vorhanden ist.
- Die Koordinaten liegen in einem Rahmen um Wuppertal.
- `datumVon` und `datumBis` sind gültige ISO-Daten, und `datumBis > datumVon`.
- `m + w <= gesamt`, wo alle drei Werte angegeben sind.
- Jede Nummer in `normdaten.json` und `beispiele.json` existiert.
- Die Filterwerte in `meta.json` stimmen mit dem GeoJSON überein.

Die Regeln laufen vor dem Einbau einmal gegen den heutigen Stand. Schlägt eine
dabei an, wird der Fall besprochen und gegebenenfalls als benannte Ausnahme mit
Begründung im Skript geführt.

**Änderungsbericht.** Er vergleicht die Eckzahlen mit dem vorigen Stand aus
`git show HEAD:data/meta.json`, dient nur zur Information und bricht nie ab.

### 2c. `requirements.txt`

`openpyxl==3.1.5`. Nötig ist Python 3.10 oder neuer; das steht in `CLAUDE.md`.

### Prüfung

- Ein absichtlich verdorbener `alt`-Wert in einer Kopie von `korrekturen.json`
  führt zu Code 1, und die Ausgabedateien bleiben unverändert.
- Der normale Lauf erzeugt byte-identische Ausgaben.

## 3. README

Deutsch, mit einem englischen Abstract. Etwa 120 bis 150 Zeilen. Aufbau und Ton
orientieren sich an `about.html`, in knapper Form. Keine Angaben zur
Entstehungsgeschichte, keine Anleitung zum lokalen Starten oder Bauen; dafür gibt
es einen Verweis auf `CLAUDE.md`.

1. Titel, ein Satz, Link zur Website, DOI-Badge (nach Schritt 4)
2. English abstract (drei Sätze)
3. Screenshot 1: Gesamtkarte mit Zeitregler und Legende
4. Worum es geht: Quelle, Zeitraum, Eckzahlen aus `meta.json`
5. Screenshot 2: geöffneter Eintrag in der Seitenleiste, Quellenfenster zu
6. Die Daten: Dateien und ihr Zweck, DOI, Lizenzlage, Hinweis „Zählungen nur an
   Standort 1“
7. Von der Quelle zur Karte: ASCII-Diagramm und fünf Schritte. Die vorgelagerten
   Schritte (Scan, OCR, Umwandlungsskript, Prüfung von Hand) werden als „nicht
   im Repo“ gekennzeichnet
8. Grenzen der Daten: undatierte Zählungen, Verortungsstufen
9. Normdaten: drei Sätze
10. Projektstruktur: kurzer Verzeichnisbaum
11. Zitieren, Lizenz, Kontakt

Die **Screenshots** macht Christos. Vorher schlage ich zwei, drei Einträge für
Bild 2 vor (mehrere ZA-Arten, hausgenau, mit Normdaten). In der README stehen bis
dahin Platzhalter mit Dateinamen unter `docs/bilder/` und Alt-Text.

### Prüfung

- Jede Zahl ist gegen `meta.json` abgeglichen.
- Die Links funktionieren, die Darstellung ist lokal mit einem Markdown-Renderer
  geprüft.
- Christos hat den Text gegengelesen, bevor committet wird.

## 4. FAIR und Zenodo

### 4a. Lizenzen im Repository

| Bestand | Lizenz |
|---|---|
| Code (`js/`, `scripts/`, HTML, CSS) | MIT, in `LICENSE` |
| Eigene Daten und Erschließung (Zählungen als Datensatz, Koordinaten, Verortung, Korrekturen, Normdaten-Zuordnungen) | CC BY 4.0, in `LICENSE-DATEN.md` |
| `speerText`, `data/ruestungsgueter.csv` | nicht lizenziert, Rechte bei Speer beziehungsweise dem Verlag |
| `data/wuppertal-umriss.geojson` | ODbL (OpenStreetMap) |
| `vendor/` | eigene Lizenzen |

Die Koordinaten sind nach der Geocoding Guideline der OSMF ein unwesentlicher
Auszug und lösen keine Share-alike-Pflicht aus; OSM und Nominatim werden trotzdem
genannt.

### 4b. `CITATION.cff`

Autor mit Zugehörigkeit, Titel, Version, Lizenz, Repository- und Website-URL;
nach der Veröffentlichung auch die DOI.

### 4c. `scripts/baue_zenodo_paket.py`

Das Skript ruft zuerst `pruefe_daten.py` auf und baut dann
`dist/zenodo-<version>/`. `dist/` steht in `.gitignore`.

| Datei | Inhalt |
|---|---|
| `unternehmen.csv` | unverändert, sie enthält keine Speer-Texte |
| `unternehmen.geojson` | ohne `speerText` und `ruestungsgueter` |
| `normdaten.json` | unverändert |
| `korrekturen.json` | ohne Einträge mit `feld: SpeerText` |
| `datapackage.json` | Frictionless Data Package: Spaltenschema, deutsche Feldbeschreibungen, Lizenz, Quellen |
| `LIESMICH.md` | Datenbeschreibung: was eine Zeile ist, Verortungsstufen, `datumBis` als Konvention, Zählungen nur an Standort 1, undatierte Zählungen, Zitierweise |
| `zenodo-metadaten.md` | Vorlage für die Eingabemaske; wird nicht hochgeladen |

Selbstprüfung am Ende des Skripts:

- Kein `speerText` im Paket.
- Stichproben aus den lokalen Speer-Dateien kommen im Paket nicht vor.
- Die Spalten in `datapackage.json` stimmen mit der CSV überein.

### 4d. Zenodo-Eintrag

- Titel (Vorschlag): „Zwangsarbeit in Wuppertaler Unternehmen 1940–1945.
  Georeferenzierter Datensatz nach Speer (2003)“
- Typ Datensatz, Version 1.0, Sprache Deutsch, Lizenz CC BY 4.0
- Beschreibung auf Deutsch mit englischem Abstract; Schlagworte
- Bezüge:
  - „is supplement to“: Website und GitHub-Repo
  - „is derived from“: Speer, Florian: Ausländer im „Arbeitseinsatz“ in
    Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im
    Zweiten Weltkrieg, Wuppertal 2003 (ISBN nachtragen, falls vorhanden)

Ablauf: Christos legt einen Entwurf über die Weboberfläche an und lädt die
Dateien hoch; wir sehen ihn gemeinsam durch; Christos veröffentlicht. Die
GitHub-Zenodo-Anbindung wird **nicht** genutzt, weil sie das ganze Repository
mitsamt Speer-Texten archivieren würde.

### 4e. Nach der Veröffentlichung

- Die DOI kommt in die README (Badge), in `CITATION.cff` und in `LIESMICH.md`.
- Ein Satz mit der DOI kommt auf `about.html` oder ins Impressum. Das ist
  Website-Text und wird wie die README gegengelesen.

## 5. Git-Historie bereinigen

Ein eigener Schritt nach Abschluss von 1 bis 4, gesondert vorbereitet und
freigegeben. Aus der Historie entfernt werden:

- `Speer/`
- der lokale Dateipfad im archivierten Plan
- der claude.ai-Link

Dafür werden `git filter-repo` und ein erzwungener Push nötig. Alle
Commit-Kennungen ändern sich. Vorher wird ein vollständiges Backup des Repos
angelegt.

Zur Kenntnis, ohne Maßnahme: Für künftige Commits ließe sich die
noreply-Adresse von GitHub als Autorenadresse einstellen.

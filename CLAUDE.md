# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Local Development

Pure static website — no build step, no package manager.

```bash
python3 -m http.server 8080
# → http://localhost:8080
```

A local server is required because `fetch()` loads GeoJSON data (won't work with `file://`).

### Rebuilding data from source

```bash
python3 scripts/build_data.py
# Reads: quellen/mainZwangsarbeit.xlsx + quellen/unternehmenGeocodiert.geojson
#        + data/korrekturen.json, data/speer_seiten.json, data/ruestungsgueter.csv
# Writes: data/unternehmen.geojson + data/meta.json + data/unternehmen.csv
```

Requires Python 3.10+ and `openpyxl` (`pip install -r requirements.txt`).
Only needed when one of the inputs changes.

Der Build bricht ab, ohne etwas zu schreiben, wenn eine Korrektur nicht mehr
passt (Wächter) oder die Daten nicht stimmig sind (`scripts/pruefe_daten.py`:
doppelte Standorte, Verortung ohne Geometrie, Koordinaten außerhalb
Wuppertals, ungültige Daten, `m + w > gesamt`, unbekannte Nummern in
`normdaten.json`/`beispiele.json`, `meta.json` passt nicht zum GeoJSON).
`--trotzdem` baut dennoch. Am Ende steht ein Änderungsbericht gegen den
letzten Commit. Fünf Meldungen mit `m + w > gesamt` stehen so im Druck und
sind in `BEKANNTE_DRUCKFEHLER_MW` benannt.

Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'`

Die Quellen liegen in `quellen/`: die XLSX, das geokodierte GeoJSON und
`geocoding.csv`, die Eingabe der einmaligen Nominatim-Geokodierung. Diese
Geokodierung lief in QGIS und ist nicht als Skript im Repo; ihr Ergebnis gilt
als eingefrorene Quelle, Berichtigungen gehen nach `korrekturen.json`.

`about/bibliographie.html` wird von Hand gepflegt. Der frühere Generator liegt
mit seiner Textvorlage in `docs/archiv/bibliographie/` und ist veraltet — nicht
mehr aufrufen.

Die Seitenzahlen bei Speer stammen aus einem eigenen Lauf über die OCR-PDF:

```bash
python3 scripts/extract_speer_seiten.py /pfad/zu/Speer_..._ocred.pdf
# Schreibt: data/speer_seiten.json
```

Nur nötig, wenn ein neuer Scan vorliegt. Die PDF liegt außerhalb des Repositorys;
der Pfad wird deshalb als Argument übergeben.

Die Prüfliste der unsicher verorteten Standorte (`strassengenau`, `ungefaehr`, `ohne`)
entsteht aus einem Abgleich gegen den heutigen Wuppertaler Adressbestand:

```bash
python3 scripts/pruefe_verortung.py        # --neu holt den OSM-Bestand frisch
# Schreibt: docs/verortung-pruefliste.md
```

Was sich an den unsicheren Fällen noch ändern ließe — welche Klasse welche
Quelle bräuchte, was Speer schon geprüft hat, wo das Stadtarchiv und wo das
Geodatenzentrum zuständig wäre — steht in `docs/verortung-weiterarbeit.md`.
Von Hand geschrieben, weil die Prüfliste bei jedem Lauf überschrieben wird.
Die Arbeit ist am 3.8.2026 aus Kapazitätsgründen zurückgestellt worden.

### Normdaten (GND, Wikidata, Wikipedia, PM20)

70 der 431 Unternehmen tragen geprüfte Normdaten-Nachweise. Der Weg dahin, in
dieser Reihenfolge:

```bash
python3 scripts/normdaten_kandidaten.py  # Vorstufe: Stichprobe, machbarkeit-unternehmen/-begriffe.md
python3 scripts/normdaten_bestand.py     # GND-Bestand mit Wuppertaler Ortsbezug
python3 scripts/normdaten_wikidata.py    # Wikidata, Ortsfilter + Typfilter
python3 scripts/normdaten_pm20.py        # Pressearchiv PM20 der ZBW
python3 scripts/normdaten_wikipedia.py   # Kategorienbaum „Unternehmen (Wuppertal)"
python3 scripts/normdaten_zweigwerke.py  # Namenssuche OHNE Ortsfilter, Liste im Skript
python3 scripts/normdaten_pruefbogen.py  # baut docs/normdaten/pruefbogen.html
python3 scripts/normdaten_uebernehmen.py # urteile.json -> data/normdaten.json
```

Der Prüfbogen ist eine in sich geschlossene HTML-Seite zum Durchklicken der
Kandidaten (Tastatur: `j` ist · `f` gehört zu · `n` nein · `u` unklar). Die
Urteile entstehen im Browser, werden dort exportiert und **von Hand** nach
`docs/normdaten/urteile.json` gelegt. Diese Datei wird von den Skripten
**nur gelesen, nie geschrieben** — dieselbe Trennung wie `korrekturen.json`
gegen das gebaute GeoJSON. Ein erneuter Lauf setzt gefällte Urteile vor, es
bleibt also nur die Differenz zu prüfen.

Zwischenspeicher, Prüfbogen und die erzeugten `machbarkeit-*.md` sind
git-ignoriert (rund 1,6 MB, jederzeit neu holbar). Versioniert sind der
handgeschriebene `docs/normdaten/machbarkeit-befund.md`, `urteile.json` und
`data/normdaten.json`.

**Die Beziehungsart ist nicht kosmetisch.** Ein Urteil ist `ist` oder
`gehoertZu`; ein Zweigwerk ist nicht sein Konzern. So halten es die
GND-Übergangsregel K11, ICA Records in Contexts (`isOrWasSubordinateTo`) und
Wikidata (`P749` gegen `P199`) übereinstimmend. Betrifft elf Nachweise bei
sieben Betrieben (I.G. Farben Werk Elberfeld, Gutehoffnungshütte, Krupp,
Trierer Walzwerk, Wicküler/Küpper, Rheinisch-Westfälische Kalkwerke).
In `urteile.json` steht dafür auch `nachfolger`; `normdaten_uebernehmen.py`
bildet es auf `gehoertZu` ab.

Was offen blieb — die 14 ungeklärten Urteile, die unbestätigte PM20-Lizenz,
die bekannten Grenzen der fünf Verfahren und die Fallstricke beim
Wiedereinstieg (der `localStorage` hängt am Port!) — steht in
`docs/normdaten/weiterarbeit.md`. Von Hand geschrieben, wie
`docs/verortung-weiterarbeit.md`, und von keinem Skript überschrieben.

### Zenodo-Datenpaket

```bash
python3 scripts/baue_zenodo_paket.py [--version 1.0] [--doi 10.5281/zenodo.NNN]
# Schreibt: dist/zenodo-<version>/ (git-ignoriert)
```

Das Paket enthält **keine Speer-Texte**: Für sie gibt es keine Zustimmung von
Autor oder Verlag. `geojson_ohne_speer()` entfernt `speerText`,
`ruestungsgueter` und das Feld `anm` der Meldungen, `korrekturen_ohne_speer()`
die `SpeerText`-Einträge. `anm` (XLSX-Spalte „Anmerkungen“) mischt
Katalogzitate, **Namen einzelner Zwangsarbeiterinnen und Zwangsarbeiter** und
interne Arbeitsnotizen; die CSV enthält es ohnehin nicht. Am Ende sucht das
Skript Textstücke aus den Speer-Feldern im fertigen Paket und entfernt es bei
einem Treffer wieder. Verglichen wird mit **gleitenden 30-Zeichen-Fenstern**
über den ganzen Text, nach `normalisiere()` (Trennungen zusammengezogen, ß→ss,
klein, ohne Anführungszeichen), gegen die entschlüsselten Zeichenketten jeder
Paketdatei. Ausgenommen sind Katalogangaben, die ohnehin Tabellenfelder sind
(Name, Branche laut Speer, Adresse, Ort, die Gruppenbezeichnung `art`), die
eigenen `quellentextAnmerkung`-Texte, Normdaten-Bezeichnungen und die von
Hand geprüften `GEPRUEFTE_STELLEN` (derzeit leer). Wörtliche Zitate in den
Begründungen von `korrekturen.json` (in `"…"` oder `'…'`, ab 8 Zeichen)
ersetzt `korrekturen_ohne_speer()` durch „[Katalogzitat ausgelassen]“; ihr
`_hinweis` wird durch einen Text für Nachnutzende ersetzt. Ein neues Feld mit
Katalogtext fällt so auf, auch wenn niemand daran denkt, es auszuschließen:
Auf diese Weise wurden am 26.9.2026 `anm` und 21 Zitate in Begründungen gefunden.

Begleittexte: `docs/zenodo/README-paket.md` (geht als `README.md` ins Paket) und
`docs/zenodo/zenodo-metadaten.md` (Vorlage für die Eingabemaske, wird nicht
hochgeladen); Platzhalter `$version`, `$datum`, `$doi`. Die Zahlen darin sind
von Hand eingesetzt und bei einer neuen Version nachzurechnen. Hochgeladen
wird **von Hand**, nicht über die GitHub-Zenodo-Anbindung: Die würde das ganze
Repository samt `speerText` archivieren.

Korrekturen an den Quelldaten gehören nach `data/korrekturen.json` — niemals direkt
in die XLSX oder das geokodierte GeoJSON. `build_data.py` wendet sie beim Bauen an
und warnt, wenn ein vorgefundener Wert nicht mehr dem in `alt` notierten entspricht.
Schlägt der Wächter an, wird die Korrektur übersprungen, nicht stillschweigend
angewendet.

**Was `feld` annehmen kann:**

| `feld` | Wirkung |
|---|---|
| ein XLSX-Spaltenname | setzt die Zelle. `alt` **wählt zugleich die Zeilen aus**: Nr. 409 hat 18 Zeilen, die Datumskorrektur trifft nur die drei mit dem betroffenen Stichtag. Gewarnt wird erst, wenn **keine** Zeile passt |
| `geometrie` | setzt die Koordinate (Vergleich mit Toleranz `1e-6`), dazu `verortung` und `verortungHinweis`. Greift auch bei Betrieben, die erst nachgetragen werden (Nr. 312, 355, 394) |
| `adresseHeute` | heutige Adresse; `alt` muss null sein, weil nichts mehr abgeleitet wird |
| `zusatzzeile` | legt eine ganz fehlende Zählung an — die neue Zeile erbt die Stammdaten von der ersten Zeile der Nummer, `neu` enthält nur die Zählungsfelder (Nr. 218, verlorener Westarbeiter) |
| `zeileEntfernen` | entfernt Zeilen, die keine Zählung sind; `alt` beschreibt sie über ihre Feldwerte (Nr. 184, „keine Ausländer") |
| `quellentextAnmerkung` | hängt eine Anmerkung in eckigen Klammern an den `speerText`, ohne ihn zu verdoppeln (Nr. 184 und 251, doppelt gedruckte Meldungen) |

**Korrigierte Datumsangaben werden in eckigen Klammern ausgewiesen** — `[30.]11.1942`
bei Nr. 218 (Druck: „38.11.1942"), `31.[12].1944` bei Nr. 409 (Druck: „31.21.1944").
Der `speerText` bleibt dabei unverändert und zeigt weiter die Druckfassung: Die
Quelle wird nicht verfälscht, nur ihre Auswertung berichtigt.

## Architecture

### Pages

| Page | JS | Purpose |
|---|---|---|
| `index.html` | `js/daten.js`, `js/startseite.js` | Landing page: Kennzahlen, gezeichnete Übersichtskarte (SVG, **kein Leaflet**), Beispielkarussell |
| `map.html` | `js/daten.js`, `js/map-app.js` | Interactive map + sidebar (core feature) |
| `about.html` | — | "Über das Projekt" hub |
| `about/bibliographie.html` | — | Bibliography |
| `about/statistiken.html` | `js/statistiken.js` | Diagramme zu Branchen, ZA-Arten, Geschlecht, Stadtteilen |
| `impressum.html` | — | Imprint/contact |

`js/branchen.js` wird auf `map.html` und `about/statistiken.html` vor dem jeweiligen
Seitenskript eingebunden und ist die einzige Quelle für Branchengruppen und Farben.
`js/daten.js` wird ebenso vor `map-app.js` bzw. `startseite.js` eingebunden — die
gemeinsame Rechenlogik über die Daten, getrennt von deren Darstellung (siehe unten).

All pages share `style.css` and an identical `<nav>` with a dropdown for "Projekt".
Das Klappmenü hängt seit dem 3.8.2026 nicht mehr allein an `:hover` — auf Touch gab
es keines, das Gerät folgte dem `href` und landete auf `about.html`. `js/nav.js` wird
auf **allen** Seiten eingebunden und macht aus dem Reiter einen Schalter
(`aria-expanded`, Klasse `offen`); ohne JavaScript bleibt der Link, was er war.
The `about/` subdirectory uses `../` relative paths for assets.

### Data Pipeline

```
quellen/mainZwangsarbeit.xlsx ──────────┐
quellen/unternehmenGeocodiert.geojson ──┤
data/korrekturen.json ──────────────────┼─ scripts/build_data.py ──→ data/unternehmen.geojson (695 KB)
data/speer_seiten.json ─────────────────┤                          → data/meta.json (filter values, stats)
data/ruestungsgueter.csv ───────────────┘                          → data/unternehmen.csv (Auswertungstabelle)
```

Fehlen `korrekturen.json`, `speer_seiten.json` oder `ruestungsgueter.csv`, baut
das Skript ohne sie weiter und meldet das auf der Konsole.

**`data/ruestungsgueter.csv`** — Speers Tabelle der Wuppertaler Firmen im Zweiten
Weltkrieg (Abschnitt 18.2, Buchseiten 616–621), per OCR gewonnen und von Hand
nachgearbeitet. Semikolon-getrennt, Spalten `seite;speerName;produkt;quelle;kartenname`.
Die Spalte `kartenname` trägt die **geprüfte** Zuordnung zum Unternehmensnamen der
Karte; Zeilen ohne sie gehören zu Firmen, die nicht im Zwangsarbeit-Katalog stehen,
und bleiben unberücksichtigt. `ruestung_fuer()` gleicht über den Namen ab und
versucht es bei Misserfolg ohne den Zusatz, den `korrekturen.json` einem Namen
gegeben haben kann. Ergebnis: das Feld `ruestungsgueter` bei 117 Unternehmen,
in der Seitenleiste der aufklappbare Block „Nachgewiesene Rüstungsproduktion“.

**`data/unternehmen.csv`** — flache Tabelle für die Auswertung außerhalb der Karte,
eine Zeile je (Standort, Zählung), derzeit 1772 Zeilen ohne Kopfzeile; UTF-8 mit BOM und Semikolon,
damit Tabellenprogramme Umlaute und Kommata im Text richtig lesen. Unternehmen
ohne Zählung erscheinen mit einer Zeile und leeren Zählfeldern. **Die Zählungen
stehen nur an `standortNr` 1** — Speer trennt sie nicht nach Standorten; wer
`gesamt` über alle Zeilen summiert, zählt die elf Mehrfachstandorte sonst
mehrfach (derselbe Fehler steckte bis Juli 2026 in der Statistikseite). Keine
Seite lädt oder verlinkt die Datei.

**Option B data model**: one GeoJSON Feature per `(Nr., StandortNr)` — 445 features total (426 with geometry). 14 davon entstehen nicht aus dem geokodierten GeoJSON, sondern werden von `build_data.py` nachgetragen: Betriebe ohne Adressspalte kamen dort nie an und fehlten früher ganz. Each feature has a nested `records` array with all time-series data for that company. Multi-location companies (11 with 2+ addresses) appear as separate features sharing the same `nr`.

### js/daten.js — Shared Logic

Beantwortet Fragen über die Daten, nicht über ihre Darstellung (keine Markerstile,
Legende, Seitenleiste, Popups — die bleiben in `map-app.js`). Jede Seite legt ihr
eigenes `let companies = {}` an, bevor sie `daten.js` einbindet.

- `buildCompanies(features)` — füllt `companies`: `nr → {name, industriezweig,
  records[], locations[]}`
- `recordGiltAm(r, dateISO)` — entscheidet nach der gewählten Zählweise, ob eine
  Meldung an einem Stichtag zählt: `zaehlmodus === "stichtag"` prüft
  `datumVon === date`, sonst `datumVon <= date < datumBis` (Fortschreibung bis zur
  nächsten Meldung derselben Art). `zaehlmodus` ist wie `filters` ein globaler
  Zustand aus `map-app.js`
- `getCompanyCountMitStand(company, dateISO)` → `{count, stand}` — die Summe plus
  das **jüngste** `datumVon` der beitragenden Meldungen. Der `stand` ist das, was
  die Seitenleiste nennt: im fortgeschriebenen Modus liegt er fast immer vor dem
  Reglerdatum, und genau das soll sichtbar sein. Setzt sich die Zahl aus mehreren
  ZA-Arten mit verschiedenen Daten zusammen, ist das jüngste eine Konvention,
  kein überlieferter Wert
- `getCompanyCount(company, dateISO)` — nur die Zahl daraus; respektiert die
  aktiven ZA-Art- und Geschlechterfilter, liest dafür das globale `filters`,
  das es nur auf `map.html` gibt; **nicht** von der Startseite aufrufbar
- `hoechststandMitZeitpunkt(company)` — höchster Stand, den
  ein Unternehmen zu irgendeinem Zeitpunkt *gleichzeitig* erreicht hat: Summe aller
  dann laufenden Zählungen über alle Arten hinweg, ungefiltert, an den `datumVon`-
  Zeitpunkten der eigenen Records gebildet (dieselbe halboffene Intervallprüfung wie
  `getCompanyCount`). Getrennt von `getCompanyCount`, weil diese Funktion auch ohne
  `filters` laufen muss (Startseite) und einen anderen Zweck hat (Maximum über alle
  Zeitpunkte statt Wert an einem Stichtag). Genutzt vom Beispielkarussell auf
  `index.html`.
- `radiusForCount(count)` / `RADIUS_STEPS` / `MIN_RADIUS` / `RADIUS_MAX` — marker radius
  is stepped: ≤0→4px, ≤10→5px, ≤50→8px, ≤100→11px, ≤250→15px, ≤500→19px, >500→24px.
  Auf `map.html` werden diese Werte zusätzlich mit `zoomFaktor()` multipliziert
  (siehe map-app.js). Die Startseite nutzt sie nicht mehr — ihre Übersichtskarte
  zeichnet alle Punkte mit demselben Radius
- `formatDateDE(iso)`, `OHNE_ANGABE_ZWEIGE` (Sentinel-Leerstellen `"xxx"`/`"unbekannt"`)

### map-app.js — Core Logic

**State model:**
- `companies` — gebaut von `buildCompanies()` aus `daten.js`
- `markerGroupByNr` — `nr → [L.circleMarker, ...]` (enables multi-location highlighting)
- `filters` — `{industriezweig[], zaArt[], geschlecht, stadtteil[], mindestzahl, suche}` (AND-combined).
  Im Industriezweig-Filter stehen 27 Einzelzweige plus der Sentinel `OHNE_ANGABE_WERT`
  („ohne Angabe"), den `companyMatchesFilters()` zu `"xxx"` + `"unbekannt"` auflöst (39 Betriebe)
- `currentDate` — ISO string from timeline slider
- `zaehlmodus` — `"fortgeschrieben"` (Voreinstellung, bisheriges Verhalten) oder
  `"stichtag"`. Umgeschaltet über zwei Knöpfe im Zeitregler (`#timeline-mode`),
  ausgewertet in `recordGiltAm()` in `daten.js`. Im Stichtag-Modus zeichnet
  `markerGrundstil()` Betriebe ohne Meldung an diesem Tag blasser, und neben dem
  Datum steht, wie viele Betriebe gemeldet haben und wie viele davon mit Zahl.
  Siehe `docs/archiv/specs/2026-08-01-zaehlweise-stichtag-fortgeschrieben-design.md`

**Initialization pipeline** (in `DOMContentLoaded`):
`buildCompanies` → `buildMarkers` → `buildList` → `updateCounter` → `initTimeline` → `initFilters` → `buildLegend` → `handleDeepLink`

**Key behaviors:**
- `applyFilters()` is called on every filter/timeline change — updates marker visibility, sidebar cards, and radii
- **Marker wachsen beim Hineinzoomen mit** (`zoomFaktor()`, `initZoomSkalierung()`):
  ab `ZOOM_BASIS` 14 mit `ZOOM_SCHRITT` 1.22 je Stufe, gedeckelt bei
  `ZOOM_DECKEL` 2.2. Grund: OpenStreetMap bringt bei hohem Zoom eigene Symbole
  in gleicher Größe und Farbigkeit mit, in denen die Standorte untergingen.
  **Alle** Radien werden mit demselben Faktor multipliziert — die Verhältnisse
  bleiben erhalten, die Größe kodiert weiter die Zahl der Menschen. Nach unten
  wird nicht skaliert (Übersicht ist ohnehin dicht), und der Deckel verhindert,
  dass der größte Punkt bei Zoomstufe 19 auf 82px wächst. Die Legendenkreise
  sind fest und zeigen das Verhältnis, nicht die Pixelgröße bei aktuellem Zoom
- **Zählungen ohne Datum** (`undatierteSumme()`, `undatierteZeile()`): 42 Zählungen
  bei 29 Betrieben tragen kein `datumVon` — zusammen 497 Menschen. `recordGiltAm()`
  liefert für sie immer `false`, sie zählen also in **keiner** der beiden Lesarten
  und fließen nicht in die Punktgröße ein. Bei 22 dieser Betriebe ist es die
  einzige überlieferte Zahl; ihr Punkt bleibt der kleinste und ist von einem
  Betrieb ohne jede Zahl nicht zu unterscheiden. **Das ist eine bewusste
  Entscheidung**, nicht ein Versehen: Die Punktgröße kodiert den Stand zu einem
  Stichtag, und einen solchen gibt es hier nicht; ein zweites Kartenzeichen hätte
  die übrigen Fälle schwerer lesbar gemacht. Die Zahlen stehen stattdessen als
  eigene Zeile im Eintrag und im Popup („Dazu 73 ohne Datum überliefert") und sind
  im Absatz „Von der Druckseite zum Datensatz" auf `about.html` offengelegt
- **Treffhilfe für den Finger** (`punktInReichweite()`, `REICHWEITE_GROB` 22px):
  Der kleinste Marker ist 8px breit (`MIN_RADIUS` 4) — mit der Maus zu treffen,
  mit dem Daumen nicht, und gerade die kleinen Punkte sind die Mehrzahl (jeder
  Betrieb ohne überlieferte Zahl). Leaflet meldet einen Klick an die **Karte**
  nur, wenn kein Marker getroffen wurde; genau dort sucht `map.on("click")` den
  nächsten Punkt in Reichweite, bevor es die Auswahl aufhebt. Bewusst **nicht**
  über größere Punkte gelöst (die Größe kodiert die Zahl der Menschen) und nicht
  über 426 unsichtbare Fangkreise. Mit der Maus ist die Reichweite 0 —
  „daneben klicken hebt die Auswahl auf" bleibt dort verlässlich. Maßgeblich ist
  der **zuletzt benutzte** Zeiger (`pointerdown`, `e.pointerType`), nicht
  `(pointer: coarse)`: das beschreibt den primären Zeiger, und ein Notebook mit
  Touchscreen meldet „fein", auch während der Finger die Karte bedient
- Deep linking: `map.html?nr=54` activates and flies to that company on load
- **Suche** (`#suche`, eigene Zeile unter `#sidebar-header`, nicht darin — dessen
  Höhe bestimmt auf schmalen Schirmen die Griffleiste): `normalisiere()` gleicht
  „Str." und „straße" an, löst Umlaute, ß und Satzzeichen auf; `baueSuchindex()`
  legt je Unternehmen ein `_suchtext` über Nummer, Name und **alle** Standorte
  (Adresse, Ort, Stadtteil, adresseHeute) an — einmal beim Aufbau, nicht je
  Tastendruck. Die Angleichung ist nicht optional: 21 Straßen kommen in beiden
  Schreibweisen vor, `adresseHeute` dagegen nur einmal (Nr. 156), sodass die
  Suche faktisch die **historischen** Adressen erschließt.
  Kein Entprellen — `applyFilters()` läuft in 10–14ms (gemessen 1.8.2026).
  Siehe `docs/archiv/specs/2026-08-01-suchfunktion-design.md`
- `setzeFilterZurueck(auchSuche)` — leert die Filter; mit `false` bleibt der
  Suchbegriff stehen. Genutzt vom Knopf „Zurücksetzen" (mit `true`) und vom
  Knopf in der Leermeldung (mit `false`)
- Der **Zwangsarbeiter-Block** in `buildList()` erscheint für jedes Unternehmen,
  auch ohne Zählungen: 24 Betriebe stehen bei Speer ganz ohne Meldung, bei 165
  weiteren nennt keine Meldung eine Zahl — die Lücke wird benannt („keine Zählung
  überliefert“ bzw. „ohne Zahlenangabe“), nicht durch das Fehlen des Blocks
  ausgedrückt. Der Knopf zum Quellenfenster sitzt
  **im** Block bei der Seitenzahl, nicht mehr darunter: so ist der Speer-Text
  auch beim Aufklappen der Zählungen sichtbar und der zugeklappte Eintrag bleibt
  aufgeräumt. Alle 431 Unternehmen haben einen Quellentext
- Der **Normdatenblock** (`normdatenBlock()`, `wikipediaVerweis()`) ist der
  dritte aufklappbare Block und erscheint **nur**, wenn es Nachweise gibt —
  anders als der Zwangsarbeiter-Block, wo das Fehlen benannt wird. Der
  Unterschied ist inhaltlich: Eine fehlende Zählung ist eine Aussage über die
  Quelle, ein fehlender GND-Eintrag nur eine über die Normdatei. Zeilen mit
  `gehoertZu` sind eingerückt und tragen das Wort im Klartext — Farbe allein
  trägt die Unterscheidung nicht. Der Wikipedia-Schriftzug steht **außerhalb**
  des Blocks unten rechts; führt der Artikel nur zum Konzern, sagt die
  Beschriftung das. `escapeHtml()` ist die einzige Maskierung im Projekt und
  nur hier nötig: Alles andere in der Seitenleiste kommt aus der eigenen XLSX,
  Bezeichnungen aus GND und Wikipedia sind fremder Text
- Der Verortungshinweis in `buildList()` steht **je Standort** unter der zugehörigen
  Adresse, nicht je Unternehmen — fünf der elf Mehrfachstandort-Unternehmen haben
  je Standort eine andere Stufe; der unsichere Fall (`strassengenau`/`ungefaehr`) ist
  über Kursivstellung samt vorangestelltem Zeichen erkennbar, nicht über Farbe — die
  Grautöne allein sind bei 11px nicht zu unterscheiden

**DatumBis logic** (in `build_data.py`): each record's end date is the next inspection date of the *same ZA-Art* for the same company, or Kriegsende (1945-05-08) if it's the last record of that type.

### js/startseite.js — Landing Page

Lädt `data/meta.json` (Kennzahlen) und `data/unternehmen.geojson` (via `buildCompanies`)
je einmal.

`baueUebersichtskarte()` zeichnet aus `data/wuppertal-umriss.geojson` ein SVG:
Stadtgrenze, Wupper und ein Punkt je Standort mit Geometrie (426), **alle gleich
groß** — die Karte zeigt die Verteilung im Stadtgebiet, nicht den Umfang der
Zwangsarbeit. Die `viewBox` ist 1000 Einheiten breit, die Höhe folgt der Bounding
Box der Stadtgrenze (plus 0,004° Rand) in Web-Mercator, derselben Projektion wie
Leaflet. `index.html` lädt **kein Leaflet** und fragt keine Kartenkacheln an.

Seit dem 3.8.2026 steht das SVG **nicht mehr als Tafel unter dem Auftakt**,
sondern als gedämpfte Ebene dahinter (`position: absolute` in der `.intro`,
die `overflow: hidden` trägt). Daraus folgt dreierlei:

- **Die Farben sind gedämpft** (`#f8f8f6`/`#e3e3de`, Wupper `#ccd8e0`, Punkte
  bei `fill-opacity: 0.3` statt 0.72). Das ist keine Geschmacksfrage: Punkte
  mit 30 % ergeben auf Weiß rund `#bfbfc0`, gegen den Fließtext `#4a4b4e`
  sind das 4,7 : 1 — knapp über der WCAG-AA-Schwelle. **Wer die Deckung
  erhöht, muss neu rechnen.**
- **Die Ebene ist dekorativ**: `aria-hidden`, `pointer-events: none`, kein
  `tabindex`. Den Weg zur Karte trägt allein der Knopf „Zur Karte"; vorher
  gab es ihn doppelt.
- **Der Ausschnitt ist nicht mehr überall derselbe.** Das war zuvor der
  ausdrückliche Zweck der SVG-Umstellung (die Leaflet-Vorschau mit festem
  `setView` schnitt auf 390px Vohwinkel, Ronsdorf und Langerfeld ab). Als
  Hintergrund ist der Beschnitt gewollt — die Ebene zeigt Punktdichte als
  Textur, nicht das Stadtgebiet als Ganzes. Wer wieder eine vollständige
  Übersicht will, braucht dafür eine eigene Fläche.

Siehe `docs/archiv/specs/2026-08-03-startseite-karte-hintergrund-handoff.md`
samt dem Abschnitt „Abweichungen bei der Umsetzung" (der Deckel
`min(150%, 620px)` im Mobilblock).

`data/wuppertal-umriss.geojson` (20 KB) stammt aus OpenStreetMap (ODbL, Relation
62478 für die Grenze, `waterway=river` für die Wupper, abgerufen 3.8.2026); die
Wupper ist auf das Stadtgebiet beschnitten und mit Douglas-Peucker vereinfacht
(ε = 0,00008°). Die Datei wird von keinem Skript erzeugt — bei einer Neufassung
gehört ihre Herkunft ins Impressum.

`baueBeispielkarussell()` zeigt unter „AUS DEN EINTRÄGEN" fünf **handverlesene**
Beispiele in einem Karussell — die Auswahl steht in `data/beispiele.json`
(Nr. 132, 68, 447, 463, 58) und ist ohne Codeänderung zu ändern. Fehlt eine
Nummer in den Daten, wird sie übersprungen und einmal auf der Konsole gemeldet;
fehlt die Datei ganz, greift der frühere Zufallseintrag als einzelne Karte.

Jede Karte nennt **keine Unternehmensnummer** (die Nummer steht weiter im Link
`map.html?nr=…`) und **schlüsselt die Zahl auf**: `hoechststandMitZeitpunkt()`
liefert Wert und Zeitpunkt, `aufschluesselung()` die dazu laufenden Meldungen,
absteigend nach Zahl. Das ist der eigentliche Grund für die Umstellung — bei den
großen Betrieben stellen Deutsche (vermutlich dienstverpflichtet) die Mehrheit (Vorwerk 821
von 1.362), und auf einer Beispielkarte gibt es keinen ZA-Art-Filter, der das
auffängt. Vier Fälle: ein einziger Posten (die Art wandert in die erste Zeile,
Nr. 58), mehrere Posten (Summe oben, Aufschlüsselung darunter), kein datierter
Stand, aber undatierte Zählungen (Nr. 463: „26 Ostarbeiter (11 M / 15 F) — ohne
Datum überliefert"), und „keine Zählung überliefert" als letzte Auffangregel.
`undatierteSumme()` aus `map-app.js` wird dafür **nicht** mitbenutzt — sie liest
das globale `filters`, das es nur auf `map.html` gibt.

Der Streifen wischt über `scroll-snap-type: x mandatory`; jede Karte ist
`flex: 0 0 100%` breit, woraus zweierlei folgt: die i-te Karte liegt bei
`i * clientWidth` (die Steuerung rechnet damit), und alle fünf stehen in
derselben Flexzeile und sind gleich hoch — sonst spränge die Seite bei jedem
Weiterlauf. `.startseite .spalte` braucht dafür `min-width: 0`, sonst nimmt das
Rasterfeld die Breite aller fünf Karten als Mindestbreite. Der Weiterlauf alle
8 s endet beim ersten Eingriff (Wischen, Punkt, Maus darüber, Fokus hinein) und
läuft nicht wieder an; bei `prefers-reduced-motion: reduce` gibt es ihn nicht.

Siehe `docs/archiv/specs/2026-08-03-startseite-uebersicht-design.md`.

### Data: `data/unternehmen.geojson`

Feature properties:

| Field | Type | Notes |
|---|---|---|
| `nr` | string | Company number ("54", "363a"); sort key |
| `name` | string | Company name |
| `industriezweig` | string | Sector |
| `existiertHeute` | string | "ja" / "nein" / "unbekannt" / null |
| `adresse`, `ort`, `stadtteil` | string | Location for this specific StandortNr |
| `standortNr` | int | 1, 2, or 3 |
| `standortNrList` | int[] | All StandortNr values for this company |
| `speerText` | string | Historical SPEER inspection text |
| `verortung` | string | `hausgenau` (279) / `strassengenau` (145) / `ungefaehr` (2) / `ohne` (19) — abgeleitet aus `class`/`type` der Nominatim-Antwort, sofern `korrekturen.json` die Stufe nicht selbst setzt |
| `verortungHinweis` | string | Klartext, wie ein korrigierter Punkt zustande kam, z. B. „über die Nachbarnummer 143 verortet". Nur aus `data/korrekturen.json` (im `geometrie`-Eintrag), sonst `null`. Ersetzt in der Seitenleiste den pauschalen Text zur Stufe. Derzeit 36 Einträge |
| `adresseHeute` | string | heutige Adresse bei **belegter** Umbenennung; kommt ausschließlich aus `data/korrekturen.json` (`"feld": "adresseHeute"`), wird nicht abgeleitet. Derzeit genau ein Eintrag: Nr. 156 |
| `speerSeite` | string | Seite bei Speer 2003, z. B. `"514"` oder `"514–515"` |
| `ruestungsgueter` | array | `[{produkt, quelle, seite, speerName}, ...]` aus `data/ruestungsgueter.csv`; leer, wenn Speer 18.2 den Betrieb nicht nennt |
| `records` | array | `[{datum, datumVon, datumBis, art, gesamt, m, w, anm?}, ...]`; `anm` nur bei 42 Meldungen, aus der XLSX-Spalte „Anmerkungen“ (Katalogzitate, Personennamen, Arbeitsnotizen — nicht im Zenodo-Paket) |

### Data: `data/normdaten.json`

`{ erzeugt, hinweis, unternehmen: { nr: [ {art, id, label, url, beziehung, grund} ] } }`

`art` ist `gnd` / `wikidata` / `wikipedia` / `pm20`, `beziehung` ist `ist` oder
`gehoertZu`. **Bewusst nicht in `unternehmen.geojson` eingebaut**: Die
Zuordnungen sind ein eigener Arbeitsstand mit eigener Prüfgeschichte, und
`map-app.js` lädt die Datei eigens (fehlt sie, bleibt der Block weg und die
Karte läuft weiter). Erzeugt von `normdaten_uebernehmen.py`, nicht von Hand
bearbeiten — Änderungen gehören in `docs/normdaten/urteile.json`.

`data/meta.json` provides pre-extracted filter values (dates, industriezweige, zaArten, stadtteile) and stats, avoiding full GeoJSON scan on load.

Dazu zwei Listen parallel zu `dates`: `meldungenJeStichtag` und
`meldungenMitZahlJeStichtag` — wie viele **Unternehmen** (nicht Standorte) an
einem Stichtag melden und wie viele davon mit Zahlenangabe. Die Differenz ist
keine Lücke im Datensatz, sondern in der Quelle: Speer verzeichnet mitunter nur
die Art der Zwangsarbeit. Am 5.7.1944 melden 56 Betriebe, keiner mit Ziffer.
Genutzt vom Zeitregler auf `map.html` und vom Diagramm „Erhebungstage" auf
`about/statistiken.html` — vorberechnet, weil `js/daten.js` auf der
Statistikseite nicht eingebunden ist.

## Extending

- **New GeoJSON field**: add to `build_data.py` output → reference in `buildList()`/`makePopup()` in map-app.js
- **New filter**: add to `filters` state → add UI in `map.html` filter panel → add check in `companyMatchesFilters()`
- **Neue Branchengruppe oder Farbe**: nur in `js/branchen.js` ändern, danach
  `node scripts/pruefe_branchen.js` — es prüft, dass jeder Zweig aus `meta.json`
  genau einer Gruppe zugeordnet ist.
- **New page**: create HTML file with same `<nav>` block, link `style.css`, add nav link to all other pages
- **GitHub Pages**: push to `main` branch, enable Pages in repo settings

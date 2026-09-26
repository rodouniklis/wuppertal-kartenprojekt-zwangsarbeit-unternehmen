# Aufräumen und Pipeline-Prüfungen — Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Das Repository wird aufgeräumt (Teilprojekt 1). Die Datenpipeline
bekommt einen Wächter, der den Build abbricht, und eine Prüfung auf
Stimmigkeit (Teilprojekt 2).

**Architecture:** Das Aufräumen besteht aus Dateiumzügen mit `git mv` und
`git rm --cached` und aus gezielten Textänderungen. Prüfungsmaßstab ist, dass
`build_data.py` danach byte-identische Ausgaben erzeugt. Die Prüfungen sitzen
in einem neuen Modul `scripts/pruefe_daten.py`, das auf den **fertigen
Datenobjekten** arbeitet. `build_data.py` ruft es auf, **bevor** etwas
geschrieben wird. Einzeln aufgerufen liest es dieselben Dateien aus `data/`.

**Tech Stack:** Python 3.10+ (Standardbibliothek, `unittest`), openpyxl 3.1.5,
statisches HTML/JS.

**Spec:** `docs/archiv/specs/2026-09-26-aufraeumen-readme-zenodo-design.md`,
Abschnitte 1 und 2. Die Teilprojekte 3 bis 5 bekommen eigene Pläne.

## Global Constraints

- Das Repo ist **öffentlich**. Keine Datei aus dem Ordner
  `kartenprojekt-arbeitsdateien` und keine lokalen Pfade kommen in einen Commit.
  **Niemals `git add -A` oder `git add .`**, immer einzelne Pfade.
- **Kein `git push`** in diesem Plan. Gepusht wird erst nach Rücksprache.
- Die untracked Dateien `docs/superpowers/specs/2026-08-06-about-wovon-die-karte-handelt-*.md`
  werden nicht angefasst.
- Korrekturen an Quelldaten nur über `data/korrekturen.json`, nie in der XLSX
  oder im geokodierten GeoJSON.
- Nach jedem Task, der Pfade oder Code der Pipeline berührt, gilt:
  `python3 scripts/build_data.py` läuft durch, und `git status --short data/`
  ist leer (byte-identisch).
- `about/bibliographie.html` wird von Hand gepflegt. **Nie
  `scripts/build_bibliographie.py` laufen lassen**: Es überschreibt die Seite
  mit einem veralteten Stand. Bei einem Test am 26.9.2026 gingen dabei vier
  Titel und die Einbindung von `nav.js` verloren.
- Testserver nur auf `127.0.0.1` und nur mit einem Baum aus versionierten
  Dateien. Der Server wird nach dem Test beendet.
- Commit-Nachrichten auf Deutsch, ohne Umlaute im Betreff wie bisher üblich,
  und mit den Attribution-Zeilen der Sitzung.

## Review Focus

1. **Ein Wächtertreffer darf die alten Daten nicht beschädigen.** Wird der Build
   abgebrochen, bleiben `data/*.geojson`, `data/*.json` und `data/*.csv`
   unverändert. Das pinnt der Test in Task 8.
2. **Die fünf bekannten Druckfehler (`m + w > gesamt`) dürfen nicht abbrechen,
   ein sechster neuer Fall schon.** Das pinnen die Tests in Task 7.
3. **Einzelaufruf ohne Git-Historie:** Fehlt `HEAD:data/meta.json` (frischer
   Klon, Datei neu), entfällt der Änderungsbericht mit einem Hinweis, statt
   abzustürzen. Das pinnt ein Test in Task 7.
4. **Private Dateien dürfen nicht in einen Commit rutschen,** auch nicht nach dem
   Verschieben. Die Prüfung mit `git status` steht in Task 1 und Task 9.
5. **Nach dem Umzug nach `quellen/` findet jedes Skript seine Eingabe,** auch
   `extract_speer_seiten.py`, das im Build nicht mitläuft. Das pinnt die
   Importprüfung in Task 4.

---

### Task 1: Arbeitsdateien aus dem Checkout verschieben

**Files:**
- Keine Änderung im Repo. Verschoben wird in einen Ordner
  neben dem Checkout (`../kartenprojekt-arbeitsdateien/`).

- [ ] **Step 1: Bestand aufnehmen**

Run: `git -C /home/christos/Projekte/wuppertal-kartenprojekt-zwangsarbeit-unternehmen status --short --untracked-files=normal | grep '^??'`

Erwartet: die untracked Einträge im Wurzelverzeichnis, dazu die zwei Specs
vom 6.8. unter `docs/superpowers/specs/`. Die beiden Specs bleiben, wo sie
sind.

- [ ] **Step 2: Verschieben**

```bash
cd /home/christos/Projekte/wuppertal-kartenprojekt-zwangsarbeit-unternehmen
ZIEL=../kartenprojekt-arbeitsdateien
mkdir -p "$ZIEL"
git status --porcelain --untracked-files=normal -z | tr '\0' '\n' \
  | sed -n 's/^?? //p' | grep -v '^docs/' | while IFS= read -r p; do
    mv -n -- "$p" "$ZIEL/"
  done
ls -la "$ZIEL"
```

Erwartet: Alle in Step 1 gelisteten Einträge des Wurzelverzeichnisses liegen
in `$ZIEL`. `mv -n` überschreibt nichts.

- [ ] **Step 3: Prüfen**

Run: `git status --short | grep '^??'`

Erwartet: nur noch die zwei Specs unter `docs/superpowers/specs/`.

Nichts zu committen.

---

### Task 2: Versionierte Altlasten entfernen

**Files:**
- Remove from index: `Speer/`, `Backup/`
- Delete: `unternehmenGeocodiert.qmd`
- Move: `eigenschaften_Karte.md` → `docs/archiv/eigenschaften_Karte.md`
- Modify: `.gitignore`

- [ ] **Step 1: Aus dem Index nehmen, Dateien bleiben lokal**

```bash
git rm -r --cached -q Speer Backup
git rm -q unternehmenGeocodiert.qmd
mkdir -p docs/archiv
git mv eigenschaften_Karte.md docs/archiv/eigenschaften_Karte.md
ls Speer Backup
```

Erwartet: `ls` zeigt die Dateien weiterhin an.

- [ ] **Step 2: `.gitignore` ergänzen** (am Dateiende anhängen)

```gitignore

# Katalogtexte aus Speer 2003 (OCR). Keine Zustimmung zur Veroeffentlichung;
# lokal fuer die Arbeit am Datensatz, aber nicht im oeffentlichen Repo.
Speer/

# Alte Sicherungskopien -- Git ist die Sicherung.
Backup/

# Zenodo-Datenpaket, von scripts/baue_zenodo_paket.py erzeugt
dist/
```

- [ ] **Step 3: Prüfen**

Run: `git status --short`

Erwartet: `D` für die drei Speer-Dateien, die zwei Backup-Dateien und das
`.qmd`, dazu `R` für `eigenschaften_Karte.md` und `M .gitignore`. Keine
`??`-Zeile für `Speer/` oder `Backup/`.

- [ ] **Step 4: Commit**

```bash
git add .gitignore
git commit -q -m "Speer-Texte und Sicherungskopien aus dem Repo genommen

Die OCR-Texte aus Speer 2003 bleiben lokal, sind aber ohne Zustimmung
nicht zur Veroeffentlichung bestimmt. Backup/ ersetzt Git. Die leere
QGIS-Metadatei entfaellt, das fruehe Konzeptpapier kommt ins Archiv."
```

(Die Löschungen und der Umzug stehen durch `git rm` und `git mv` schon im
Index.)

---

### Task 3: Pläne und Specs archivieren, Privates schwärzen

**Files:**
- Move: `docs/superpowers/plans/*.md` (5, versioniert) → `docs/archiv/plans/`
- Move: `docs/superpowers/specs/*.md` (8, versioniert) → `docs/archiv/specs/`
- Modify: `docs/archiv/plans/2026-07-30-kartenteil-ueberarbeitung.md:16,436`
- Modify: `docs/archiv/specs/2026-08-03-karte-und-navigation-design.md:31`
- Modify: `CLAUDE.md:226,275,336,374`, `js/daten.js:87`, dazu die
  Querverweise innerhalb der archivierten Pläne

- [ ] **Step 1: Verschieben (nur versionierte Dateien)**

```bash
mkdir -p docs/archiv/plans docs/archiv/specs
git ls-files docs/superpowers/plans | xargs -I{} git mv {} docs/archiv/plans/
git ls-files docs/superpowers/specs | xargs -I{} git mv {} docs/archiv/specs/
git ls-files docs/superpowers
```

Erwartet: Die letzte Zeile gibt nichts aus. Die zwei untracked Specs vom 6.8.
liegen weiter in `docs/superpowers/specs/`.

- [ ] **Step 2: Lokalen Pfad schwärzen**

In `docs/archiv/plans/2026-07-30-kartenteil-ueberarbeitung.md` den langen
Pfad, der mit `/home/christos/Dokumente/` beginnt und auf
`…_verkleinert.pdf` endet, an beiden Stellen (Z. 16 und Z. 436) durch
`/pfad/zu/Speer_Zwangsarbeit_Anhang_2003_ocred.pdf` ersetzen:

```bash
sed -i 's#/home/christos/Dokumente/[^"`]*\.pdf#/pfad/zu/Speer_Zwangsarbeit_Anhang_2003_ocred.pdf#g' \
  docs/archiv/plans/2026-07-30-kartenteil-ueberarbeitung.md
grep -c "home/christos/Dokumente" docs/archiv/plans/2026-07-30-kartenteil-ueberarbeitung.md
```

Erwartet: `0`

- [ ] **Step 3: claude.ai-Link entfernen**

Zeile 31 in `docs/archiv/specs/2026-08-03-karte-und-navigation-design.md`
lesen und den Satzteil mit `<https://claude.ai/code/artifact/…>` so umformulieren,
dass der Satz ohne Link stehen bleibt. Danach:

Run: `grep -rn "claude.ai/code/artifact" docs/archiv`
Erwartet: keine Ausgabe

- [ ] **Step 4: Verweise nachziehen**

```bash
sed -i 's#docs/superpowers/specs/#docs/archiv/specs/#g; s#docs/superpowers/plans/#docs/archiv/plans/#g' \
  CLAUDE.md js/daten.js $(ls docs/archiv/plans/*.md | grep -v 2026-09-26)
grep -rn "docs/superpowers" CLAUDE.md js/ scripts/ docs/archiv/plans docs/archiv/specs \
  | grep -v "2026-08-06-about\|2026-09-26-aufraeumen"
```

Erwartet: keine Ausgabe. Die Spec vom 26.9. nennt den alten Ort absichtlich,
und die Specs vom 6.8. liegen wirklich noch dort.

- [ ] **Step 5: Commit**

```bash
git add CLAUDE.md js/daten.js docs/archiv
git commit -q -m "Abgeschlossene Plaene und Specs nach docs/archiv

Die Plaene tragen keine abgehakten Kaestchen, obwohl alles umgesetzt ist,
und fuehrten in die Irre. Ein lokaler Dateipfad und ein privater Link
sind dabei entfernt worden."
```

---

### Task 4: Quellen nach `quellen/`, Bibliographie-Generator ins Archiv

**Files:**
- Move: `mainZwangsarbeit.xlsx`, `unternehmenGeocodiert.geojson`, `geocoding.csv` → `quellen/`
- Move: `vorläufige Auswahlbibliographie-v1`, `scripts/build_bibliographie.py` → `docs/archiv/bibliographie/`
- Modify: `scripts/build_data.py:3-4,18-19`, `scripts/extract_speer_seiten.py:21`, `data/korrekturen.json:2`, `CLAUDE.md`

**Interfaces:**
- Produces: `build_data.XLSX_PATH == <BASE>/quellen/mainZwangsarbeit.xlsx`,
  `build_data.GEO_PATH == <BASE>/quellen/unternehmenGeocodiert.geojson`

- [ ] **Step 1: Verschieben**

```bash
mkdir -p quellen docs/archiv/bibliographie
git mv mainZwangsarbeit.xlsx unternehmenGeocodiert.geojson geocoding.csv quellen/
git mv "vorläufige Auswahlbibliographie-v1" scripts/build_bibliographie.py docs/archiv/bibliographie/
```

- [ ] **Step 2: Build schlägt fehl (Nachweis, dass die Pfade gebraucht werden)**

Run: `python3 scripts/build_data.py`
Erwartet: `FileNotFoundError` für `mainZwangsarbeit.xlsx`

- [ ] **Step 3: Pfade anpassen**

`scripts/build_data.py`, Z. 3–4 (Docstring):

```python
Merge-Skript: Erzeugt data/unternehmen.geojson, data/meta.json und
data/unternehmen.csv aus quellen/mainZwangsarbeit.xlsx +
quellen/unternehmenGeocodiert.geojson.
```

`scripts/build_data.py`, Z. 18–19:

```python
XLSX_PATH = os.path.join(BASE, "quellen", "mainZwangsarbeit.xlsx")
GEO_PATH = os.path.join(BASE, "quellen", "unternehmenGeocodiert.geojson")
```

`scripts/extract_speer_seiten.py`, Z. 21:

```python
XLSX_PATH = os.path.join(BASE, "quellen", "mainZwangsarbeit.xlsx")
```

`data/korrekturen.json`, Z. 2: im Text von `_hinweis` die beiden Dateinamen
durch `quellen/mainZwangsarbeit.xlsx` und `quellen/unternehmenGeocodiert.geojson`
ersetzen (mit `sed` nur in Zeile 2, damit das Format der Datei erhalten bleibt):

```bash
sed -i '2s#damit mainZwangsarbeit.xlsx und unternehmenGeocodiert.geojson#damit quellen/mainZwangsarbeit.xlsx und quellen/unternehmenGeocodiert.geojson#' data/korrekturen.json
python3 -c "import json;json.load(open('data/korrekturen.json'))" && echo gueltig
```

- [ ] **Step 4: Build und Byte-Gleichheit**

Run: `python3 scripts/build_data.py && git status --short data/`
Erwartet: Nur `M data/korrekturen.json` (die Textänderung). `unternehmen.geojson`,
`meta.json` und `unternehmen.csv` erscheinen nicht.

- [ ] **Step 5: `extract_speer_seiten.py` findet die XLSX**

```bash
python3 -c "
import importlib.util,os
s=importlib.util.spec_from_file_location('e','scripts/extract_speer_seiten.py')
m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
assert os.path.exists(m.XLSX_PATH), m.XLSX_PATH; print('ok', m.XLSX_PATH)"
```

Erwartet: `ok …/quellen/mainZwangsarbeit.xlsx`. Falls das Modul beim Import
wegen einer fehlenden PDF-Bibliothek scheitert, stattdessen
`grep -n XLSX_PATH scripts/extract_speer_seiten.py` und die Datei mit `ls`
nachweisen.

- [ ] **Step 6: `CLAUDE.md` anpassen**

- Im Abschnitt „Rebuilding data from source“ steht in der Zeile `# Reads:`
  künftig `quellen/mainZwangsarbeit.xlsx + quellen/unternehmenGeocodiert.geojson`.
- In der Skizze unter „Data Pipeline“ bekommen die beiden linken Kästen das
  Präfix `quellen/`.
- Nach dem ersten Absatz von „Rebuilding data from source“ einfügen:

```markdown
Die Quellen liegen in `quellen/`: die XLSX, das geokodierte GeoJSON und
`geocoding.csv`, die Eingabe der einmaligen Nominatim-Geokodierung. Diese
Geokodierung lief in QGIS und ist nicht als Skript im Repo; ihr Ergebnis gilt
als eingefrorene Quelle, Berichtigungen gehen nach `korrekturen.json`.

`about/bibliographie.html` wird von Hand gepflegt. Der frühere Generator liegt
mit seiner Textvorlage in `docs/archiv/bibliographie/` und ist veraltet — nicht
mehr aufrufen.
```

- [ ] **Step 7: Commit**

```bash
git add quellen docs/archiv/bibliographie scripts/build_data.py scripts/extract_speer_seiten.py data/korrekturen.json CLAUDE.md
git commit -q -m "Quelldateien nach quellen/, Bibliographie-Generator ins Archiv

Die Wurzel enthaelt nun nur noch die Webseiten. about/bibliographie.html
wird seit August von Hand gepflegt; der Generator haette sie mit einem
veralteten Stand ueberschrieben."
```

---

### Task 5: Toten Code entfernen, Lizenztexte ergänzen

**Files:**
- Modify: `js/daten.js:165-178` (Kommentar und `hoechststand()`), `js/startseite.js:75-76`
- Modify: `style.css` (`.popup-nr`, `.popup-records`, `.popup-record`)
- Delete: `vendor/leaflet-1.9.4/images/marker-icon-2x.png`, `marker-shadow.png`
- Create: `vendor/leaflet-1.9.4/LICENSE`, `vendor/chart.js-4.4.0/LICENSE.md`
- Modify: `vendor/README.md`, `CLAUDE.md:199-205`

- [ ] **Step 1: Nachweis, dass nichts aufruft**

Run: `grep -rn "hoechststand(\|popup-nr\|popup-records\|popup-record\b\|marker-icon-2x\|marker-shadow" --include=*.js --include=*.html --include=*.css . | grep -v "^./vendor/leaflet-1.9.4/leaflet.js"`

Erwartet: nur die Definition in `daten.js`, der Kommentar in `startseite.js:76`
und die CSS-Regeln selbst. Findet sich ein Aufrufer, **abbrechen und melden**.

- [ ] **Step 2: `hoechststand()` entfernen**

In `js/daten.js` den Kommentarblock, der mit `/* Nur der Hoechstwert, fuer
die Kartenvorschau` beginnt, samt der folgenden Funktion `hoechststand(company)`
löschen. `hoechststandMitZeitpunkt()` und ihr Kommentar bleiben.

In `js/startseite.js`, Z. 75–76 `nach\n   hoechststand()` durch
`nach dem\n   Hoechststand` ersetzen, sodass der Kommentar weiter stimmt.

- [ ] **Step 3: CSS-Regeln entfernen**

In `style.css` die drei Regeln `.popup-nr { … }`, `.popup-records { … }` und
`.popup-record { … }` vollständig löschen. `.popup-mehr`, `.popup-name`,
`.popup-meta` und `.popup-current-count` bleiben.

- [ ] **Step 4: Leaflet-Bilder und Lizenztexte**

```bash
git rm -q vendor/leaflet-1.9.4/images/marker-icon-2x.png vendor/leaflet-1.9.4/images/marker-shadow.png
curl -fsSL https://raw.githubusercontent.com/Leaflet/Leaflet/v1.9.4/LICENSE -o vendor/leaflet-1.9.4/LICENSE
curl -fsSL https://raw.githubusercontent.com/chartjs/Chart.js/v4.4.0/LICENSE.md -o vendor/chart.js-4.4.0/LICENSE.md
head -3 vendor/leaflet-1.9.4/LICENSE vendor/chart.js-4.4.0/LICENSE.md
```

Erwartet: Die Leaflet-Lizenz beginnt mit „BSD 2-Clause License“, die von
Chart.js mit „The MIT License (MIT)“.

In `vendor/README.md` bei beiden Bibliotheken die Zeile `- Lizenz: …` um
`, Text in LICENSE` beziehungsweise `, Text in LICENSE.md` ergänzen.

- [ ] **Step 5: `CLAUDE.md`**

Im Abschnitt `js/daten.js` den Punkt `hoechststand(company)` /
`hoechststandMitZeitpunkt(company)` auf `hoechststandMitZeitpunkt(company)`
umstellen und den Satz „`hoechststand()` hat seit dem 3.8.2026 keinen Aufrufer
mehr: die Übersichtskarte zeichnet alle Punkte gleich groß“ streichen.

- [ ] **Step 6: Im Browser prüfen**

```bash
T=$(mktemp -d)
git ls-files -z | xargs -0 cp --parents -t "$T"   # kopiert den Arbeitsstand der versionierten Dateien
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$T" &
```

Mit Playwright `http://127.0.0.1:8765/index.html`, `/map.html?nr=54` und
`/about/statistiken.html` öffnen. Bei `map.html` einen Punkt anklicken, damit
das Popup erscheint. Erwartet: keine Fehlermeldungen in der Konsole, die
Startseite zeigt das Karussell, das Popup hat Name und Zahl. Danach den Server
beenden: `kill %1`.

- [ ] **Step 7: Commit**

```bash
git add js/daten.js js/startseite.js style.css vendor CLAUDE.md
git commit -q -m "Toten Code entfernt, Lizenztexte der Bibliotheken ergaenzt"
```

---

### Task 6: Veraltete Doku berichtigen

**Files:**
- Regenerate: `docs/verortung-pruefliste.md`
- Modify: `CLAUDE.md`, `scripts/normdaten_kandidaten.py:6-7`, `docs/normdaten/weiterarbeit.md:36,40`

- [ ] **Step 1: Prüfliste neu erzeugen**

Run: `python3 scripts/pruefe_verortung.py --neu`
(Der OSM-Abzug in `data/.cache/` fehlt lokal; `--neu` holt ihn von Overpass.)

Erwartet: `docs/verortung-pruefliste.md` nennt 166 unsichere Standorte (145
straßengenau, 2 ungefähr, 19 ohne). Weicht die Zahl ab, ist `meta.json`
maßgeblich: `python3 -c "import json;print(json.load(open('data/meta.json'))['stats']['verortung'])"`.
Scheitert Overpass, den Schritt überspringen und im Abschlussbericht melden.

- [ ] **Step 2: Zahlen in `CLAUDE.md`**

Jede Zahl vor dem Eintragen aus den Daten nachrechnen:

```bash
python3 - <<'EOF'
import json,collections
g=json.load(open('data/unternehmen.geojson'));P=[f['properties'] for f in g['features']]
erste={p['nr']:p for p in P if p['standortNr']==min(P2['standortNr'] for P2 in P if P2['nr']==p['nr'])}
print('verortung',collections.Counter(p['verortung'] for p in P))
print('hinweise',sum(1 for p in P if p['verortungHinweis']))
und=[(n,r) for n,p in erste.items() for r in p['records'] if not r.get('datumVon')]
print('undatiert',len(und),len({n for n,_ in und}),sum(r.get('gesamt') or 0 for _,r in und))
print('ohne Angabe',sum(1 for p in erste.values() if p['industriezweig'] in ('xxx','unbekannt')))
print('ohne records',sum(1 for p in erste.values() if not p['records']))
print('ohne Zahl',sum(1 for p in erste.values() if not any(r.get('gesamt') for r in p['records'])))
print('csv zeilen',sum(1 for _ in open('data/unternehmen.csv',encoding='utf-8-sig')))
EOF
```

Erwartet (Stand 26.9.): Verortung 279/145/2/19, Hinweise 36, undatiert 42/29/497,
ohne Angabe 39, CSV 1772 Zeilen einschließlich Kopfzeile.

In `CLAUDE.md` ersetzen:
- Tabelle „Data: `data/unternehmen.geojson`“, Zeile `verortung`:
  `hausgenau` (279) / `strassengenau` (145) / `ungefaehr` (2) / `ohne` (19)
- Zeile `verortungHinweis`: „Derzeit 36 Einträge“
- Absatz zu `data/unternehmen.csv`: „derzeit 1772 Zeilen einschließlich Kopfzeile“
- „Zählungen ohne Datum“: „42 Zählungen bei 29 Betrieben … zusammen 497 Menschen“
- Industriezweig-Filter: „(39 Betriebe)“
- Zwangsarbeiter-Block: Den Satz „23 Betriebe stehen bei Speer, ohne dass eine
  Zahl überliefert wäre“ durch die nachgerechneten Werte ersetzen: „N Betriebe
  stehen bei Speer ganz ohne Zählung, bei M weiteren nennt die Zählung keine
  Zahl“. Dabei ist N = „ohne records“ und M = „ohne Zahl“ − N.

- [ ] **Step 3: Skripte in `CLAUDE.md` nachtragen**

Im Abschnitt „Normdaten“ vor `normdaten_bestand.py` einfügen:

```bash
python3 scripts/normdaten_kandidaten.py  # Vorstufe: Stichprobe, machbarkeit-unternehmen/-begriffe.md
```

Nach dem Absatz „**Die Beziehungsart ist nicht kosmetisch.**“ einen Satz
anhängen: „In `urteile.json` steht dafür auch `nachfolger`;
`normdaten_uebernehmen.py` bildet es auf `gehoertZu` ab.“

- [ ] **Step 4: Docstring und Weiterarbeit**

`scripts/normdaten_kandidaten.py`, Z. 6–7: Den Satz, dass Entscheidungen
„nach data/normdaten.json“ kommen, ersetzen durch: „Die Entscheidungen stehen
in docs/normdaten/urteile.json; normdaten_uebernehmen.py macht daraus
data/normdaten.json.“

`docs/normdaten/weiterarbeit.md`, Z. 36 und 40: „sieben Skripte“ → „acht
Skripte“. Den Kontext vorher lesen: Wenn dort eine Liste folgt, dort
`normdaten_kandidaten.py` als Vorstufe ergänzen.

- [ ] **Step 5: Commit**

```bash
git add docs/verortung-pruefliste.md CLAUDE.md scripts/normdaten_kandidaten.py docs/normdaten/weiterarbeit.md
git commit -q -m "Zahlen und Skriptlisten in der Doku auf den heutigen Stand"
```

---

### Task 7: `scripts/pruefe_daten.py`

**Files:**
- Create: `scripts/pruefe_daten.py`
- Test: `scripts/test_pruefe_daten.py`

**Interfaces:**
- Produces:
  - `pruefe(geojson: dict, meta: dict, normdaten: dict | None, beispiele: dict | None) -> list[str]`
    liefert die Verstöße als Klartext; eine leere Liste bedeutet „stimmig“.
  - `aenderungsbericht(alt: dict | None, neu: dict) -> list[str]`, wobei `alt`
    und `neu` jeweils `meta["stats"]` sind.
  - `main(argv: list[str] | None = None) -> int` liest `data/`, gibt 0 oder 1
    zurück.

- [ ] **Step 1: Tests schreiben**

`scripts/test_pruefe_daten.py`:

```python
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
```

- [ ] **Step 2: Tests laufen und scheitern**

Run: `python3 -m unittest discover -s scripts -p 'test_*.py'`
Erwartet: `ModuleNotFoundError: No module named 'pruefe_daten'`

- [ ] **Step 3: Implementierung**

`scripts/pruefe_daten.py`:

```python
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
```

- [ ] **Step 4: Tests laufen und bestehen**

Run: `python3 -m unittest discover -s scripts -p 'test_*.py' -v`
Erwartet: alle Tests `ok`

- [ ] **Step 5: Gegen den echten Bestand**

Run: `python3 scripts/pruefe_daten.py; echo "Exit $?"`
Erwartet: `stimmig`, `(keine Änderung)`, `Exit 0`. Meldet es einen Verstoß,
**nicht** die Regel aufweichen, sondern abbrechen und den Fall melden.

- [ ] **Step 6: Commit**

```bash
git add scripts/pruefe_daten.py scripts/test_pruefe_daten.py
git commit -q -m "Pruefung der erzeugten Daten auf innere Stimmigkeit

Regeln statt fester Eckzahlen, dazu ein Aenderungsbericht gegen den
letzten Commit. Fuenf Meldungen mit m + w > gesamt stehen so im Druck
und sind als bekannte Ausnahmen benannt."
```

---

### Task 8: Wächter in `build_data.py`, `requirements.txt`

**Files:**
- Modify: `scripts/build_data.py` (Import, Helfer `warne`, zehn Warnstellen, `main`)
- Create: `requirements.txt`
- Test: `scripts/test_build_waechter.py`
- Modify: `CLAUDE.md`

**Interfaces:**
- Consumes: `pruefe_daten.pruefe(...)` und `pruefe_daten.berichte(verstoesse, stats) -> int` aus Task 7
- Produces: `build_data.main(argv: list[str] | None = None) -> int`,
  `build_data.WAECHTER: list[str]`

- [ ] **Step 1: Tests schreiben**

`scripts/test_build_waechter.py`:

```python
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

    def test_normaler_lauf_byte_identisch(self):
        self.assertEqual(bd.main([]), 0)
        for name in ("unternehmen.geojson", "meta.json", "unternehmen.csv"):
            self.assertTrue(filecmp.cmp(os.path.join(self.tmp, name),
                                        os.path.join(DATA, name), shallow=False), name)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Tests scheitern**

Run: `python3 -m unittest scripts/test_build_waechter.py -v`
Erwartet: `AttributeError: module 'build_data' has no attribute 'WAECHTER'`

- [ ] **Step 3: Warnstellen umstellen**

```bash
sed -i '/Standorte, die Korrektur/!s/print(f"  WARNUNG: /warne(f"/' scripts/build_data.py
grep -n 'WARNUNG\|warne(' scripts/build_data.py
```

Erwartet: zehn Zeilen mit `warne(f"` und genau eine mit `print(f"  WARNUNG:`,
nämlich den Hinweis auf eine Korrektur ohne `standortNr`.

- [ ] **Step 4: Helfer und Importe**

In `scripts/build_data.py` nach `import csv`, `import json`, `import os`,
`import re` die Zeilen `import argparse` und `import sys` in alphabetischer
Ordnung ergänzen. Nach `import openpyxl` einfügen:

```python

import pruefe_daten
```

Nach dem Pfadblock (hinter `RUESTUNG_PATH = …`) einfügen:

```python

# Treffer des Waechters: Korrekturen, deren "alt" nicht mehr passt, und
# Katalogeintraege, die sich nicht sauber trennen lassen. main() schreibt
# nur, wenn die Liste leer bleibt -- oder mit --trotzdem.
WAECHTER = []


def warne(text):
    print(f"  WARNUNG: {text}")
    WAECHTER.append(text)
```

- [ ] **Step 5: `main` umbauen**

Signatur und Anfang:

```python
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--trotzdem", action="store_true",
                        help="auch bei Treffern des Waechters schreiben")
    args = parser.parse_args(argv)
    WAECHTER.clear()
```

Direkt **vor** `os.makedirs(os.path.dirname(OUT_GEOJSON), exist_ok=True)`
einfügen:

```python
    if WAECHTER and not args.trotzdem:
        print(f"\nABBRUCH: {len(WAECHTER)} Treffer des Wächters, nichts geschrieben:")
        for t in WAECHTER:
            print(f"  - {t}")
        print("Die Korrekturen in data/korrekturen.json pruefen; "
              "mit --trotzdem wird dennoch gebaut.")
        return 1

    normdaten = beispiele = None
    for name in ("normdaten.json", "beispiele.json"):
        pfad = os.path.join(BASE, "data", name)
        if os.path.exists(pfad):
            with open(pfad, encoding="utf-8") as f:
                if name == "normdaten.json":
                    normdaten = json.load(f)
                else:
                    beispiele = json.load(f)
    verstoesse = pruefe_daten.pruefe(merged, meta, normdaten, beispiele)
    if verstoesse and not args.trotzdem:
        pruefe_daten.berichte(verstoesse, meta["stats"])
        print("\nABBRUCH: Daten nicht stimmig, nichts geschrieben.")
        return 1
```

Am Ende von `main` nach den Größenangaben:

```python
    print()
    pruefe_daten.berichte(verstoesse, meta["stats"])
    return 0
```

Und den Aufruf am Dateiende:

```python
if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 6: Tests bestehen**

Run: `python3 -m unittest discover -s scripts -p 'test_*.py' -v`
Erwartet: alle Tests `ok`, darunter die drei Wächtertests.

- [ ] **Step 7: Echter Lauf**

Run: `python3 scripts/build_data.py; echo "Exit $?"; git status --short data/`
Erwartet: `stimmig`, `(keine Änderung)`, `Exit 0`, keine Zeile von `git status`.

- [ ] **Step 8: `requirements.txt` und Doku**

`requirements.txt`:

```text
# Fuer scripts/build_data.py und scripts/extract_speer_seiten.py; alle
# anderen Skripte kommen mit der Standardbibliothek aus. Python >= 3.10.
openpyxl==3.1.5
```

`CLAUDE.md`, Abschnitt „Rebuilding data from source“: Den Satz
„Requires `openpyxl`.“ ersetzen durch:

```markdown
Requires Python 3.10+ and `openpyxl` (`pip install -r requirements.txt`).

Der Build bricht ab, ohne etwas zu schreiben, wenn eine Korrektur nicht mehr
passt (Wächter) oder die Daten nicht stimmig sind (`scripts/pruefe_daten.py`:
doppelte Standorte, Verortung ohne Geometrie, Koordinaten außerhalb
Wuppertals, ungültige Daten, `m + w > gesamt`, unbekannte Nummern in
`normdaten.json`/`beispiele.json`, `meta.json` passt nicht zum GeoJSON).
`--trotzdem` baut dennoch. Am Ende steht ein Änderungsbericht gegen den
letzten Commit. Fünf Meldungen mit `m + w > gesamt` stehen so im Druck und
sind in `BEKANNTE_DRUCKFEHLER_MW` benannt.

Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'`
```

- [ ] **Step 9: Commit**

```bash
git add scripts/build_data.py scripts/test_build_waechter.py requirements.txt CLAUDE.md
git commit -q -m "Build bricht bei Waechtertreffern und unstimmigen Daten ab

Bisher standen die Warnungen nur in der Konsolenausgabe. Jetzt wird
nichts geschrieben, der alte Stand bleibt unangetastet; --trotzdem
baut wie zuvor."
```

---

### Task 9: Abschlussprüfung

- [ ] **Step 1: Nichts Privates im Index oder in den neuen Commits**

```bash
# dff623b ist der Commit mit der Spec, der letzte vor diesem Plan
git status --short
git log --name-only --format= dff623b..HEAD | sort -u
git log -p dff623b..HEAD -- . ':!docs/archiv/plans/2026-09-26-aufraeumen-und-pruefungen.md' \
  | grep "home/christos/Dokumente\|claude.ai/code/artifact\|persönliche Dokumentation"
```

Erwartet: `git status` zeigt nur die zwei Specs vom 6.8. als `??`. Die
Dateiliste enthält nichts aus dem Arbeitsdateien-Ordner. Die `grep`-Ausgabe
enthält nur Zeilen, die mit `-` beginnen (Entfernungen aus Task 3). Die
`Claude-Session`-Zeilen der Commit-Nachrichten sind gewollt und werden vom
Muster nicht erfasst.

- [ ] **Step 2: Volle Testreihe und Build**

Run: `python3 -m unittest discover -s scripts -p 'test_*.py' && python3 scripts/build_data.py && git status --short data/`
Erwartet: alles grün, `data/` unverändert.

- [ ] **Step 3: Wurzelverzeichnis**

Run: `git ls-files | grep -v / ; ls`
Erwartet in `git ls-files`: `.gitignore`, `CLAUDE.md`, `README.md`,
`about.html`, `impressum.html`, `index.html`, `map.html`, `requirements.txt`,
`style.css`.

- [ ] **Step 4: Browser-Stichprobe** wie in Task 5, Step 6, diesmal mit dem
fertigen Stand (`git ls-files`-Baum ohne zusätzliches Kopieren). Danach den
Server beenden.

- [ ] **Step 5: Bericht an Christos**

Welche Commits entstanden sind, was bei Overpass oder anderswo übersprungen
wurde, und dass **nicht gepusht** wurde.

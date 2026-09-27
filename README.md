# Zwangsarbeit in Wuppertaler Unternehmen 1939–1945

Eine interaktive Karte der Wuppertaler Unternehmen, die im Zweiten Weltkrieg
Zwangsarbeiterinnen und Zwangsarbeiter beschäftigten, und der Datensatz dahinter.

**Zur Karte: <https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/>**

<!-- DOI-Badge folgt nach der Veröffentlichung auf Zenodo -->

> **English abstract.** This project maps 431 companies in Wuppertal (Germany)
> that employed forced labourers during the Second World War. The data derive
> from the catalogue in Florian Speer's local study (2003), which was digitised,
> structured into 1,734 individual reports (1,291 of them with a
> headcount) and geocoded. The website
> shows the counts over time on an interactive map; the dataset is published
> separately for reuse.

![Die Karte am 30. Juni 1944: farbige Kreise für die Unternehmen, ihre Größe nach der Zahl der Zwangsarbeiter, links die Legende, unten der Zeitregler, rechts die Liste der Unternehmen](docs/bilder/karte-uebersicht.jpg)

## Worum es geht

Florian Speer hat für seine Lokalstudie *Ausländer im „Arbeitseinsatz“ in
Wuppertal* (2003) die Bestände mehrerer Archive ausgewertet, vor allem die
Meldungen der Unternehmen an die Industrie- und Handelskammer Wuppertal, die
heute im Rheinisch-Westfälischen Wirtschaftsarchiv in Köln liegen. Der Katalog
im Anhang des Buches verzeichnet Betrieb für Betrieb, an welchem Stichtag wie
viele Menschen welcher Herkunft oder welchen Status dort arbeiten mussten.

Dieses Projekt hat den Katalog für die Unternehmen der Privatwirtschaft
erschlossen:

- **431 Unternehmen** an **445 Standorten**, davon 412 Unternehmen auf der Karte
  verortet
- **47 Stichtage** zwischen Januar 1940 und Februar 1945
- **242 Unternehmen** mit mindestens einer Zahlenangabe; bei den übrigen nennt
  der Katalog nur die Art der Zwangsarbeit oder gar keine Meldung
- **1.734 Meldungen**, davon 1.291 mit Zahlenangabe
- **34 Bezeichnungen** für die gemeldeten Gruppen, so wie die Quelle sie führt,
  von „Ostarbeiter“ über „Westarbeiter“ bis „italienische Militärinternierte“;
  darunter auch dienstverpflichtete Deutsche

Auf der Karte lässt sich jeder Stichtag einzeln aufrufen. Zwei Lesarten stehen
zur Wahl: **Stichtag** zeigt nur, was an genau diesem Tag gemeldet wurde;
**Fortgeschrieben** lässt jede Meldung gelten, bis dieselbe Gruppe im selben
Betrieb neu gemeldet wird.

![Ein geöffneter Eintrag: C. Blumhardt in Vohwinkel mit 18 Zählungen zwischen 1942 und 1944, der Seitenangabe bei Speer und Verweisen auf Wikidata und Wikipedia](docs/bilder/eintrag.jpg)

## Die Daten

| Datei | Inhalt |
|---|---|
| [`data/unternehmen.csv`](data/unternehmen.csv) | Tabelle zur Auswertung: eine Zeile je Standort und Zählung, Semikolon-getrennt, UTF-8 |
| [`data/unternehmen.geojson`](data/unternehmen.geojson) | dieselben Daten für Karten: ein Punkt je Standort, die Zählungen darin verschachtelt |
| [`data/normdaten.json`](data/normdaten.json) | geprüfte Verweise auf GND, Wikidata, Wikipedia und das Pressearchiv PM20 |
| [`data/korrekturen.json`](data/korrekturen.json) | jede Berichtigung an den Quelldaten, einzeln begründet |

> **Achtung beim Summieren.** Speer weist die Zählungen je Unternehmen aus,
> nicht je Standort. Bei den elf Unternehmen mit mehreren Adressen stehen sie
> in der CSV deshalb nur beim ersten Standort. Wer über die GeoJSON-Punkte
> summiert, zählt sie mehrfach.

Ein zitierfähiger Datensatz mit DOI erscheint auf Zenodo. Er enthält alle
Dateien der Tabelle oben, aber nicht die wörtlichen Katalogtexte aus Speer
(2003), für die keine offene Lizenz vorliegt.
<!-- Link und DOI nach der Veröffentlichung ergänzen -->

## Von der Druckseite zur Karte

```
  Speer 2003, Katalog S. 509–566 (gedruckt)
        │
        │  Scan, Texterkennung, Umwandlungsskript,    ┐  vorgelagert,
        │  Prüfung und Korrektur von Hand              ┘  nicht im Repository
        ▼
  quellen/mainZwangsarbeit.xlsx          quellen/unternehmenGeocodiert.geojson
  (eine Zeile je Zählung)                (Koordinaten über Nominatim, einmalig)
        │                                          │
        └────────────────┬─────────────────────────┘
                         │
                         │  ◄── data/korrekturen.json
                         ▼
               scripts/build_data.py
                         │  prüft die Daten, bevor es schreibt
                         │  (scripts/pruefe_daten.py)
          ┌──────────────┼───────────────────┐
          ▼              ▼                   ▼
  unternehmen.geojson  meta.json      unternehmen.csv
          │
          ▼
  Website: Karte, Statistiken
```

1. **Erschließen.** Die Katalogseiten wurden gescannt und per Texterkennung in
   Text überführt. Ein mithilfe des Sprachmodells Claude geschriebenes Skript
   zerlegte die Einträge in einzelne Zählungen; das Ergebnis wurde von Hand
   geprüft und korrigiert.
2. **Verorten.** Speer nennt zu den historischen Adressen meist die heutigen.
   Sie wurden einmalig über Nominatim (OpenStreetMap) geokodiert.
3. **Berichtigen.** Fehler werden nicht in den Quellen selbst behoben, sondern
   in `korrekturen.json` festgehalten, jeweils mit dem alten Wert und einer
   Begründung. So bleibt jede Änderung nachvollziehbar.
4. **Bauen.** `scripts/build_data.py` führt Tabelle, Koordinaten und
   Korrekturen zusammen. Passt eine Korrektur nicht mehr zu den Quellen oder
   sind die Daten in sich widersprüchlich, bricht es ab, ohne etwas zu
   schreiben.
5. **Zeigen.** Die Website ist statisch: HTML, CSS und JavaScript mit Leaflet
   und Chart.js, ohne Server und ohne Datenbank.

## Grenzen der Daten

- **Die Karte zeigt einen Ausschnitt, kein vollständiges Bild.** Sie gibt
  wieder, was die Unternehmen gemeldet und was sich erhalten hat.
- **Zählungen ohne Datum.** 42 Zählungen bei 29 Betrieben, zusammen 497
  Menschen, sind ohne Stichtag überliefert. Sie erscheinen in keiner Ansicht
  des Zeitreglers, stehen aber im Eintrag des jeweiligen Betriebs.
- **Verortung.** 279 Standorte sind hausgenau verortet, 145 nur auf die
  Straße, 2 ungefähr; 19 Standorte ließen sich nicht verorten. Unsichere
  Punkte sind auf der Karte gestrichelt umrandet.
- **Die Bezeichnungen stammen aus der Quelle.** Begriffe wie „Ostarbeiter“
  sind Kategorien der NS-Verwaltung und werden als solche wiedergegeben.

## Normdaten

70 Unternehmen tragen Verweise auf die Gemeinsame Normdatei (GND), Wikidata,
Wikipedia oder das Pressearchiv PM20. Jeder Verweis wurde von Hand geprüft.
Ein fehlender Verweis bedeutet nicht, dass es den Betrieb nicht gab, sondern
nur, dass keines der Verzeichnisse ihn führt.

## Aufbau des Repositorys

```
index.html, map.html, about.html, impressum.html   Website
about/                 Bibliographie, Statistiken
js/, style.css         Programmlogik und Gestaltung
data/                  erzeugte Daten (siehe oben)
quellen/               Ausgangsdaten: Tabelle und Geokodierung
scripts/               Aufbereitung, Prüfung, Normdatenabgleich
docs/                  Arbeitsdokumentation und Archiv
vendor/                Leaflet und Chart.js
```

Die technische Dokumentation für die Weiterarbeit steht in
[`CLAUDE.md`](CLAUDE.md).

## Zitieren, Lizenz, Kontakt

**Zitieren:** Rodouniklis, Christos: Zwangsarbeit in Wuppertaler Unternehmen
1939–1945. Georeferenzierter Datensatz nach Speer (2003). <!-- Version, Jahr und DOI nach der Veröffentlichung ergänzen -->

**Lizenz:** Der Code steht unter der MIT-Lizenz, die eigenen Daten und ihre
Erschließung unter CC BY 4.0. Ausgenommen sind die wörtlich wiedergegebenen
Texte aus Speer 2003 (Feld `speerText`, `data/ruestungsgueter.csv`); die Rechte
daran liegen beim Autor bzw. Verlag. Näheres in `LICENSE` und
`LICENSE-DATEN.md`.
<!-- beide Dateien entstehen in Teilprojekt 4 -->

**Quelle:** Speer, Florian: Ausländer im „Arbeitseinsatz“ in Wuppertal.
Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im Zweiten Weltkrieg,
Wuppertal 2003.

**Kontakt:** Christos Rodouniklis, Master-Student, Bergische Universität Wuppertal, siehe
[Impressum](https://rodouc6.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/impressum.html).

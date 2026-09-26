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
Zustimmung zur Veröffentlichung unter einer offenen Lizenz vor. Ebenfalls
nicht enthalten sind Anmerkungen zu einzelnen Meldungen, die teils aus dem
Katalog zitieren und teils Namen einzelner Menschen nennen.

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

# Vorlage für die Zenodo-Eingabemaske (Version $version)

Diese Datei wird **nicht** hochgeladen. Sie hält fest, was in welches Feld gehört.

## Ablauf

1. Auf zenodo.org „New upload“ wählen. Das ist ein Entwurf und lässt sich
   bis zur Veröffentlichung löschen.
2. Unter „Digital Object Identifier“ die Frage „Do you already have a DOI?“ mit
   **Nein** beantworten und **„Get a DOI now!“** wählen. Die reservierte DOI
   notieren.
3. Das Paket mit dieser DOI neu bauen, damit sie in `README.md` steht:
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
  - *Is supplement to* — URL — https://rodouniklis.github.io/wuppertal-kartenprojekt-zwangsarbeit-unternehmen/
  - *Is supplement to* — URL — https://github.com/rodouniklis/wuppertal-kartenprojekt-zwangsarbeit-unternehmen
- **References:** Speer, Florian: Ausländer im „Arbeitseinsatz“ in Wuppertal. Zivile Arbeitskräfte, Zwangsarbeiter und Kriegsgefangene im Zweiten Weltkrieg, Wuppertal 2003.

## Description

Der Datensatz verzeichnet 431 Wuppertaler Unternehmen an 445 Standorten, die
Speer (2003) als Arbeitsstellen von Zwangsarbeiterinnen und Zwangsarbeitern im
Zweiten Weltkrieg aufführt: 1.734
Meldungen zu 47 Stichtagen zwischen Januar 1940 und Februar 1945, davon 1.291 mit
Zahlenangabe, dazu Koordinaten mit ausgewiesener Genauigkeit und geprüfte
Verweise auf GND, Wikidata, Wikipedia und das Pressearchiv PM20. Grundlage ist
der Katalog bei Speer (2003), der aus der gedruckten Fassung erschlossen und
strukturiert wurde. Die Katalogtexte selbst sind nicht enthalten. Die Datei
README.md beschreibt Aufbau, Spalten und Grenzen des Datensatzes.

*English:* This dataset lists 431 companies in Wuppertal (Germany) at 445
locations that Speer (2003) records as workplaces of forced labourers during
the Second World War: 1,734
reports on 47 reporting dates between January 1940 and February 1945, 1,291 of
them with a headcount, together with geocoordinates of stated precision and
verified links to authority files. It is derived from the catalogue in Speer
(2003); the catalogue texts themselves are not included.

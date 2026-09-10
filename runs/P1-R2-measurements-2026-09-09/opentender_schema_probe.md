# OpenTender.eu Bulk-Export DE — Schema-Sonde (Daten-Sonde, 2026-09-10)

Status: **BLOCKIERT vor Download** — kein Verdict zur Matching-Machbarkeit moeglich.
Branch `revision/paper1-minor-r2`, kein Commit, keine getrackte Datei geaendert.

## 1. Zugriff (Schritt 1) — STOPP-Bedingung eingetreten

| Anfrage | Ergebnis |
|---|---|
| `curl -sI https://opentender.eu/de/download` (Chrome-UA) | `HTTP 403`, Header `Cf-Mitigated: challenge`, `Server: cloudflare` |
| `curl -sI` auf `/data/downloads/data-de.json.tar.gz`, `/data/downloads/data-de.csv.tar.gz`, `/data/downloads/`, `/api/tender/downloads`, `/de/download.json` | alle `403` + `Cf-Mitigated: challenge` |
| Browser-Pane `https://opentender.eu/de/download` | Redirect auf `https://opentender.eu`, Seite "Nur einen Moment… Sicherheitsueberpruefung wird durchgefuehrt", nach 6 s Wartezeit erscheint eine **interaktive Cloudflare-Turnstile-Checkbox** ("Bestaetigen Sie, dass Sie ein Mensch sind") |

Die gesamte Domain (Seite, Direkt-Downloads, API) steht hinter einer interaktiven Bot-Detection.
Eine CAPTCHA-/Turnstile-Challenge darf von der Sonde nicht geloest werden (harte Regel), und die
Aufgabenstellung sieht bei Login-Wand/HTTP-Fehler STOPP ohne Alternativquellen vor.

Folgen fuer die Auftragspunkte:

- Dateigroesse per HEAD: **nicht ermittelbar** (403 vor Content-Length).
- Download / SHA-256: **nicht durchgefuehrt**. `data/raw/opentender/` ist angelegt und leer.
- Lizenz/Attribution von der Seite: **nicht verifiziert**. Projektstand (CLAUDE.md, Unterschwellen-Recherche
  2026-02-27): CC BY-NC-SA 4.0, Attribution "OpenTender.eu / DIGIWHIST (Government Transparency Institute)".
  Muss beim manuellen Download von der Seite bestaetigt werden. [UNSICHER — nicht heute gelesen]
- Schritte 2 und 3 (Schema-Zaehlung, Probematching): **nicht ausgefuehrt**, Skript steht bereit.

## 2. Was vorbereitet ist

### Hilfsskript

`scripts/analysis/probe_opentender_schema.py` (neu, ungetrackt; ruff + black gruen, py_compile ok).
Streaming (gzip + zeilenweises `json.loads`, kein Volllade), argparse:

```
python scripts/analysis/probe_opentender_schema.py \
  --path data/raw/opentender/<datei>.ndjson.gz \
  --limit 200000 \
  --ted-parquet data/processed/ted_cpv45_de_2018_2023_clean.parquet \
  --out runs/P1-R2-measurements-2026-09-09/opentender_probe_summary.json
```

Liefert: Top-Level-Keys, vollstaendige Pfadstruktur der ersten 3 Records, Records gesamt, Records mit
Indikator-Feld (Pfad-Regex `indicator|integrity|cri|score`) + `indicators[].type`-Haeufigkeiten,
Records mit TED-Referenz (OJS-Muster `YYYY/S NNN-NNNNNN`, `ted.`-URLs, "TED" in `source`-Feldern; je Pfad
5 Beispiele), Jahresverteilung (`publicationDate`/`awardDecisionDate`, Summe 2018–2023), CPV-45-Anzahl
(alle Pfade mit `cpv`), `lots[]`/`bids[]`-Vorkommen, Probematching der ersten 20 OJS-Referenzen.

Smoke-Test auf synthetischem 3-Record-gz: alle Zaehler korrekt, Probematching 2/2 gegen das echte Parquet.
Annahme: Export ist NDJSON (eine Zeile = ein Tender). Ein JSON-Array in einer Zeile oder ein tar.gz
mit Einzeldateien wuerde das Skript mit klarer Fehlermeldung abbrechen (kein `ijson` installiert);
dann Format melden und Reader anpassen (~0,5 h).

### TED-Seite (Schritt 3, bereits geprueft)

`data/processed/ted_cpv45_de_2018_2023_clean.parquet` (115.494 Records): Notice-Spalten sind
`ID_NOTICE_CAN` (int64) und `TED_NOTICE_URL`; weitere IDs `ID_TYPE`, `ID_LOT`, `ID_AWARD`, `ID_LOT_AWARDED`
sind keine Notice-Schluessel.

Format-Transformation (verifiziert an echten Werten):

| OJS-Referenz (OpenTender-typisch) | TED_NOTICE_URL | ID_NOTICE_CAN |
|---|---|---|
| `2019/S 001-000081` | `...TED:NOTICE:81-2019:...` | `201981` |
| `2020/S 010-000050` | `...TED:NOTICE:50-2020:...` | `202050` |

Regel: `int(f"{Jahr}{int(Laufnummer)}")` — Jahr + Laufnummer **ohne** fuehrende Nullen. Die
OJS-Ausgabenummer (`NNN`) wird nicht benoetigt. Implementiert in `ojs_to_notice_id()`.

## 3. Ausstehende Kernzahlen

Records gesamt / 2018–2023 / CPV 45 / Anteil mit Indikatoren / Anteil mit TED-Referenz /
Indikator-Typen / Probematching x/20: **alle offen** (Datei nicht verfuegbar).

## 4. Verdict

**NICHT ENTSCHEIDBAR (BLOCKIERT)** — Zugriff auf opentender.eu ist heute nur nach manueller
Turnstile-Bestaetigung moeglich. Kein Befund zum Schema, daher weder MACHBAR noch NICHT MACHBAR belegbar.

Bedingte Einschaetzung, falls die Datei vorliegt: Matching ueber OJS-Referenz ist technisch trivial
(Transformation oben), sofern OpenTender die Referenz pro Publikation fuehrt. Das Risiko liegt nicht
im Join, sondern darin, ob der Export (a) Indikatoren pro Tender enthaelt und (b) welche
Aggregationsebene (Tender vs. Lot) gegen unsere CAN-Ebene steht. Beides ist genau das, was die
Sonde messen sollte.

Restaufwand (bedingt, ab vorliegender Datei):
- Sonde ausfuehren + Bericht ergaenzen: ~1 h (Streaming 200k Records; volle Datei je nach Groesse).
- Matching TED↔OpenTender inkl. Lot/Tender-Aufloesung und Coverage-Pruefung: 3–5 h.
- 4-Komponenten-Vergleich (Single Bidder, Fristen, Verfahren, Repeat Winner gegen die
  OpenTender-Indikatoren): 6–10 h inkl. Definitionsabgleich und Lizenz-/data_source-Trennung.
- Summe: **10–16 h**, konsistent mit der R1-Plan-Schaetzung (15–25 h) am unteren Rand — nur wenn
  die Sonde (a) und (b) positiv beantwortet. [SCHAETZUNG]

## 5. Naechster Schritt (manuell, Projektinhaber)

1. `https://opentender.eu/de/download` im eigenen Browser oeffnen, Turnstile bestaetigen, Deutschland
   JSON/NDJSON-Link + Dateigroesse + Lizenztext notieren.
2. Datei nach `data/raw/opentender/` speichern; `sha256sum <datei>` in diesen Bericht eintragen.
3. Skript wie oben ausfuehren (erst `--limit 200000`, Laufzeit beobachten, dann ggf. ohne Limit).
4. Abschnitt 3 und 4 dieses Berichts mit den Zahlen fuellen; Verdict setzen.

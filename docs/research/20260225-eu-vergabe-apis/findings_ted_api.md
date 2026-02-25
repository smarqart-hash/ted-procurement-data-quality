# TED (Tenders Electronic Daily) API -- Recherche-Ergebnis

> Stand: 25. Februar 2026 | Getestet: Search API v3 (live, ohne Auth)

---

## 1. API-Landschaft: Welche APIs gibt es?

TED bietet seit dem Umstieg auf eForms (14.11.2022) eine **neue einheitliche API-Plattform** unter `api.ted.europa.eu`. Parallel existieren Legacy-Zugaenge.

### 1.1 Neue APIs (v3, eForms-basiert)

| API | Zweck | Auth erforderlich? |
|-----|-------|-------------------|
| **Search API** | Suche + Abruf veroeffentlichter Bekanntmachungen | Nein (anonym) |
| **Publication API** | Einreichung, Verwaltung, Status-Abfrage von Notices | Ja (API Key) |
| **Validation API** | Compliance-Pruefung vor Einreichung | Ja |
| **Visualisation API** | Rendering zu PDF/HTML | Ja |
| **Conversion API** | Legacy TED-XML → eForms-Konvertierung | Ja |
| **Developer Operations API** | System-Management-Tools | Ja |

### 1.2 Legacy-Zugaenge

| Zugang | Beschreibung |
|--------|-------------|
| **XML Bulk Download** | Tages-/Monatspakete aller Notices als XML |
| **CSV Subset** | Kuratierter Datensatz auf data.europa.eu |
| **Alte Search API** (ted.europa.eu/api/) | Wird durch v3 auf api.ted.europa.eu ersetzt |

### 1.3 Datenschemas

- **eForms** (Verordnung EU 2019/1780) -- aktueller Standard seit 14.11.2022
- **TED Schema** (Verordnung EU 2015/1986) -- Legacy, wird weiter unterstuetzt

---

## 2. Endpunkte, Base-URLs, Auth, Rate Limits

### 2.1 Base-URL und URL-Schema

```
https://api.ted.europa.eu/{api-version}/{resource}/{action}
```

**Swagger-UI:** https://api.ted.europa.eu/swagger-ui/index.html

### 2.2 Search API Endpunkt (Kernendpunkt fuer Reuser)

```
POST https://api.ted.europa.eu/v3/notices/search
Content-Type: application/json
```

**Kein Auth erforderlich** fuer Search -- vollstaendig oeffentlich zugaenglich.

### 2.3 Authentifizierung (fuer Publication/Validation/etc.)

- Login via **EU Login** (ehemals ECAS)
- API Key generieren im **TED Developer Portal**: https://developer.ted.europa.eu
- 1 Key pro User, **24 Monate gueltig**, verlaengerbar um 12 Monate
- Key wird als HTTP-Header mitgeschickt

### 2.4 Rate Limits / Fair Use

| Aktivitaet | Limit |
|-----------|-------|
| Visualisierungen/Downloads pro IP | **600 in 6 Minuten** |
| HTTP Requests | **700 pro Minute** |
| Parallele Paket-Downloads | **max. 3 gleichzeitig** |

### 2.5 Search API Pagination Limits

| Modus | Max. Notices gesamt | Max. pro Seite | Max. Felder pro Seite |
|-------|--------------------|--------------|--------------------|
| **PAGE_NUMBER** (Standard) | 15.000 | 250 | 10.000 |
| **ITERATION** (Scroll-Modus) | unbegrenzt | 250 | 10.000 |

Im Iteration-Modus wird ein `iterationNextToken` zurueckgegeben fuer sequenziellen Abruf.

---

## 3. Datenfelder / Attribute

### 3.1 Request-Parameter (Search API)

| Parameter | Typ | Beschreibung |
|-----------|-----|-------------|
| `query` | string | Expert Search Query (s. Abschnitt 3.3) |
| `fields` | string[] | Welche Felder zurueckgegeben werden |
| `page` | int | Seitennummer (Pagination-Modus) |
| `limit` | int | Max. Notices pro Seite (max. 250) |
| `scope` | string | Suchbereich |
| `paginationMode` | enum | `PAGE_NUMBER` oder `ITERATION` |
| `iterationNextToken` | string | Token fuer naechste Seite (Iteration) |
| `checkQuerySyntax` | bool | Query-Syntax validieren |

### 3.2 Wichtigste Antwort-Felder (getestet)

#### Identifikation & Meta

| Feldname | Beschreibung | Beispielwert |
|----------|-------------|-------------|
| `publication-number` | Bekanntmachungsnummer | `"71787-2026"` |
| `publication-date` | Veroeffentlichungsdatum | `"2026-02-02+01:00"` |
| `dispatch-date` | Absendedatum | `"2026-01-30+01:00"` |
| `notice-type` | Bekanntmachungstyp | `"can-standard"`, `"cn-standard"` |
| `notice-subtype` | Untertyp | -- |
| `procedure-type` | Verfahrensart | `"neg-wo-call"`, `"open"`, `"restricted"` |
| `contract-nature` | Auftragsart | `["services"]`, `["supplies"]`, `["works"]` |
| `legal-basis` | Rechtsgrundlage | -- |

#### Auftraggeber (Buyer)

| Feldname | Beschreibung | Beispielwert |
|----------|-------------|-------------|
| `buyer-name` | Name des Auftraggebers (multilingual) | `{"deu": ["Stuttgarter Strassenbahnen AG"]}` |
| `buyer-country` | Land (ISO 3166-1 alpha-3) | `["DEU"]` |
| `buyer-city` | Stadt | -- |
| `buyer-identifier` | Kennung (z.B. Leitweg-ID) | -- |
| `buyer-legal-type` | Rechtsform | -- |
| `organisation-name-buyer` | Organisationsname | -- |
| `organisation-email-buyer` | E-Mail | -- |
| `organisation-internet-address-buyer` | Website | -- |

#### Auftragsgegenstand

| Feldname | Beschreibung | Beispielwert |
|----------|-------------|-------------|
| `title-lot` | Titel des Loses (multilingual) | `{"deu": ["..."]}` |
| `title-proc` | Titel des Verfahrens | -- |
| `description-lot` | Beschreibung des Loses (multilingual) | `{"deu": ["Gegenstand des Auftrags..."]}` |
| `description-proc` | Verfahrensbeschreibung | -- |
| `classification-cpv` | CPV-Codes (Hauptklassifizierung) | `["72230000", "72000000"]` |
| `additional-classification-lot` | Zusatz-CPV | -- |
| `place-of-performance` | NUTS-Code + Laendercode | `["DE111", "DEU"]` |

#### Werte & Schaetzungen

| Feldname | Beschreibung | Beispielwert |
|----------|-------------|-------------|
| `total-value` | Gesamtauftragswert | `0` (oft bei Zuschlag) |
| `total-value-cur` | Waehrung Gesamtwert | `["EUR"]` |
| `estimated-value-lot` | Geschaetzter Wert pro Los | -- |
| `estimated-value-cur-lot` | Waehrung geschaetzter Wert | -- |
| `estimated-value-proc` | Geschaetzter Verfahrenswert | -- |
| `framework-maximum-value-lot` | Rahmenvertrags-Hoechstwert | -- |
| `tender-value` | Angebotswert | -- |
| `tender-value-lowest` / `tender-value-highest` | Min/Max eingegangene Angebote | -- |

#### Fristen

| Feldname | Beschreibung |
|----------|-------------|
| `deadline-date-lot` | Angebotsfrist pro Los |
| `deadline-time-lot` | Uhrzeit der Frist |
| `deadline-receipt-request` | Frist fuer Teilnahmeantraege |
| `deadline-receipt-request-date-lot` | Teilnahmefrist pro Los |
| `deadline-receipt-expressions-date-lot` | Frist fuer Interessensbekundungen |

#### Zuschlagskriterien

| Feldname | Beschreibung | Beispielwert |
|----------|-------------|-------------|
| `award-criterion-type-lot` | Kriterientyp | `["price"]`, `["quality"]` |
| `award-criterion-name-lot` | Kriterienname (multilingual) | -- |
| `award-criterion-description-lot` | Beschreibung | -- |
| `award-criterion-number-lot` | Gewichtung (Zahl) | -- |
| `award-criterion-number-weight-lot` | Gewichtung in % | -- |

#### Ergebnis / Zuschlag

| Feldname | Beschreibung |
|----------|-------------|
| `winner-name` | Name des Zuschlagsempfaengers |
| `winner-country` | Land des Gewinners |
| `winner-identifier` | Kennung des Gewinners |
| `winner-size` | Unternehmensgroesse (KMU etc.) |
| `winner-selection-status` | Zuschlagsstatus |
| `contract-conclusion-date` | Vertragsabschluss-Datum |
| `contract-title` | Vertragstitel |

#### Lose (Lots)

| Feldname | Beschreibung |
|----------|-------------|
| `identifier-lot` | Los-Kennung |
| `title-lot` | Los-Titel |
| `description-lot` | Los-Beschreibung |
| `sme-lot` | KMU-geeignet |
| `quantity-lot` | Menge |
| `contract-duration-period-lot` | Vertragslaufzeit |
| `renewal-maximum-lot` | Max. Verlaengerungen |

### 3.3 Expert Search Query Syntax

#### Suchfelder (Aliases)

| Feld | Alias | Beschreibung |
|------|-------|-------------|
| `publication-number` | `ND` | Bekanntmachungsnummer |
| `publication-date` | `PD` | Veroeffentlichungsdatum |
| `ojs-number` | `OJ` | Amtsblatt-Nummer |
| `dispatch-date` | `DS` | Absendedatum |
| `FT` | -- | Volltextsuche |
| `notice-type` | -- | Bekanntmachungstyp |
| `classification-cpv` | `PC` | CPV-Code |
| `place-of-performance` | `RC` | NUTS-Region |
| `buyer-identifier` | `BI` | Auftraggeber-Kennung |
| `buyer-name` | -- | Auftraggeber-Name |
| `buyer-country` | `CY` | Land (ISO 3166-1 alpha-3!) |
| `total-value` | -- | Auftragswert |
| `total-value-cur` | -- | Waehrung |
| `legal-basis-proc` | -- | Rechtsgrundlage |
| `dps-usage-lot` | -- | Dynamisches Beschaffungssystem |
| `winner-selection-status` | -- | Zuschlagsstatus |
| `procedure-type` | -- | Verfahrensart |

#### Operatoren

| Operator | Beschreibung | Beispiel |
|----------|-------------|---------|
| `=` | Exakter Match (mit Wildcards/Phrasen) | `buyer-country = DEU` |
| `~` | Volltext mit Stemming (implizites AND) | `FT ~ "kuenstliche intelligenz"` |
| `IN` | Liste (implizites OR) | `notice-type IN (cn-standard can-standard)` |
| `!=`, `!~` | Negation | `buyer-country != DEU` |
| `>`, `<`, `>=`, `<=` | Vergleich (numerisch/Datum) | `publication-date >= 20260201` |
| `NOT IN` | Ausschluss aus Liste | -- |
| `SORT BY` | Sortierung | `SORT BY publication-date DESC` |

#### Boolesche Logik

`AND`, `OR`, `NOT` -- Klammern fuer Gruppierung.

#### Datumsformat

`YYYYMMDD` (z.B. `20260201`)

#### Laendercodes

**Wichtig:** `buyer-country` erwartet **ISO 3166-1 alpha-3** Codes (z.B. `DEU`, nicht `DE`).

---

## 4. Formate

### 4.1 Search API Response

- **JSON** -- Standardformat der Search API Response

### 4.2 Einzelne Notices (via Links in Response)

Jede Notice liefert im `links`-Objekt URLs in folgenden Formaten:

| Format | URL-Schema | Beschreibung |
|--------|-----------|-------------|
| **XML** | `https://ted.europa.eu/en/notice/{id}/xml` | eForms-XML (Multilingual) |
| **HTML** | `https://ted.europa.eu/{lang}/notice/{id}/html` | HTML-Ansicht |
| **PDF** | `https://ted.europa.eu/{lang}/notice/{id}/pdf` | PDF-Download |
| **PDF (signiert)** | `https://ted.europa.eu/{lang}/notice/{id}/pdfs` | Digital signierte PDF |

Sprachen: Alle 24 EU-Amtssprachen (BUL, SPA, CES, DAN, DEU, EST, ELL, ENG, FRA, etc.)

### 4.3 Bulk Download

| Pakettyp | URL-Schema | Format |
|----------|-----------|--------|
| **Tagespakete** | `https://ted.europa.eu/packages/daily/{yyyynnnnn}` | ZIP mit XML |
| **Monatspakete** | `https://ted.europa.eu/packages/monthly/{yyyy-n}` | ZIP mit XML |

### 4.4 CSV Subset

Kuratierter Datensatz auf data.europa.eu:
`https://data.europa.eu/data/datasets/ted-csv?locale=en`

### 4.5 eForms SDK

- XML-Schema: OASIS UBL-basiert
- Codelists: OASIS Genericode XML-Format
- Notice-Type-Definitions: JSON
- GitHub: https://github.com/OP-TED/eForms-SDK

---

## 5. Beispiel-Requests (getestet am 25.02.2026)

### 5.1 Einfache Suche: IT-Ausschreibungen in Deutschland

```bash
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "classification-cpv = 72000000 AND buyer-country = DEU AND publication-date >= 20260201",
    "fields": [
      "publication-number",
      "publication-date",
      "buyer-name",
      "buyer-country",
      "classification-cpv",
      "notice-type"
    ],
    "limit": 3,
    "page": 1
  }'
```

**Ergebnis** (487 Treffer fuer Feb 2026):
```json
{
  "notices": [
    {
      "notice-type": "can-standard",
      "publication-number": "71787-2026",
      "classification-cpv": ["72230000"],
      "publication-date": "2026-02-02+01:00",
      "buyer-name": {"deu": ["Stuttgarter Strassenbahnen AG"]},
      "buyer-country": ["DEU"]
    }
  ],
  "totalNoticeCount": 487,
  "iterationNextToken": null,
  "timedOut": false
}
```

### 5.2 Erweiterte Suche mit Wert, Fristen und Zuschlagskriterien

```bash
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "classification-cpv = 72000000 AND buyer-country = DEU AND publication-date >= 20260201",
    "fields": [
      "publication-number",
      "publication-date",
      "buyer-name",
      "buyer-country",
      "classification-cpv",
      "notice-type",
      "total-value",
      "total-value-cur",
      "place-of-performance",
      "dispatch-date",
      "deadline-date-lot",
      "procedure-type",
      "title-lot",
      "description-lot",
      "estimated-value-lot",
      "estimated-value-cur-lot",
      "contract-nature",
      "award-criterion-type-lot"
    ],
    "limit": 2,
    "page": 1
  }'
```

**Ergebnis** (Auszug):
```json
{
  "place-of-performance": ["DE111", "DEU"],
  "notice-type": "can-standard",
  "publication-number": "71787-2026",
  "award-criterion-type-lot": ["price"],
  "total-value-cur": ["EUR"],
  "total-value": 0,
  "procedure-type": "neg-wo-call",
  "classification-cpv": ["72230000"],
  "contract-nature": ["services"],
  "buyer-name": {"deu": ["Stuttgarter Strassenbahnen AG"]},
  "description-lot": {"deu": ["Gegenstand des Auftrags ist die Erneuerung..."]}
}
```

### 5.3 Offene Ausschreibungen mit Volltextsuche

```bash
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "FT ~ \"kuenstliche intelligenz\" AND buyer-country = DEU AND notice-type IN (cn-standard cn-social)",
    "fields": ["publication-number","buyer-name","title-lot","deadline-date-lot"],
    "limit": 10,
    "page": 1
  }'
```

### 5.4 Iteration-Modus (fuer > 15.000 Ergebnisse)

```bash
# Erste Seite
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "buyer-country = DEU AND publication-date >= 20250101",
    "fields": ["publication-number","notice-type"],
    "limit": 250,
    "paginationMode": "ITERATION"
  }'
# Response enthaelt "iterationNextToken": "abc123..."

# Naechste Seite
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "buyer-country = DEU AND publication-date >= 20250101",
    "fields": ["publication-number","notice-type"],
    "limit": 250,
    "paginationMode": "ITERATION",
    "iterationNextToken": "abc123..."
  }'
```

### 5.5 Einzelne Notice als XML herunterladen

```bash
curl -s "https://ted.europa.eu/en/notice/71787-2026/xml" -o notice.xml
```

### 5.6 Bulk Download (Monatspaket)

```bash
curl -s "https://ted.europa.eu/packages/monthly/2026-1" -o 2026-01.zip
```

---

## 6. Notice-Typen (wichtigste)

| Code | Beschreibung |
|------|-------------|
| `cn-standard` | Auftragsbekanntmachung (Contract Notice) -- offene Ausschreibung |
| `cn-social` | Auftragsbekanntmachung soziale Dienste |
| `can-standard` | Vergabebekanntmachung (Contract Award Notice) -- Zuschlag erteilt |
| `can-social` | Vergabebekanntmachung soziale Dienste |
| `pin-only` | Vorinformation (Prior Information Notice) |
| `pin-cfc` | Vorinformation als Aufruf zum Wettbewerb |
| `veat` | Freiwillige Ex-ante-Transparenzbekanntmachung |

---

## 7. CPV-Codes (Auszug, relevant fuer KI-Beratung)

| CPV-Code | Beschreibung |
|----------|-------------|
| `72000000` | IT-Dienste: Beratung, Software, Internet |
| `72100000` | Hardware-Beratung |
| `72200000` | Softwareprogrammierung und -beratung |
| `72220000` | Systemberatung und technische Beratung |
| `72221000` | Beratung im Bereich Unternehmensanalyse |
| `72222000` | Strategische Ueberpruefung und Planung von IT |
| `72222100` | Strategische Ueberpruefung von IT |
| `72222200` | Planung von IT-Systemen |
| `72222300` | IT-Dienste |
| `72230000` | Entwicklung von kundenspezifischer Software |
| `72240000` | Systemanalyse und Programmierung |
| `72260000` | Software-Dienste |
| `72300000` | Datendienste |
| `72310000` | Datenverarbeitung |
| `72320000` | Datenbankdienste |
| `72400000` | Internetdienste |
| `72600000` | Support und Beratung (Computer) |
| `79400000` | Unternehmensberatung und Management-Beratung |
| `79410000` | Unternehmens- und Managementberatung |
| `79411000` | Allgemeine Managementberatung |
| `79411100` | Beratung im Bereich Unternehmensentwicklung |
| `79421000` | Projektmanagement (ausser Bau) |

---

## 8. Wichtige Links

| Ressource | URL |
|-----------|-----|
| TED Portal | https://ted.europa.eu |
| API Swagger | https://api.ted.europa.eu/swagger-ui/index.html |
| Developer Portal | https://developer.ted.europa.eu |
| Developer Docs | https://docs.ted.europa.eu |
| Search API Docs | https://docs.ted.europa.eu/api/latest/search.html |
| eForms SDK (GitHub) | https://github.com/OP-TED/eForms-SDK |
| eForms Felder | https://docs.ted.europa.eu/eforms/latest/fields/index.html |
| Codelists | https://docs.ted.europa.eu/eforms/latest/codelists/index.html |
| Expert Search | https://ted.europa.eu/en/expert-search |
| CSV Datensatz | https://data.europa.eu/data/datasets/ted-csv |
| Bulk Download Docs | https://docs.ted.europa.eu/ODS/latest/reuse/search-api.html |
| Developers Corner | https://ted.europa.eu/en/simap/developers-corner-for-reusers |

---

## 9. Zusammenfassung fuer unseren Use Case

### Empfohlener Ansatz: Search API v3

- **Kein API-Key noetig** fuer reine Suche/Leseoperationen
- **JSON-Response** direkt verwendbar
- **Expert Search Syntax** erlaubt praezise Filterung nach CPV, Land, Datum, Fristen
- **Pagination + Iteration** fuer grosse Datenmengen

### Relevante Filter-Kombination (KI-Beratung DE)

```
classification-cpv IN (72000000 72200000 72220000 72222000 79410000 79411000)
AND buyer-country = DEU
AND notice-type IN (cn-standard cn-social)
AND publication-date >= 20260101
```

### Nuetzliche Felder fuer Lead-Qualifizierung

- `buyer-name`, `buyer-country`, `buyer-city` -- Wer schreibt aus?
- `classification-cpv` -- Welche Dienstleistung wird gesucht?
- `estimated-value-lot`, `total-value` -- Auftragsvolumen
- `deadline-date-lot` -- Angebotsfrist (Dringlichkeit)
- `description-lot` -- Inhaltliche Details
- `award-criterion-type-lot` -- Preis vs. Qualitaet
- `procedure-type` -- Offen/beschraenkt/Verhandlung
- `winner-name`, `winner-selection-status` -- Wer hat gewonnen? (fuer Wettbewerbsanalyse)

### Limitierungen

- Nur **EU-weite Vergaben** (ueber EU-Schwellenwerten, ca. 215.000 EUR fuer Dienstleistungen)
- Nationale/kommunale Vergaben unter Schwellenwert nicht enthalten
- Fuer DE nationale Vergaben: bund.de, DTVP, eVergabe-Portale der Laender
- Textfelder manchmal mit Encoding-Artefakten (UTF-8 Umlaute als Multibyte)

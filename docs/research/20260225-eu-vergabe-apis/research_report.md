# EU-Vergabe-APIs — Synthese-Report

> Datum: 25. Februar 2026 | Autor: Claude (agent-curated)
> Detail-Findings: `findings_ted_api.md`, `findings_deutsche_vergabe.md`, `findings_alternative_apis.md`

---

## Executive Summary

Es gibt **6 relevante API-Quellen** für EU-Vergabedaten, davon **3 sofort nutzbar ohne Registrierung**. Die Datenlandschaft ist zweigeteilt: EU-oberschwellige Vergaben (>215.000 EUR) sind über TED zentral zugänglich, nationale/kommunale Vergaben sind fragmentiert.

---

## API-Landkarte (Überblick)

| # | Quelle | Scope | Auth | Format | Qualität | Sofort nutzbar |
|---|--------|-------|------|--------|----------|----------------|
| 1 | **TED Search API v3** | EU-weit (oberschwellig) | Nein | JSON | ★★★★★ | ✅ Ja |
| 2 | **oeffentlichevergabe.de** | DE (alle Ebenen) | Nein | eForms/OCDS/CSV | ★★★★☆ | ✅ Ja |
| 3 | **OpenTender.eu** | 35 EU+ Länder | Nein | JSON/CSV | ★★★★☆ | ✅ Ja |
| 4 | **Vergabe.NRW** | NRW | Nein | JSON | ★★★☆☆ | ✅ Ja |
| 5 | **TED Open Data (SPARQL)** | EU-weit | Nein | RDF/SPARQL | ★★★★★ | ⚠️ Steil |
| 6 | **Contracts Finder (UK)** | UK | Nein | JSON/OCDS | ★★★★☆ | ✅ Ja |

**Nicht-APIs (kein programmatischer Zugang):** service.bund.de, DTVP, Vergabe24, 14 von 16 Länderportalen.

---

## Die 3 wichtigsten APIs im Detail

### 1. TED Search API v3 — Die Haupt-API

```
POST https://api.ted.europa.eu/v3/notices/search
Content-Type: application/json
```

**Kein API-Key nötig.** 700 Requests/Min. Bis 15.000 Notices per Page-Mode, unbegrenzt per Iteration-Mode.

**Kern-Datenfelder (getestet, Live-Daten):**

| Kategorie | Felder |
|-----------|--------|
| Identifikation | `publication-number`, `publication-date`, `notice-type`, `procedure-type` |
| Auftraggeber | `buyer-name` (multilingual), `buyer-country` (ISO alpha-3), `buyer-city` |
| Gegenstand | `title-lot`, `description-lot` (multilingual), `classification-cpv`, `contract-nature` |
| Werte | `total-value`, `estimated-value-lot`, `framework-maximum-value-lot` + Währung |
| Fristen | `deadline-date-lot`, `deadline-time-lot`, `deadline-receipt-request` |
| Zuschlag | `award-criterion-type-lot` (price/quality), Gewichtung, Beschreibung |
| Ergebnis | `winner-name`, `winner-country`, `winner-size` (KMU), `contract-conclusion-date` |
| Ort | `place-of-performance` (NUTS-Codes) |
| Lose | `identifier-lot`, `sme-lot`, `contract-duration-period-lot` |

**Query-Syntax (Expert Search):**
```
classification-cpv = 72000000 AND buyer-country = DEU AND publication-date >= 20260201
```
Operatoren: `=`, `~` (Volltext), `IN`, `!=`, `>`, `<`, `AND`, `OR`, `NOT`, `SORT BY`

**~1.500+ abfragbare Felder** insgesamt. Swagger: https://api.ted.europa.eu/swagger-ui/index.html

---

### 2. Datenservice Öffentlicher Einkauf (oeffentlichevergabe.de) — Deutsche Vergaben

```
REST API — Swagger: oeffentlichevergabe.de/documentation/swagger-ui/opendata/
```

**Kein API-Key nötig.** Bündelt Daten von Bund, Ländern und Kommunen.

**3 Export-Formate:**
- **eForms** (eForms-DE, XML) — vollständig, EU-konform
- **OCDS** (JSON) — international vergleichbar
- **CSV** — schnelle Analyse

**Datenfelder (eForms-DE):**

| Kategorie | Felder |
|-----------|--------|
| Identifikation | Bekanntmachungs-ID, Vergabenummer, Aktenzeichen |
| Auftraggeber | Name, Anschrift, NUTS, Kontakt, Typ (öffentlich/Sektoren) |
| Gegenstand | Titel, Beschreibung, CPV, Auftragsart, geschätzter Wert |
| Verfahren | Verfahrensart, Rechtsgrundlage (VgV/UVgO/VOB/SektVO), Lose |
| Fristen | Angebots-, Teilnahme-, Binde-, Ausführungsfrist |
| Kriterien | Eignungs- + Zuschlagskriterien mit Gewichtung |
| Ergebnis | Zuschlagsempfänger, Zuschlagspreis, Anzahl Angebote |
| EU-Bezug | TED-Referenznummer, Schwellenwert-Überschreitung |

**Wichtig:** Enthält auch **unterschwellige Vergaben** (die TED nicht hat).

---

### 3. OpenTender.eu — EU-weite Vergleichsdaten

```
REST API — Bulk Download: CSV/JSON pro Land
Portal: opentender.eu
```

**~17,5 Mio. Verträge** aus 35 Jurisdiktionen. Akademisch kuratiert (Digiwhist/H2020).

**Besonderheit: Integrity Indicators** — Korruptionsrisiko-Scores (Single Bidder, Short Deadline etc.)

**Kern-Datenfelder:**
Buyer, Supplier, Contract Value, CPV, Award Date, Procedure Type, NUTS, Integrity Indicators

---

## Datenstandards

### eForms (EU-Pflichtformat seit 25.10.2023)

- ~1.500+ Felder, OASIS UBL-basiert (XML)
- eForms-EU (Basis) + eForms-DE (nationale Erweiterung)
- SDK auf GitHub: https://github.com/OP-TED/eForms-SDK
- Codelists: https://docs.ted.europa.eu/eforms/latest/codelists/index.html

### OCDS (Open Contracting Data Standard)

- De-facto-Weltstandard, JSON Schema
- 4 Phasen: Planning → Tender → Award → Contract → Implementation
- 100+ Publisher weltweit, ~49 europäische Datensätze
- Unique ID: OCID verbindet alle Phasen
- Kingfisher Collect: Python-Tool für automatisiertes Harvesting (50+ Quellen)

### XVergabe (deutscher Standard)

- XÖV-Familie, XML-basiert
- 3 Interfaces: Client (Bieter), Notice (Bekanntmachungen), Form (Vergabeunterlagen)
- Ermöglicht Aggregation der ~70 heterogenen deutschen Plattformen

---

## Abdeckungslücken

| Was fehlt | Wo stattdessen |
|-----------|----------------|
| DE-Vergaben unter EU-Schwellenwert | oeffentlichevergabe.de (nicht TED) |
| Kommunale Kleinstaufträge | Oft gar nicht digital publiziert |
| Vertrauliche Vergaben (Sicherheit) | Nicht öffentlich |
| Bieterkommunikation | Nur auf jeweiliger Plattform |
| Vollständige Vergabeunterlagen | Download nur über Bieter-Plattform (DTVP etc.) |

---

## Tool-Ideen (erste Einschätzung, Wettbewerbsanalyse folgt)

### Sofort machbar (Daten frei verfügbar)

1. **Vergabe-Monitor / Alert-Service** — Neue Ausschreibungen nach CPV/Region/Keyword per E-Mail/Push
2. **Marktanalyse-Dashboard** — Vergabevolumen nach Branche/Region/Auftraggeber über Zeit
3. **Gewinner-Tracker** — Welche Unternehmen gewinnen welche Aufträge? (TED `winner-name`)
4. **Fristenkalender** — Offene Ausschreibungen mit Deadlines, sortiert nach Relevanz
5. **CPV-Explorer** — Navigation durch die CPV-Klassifikation mit Live-Daten

### Mit mehr Aufwand

6. **Cross-Border-Vergabe-Vergleich** — DE vs. EU per OCDS + OpenTender
7. **KI-basierte Ausschreibungs-Matching** — Firmenprofil → passende Ausschreibungen (NLP auf `description-lot`)
8. **Integrity-Dashboard** — OpenTender Integrity Indicators für DE-Vergaben
9. **Vergabe-Trend-Analyse** — Historische Daten aus TED Bulk + OpenTender

---

## Nächste Schritte

- [ ] Live-Test: oeffentlichevergabe.de API (Swagger testen, Felder dokumentieren)
- [ ] Live-Test: OpenTender.eu API (Bulk Download, Datenqualität prüfen)
- [ ] Wettbewerbsanalyse: Welche Tools gibt es bereits? (DTAD, Tenderly, vergabe.de etc.)
- [ ] OCDS Kingfisher Collect evaluieren (Python-Setup, Quellen-Abdeckung)

---

## Quellen

### TED / EU
- [TED Portal](https://ted.europa.eu)
- [TED API Swagger](https://api.ted.europa.eu/swagger-ui/index.html)
- [TED Developer Portal](https://developer.ted.europa.eu)
- [TED Developer Docs](https://docs.ted.europa.eu)
- [TED Search API Docs](https://docs.ted.europa.eu/api/latest/search.html)
- [eForms SDK (GitHub)](https://github.com/OP-TED/eForms-SDK)
- [eForms Felder](https://docs.ted.europa.eu/eforms/latest/fields/index.html)
- [TED CSV Dataset](https://data.europa.eu/data/datasets/ted-csv)

### Deutschland
- [Datenservice Öffentlicher Einkauf](https://oeffentlichevergabe.de)
- [oeffentlichevergabe.de Swagger API](https://oeffentlichevergabe.de/documentation/swagger-ui/opendata/index.html)
- [Beschaffungsamt — OpenData-Schnittstelle](https://www.bescha.bund.de/DE/ElektronischerEinkauf/Bekanntmachungsservice_Bund/BKMS/OpenData-Schnittstelle_im_Bekanntmachungsservice/OpenData-Schnittstelle_im_Bekanntmachungsservice_node.html)
- [XVergabe-Projekt](https://www.xvergabe.org/spaces/xv/pages/11797567/Projekt)
- [Vergabe.NRW Open Data](https://open.nrw/dataset/ausschreibungen-vergabeverfahren-bn)

### International / Open Standards
- [OpenTender.eu](https://opentender.eu)
- [OCDS Standard](https://standard.open-contracting.org)
- [OCP Data Registry](https://data.open-contracting.org)
- [ProZorro API Docs](https://prozorro-api-docs.readthedocs.io)
- [Contracts Finder API](https://www.contractsfinder.service.gov.uk/apidocumentation)
- [Kingfisher Collect (GitHub)](https://github.com/open-contracting/kingfisher-collect)
- [data.europa.eu](https://data.europa.eu)

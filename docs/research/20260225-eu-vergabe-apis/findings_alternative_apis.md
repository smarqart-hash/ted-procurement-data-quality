# Open-Data-APIs fuer oeffentliche Vergabe/Ausschreibungen

> Recherche-Datum: 25. Februar 2026
> Zweck: Ueberblick ueber internationale Open-Data-Quellen fuer Public Procurement

---

## 1. OpenTender.eu (Digiwhist-Projekt)

**URL:** https://opentender.eu
**Betreiber:** Government Transparency Institute (GTI), Ursprung: EU Horizon 2020 Projekt DIGIWHIST (2015-2018)
**GitHub:** https://github.com/okfde/opentender.eu

### Abdeckung

- **35 Jurisdiktionen**: 27 EU-Mitgliedstaaten + EU-Institutionen + Georgia, Island, Nordmazedonien, Norwegen, Serbien, Schweiz, UK
- **~17,5 Mio. oeffentliche Vertraege** (Zeitraum 2003-2017, laufend aktualisiert)
- Datenquellen: TED (Tenders Electronic Daily) + nationale Vergabeportale

### Datenfelder (Kernfelder)

| Feld | Beschreibung |
|------|-------------|
| Buyer (Auftraggeber) | Name, Land, Typ, Sektor |
| Supplier (Anbieter) | Name, Land, Gruendungsjahr |
| Contract Value | Geschaetzter Wert, finaler Wert, Waehrung |
| CPV Codes | Common Procurement Vocabulary (Branchenklassifikation) |
| Award Decision Date | Datum der Zuschlagsentscheidung |
| Procedure Type | Verfahrensart (offen, eingeschraenkt, verhandelt) |
| Integrity Indicators | Korruptionsrisiko-Indikatoren (Single Bidder, Short Deadline etc.) |
| NUTS Codes | Regionale Klassifikation |

### Zugang

- **Bulk Download**: CSV und JSON Dateien pro Land
- **Web-Suche**: Filter nach Buyer, Supplier, Sektor, Land, Zeitraum
- **API**: REST API vorhanden (Dokumentation auf GitHub)
- **Datenformate**: JSON, CSV, Excel
- **Kosten**: Kostenlos (Open Data)
- **OCDS-kompatibel**: Ja, Daten werden im OCP Data Registry gelistet

### Bewertung

| Kriterium | Bewertung |
|-----------|-----------|
| Datenqualitaet | Hoch (akademisch kuratiert, Integrity Indicators) |
| Aktualitaet | Mittel (historischer Schwerpunkt, laufende Updates) |
| API-Qualitaet | Mittel (REST, aber Dokumentation duenn) |
| EU-Relevanz | Sehr hoch (alle EU-Laender abgedeckt) |

---

## 2. OCDS (Open Contracting Data Standard)

**URL:** https://standard.open-contracting.org
**Betreiber:** Open Contracting Partnership (OCP)
**Registry:** https://data.open-contracting.org
**Aktuelle Version:** 1.1.5 (1.2 in Entwicklung)

### Was ist OCDS?

OCDS ist kein einzelner Datensatz, sondern ein **offener Datenstandard** (JSON Schema), der definiert, wie Vergabedaten strukturiert und veroeffentlicht werden sollen. Er deckt den gesamten Vergabeprozess ab.

### Schema-Struktur (4 Phasen)

```
Planning --> Tender --> Award --> Contract --> Implementation
```

**Kern-Objekte:**

| Objekt | Beschreibung |
|--------|-------------|
| `release` | Einzelne Datenveroeffentlichung mit Metadaten |
| `parties` | Alle beteiligten Organisationen (Buyer, Supplier, etc.) |
| `planning` | Ziele, Budget, verwandte Projekte |
| `tender` | Ausschreibungsdetails, Verfahrensart, Spezifikationen |
| `awards` | Zuschlagsentscheidungen, Bieter-Info, Bewertung |
| `contracts` | Unterschriebene Vertraege, Aenderungen |
| `implementation` | Zahlungen, Fortschritt, Abschluss |

**Unique Identifier:** OCID (Open Contracting ID) — verbindet alle Phasen eines Vergabeprozesses.

### Adoption (50+ Regierungen weltweit)

**Europa (Auswahl mit eigenen Publikationen im OCP Registry):**

| Land | Publisher | Besonderheit |
|------|-----------|-------------|
| Deutschland | OpenTender + BMI | Foederal, fragmentiert |
| Frankreich | DINSIC + OpenTender | Zentraler Publisher (data.gouv.fr) |
| Italien | ANAC + Min. Infrastruktur + OnData + OpenTender | Mehrere Publisher |
| Niederlande | Min. fuer Wirtschaft + OpenTender | Zentralisiert |
| Portugal | IMPIC + OpenTender | Regulierungsbehoerde publiziert |
| Slowenien | Min. fuer oeffentl. Verwaltung + OpenTender | Dual |
| UK | Contracts Finder + Find a Tender + SPCD + Sell2Wales | Post-Brexit eigene Systeme |
| Kroatien | Narodne Novine + OpenTender | Staatlicher Verlag |
| Spanien | Zaragoza (kommunal) + OpenTender | Kommunale Vorreiter |

**Gesamt im Registry:** 100+ Publisher weltweit, davon ~49 europaeische Datensaetze.

### Zugang

- **OCP Data Registry**: Zentrale Suchmaschine ueber alle Publisher
- **Datenformate**: JSON (nativ), CSV (konvertiert), Excel
- **Tools**: Validation, Flatten (JSON zu CSV), Kingfisher (Collect + Store)
- **Kosten**: Standard und Daten kostenlos (Open Source, Open Data)

### Bewertung

| Kriterium | Bewertung |
|-----------|-----------|
| Standardisierung | Sehr hoch (de-facto Weltstandard) |
| Interoperabilitaet | Sehr hoch (einheitliches Schema) |
| Direkte Nutzbarkeit | Mittel (Meta-Standard, kein einzelner Endpunkt) |
| Community | Sehr aktiv (GitHub, Slack, jaehrliche Konferenz) |

---

## 3. OpenProcurement / ProZorro (Ukraine)

**URL:** https://prozorro.gov.ua/en | https://openprocurement.io
**API Docs:** https://prozorro-api-docs.readthedocs.io
**GitHub:** https://github.com/ProzorroUKR/openprocurement.api
**OCDS-Feed:** http://ocds.prozorro.openprocurement.io

### Architektur

```
eMalls (Web-Plattformen) <--> OpenProcurement API <--> Central Database (CDB)
```

- **eMalls**: Kommerzielle Plattformen, die ueber die API mit der zentralen Datenbank interagieren
- **CDB**: Zentrale Datenbank, alle Daten synchronisiert
- **Auction Module**: Separate Komponente fuer elektronische Auktionen

### API-Struktur

| Endpunkt | Beschreibung |
|----------|-------------|
| `/api/2.5/tenders` | Alle Ausschreibungen (Listing + Detail) |
| `/api/2.5/tenders/{id}/bids` | Gebote zu einer Ausschreibung |
| `/api/2.5/tenders/{id}/awards` | Zuschlaege |
| `/api/2.5/tenders/{id}/contracts` | Vertraege |
| `/api/2.5/tenders/{id}/documents` | Dokumente |

**Verfahrensarten (procurementMethodType):**

- `belowThreshold` — Unterschwellig
- `aboveThresholdUA` — Oberschwellig (national)
- `aboveThresholdEU` — Oberschwellig (EU-konform)
- `competitiveDialogueUA/EU` — Wettbewerblicher Dialog
- `negotiation` — Verhandlungsverfahren

### Technologie

- Python + Pyramid (Backend)
- Angular (Frontend)
- OCDS 1.0RC kompatibel (erweitert)
- Open Source (Apache 2.0)

### EU-Relevanz

- ProZorro gilt als **internationales Best-Practice-Beispiel** fuer Open Procurement
- OCDS-kompatibel, daher grenzueberschreitend vergleichbar
- Ukraine ist EU-Beitrittskandidat — Angleichung an EU-Vergaberecht laeuft
- Toolkit wurde bereits in anderen Laendern adaptiert (Moldawien, etc.)

### Bewertung

| Kriterium | Bewertung |
|-----------|-----------|
| API-Qualitaet | Sehr hoch (vollstaendige REST API, gut dokumentiert) |
| Datenqualitaet | Hoch (Echtzeit, transaktional) |
| Open Source | Ja (Apache 2.0, aktiv gepflegt) |
| EU-Relevanz | Hoch (Best Practice, OCDS-konform) |

---

## 4. Contracts Finder (UK)

**URL:** https://www.contractsfinder.service.gov.uk
**API Docs:** https://www.contractsfinder.service.gov.uk/apidocumentation
**OCDS-Feed:** Im OCP Data Registry gelistet

### Ueberblick

Offizielle Plattform der britischen Regierung fuer oeffentliche Vergabe. Seit Brexit getrennt von TED, aber weiterhin mit OCDS-Export.

### API (Version 2)

| Feature | Details |
|---------|---------|
| Typ | RESTful API |
| Authentifizierung | Keine (Open Data) |
| Formate | JSON (OCDS), XML, CSV |
| Rate Limiting | Ja (Details in API Docs) |
| Bulk Download | Taegliche ZIP-Dateien (XML + CSV) |
| Suchparameter | Keyword, CPV, Auftraggeber, Wert, Datum, Status |

**Endpunkte (Kern):**

- `GET /Published/Notices/OCDS/Search` — OCDS-formatierte Suche
- `GET /Published/Notices/Search` — Standard-Suche
- Taegliche Bulk-Exports via data.gov.uk

### Datenfelder

- Notice ID, Titel, Beschreibung
- Auftraggeber (Name, Typ, Region)
- CPV Codes, NUTS Codes
- Vertragswert (geschaetzt + final)
- Verfahrensart, Status
- Fristen (Einreichung, Veroeffentlichung)
- Zuschlagsempfaenger

### Bewertung

| Kriterium | Bewertung |
|-----------|-----------|
| API-Qualitaet | Hoch (gut dokumentiert, REST + OCDS) |
| Datenqualitaet | Hoch (offiziell, verpflichtend fuer UK) |
| EU-Relevanz | Mittel (Post-Brexit, aber guter Vergleichswert) |
| Zugang | Sehr einfach (kein API-Key noetig) |

---

## 5. data.europa.eu + TED Open Data

**URL Portal:** https://data.europa.eu
**URL TED Open Data:** https://data.ted.europa.eu
**TED Developer Docs:** https://docs.ted.europa.eu
**GitHub:** https://github.com/OP-TED

### data.europa.eu (EU Open Data Portal)

Zentrales Portal fuer alle offenen Daten der EU. Vergabedaten sind ein Teilbereich.

| Feature | Details |
|---------|---------|
| SPARQL Endpoint | https://data.europa.eu/euodp/sparqlep |
| REST API | Suche und Zugang zu Datensaetzen |
| Formate | JSON-LD, RDF, CSV, diverse |
| Vergabe-Datasets | Ueber TED-Integration |

### TED Open Data Service (Kernquelle)

Das **Publications Office der EU** betreibt TED Open Data als dedizierte Vergabedatenquelle.

| Feature | Details |
|---------|---------|
| Abfragesprache | SPARQL (semantische Abfragen) |
| Ontologie | eProcurement Ontology (formale Semantik) |
| Datenformat | RDF / Linked Open Data |
| eForms Mapping | ~60% der Felder verfuegbar (Stand Mitte 2025), Ziel: 100% |
| Historische Daten | Werden schrittweise hinzugefuegt |
| Kosten | Kostenlos |

**eForms** ist das neue EU-Standardformat fuer Vergabebekanntmachungen (ersetzt alte TED-XML-Formulare). Die Umstellung laeuft seit 2023.

### Bewertung

| Kriterium | Bewertung |
|-----------|-----------|
| Datenumfang | Sehr hoch (alle EU-oberschwelligen Vergaben) |
| Zugang | Komplex (SPARQL-Kenntnisse noetig) |
| Aktualitaet | Hoch (offizielle EU-Quelle) |
| Lernkurve | Steil (eProcurement Ontology + SPARQL) |
| Zukunftssicherheit | Sehr hoch (EU-Standard, aktiv weiterentwickelt) |

---

## 6. Weitere relevante APIs/Datenquellen

### 6.1 Find a Tender Service (UK, Post-Brexit)

- **URL:** https://www.find-tender.service.gov.uk
- Ersetzt TED fuer UK-oberschwellige Vergaben seit Brexit
- OCDS-kompatibel, im OCP Registry gelistet
- Ergaenzt Contracts Finder (der eher unterschwellig abdeckt)

### 6.2 ANAC (Italien)

- **URL:** https://dati.anticorruzione.it
- Italienische Antikorruptionsbehoerde publiziert Vergabedaten
- OCDS-Format, eigene API
- Fokus: Integritaet und Transparenz

### 6.3 BOAMP / data.gouv.fr (Frankreich)

- **URL:** https://www.data.gouv.fr
- DINSIC (Direction Interministerielle du Numerique) publiziert franzoesische Vergabedaten
- OCDS-kompatibel
- Zugang ueber data.gouv.fr API

### 6.4 IMPIC (Portugal)

- Portugiesische Regulierungsbehoerde fuer Bauwesen und Immobilien
- Publiziert Vergabedaten im OCDS-Format
- Im OCP Registry gelistet

### 6.5 Opentender-Laender mit eigenen nationalen Portalen

Mehrere Laender haben **zusaetzlich** zu OpenTender eigene nationale Publisher:

| Land | Nationaler Publisher |
|------|---------------------|
| Deutschland | BMI (Bundesministerium des Innern) |
| Niederlande | Ministerium fuer Wirtschaft |
| Kroatien | Narodne Novine d.d. |
| Slowenien | Ministerium fuer oeffentl. Verwaltung |

### 6.6 Kingfisher (OCP Tool)

- **URL:** https://github.com/open-contracting/kingfisher-collect
- Python-Tool zum automatisierten Sammeln von OCDS-Daten aus allen Registrierten Quellen
- Unterstuetzt 50+ Quellen out of the box
- Ideal fuer systematische Datensammlung

---

## Vergleichsmatrix

| Quelle | Abdeckung | Format | API-Typ | Auth | Kosten | OCDS |
|--------|-----------|--------|---------|------|--------|------|
| **OpenTender.eu** | 35 EU+ Laender | JSON/CSV | REST | Nein | Frei | Ja |
| **OCDS Registry** | 100+ Publisher weltweit | JSON/CSV | Variiert | Variiert | Frei | Ja (nativ) |
| **ProZorro** | Ukraine | JSON | REST | Nein | Frei | Ja |
| **Contracts Finder** | UK | JSON/XML/CSV | REST | Nein | Frei | Ja |
| **TED Open Data** | EU (oberschwellig) | RDF/SPARQL | SPARQL | Nein | Frei | Nein (eigene Ontologie) |
| **data.europa.eu** | EU gesamt | JSON-LD/RDF | REST+SPARQL | Nein | Frei | Nein |

---

## Empfehlung: Einstiegspunkte

### Fuer schnellen Zugang zu EU-Vergabedaten:
1. **OpenTender.eu** — Bulk Download, sofort nutzbar, alle EU-Laender
2. **Contracts Finder** — Einfachste API, kein Key noetig, guter Vergleichswert

### Fuer standardisierten, strukturierten Zugang:
3. **OCP Data Registry** — Zentraler Einstieg zu allen OCDS-Publishern
4. **Kingfisher Collect** — Automatisiertes Harvesting aller OCDS-Quellen

### Fuer tiefe EU-Integration:
5. **TED Open Data** — Offizielle EU-Quelle, aber SPARQL-Kenntnisse noetig
6. **ProZorro** — Best-Practice-Referenz fuer API-Design

---

## Quellen

- [OpenTender.eu Portal](https://opentender.eu)
- [OpenTender GitHub](https://github.com/okfde/opentender.eu)
- [Government Transparency Institute](https://www.govtransparency.eu/opentender/)
- [OCDS Dokumentation](https://standard.open-contracting.org)
- [OCP Data Registry](https://data.open-contracting.org)
- [Open Contracting Partnership](https://www.open-contracting.org/data-standard/)
- [ProZorro API Docs](https://prozorro-api-docs.readthedocs.io)
- [OpenProcurement.io](https://openprocurement.io/en/cases/prozorro)
- [ProZorro GitHub](https://github.com/ProzorroUKR/openprocurement.api)
- [Contracts Finder API Docs](https://www.contractsfinder.service.gov.uk/apidocumentation)
- [Contracts Finder API V2 Release Notes](https://www.contractsfinder.service.gov.uk/apidocumentation/V2)
- [TED Open Data Service](https://data.ted.europa.eu)
- [TED Developer Docs](https://docs.ted.europa.eu)
- [data.europa.eu](https://data.europa.eu)
- [OP-TED GitHub](https://github.com/OP-TED)
- [OCDS Wikipedia](https://en.wikipedia.org/wiki/Open_Contracting_Data_Standard)

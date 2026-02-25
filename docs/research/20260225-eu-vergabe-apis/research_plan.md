# Research Plan: EU-Vergabe-APIs

## Forschungsfrage
Welche öffentlichen APIs existieren für EU-Ausschreibungen/öffentliche Vergabe?
Technische Evaluierung: Endpunkte, Datenfelder, Zugang, Limits, Formate.

## Kontext
Ziel ist die Exploration für mögliche Tool-Entwicklung auf Basis dieser Daten.
Spätere Phase: Wettbewerbsanalyse bestehender Tools (nicht in dieser Recherche).

## Subtopics

### 1. TED (Tenders Electronic Daily) — EU-Hauptplattform
- Neue TED-API (eForms, seit 2023/2024)
- Legacy-API (TED Open Data)
- Endpunkte, Auth, Rate Limits
- Datenfelder/Schema (eForms vs. legacy XML)
- Bulk-Download vs. Search-API

### 2. BKMS / service.bund.de — Deutsche Vergabe-APIs
- Bundesweite Vergabeplattformen (bund.de, DTVP, Vergabe24)
- Öffentliche APIs oder Open-Data-Portale
- XVergabe-Standard (deutscher Vergabe-Datenaustausch)

### 3. OpenTender / OpenProcurement / Alternative APIs
- OpenTender.eu (Digiwhist-Projekt)
- OpenProcurement (ProZorro/Ukraine-basiert, aber EU-relevant)
- Weitere Open-Data-Quellen (OCDS — Open Contracting Data Standard)
- ContractsFinder (UK, post-Brexit, Vergleichswert)

## Output-Dateien
- `findings_ted_api.md` — TED/EU-Hauptplattform
- `findings_deutsche_vergabe.md` — Deutsche Plattformen
- `findings_alternative_apis.md` — OpenTender, OCDS, weitere
- `research_report.md` — Synthese (nach Abschluss)

## Suchbudget
3-5 Websuchen pro Subtopic, max 15 gesamt.

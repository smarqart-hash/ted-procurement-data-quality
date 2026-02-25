# Handover-Prompt: OSINT Vergabedaten-Analyse

> **Zweck:** Starte eine neue Claude-Code-Instanz mit diesem Prompt, um die OSINT-Entwicklung für Vergabedaten-Analyse fortzuführen.
> **Erstellt:** 25.02.2026
> **Abhängig von:** Research in `docs/research/20260225-eu-vergabe-apis/`

---

## Prompt (kopieren und in neue Instanz einfügen)

```
Du übernimmst ein Forschungs- und Entwicklungsprojekt: Eine OSINT-Plattform zur Analyse historischer EU-Vergabedaten auf Unregelmäßigkeiten und Korruptionsrisiken, mit Fokus auf deutsche Vergaben.

## Kontext: Was bereits erledigt ist

In einer vorherigen Session wurde umfassend recherchiert. LIES ZUERST diese Dateien (in dieser Reihenfolge):

1. `docs/research/20260225-eu-vergabe-apis/research_report.md` — Synthese aller EU-Vergabe-APIs
2. `docs/research/20260225-eu-vergabe-apis/osint_vergabedaten_analyse.md` — OSINT-Strategie (Kern-Dokument!)
3. `docs/research/20260225-eu-vergabe-apis/wettbewerb_vergabe_tools.md` — 12 Wettbewerber analysiert
4. `docs/research/20260225-eu-vergabe-apis/mvp_vergabe_monitor.md` — MVP-Aufwand Alert-Service
5. `docs/research/20260225-eu-vergabe-apis/findings_ted_api.md` — TED API im Detail (Endpunkte, Felder, curl-Beispiele)

## Kern-Erkenntnisse aus der Vorrecherche

### Datenquellen (alle ohne API-Key nutzbar)

| API | URL | Scope | Format |
|-----|-----|-------|--------|
| TED Search API v3 | POST `https://api.ted.europa.eu/v3/notices/search` | EU-weit, >215k EUR | JSON |
| oeffentlichevergabe.de | REST API (Swagger verfügbar) | DE (Bund+Länder+Kommunen) | eForms/OCDS/CSV |
| OpenTender.eu | REST + Bulk Download | 35 EU-Länder, 17,5 Mio. Verträge | JSON/CSV |

### Bereits getestete TED-API-Calls (funktionieren live)

```bash
# IT-Ausschreibungen Deutschland, Feb 2026 (487 Treffer)
curl -s -X POST "https://api.ted.europa.eu/v3/notices/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "classification-cpv = 72000000 AND buyer-country = DEU AND publication-date >= 20260201",
    "fields": ["publication-number","buyer-name","notice-type","award-criterion-type-lot"],
    "limit": 3, "page": 1
  }'
```

### OpenTender DE-Daten (schnellster Einstieg)
- **652.505 Tenders**, 676.223 Awards, 662.939 Suppliers
- Zeitraum: 2006–2023
- Download: CSV (578 MB gz, ~3-4 GB entpackt)
- Lizenz: CC BY-NC-SA 4.0 (nur nicht-kommerziell!)
- Registry: https://data.open-contracting.org/en/publication/53

### Wettbewerbslage
- **Kein** kommerzieller Anbieter hat ein offenes API
- **Kein** Anbieter bietet Red-Flag-Analyse für deutsche Vergaben
- DIGIWHIST/OpenTender hat 9 Integrity Indicators, aber kein DE-spezifisches Dashboard
- Transparency International Red Flags deckt DE national NICHT ab
- Marktlücke: Erste öffentliche Red-Flag-Plattform spezifisch für deutsche Vergaben

### Impact-Zahlen
- ~5 Mrd. EUR/Jahr Procurement-Korruption in der EU (RAND Europe)
- DE Vergabevolumen: ~370 Mrd. EUR/Jahr
- Single-Bidder-Rate EU-Durchschnitt: 29% (steigend!)
- DE besonders verwundbar: dezentrales System, schwache Vergabestatistik

## Dein Auftrag: MVP in 4 Phasen

### Phase 1: Daten sammeln & verstehen (Woche 1-2)

**Ziel:** Einen definierten Teilbereich der OpenTender-DE-Daten herunterladen, explorieren und in Supabase laden.

**Scope-Empfehlung (eine der Optionen wählen):**
- Option A: **NRW** — größtes Vergabevolumen, ~50.000-80.000 Tenders
- Option B: **CPV 45 (Bauarbeiten)** — korruptionsanfälligster Sektor, ~120.000-150.000 Tenders bundesweit
- Option C: **2020-2023** — COVID-Zeitraum (verkürzte Verfahren, Notbeschaffung)

**Aufgaben:**
1. OpenTender DE Bulk-Download herunterladen und entpacken
2. Explorative Datenanalyse (Jupyter Notebook): Feldstruktur, Nullwerte, Verteilungen
3. Scope auf einen Teilbereich reduzieren (s. Optionen oben)
4. Datenqualitäts-Report erstellen

### Phase 2: Supabase + Embeddings (Woche 2-3)

**Ziel:** Daten in Supabase PostgreSQL laden, Organisationen deduplizieren, Embeddings generieren.

**DB-Schema (bereits designed, s. `osint_vergabedaten_analyse.md` Abschnitt 6.2):**
- `tenders` — Kern-Tabelle mit pgvector-Embedding-Spalten
- `awards` — Zuschläge mit Supplier-Referenz
- `organizations` — Deduplizierte Auftraggeber + Auftragnehmer
- `red_flag_scores` — Scoring-Ergebnisse pro Tender
- `org_relationships` — Netzwerk-Kanten (Buyer ↔ Supplier)

**Aufgaben:**
1. Supabase-Projekt anlegen (Pro-Plan, EU-Region Frankfurt)
2. Schema + Indizes erstellen (inkl. pgvector, pg_trgm, GIN)
3. ETL-Pipeline (Python): CSV → normalisiert → Supabase Batch-Insert
4. Entity Resolution: Organisationen deduplizieren (Name-Normalisierung + pg_trgm Similarity)
5. Embeddings generieren: Titel + Beschreibungen via OpenAI text-embedding-3-small → pgvector
6. Kosten: ~$25/Mo Supabase Pro + ~$2-4 einmalig für Embeddings

### Phase 3: Red-Flag-Algorithmen (Woche 3-5)

**Ziel:** DIGIWHIST-Indikatoren nachbauen, erweitern, und ein Composite-Scoring implementieren.

**9 Red Flags zu implementieren (Pseudocode bereits in `osint_vergabedaten_analyse.md` Abschnitt 7):**

| # | Red Flag | Methode | Schwierigkeit |
|---|----------|---------|---------------|
| 1 | Single Bidder | `num_bids == 1` | Einfach |
| 2 | Kurze Fristen | Abweichung vom CPV-Median | Einfach |
| 3 | Verfahrenswechsel | `procedure_type != 'open'` | Einfach |
| 4 | Repeat Winner | Buyer-Supplier-Paar-Häufigkeit | Mittel |
| 5 | Preisanomalien | `award_value / estimated_value` Ratio | Mittel |
| 6 | Auftragssplitting | Cluster: gleicher Buyer + CPV, Summe > Schwellenwert | Mittel |
| 7 | Copy-Paste-Specs | Embedding-Similarity > 0.95 über Behördengrenzen | Mittel |
| 8 | Netzwerk-Cluster | NetworkX Betweenness Centrality | Schwer |
| 9 | Fehlende Felder | Anzahl Nullwerte als Signal | Einfach |

**Composite Score (gewichtet):**
```python
weights = {
    'single_bidder': 0.25, 'short_deadline': 0.15,
    'procedure_risk': 0.15, 'price_anomaly': 0.15,
    'repeat_winner': 0.15, 'splitting_risk': 0.10,
    'network_risk': 0.05
}
```

**Zusätzliche Analytics:**
- Anomaly Detection: Isolation Forest (scikit-learn) auf Preis/Fristen/Bieterzahl
- Netzwerk-Analyse: NetworkX Graphen, Betweenness Centrality → verdächtige Broker-Rollen
- Embedding-Suche: pgvector für Copy-Paste-Ausschreibungen über Behördengrenzen

### Phase 4: Validierung & Dashboard (Woche 5-8)

**Ziel:** False Positives filtern, Top-50 High-Risk Cases manuell reviewen, einfaches Dashboard bauen.

**False-Positive-Filter:**
- Rahmenverträge erklären Repeat-Winner → taggen + Scoring anpassen
- Nischen-CPV (Spezialgeräte) erklärt Single-Bidder → CPV-Kontext-Kalibrierung
- COVID-Zeitraum (2020-2021) → separate Baseline
- Top-5% als "High Risk" taggen, Top-50 manuell reviewen

**Erwartete Ergebnisse:**
- ~80.000 Records gesamt (je nach Scope)
- ~4.000-6.000 High-Risk (5-8%)
- ~400-1.200 echte Irregularitäten (10-30% der High-Risk)
- ~40-120 schwerwiegend (1-3%)

**Dashboard (Next.js, da KI-Richtlinien-Wiki bereits Next.js nutzt):**
- Red-Flag-Explorer: Sortieren/Filtern nach Score, CPV, Region, Zeitraum
- Tender-Detailansicht: Alle Scores + Begründung
- Netzwerk-Visualisierung: Buyer-Supplier-Graph (D3.js oder Sigma.js)
- Ähnlichkeitssuche: "Zeige mir ähnliche Ausschreibungen" via Embedding

## Technische Randbedingungen

- **Sprache:** Code-Kommentare Deutsch, Variablen/Funktionen Englisch
- **Python:** 3.11+ (pip, venv) — für ETL, Scoring, ML
- **Node.js:** 24+ — für Dashboard (Next.js)
- **DB:** Supabase (PostgreSQL + pgvector, EU-Region)
- **Embeddings:** OpenAI text-embedding-3-small (günstigster, 1536 Dimensionen)
- **ML:** scikit-learn (Isolation Forest), NetworkX (Graph-Analyse)
- **Dashboard:** Next.js 15+ / shadcn/ui / Tailwind v4
- **Git:** Conventional Commits, eigenes Repo (nicht im KI-Richtlinien-Repo)
- **Budget:** ~$50-100/Monat Infrastruktur

## Rechtliches

- TED-Daten: Frei nutzbar, auch kommerziell (EU Reuse Decision 2011/833/EU)
- OpenTender DE: CC BY-NC-SA 4.0 — **NUR nicht-kommerziell!** Für kommerziell: TED direkt nutzen
- DSGVO: Vergabedaten = Firmennamen (i.d.R. keine natürlichen Personen). Einzelunternehmer/GF-Namen = personenbezogen → Zweckbindung beachten
- Red-Flag-Score ≠ Beschuldigung → klare Disclaimer in jedem Output

## Referenz-Literatur (aus Vorrecherche)

- Fazekas & Kocsis (2017): "Uncovering high-level corruption" — Basis für DIGIWHIST
- Ferrali et al. (2022): "Corruption red flags in Italian tenders" (EPJ Data Science)
- ArXiv (2023): "Automatic Procurement Fraud Detection with ML" — 9-Feature-Modell
- OCP (2024): "Red Flags in Public Procurement" — Praxisleitfaden
- CorruptionData.eu (2025): Deliverable 9.1

## Erwarteter Output

1. **Explorativer Notebook** (`notebooks/01_exploration.ipynb`) — Datenqualität, Verteilungen
2. **ETL-Pipeline** (`scripts/etl/`) — CSV → Supabase, Entity Resolution, Embeddings
3. **Scoring-Engine** (`scripts/scoring/`) — Red-Flag-Algorithmen + Composite Score
4. **Validierungs-Report** (`docs/validation_report.md`) — Top-50 Cases, False-Positive-Rate
5. **Dashboard** (`dashboard/`) — Next.js App mit Red-Flag-Explorer + Netzwerk-Viz

## Erste Aktion

Beginne mit Phase 1: Lade die OpenTender-DE-Daten herunter und erstelle ein Jupyter Notebook für explorative Datenanalyse. Frage mich vorab, welchen Scope (NRW, CPV 45, oder COVID-Zeitraum) ich bevorzuge.
```

---

## Checkliste vor dem Start

- [ ] Neues Git-Repo anlegen (z.B. `vergabe-osint/`)
- [ ] Python 3.11+ venv einrichten
- [ ] Supabase-Projekt anlegen (Pro-Plan, EU Frankfurt)
- [ ] OpenAI API-Key bereithalten (für Embeddings)
- [ ] Diesen Prompt in neue Claude-Code-Instanz einfügen

## Geschätzter Aufwand

| Phase | Wochen | Aufgaben |
|-------|--------|----------|
| 1: Daten sammeln & verstehen | 1-2 | Download, EDA, Scope definieren |
| 2: Supabase + Embeddings | 2-3 | Schema, ETL, Entity Resolution, Embeddings |
| 3: Red-Flag-Algorithmen | 3-5 | 9 Indikatoren, Anomaly Detection, Netzwerk |
| 4: Validierung & Dashboard | 5-8 | False-Positive-Filter, Top-50 Review, Next.js UI |

**Gesamt: 6-8 Wochen Teilzeit, ~$50-100/Monat Infrastruktur**

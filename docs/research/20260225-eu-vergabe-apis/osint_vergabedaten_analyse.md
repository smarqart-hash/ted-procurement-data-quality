# OSINT-Analyse: Historische EU-Vergabedaten auf Missbrauch untersuchen

> Recherche vom 25.02.2026 | Datengetriebene Korruptionserkennung in Public Procurement

---

## 1. Bestehende Projekte und Akteure

### 1.1 DIGIWHIST / OpenTender.eu

Das wichtigste Referenzprojekt. Horizon-2020-finanziert, entwickelt am Government Transparency Institute (Budapest) und der Universität Cambridge.

- **OpenTender.eu**: Portal mit Vergabedaten aus 35 Jurisdiktionen
- **9 Integrity Indicators** + 1 Average Integrity Score pro Vergabe
- 3 neue Indikatoren seit 2024 (iMonitor-Erweiterung)
- Daten für IT, LT, RO, ES wöchentlich/monatlich aktualisiert
- **Open Source**: [github.com/okfde/opentender.eu](https://github.com/okfde/opentender.eu)
- Akademische Grundlage: Mihaly Fazekas et al. "Uncovering high-level corruption" (2017)

**Stärke**: Fertige Integrity-Scores als Benchmark. Man muss das Rad nicht neu erfinden.

### 1.2 Transparency International — Integrity Watch Red Flags

- **integritywatch.eu/redflags**: Echtzeit-Monitoring von EU-Vergabeverfahren
- ~40.000 EU-Budget-finanzierte Verträge
- ~320.000 nationale Verträge (BG, GR, IT, LT, LV, PL, PT, RO, SI)
- Red-Flag-Scoring auf Verfahrensebene
- Deutschland NICHT in den nationalen Daten enthalten (nur EU-Schwellenwert-Vergaben via TED)

### 1.3 OCCRP (Organized Crime and Corruption Reporting Project)

- **Aleph**: Investigative Datenplattform mit 1.000+ Quellen aus 180+ Ländern
- Company Registries, Court Records, Leaked Documents
- Impact: $9,6 Mrd. Strafen/Beschlagnahmungen, 611 Verhaftungen
- Vergabe-Recherchen v.a. im COVID-Beschaffungskontext
- Nützlich für: Cross-Referencing von Auftragnehmern gegen PEP-Listen und Firmennetzwerke

### 1.4 EU OLAF (Europäisches Amt für Betrugsbekämpfung)

- **Anti-Fraud Knowledge Centre**: Katalog von Red-Flag-Methoden und Good Practices
- "Early Warning Red Flags" als Referenzdokument
- Fokus auf EU-Fonds (Kohäsion, Agrar, Recovery Fund)
- Nicht öffentlich zugänglich für Batch-Analyse, aber Methodik dokumentiert

### 1.5 Journalistische Projekte

| Akteur | Fokus | Methode |
|--------|-------|---------|
| **Correctiv** (DE) | Investigativ-Recherche, keine spezifische Vergabe-Unit | Datengetrieben, aber thematisch breiter (CumEx, Rechtsextremismus) |
| **ICIJ** | Grenzüberschreitende Finanzflüsse | Leaked Data (Panama/Pandora Papers), weniger Vergabefokus |
| **Follow the Money** (NL) | Geldflüsse in NL/EU | Starke Procurement-Recherche, niederländische Daten |
| **GIJN** | Netzwerk für investigativen Journalismus | Methodenwissen, Trainings, "Following the Money"-Guides |

### 1.6 Akademische Forschung

- **Fazekas & Kocsis (2017)**: Corruption Risk Indicators aus TED-Daten, Basis für DIGIWHIST
- **Ferrali et al. (2022)**: "Corruption red flags in Italian calls for tenders" (EPJ Data Science) — ML-basierte Red-Flag-Erkennung
- **CorruptionData.eu (2025)**: EU-Forschungsprojekt, Deliverable 9.1 zu Corruption Risk in EU
- **Open Contracting Partnership (2024)**: "Red Flags in Public Procurement" — Praxisleitfaden
- **ArXiv (2023)**: "Automatic Procurement Fraud Detection with Machine Learning" — 9-Feature-Modell pro Vergabeevent

---

## 2. Red Flags und Muster

### 2.1 Verfahrens-Red-Flags (aus Literatur konsolidiert)

| Red Flag | Beschreibung | Erkennungsmethode |
|----------|--------------|-------------------|
| **Single Bidder** | Nur 1 Bieter bei Ausschreibung | `num_bids == 1` — EU-Durchschnitt: 29%! |
| **Kurze Fristen** | Ungewöhnlich kurze Bewerbungsfrist | `submission_deadline - publication_date < threshold` |
| **Verfahrenswechsel** | Offenes Verfahren → Verhandlungsverfahren | `procedure_type` wechselt oder ist non-open |
| **Keine Veröffentlichung** | Call for Tenders nicht publiziert | Fehlende Notice in TED |
| **Auftragssplitting** | Aufträge knapp unter EU-Schwellenwert | Cluster-Analyse: gleicher Auftraggeber + gleicher CPV + Summe > Schwellenwert |
| **Wiederholte Vergabe** | Gleicher Auftragnehmer gewinnt systematisch | `buyer_id + supplier_id` Häufigkeitsanalyse |
| **Preisanomalien** | Endpreis >> Schätzwert oder Endpreis << Schätzwert | `final_price / estimated_price` Ratio |
| **Subjektive Kriterien** | Schwer quantifizierbare Bewertungskriterien | NLP auf Award Criteria Text |
| **Nachtragsexplosion** | Vertragswert steigt nach Vergabe erheblich | `amendment_value / original_value` Ratio |

### 2.2 Netzwerk-Red-Flags

| Red Flag | Beschreibung | Erkennungsmethode |
|----------|--------------|-------------------|
| **Buyer-Supplier-Cluster** | Geschlossene Vergabekreise | Graph Analysis: stark verbundene Subgraphen |
| **Drehtür-Effekt** | Personen wechseln zwischen Auftraggeber und Auftragnehmer | PEP/Handelsregister-Abgleich (schwer automatisierbar) |
| **Shell-Company-Patterns** | Auftragnehmer ohne echte Geschäftstätigkeit | Firmendatenabgleich: Alter, Mitarbeiterzahl, Umsatz |
| **Geographische Anomalien** | Auftragnehmer aus weit entfernten Regionen gewinnt lokale Vergabe | Distanzberechnung Buyer ↔ Supplier |
| **Subunternehmer-Ketten** | Tatsächliche Leistung durch andere Firma | In TED-Daten nur teilweise abgebildet |

### 2.3 DIGIWHIST Integrity Indicators (die 9+3)

1. Single Bidder Indicator
2. Call for Tender Publication
3. Procedure Type
4. Decision Period (Zeit bis Zuschlag)
5. Advertisement Period (Frist für Bieter)
6. Number of Key Missing Fields
7. Tax Haven Supplier
8. Contract Modification Indicator
9. Cooperative Procurement Indicator
10. *(neu)* Framework Agreement Risk
11. *(neu)* Subcontracting Risk
12. *(neu)* Electronic Submission Indicator

---

## 3. Datenquellen und Volumina

### 3.1 TED (Tenders Electronic Daily) — Primärquelle

| Eigenschaft | Detail |
|-------------|--------|
| **URL** | [data.ted.europa.eu](https://data.ted.europa.eu/) |
| **Abdeckung** | EU/EWR, oberhalb EU-Schwellenwerte |
| **Zeitraum** | Ab 1993 (FTP), strukturiert ab 2006 |
| **Zugang** | SPARQL Endpoint, REST API, CSV Bulk Download, XML Bulk |
| **Format** | RDF (SPARQL), XML, CSV, eForms (ab Nov 2022) |
| **API Docs** | [docs.ted.europa.eu/api](https://docs.ted.europa.eu/api/latest/index.html) |
| **GitHub** | [github.com/OP-TED](https://github.com/OP-TED) |
| **Lizenz** | Open Data (Reuse Decision 2011/833/EU) — frei für alle Zwecke |

### 3.2 OpenTender Deutschland — Aufbereitete Daten

| Eigenschaft | Detail |
|-------------|--------|
| **URL** | [data.open-contracting.org/en/publication/53](https://data.open-contracting.org/en/publication/53) |
| **Records** | **652.505 Tenders**, 676.223 Awards, 1.317.769 Parteien |
| **Zeitraum** | Januar 2006 — November 2023 |
| **Items** | 1.767.874 Tender Items, 486.985 Award Items |
| **Suppliers** | 662.939 Supplier-Records |
| **Dokumente** | 1.928.724 verknüpfte Dokumente |
| **Download** | JSON (485 MB gz), CSV (578 MB gz), XLSX (9-78 MB/Jahr) |
| **Format** | OCDS (Open Contracting Data Standard) |
| **Lizenz** | CC BY-NC-SA 4.0 — **nur nicht-kommerziell!** |

### 3.3 Weitere Quellen

| Quelle | Nutzen | Zugang |
|--------|--------|--------|
| **bund.de** | Deutsche Vergaben unterhalb EU-Schwellenwert | Kein Bulk-Export, Scraping nötig |
| **Vergabe.NRW / service.bund.de** | Länderspezifische Vergabeplattformen | Fragmentiert, kein einheitliches API |
| **Handelsregister** | Firmendaten für Supplier-Enrichment | Teilweise via offeneregister.de |
| **North Data** | Firmenverbindungen, Bilanzen | Kommerziell, API verfügbar |
| **Transparenzregister** | Wirtschaftlich Berechtigte | Seit 2022 teilweise öffentlich |
| **OCCRP Aleph** | Cross-Referencing gegen PEP/Sanctions | [aleph.occrp.org](https://aleph.occrp.org/) |

---

## 4. Rechtliche Bewertung

### 4.1 Open Data = Frei analysierbar?

**Ja, mit Einschränkungen:**

| Aspekt | Bewertung |
|--------|-----------|
| **TED-Daten** | Frei nutzbar (Reuse Decision 2011/833/EU), auch kommerziell |
| **OpenTender DE** | CC BY-NC-SA 4.0 — **nur nicht-kommerziell**, Attribution + ShareAlike Pflicht |
| **DSGVO** | Vergabedaten enthalten i.d.R. Firmennamen (keine natürlichen Personen) — unproblematisch. **Aber**: Einzelunternehmer, Geschäftsführer-Namen = personenbezogen → Zweckbindung beachten |
| **Presserecht** | Investigative Veröffentlichung geschützt durch Art. 5 GG (Pressefreiheit) |
| **Wettbewerbsrecht** | Kein Problem bei Open Data, aber vorsicht bei Scraping proprietärer Quellen |
| **Veröffentlichung** | Red-Flag-Score ist keine Beschuldigung — klare Disclaimer nötig |

### 4.2 Empfehlung

- **Phase 1 (Forschung)**: TED + OpenTender = rechtlich unbedenklich
- **Phase 2 (Veröffentlichung)**: Juristischen Review vor Namensnennung
- **Phase 3 (Kommerziell)**: TED direkt nutzen (nicht OpenTender wegen NC-Lizenz)

---

## 5. Impact-Potenzial

### 5.1 Dimension des Problems

| Kennzahl | Wert | Quelle |
|----------|------|--------|
| EU Public Procurement Volumen | ~2 Billionen EUR/Jahr | EU-Kommission |
| Korruptionskosten Procurement EU27 (2016-2021) | 29,6 Mrd. EUR kumuliert (~5 Mrd./Jahr) | RAND Europe |
| Gesamtkosten Korruption EU | bis 990 Mrd. EUR/Jahr | RAND 2016 |
| Deutschland BIP-Verlust durch Korruption | >104 Mrd. EUR/Jahr | RAND Europe |
| DE Vergabevolumen | ~370 Mrd. EUR/Jahr | ERCAS/Pippidi |
| Single-Bidder-Rate EU-Durchschnitt | 29% (steigend) | Transparency International |
| Single-Bidder-Rate Ungarn | >50% | Fazekas et al. |

### 5.2 Deutschland-spezifische Schwachstellen

1. **Dezentrales System**: 16 Bundesländer + Kommunen = fragmentierte Vergabepraxis
2. **Unter-Schwellenwert-Vergaben**: Geringe Transparenz, kein TED-Eintrag
3. **Wenig E-Procurement**: Niedrigere Digitalisierung als skandinavische Länder
4. **Keine zentrale Vergabestatistik**: Im Gegensatz zu Italien, Rumänien oder Litauen
5. **Bausektor**: Traditionell korruptionsanfällig (ca. 40% des Vergabevolumens)

### 5.3 Bekannte aufgedeckte Fälle in DE

- **Berliner Flughafen BER**: Massive Kostensteigerungen, Vergabe-Irregularitäten
- **Maut-Desaster (Toll Collect / PKW-Maut)**: Vergabeprozess-Versagen
- **Masken-Deals COVID**: Überhöhte Preise, verkürzte Verfahren, politische Verbindungen
- **Kommunale Bauaufträge**: Regelmäßig BKA-Lageberichte zu Baukorruption

---

## 6. Technische Architektur für ein MVP

### 6.1 Stack-Übersicht

```
┌─────────────────────────────────────────────┐
│              Frontend (Next.js)              │
│   Dashboard, Red-Flag-Explorer, Network-    │
│   Visualisierung                            │
├─────────────────────────────────────────────┤
│              API Layer (Python)              │
│   FastAPI, Scoring Engine, NLP Pipeline     │
├──────────────┬──────────────────────────────┤
│  Supabase    │  Analytics                   │
│  PostgreSQL  │  - pgvector (Embeddings)     │
│  + pgvector  │  - PostGIS (Geodaten)        │
│              │  - pg_trgm (Fuzzy Matching)  │
├──────────────┴──────────────────────────────┤
│           Data Pipeline (Python)            │
│   ETL, Embedding-Generation, Scoring       │
└─────────────────────────────────────────────┘
```

### 6.2 Datenbank-Schema (Supabase/PostgreSQL)

```sql
-- Kern-Tabellen
CREATE TABLE tenders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ted_id TEXT UNIQUE,                    -- TED Referenz
  title TEXT,
  title_embedding VECTOR(1536),          -- OpenAI text-embedding-3-small
  description TEXT,
  description_embedding VECTOR(1536),
  buyer_id UUID REFERENCES organizations(id),
  cpv_code TEXT,                         -- Common Procurement Vocabulary
  estimated_value NUMERIC,
  currency TEXT DEFAULT 'EUR',
  procedure_type TEXT,                   -- open, restricted, negotiated, ...
  publication_date DATE,
  submission_deadline DATE,
  award_date DATE,
  num_bids INTEGER,
  country TEXT DEFAULT 'DE',
  nuts_code TEXT,                        -- NUTS-Region (DE111, DE712, ...)
  raw_data JSONB,                        -- Originaldaten
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE awards (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tender_id UUID REFERENCES tenders(id),
  supplier_id UUID REFERENCES organizations(id),
  award_value NUMERIC,
  currency TEXT DEFAULT 'EUR',
  award_date DATE,
  is_subcontracted BOOLEAN DEFAULT FALSE,
  raw_data JSONB
);

CREATE TABLE organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT,
  name_normalized TEXT,                  -- Fuzzy-Matching-Basis
  country TEXT,
  nuts_code TEXT,
  address TEXT,
  org_type TEXT,                         -- buyer, supplier, both
  external_ids JSONB,                    -- Handelsregister, DUNS, etc.
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Red-Flag-Scoring
CREATE TABLE red_flag_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tender_id UUID REFERENCES tenders(id),
  single_bidder FLOAT DEFAULT 0,         -- 0-1
  short_deadline FLOAT DEFAULT 0,
  procedure_risk FLOAT DEFAULT 0,
  price_anomaly FLOAT DEFAULT 0,
  repeat_winner FLOAT DEFAULT 0,
  splitting_risk FLOAT DEFAULT 0,
  network_risk FLOAT DEFAULT 0,
  composite_score FLOAT DEFAULT 0,       -- Gewichteter Gesamtscore
  computed_at TIMESTAMPTZ DEFAULT NOW()
);

-- Netzwerk-Kanten
CREATE TABLE org_relationships (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_a UUID REFERENCES organizations(id),
  org_b UUID REFERENCES organizations(id),
  relationship_type TEXT,                -- 'awarded_to', 'co_bid', 'subcontracted'
  weight INTEGER DEFAULT 1,              -- Häufigkeit
  first_seen DATE,
  last_seen DATE
);

-- Indizes
CREATE INDEX idx_tenders_buyer ON tenders(buyer_id);
CREATE INDEX idx_tenders_cpv ON tenders(cpv_code);
CREATE INDEX idx_tenders_nuts ON tenders(nuts_code);
CREATE INDEX idx_tenders_date ON tenders(publication_date);
CREATE INDEX idx_awards_supplier ON awards(supplier_id);
CREATE INDEX idx_title_embedding ON tenders USING ivfflat (title_embedding vector_cosine_ops);
CREATE INDEX idx_org_name_trgm ON organizations USING gin (name_normalized gin_trgm_ops);
```

### 6.3 Analytics-Methoden

| Methode | Tool | Anwendung |
|---------|------|-----------|
| **Rule-Based Scoring** | SQL/Python | DIGIWHIST-Indikatoren nachbauen |
| **Anomaly Detection** | scikit-learn (Isolation Forest, LOF) | Preis-/Fristen-Ausreißer |
| **Network Analysis** | NetworkX / neo4j | Buyer-Supplier-Cluster, Betweenness Centrality |
| **NLP / Embeddings** | OpenAI Embeddings + pgvector | Ähnliche Ausschreibungstexte finden (Copy-Paste-Specs) |
| **Time Series** | pandas + statsmodels | Saisonale Muster, Trend-Breaks |
| **Supervised ML** | XGBoost / LightGBM | Training auf bekannten Korruptionsfällen (wenn Labels vorhanden) |
| **Entity Resolution** | dedupe (Python) / pg_trgm | Gleiche Organisation unter verschiedenen Namen erkennen |
| **Geospatial** | PostGIS | Distanz Buyer ↔ Supplier, regionale Cluster |

---

## 7. Konkrete Teststrategie: Schritt-für-Schritt

### Phase 1: Daten sammeln (Woche 1-2)

**Scope-Definition:**
- **Geographie**: Ein Bundesland (Empfehlung: NRW — größtes Vergabevolumen) ODER ein CPV-Bereich (Empfehlung: CPV 45 = Bauarbeiten, korruptionsanfälligster Sektor)
- **Zeitraum**: 2018-2023 (5 Jahre, pre-/post-COVID)
- **Geschätztes Volumen**: ~50.000-80.000 Tenders für NRW, ~120.000-150.000 für CPV 45 bundesweit

**Datenquellen:**
```bash
# Option A: OpenTender Bulk Download (schnellster Start)
# CSV für DE: ~578 MB komprimiert, ~3-4 GB entpackt
wget https://data.open-contracting.org/[...]/germany_ocds.csv.tar.gz
tar -xzf germany_ocds.csv.tar.gz

# Option B: TED SPARQL (flexibler, aktuellere Daten)
# Beispiel-Query für NRW Bauaufträge 2018-2023
curl -X POST https://data.ted.europa.eu/sparql \
  -H "Content-Type: application/sparql-query" \
  -d "SELECT ?notice ?title ?buyer ?value
      WHERE {
        ?notice epo:hasCountry <http://publications.europa.eu/resource/authority/country/DEU> ;
                epo:hasCPV <http://data.europa.eu/cpv/cpv/45000000> ;
                epo:hasPublicationDate ?date .
        FILTER(?date >= '2018-01-01' && ?date <= '2023-12-31')
      } LIMIT 10000"

# Option C: TED CSV Bulk (einfachster Einstieg)
# Verfügbar auf data.europa.eu — jährliche CSVs
```

**Aufwand**: ~2-3 Tage für Download + Parsing + Laden in Supabase

### Phase 2: In Supabase laden (Woche 2-3)

```python
# ETL-Pipeline (Python)
import pandas as pd
from supabase import create_client
import openai

# 1. CSV parsen und normalisieren
df = pd.read_csv("main.csv", low_memory=False)

# 2. Organisationen deduplizieren
#    - Name normalisieren (Lowercase, Rechtsform entfernen)
#    - pg_trgm Similarity > 0.8 → Merge-Kandidaten
#    - dedupe-Library für ML-basierte Deduplizierung

# 3. In Supabase laden (Batch-Insert)
#    - tenders: ~80.000 Records
#    - awards: ~85.000 Records
#    - organizations: ~40.000 Records (nach Dedup)

# 4. Embeddings generieren (nur Titel, ~$2-4 für 80k Records)
for batch in chunks(tenders, 100):
    embeddings = openai.embeddings.create(
        model="text-embedding-3-small",
        input=[t.title for t in batch]
    )
    # In pgvector speichern
```

**Kosten-Schätzung:**
- Supabase Pro: $25/Monat (8 GB DB, pgvector inkl.)
- OpenAI Embeddings: ~$2-4 für 80.000 Titel
- Compute: Lokaler Rechner reicht für MVP

### Phase 3: Red-Flag-Algorithmen (Woche 3-5)

**Schritt 3a: Rule-Based Scoring (DIGIWHIST-Nachbau)**

```python
def score_single_bidder(tender) -> float:
    """1.0 wenn nur 1 Bieter, 0.0 wenn > 3 Bieter"""
    if tender.num_bids == 1:
        return 1.0
    elif tender.num_bids == 2:
        return 0.5
    return 0.0

def score_short_deadline(tender) -> float:
    """Score basierend auf Abweichung von Median-Frist im CPV-Bereich"""
    median_days = get_median_deadline(tender.cpv_code)
    actual_days = (tender.submission_deadline - tender.publication_date).days
    if actual_days < median_days * 0.5:
        return 1.0
    elif actual_days < median_days * 0.75:
        return 0.5
    return 0.0

def score_repeat_winner(tender, award) -> float:
    """Score basierend auf Häufigkeit der Buyer-Supplier-Kombination"""
    pair_count = count_awards(tender.buyer_id, award.supplier_id, years=5)
    total_awards = count_buyer_awards(tender.buyer_id, years=5)
    ratio = pair_count / max(total_awards, 1)
    if ratio > 0.5:
        return 1.0
    elif ratio > 0.3:
        return 0.7
    elif ratio > 0.15:
        return 0.4
    return 0.0

def composite_score(scores: dict) -> float:
    """Gewichteter Gesamtscore"""
    weights = {
        'single_bidder': 0.25,
        'short_deadline': 0.15,
        'procedure_risk': 0.15,
        'price_anomaly': 0.15,
        'repeat_winner': 0.15,
        'splitting_risk': 0.10,
        'network_risk': 0.05,
    }
    return sum(scores[k] * weights[k] for k in weights)
```

**Schritt 3b: Anomaly Detection**

```python
from sklearn.ensemble import IsolationForest
import networkx as nx

# Preis-Anomalien
features = df[['estimated_value', 'award_value', 'num_bids', 'deadline_days']]
clf = IsolationForest(contamination=0.05, random_state=42)
df['anomaly_score'] = clf.fit_predict(features)

# Netzwerk-Analyse
G = nx.Graph()
for _, award in awards.iterrows():
    G.add_edge(award.buyer_id, award.supplier_id, weight=award.award_value)

# Verdächtige Cluster: hohe Betweenness Centrality = Broker-Rolle
centrality = nx.betweenness_centrality(G, weight='weight')
top_brokers = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:50]
```

**Schritt 3c: Embedding-basierte Ähnlichkeitssuche**

```sql
-- Copy-Paste-Ausschreibungen finden (fast identische Texte → abgesprochene Specs?)
SELECT a.ted_id, b.ted_id,
       1 - (a.title_embedding <=> b.title_embedding) AS similarity,
       a.buyer_id, b.buyer_id
FROM tenders a, tenders b
WHERE a.id < b.id
  AND a.buyer_id != b.buyer_id
  AND 1 - (a.title_embedding <=> b.title_embedding) > 0.95
ORDER BY similarity DESC
LIMIT 100;
```

### Phase 4: Ergebnisse validieren (Woche 5-6)

**False-Positive-Filter:**

1. **Kontextprüfung**: Single-Bidder bei Nischen-CPV (Spezialgeräte) = normal, bei Standard-CPV (Büromaterial) = verdächtig
2. **Rahmenverträge ausschließen**: Wiederholte Vergaben an gleichen Supplier oft durch Rahmenvertrag erklärt
3. **Notfallvergaben taggen**: COVID-Zeitraum, Hochwasser 2021 etc. → andere Baseline
4. **Schwellenwert-Kalibrierung**: Top-5% als "High Risk" taggen, manuell die Top-50 reviewen
5. **Cross-Validation**: Ergebnisse gegen DIGIWHIST Integrity Scores abgleichen

**Erwartete Ergebnisse:**

| Metrik | Schätzung |
|--------|-----------|
| Records gesamt | ~80.000 |
| High-Risk (Composite > 0.7) | ~4.000-6.000 (5-8%) |
| Davon echte Irregularitäten | ~400-1.200 (10-30% der High-Risk) |
| Davon schwerwiegend | ~40-120 (1-3% der High-Risk) |

---

## 8. Differenzierung und Positionierung

### 8.1 Was existiert vs. was fehlt

| Existiert | Fehlt / Opportunity |
|-----------|---------------------|
| OpenTender Integrity Scores (EU-weit) | **Deutschland-spezifischer Tiefgang** (Unter-Schwellenwert, Länder) |
| TI Red Flags (EU-Budget) | **Kommunale Vergaben** (nicht in TED) |
| Akademische Papers | **Journalistisch aufbereitete Ergebnisse** |
| OLAF (intern, nicht öffentlich) | **Öffentlich zugängliches Dashboard** für DE |
| Statische Reports | **Echtzeit-Monitoring** mit Alerting |

### 8.2 Mögliche USPs

1. **DE-Fokus**: Erste öffentliche Red-Flag-Plattform spezifisch für deutsche Vergaben
2. **Embedding-Search**: Ähnliche Ausschreibungstexte über Behördengrenzen hinweg finden
3. **Netzwerk-Visualisierung**: Buyer-Supplier-Graphen interaktiv explorieren
4. **Journalismus-Tool**: Self-Service für Journalisten (nicht nur für Forscher)
5. **Unter-Schwellenwert**: Langfristig auch bund.de/Länderdaten integrieren

---

## 9. Risiken und Limitationen

| Risiko | Mitigation |
|--------|-----------|
| **False Positives** zu hoch → Reputationsschaden | Klar kommunizieren: "Risiko-Indikator, kein Beweis" |
| **Datenqualität** in TED lückenhaft | Fehlende Felder als eigenen Indikator nutzen (DIGIWHIST-Ansatz) |
| **Unter-Schwellenwert** nicht abgedeckt | MVP auf EU-Schwellenwert fokussieren, später erweitern |
| **Kein Ground Truth** für Labels | Unsupervised Methods (Anomaly Detection) + manuelle Validierung |
| **Rechtliche Risiken** bei Veröffentlichung | Juristischen Review vor Namensnennung, Disclaimer |
| **Wartungsaufwand** | eForms-Umstellung erfordert Parser-Update |
| **Skalierung** | Supabase Free/Pro reicht für DE, für EU-weit größere Infra nötig |

---

## 10. Fazit und Empfehlung

**Das Feld ist reif für einen Deutschland-spezifischen OSINT-Ansatz.** Die Infrastruktur existiert (TED Open Data, SPARQL, OCDS), die Methodik ist akademisch validiert (DIGIWHIST, Fazekas), und das Problem ist massiv (geschätzt 5 Mrd. EUR/Jahr EU-weit in Procurement-Korruption).

**Empfohlener Einstieg:**
1. OpenTender DE-Daten laden (652k Records, 578 MB) → schnellster Start
2. DIGIWHIST Integrity Indicators nachbauen → Validierung gegen vorhandene Scores
3. Embedding-Suche als Differenzierungsmerkmal aufbauen
4. Netzwerk-Analyse für Buyer-Supplier-Cluster
5. Ergebnisse mit 2-3 Journalisten validieren lassen

**Zeitaufwand MVP**: 6-8 Wochen Teilzeit, ~$50-100 Infrastrukturkosten

---

## Quellen

### Plattformen und Tools
- [OpenTender.eu](https://opentender.eu/) — DIGIWHIST Vergabedaten-Portal
- [TED Open Data Service](https://data.ted.europa.eu/) — EU SPARQL Endpoint
- [TED API Docs](https://docs.ted.europa.eu/api/latest/index.html) — REST API
- [OpenTender DE auf OCP Registry](https://data.open-contracting.org/en/publication/53) — 652k Records
- [TED CSV auf data.europa.eu](https://data.europa.eu/data/datasets/ted-csv?locale=en) — Bulk Download
- [Integrity Watch Red Flags](http://redflags.integritywatch.eu/) — Transparency International
- [OCCRP Aleph](https://aleph.occrp.org/) — Investigative Datenplattform
- [GitHub OP-TED](https://github.com/OP-TED) — TED Open Source Tools

### Forschung und Reports
- [iMonitor: Extended OpenTender Framework (2024)](https://imonitor.govtransparency.eu/2024/03/05/corruption-risk-indicators-in-public-procurement-an-extended-opentender-eu-framework/)
- [iMonitor: Civic Monitoring with OpenTender (2024)](https://imonitor.govtransparency.eu/2024/05/07/empowering-civic-monitoring-identifying-low-integrity-contracts-with-opentender-eu/)
- [DIGIWHIST Research Papers](https://digiwhist.eu/resources/research-and-policy-papers/)
- [Ferrali et al.: Corruption Red Flags in Italian Tenders (EPJ Data Science, 2022)](https://epjdatascience.springeropen.com/articles/10.1140/epjds/s13688-022-00325-x)
- [CorruptionData.eu Deliverable 9.1 (2025)](https://corruptiondata.eu/wp-content/uploads/2025/05/D9.1_updated_June242025_ip.pdf)
- [Open Contracting: Red Flags Guide (2024)](https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf)
- [ArXiv: Automatic Procurement Fraud Detection with ML (2023)](https://arxiv.org/abs/2304.10105)
- [EPJ Data Science: Fraud Detection Systematic Mapping (2025)](https://link.springer.com/article/10.1140/epjds/s13688-025-00569-3)
- [EU Anti-Fraud Knowledge Centre: Early Warning Red Flags](https://antifraud-knowledge-centre.ec.europa.eu/library-good-practices-and-case-studies/good-practices/early-warning-red-flags_en)

### Impact und Kosten
- [RAND Europe: Cost of Corruption (2016)](https://www.rand.org/news/press/2016/03/22.html)
- [RAND Europe: Quantitative Analysis (2023)](https://www.rand.org/randeurope/research/projects/2023/quantitative-analysis-of-costs-of-corruption.html)
- [ERCAS: Germany Country Profile](https://www.againstcorruption.eu/countries/germany/)
- [Greens/EFA: Costs of Corruption](https://www.greens-efa.eu/en/article/document/the-costs-of-corruption-across-the-european-union)
- [EU Public Procurement Data Space (PPDS)](https://single-market-economy.ec.europa.eu/single-market/public-procurement/digital-procurement/public-procurement-data-space-ppds_en)

### Journalismus
- [GIJN: Following the Money](https://gijn.org/resource/introduction-investigative-journalism-following-money/)
- [GIJN: Researching Government Contracts for COVID-19](https://gijn.org/stories/researching-government-contracts-for-covid-19-spending/)
- [Correctiv.org](https://correctiv.org/en/correctiv-investigations-in-the-public-interest/)

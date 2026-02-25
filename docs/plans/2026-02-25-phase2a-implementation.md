# Phase 2a: Entity Resolution + Schema + ETL-Vorbereitung — Implementierungsplan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Lokale Vorbereitung fuer Phase 2 abschliessen: Entity Resolution (Buyer/Supplier Deduplizierung), Supabase-Schema als SQL-Migrationen, ETL-Pipeline lokal testbar, Audit-Trail-Modul. Alles OHNE Supabase-Cloud-Account.

**Architecture:** Entity Resolution als lokaler Python-Algorithmus (Normalisierung + rapidfuzz Clustering). Schema als SQL-Migrationen in `supabase/migrations/`. ETL als Python-Pipeline die DataFrames in strukturierte Tabellen transformiert und lokal gegen SQLite testbar ist. Audit-Trail als JSON Lines Logger.

**Tech Stack:** Python 3.11+, pandas 2.x, rapidfuzz (Fuzzy Matching), SQLite (lokal), pytest

---

## Kontext: Was existiert bereits

### Erledigt (Phase 1a + 1b)

- TED-Daten roh: `data/raw/ted_cpv45_de_2018_2023.parquet` (115.494 Records)
- Bereinigter Datensatz: `data/processed/ted_cpv45_de_2018_2023_clean.parquet` (115.494 Records)
- SHA-256 Checksums: `data/checksums.sha256` (3 Eintraege)
- Pydantic-Schema: `scripts/utils/schemas.py`
- Validierung: `scripts/utils/validate_tender.py`
- EDA-Notebook: `notebooks/02_eda.ipynb` (9 Figuren)
- Indikator-Machbarkeit: `scripts/utils/indicator_feasibility.py` (7/8 machbar)
- Scoring-Config: `config/scoring_v1.yaml`
- Datenqualitaets-Report: `docs/plans/phase1-data-quality-report.md`
- 54 Tests gruen

### Warum Entity Resolution ZUERST?

Entity Resolution muss VOR dem ETL passieren, weil:
1. Gleicher Auftraggeber mit verschiedenen Schreibweisen = verschiedene IDs im Schema
2. Indikator 4 (Repeat Winner) braucht kanonische IDs
3. Indikator 6 (Auftragssplitting) braucht gleiche Buyer-IDs
4. Schema-Design braucht Buyer/Supplier-Tabellen mit kanonischen IDs

### Entity-Daten (aus EDA)

- 8.046 einzigartige CAE_NAME (Auftraggeber)
- 38.541 einzigartige WIN_NAME (Auftragnehmer)
- Typische Duplikat-Quellen: Rechtsform-Varianten, Umlaute, Abkuerzungen, Zusaetze

---

## Abhaengigkeiten zwischen Tasks

```
Task 1 (Entity Resolution: Normalisierung + Clustering)
    |
Task 2 (Auftraggeber-Deduplizierung anwenden)
    |
Task 3 (Supabase-Schema SQL)
    |
Task 4 (ETL-Pipeline lokal)
    |
Task 5 (Gate G2a)
```

Alle Tasks sind sequenziell.

---

### Task 1: Entity Resolution — Normalisierungs- und Cluster-Modul

**Files:**
- Create: `scripts/utils/entity_resolution.py`
- Create: `tests/utils/test_entity_resolution.py`

**Ziel:** Modul das Namen normalisiert und per Fuzzy-Matching clustert. Wiederverwendbar fuer CAE_NAME und WIN_NAME.

#### Step 1: Dependency installieren

```bash
pip install rapidfuzz
```

Falls `requirements.in` existiert: rapidfuzz hinzufuegen und `pip-compile`.

#### Step 2: Tests schreiben

```python
# tests/utils/test_entity_resolution.py
"""Tests fuer Entity Resolution (Name-Normalisierung + Clustering)."""
import pytest
from scripts.utils.entity_resolution import (
    normalize_name,
    cluster_names,
    ClusterResult,
)


class TestNormalizeName:
    """Normalisierung von Organisationsnamen."""

    def test_lowercase(self):
        assert normalize_name("Stadt BERLIN") == "stadt berlin"

    def test_strip_whitespace(self):
        assert normalize_name("  Stadt Berlin  ") == "stadt berlin"

    def test_strip_legal_form_gmbh(self):
        assert normalize_name("Siemens GmbH") == "siemens"

    def test_strip_legal_form_ag(self):
        assert normalize_name("Siemens AG") == "siemens"

    def test_strip_legal_form_gmbh_co_kg(self):
        assert normalize_name("Weiss GmbH & Co. KG") == "weiss"

    def test_strip_legal_form_se(self):
        assert normalize_name("Lindner SE") == "lindner"

    def test_strip_legal_form_ev(self):
        assert normalize_name("Verein e.V.") == "verein"

    def test_replace_umlauts(self):
        result = normalize_name("Münchner Bäder-Betriebe")
        assert "ue" in result or "muen" in result

    def test_collapse_multiple_spaces(self):
        assert normalize_name("Stadt   Berlin") == "stadt berlin"

    def test_strip_parenthetical(self):
        # Optionale Zusaetze in Klammern entfernen
        result = normalize_name("DB Netz AG (Bukr 16)")
        assert "bukr" not in result

    def test_empty_string(self):
        assert normalize_name("") == ""

    def test_none_returns_empty(self):
        assert normalize_name(None) == ""


class TestClusterNames:
    """Fuzzy-Clustering von normalisierten Namen."""

    def test_exact_duplicates_clustered(self):
        names = ["Stadt Berlin", "Stadt Berlin", "Stadt München"]
        result = cluster_names(names, threshold=90)
        # Berlin-Eintraege sollten im gleichen Cluster sein
        assert len(result.clusters) <= 2

    def test_similar_names_clustered(self):
        names = [
            "Berliner Wasserbetriebe",
            "Berliner Wasserbetriebe AöR",
            "Stadt München",
        ]
        result = cluster_names(names, threshold=80)
        # Die Berliner Varianten sollten zusammen sein
        assert len(result.clusters) <= 2

    def test_different_names_not_clustered(self):
        names = ["Stadt Berlin", "Siemens AG", "Deutsche Bahn"]
        result = cluster_names(names, threshold=90)
        assert len(result.clusters) == 3

    def test_result_has_mapping(self):
        names = ["Stadt Berlin", "Stadt München"]
        result = cluster_names(names, threshold=90)
        assert isinstance(result.name_to_cluster, dict)
        assert len(result.name_to_cluster) == 2

    def test_cluster_result_fields(self):
        names = ["A", "B"]
        result = cluster_names(names, threshold=90)
        assert isinstance(result, ClusterResult)
        assert hasattr(result, "clusters")
        assert hasattr(result, "name_to_cluster")
        assert hasattr(result, "n_input")
        assert hasattr(result, "n_clusters")
```

Run: `python -m pytest tests/utils/test_entity_resolution.py -v`
Expected: FAIL (ImportError)

#### Step 3: Implementieren

```python
# scripts/utils/entity_resolution.py
"""Entity Resolution: Name-Normalisierung und Fuzzy-Clustering.

Dedupliziert Organisationsnamen (Auftraggeber/Auftragnehmer) durch:
1. Normalisierung (Lowercase, Rechtsform-Strip, Umlaut-Ersetzung)
2. Fuzzy-Matching via rapidfuzz (Token Sort Ratio)
3. Greedy-Clustering mit konfigurierbarem Schwellenwert
"""
import re
from dataclasses import dataclass, field

from rapidfuzz import fuzz, process


# Rechtsformen die entfernt werden (sortiert nach Laenge, laengste zuerst)
LEGAL_FORMS = [
    r"\bGmbH\s*&\s*Co\.?\s*KG\b",
    r"\bGmbH\s*&\s*Co\.?\s*OHG\b",
    r"\bGmbH\b",
    r"\bmbH\b",
    r"\bAG\b",
    r"\bSE\b",
    r"\be\.?\s*V\.?\b",
    r"\bAöR\b",
    r"\bKG\b",
    r"\bOHG\b",
    r"\bKdöR\b",
    r"\bGbR\b",
]

# Umlaut-Mapping
UMLAUT_MAP = {
    "ä": "ae",
    "ö": "oe",
    "ü": "ue",
    "Ä": "Ae",
    "Ö": "Oe",
    "Ü": "Ue",
    "ß": "ss",
}


@dataclass
class ClusterResult:
    """Ergebnis des Fuzzy-Clusterings."""

    clusters: dict[str, list[str]]  # canonical_name -> [varianten]
    name_to_cluster: dict[str, str]  # original_name -> canonical_name
    n_input: int
    n_clusters: int


def normalize_name(name: str | None) -> str:
    """Normalisiert einen Organisationsnamen.

    Schritte:
    1. None/leer abfangen
    2. Klammer-Zusaetze entfernen
    3. Rechtsformen entfernen
    4. Umlaute ersetzen
    5. Lowercase + Whitespace normalisieren
    """
    if not name:
        return ""

    result = str(name).strip()

    # Klammer-Zusaetze entfernen: "(Bukr 16)", "(Abt. Bau)"
    result = re.sub(r"\([^)]*\)", "", result)

    # Rechtsformen entfernen
    for pattern in LEGAL_FORMS:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE)

    # Umlaute ersetzen
    for umlaut, replacement in UMLAUT_MAP.items():
        result = result.replace(umlaut, replacement)

    # Lowercase
    result = result.lower()

    # Sonderzeichen durch Space ersetzen (behalte Buchstaben, Zahlen, Space)
    result = re.sub(r"[^a-z0-9\s]", " ", result)

    # Mehrfach-Spaces kollabieren + trim
    result = re.sub(r"\s+", " ", result).strip()

    return result


def cluster_names(
    names: list[str],
    threshold: int = 85,
) -> ClusterResult:
    """Clustert eine Liste von Namen per Fuzzy-Matching.

    Args:
        names: Liste von Original-Namen
        threshold: Mindest-Aehnlichkeit fuer Cluster (0-100)

    Returns:
        ClusterResult mit Cluster-Zuordnung
    """
    unique_names = list(set(names))
    normalized = {name: normalize_name(name) for name in unique_names}

    # Greedy-Clustering: erster passender Cluster gewinnt
    clusters: dict[str, list[str]] = {}  # canonical -> [varianten]
    name_to_cluster: dict[str, str] = {}
    canonical_normalized: dict[str, str] = {}  # canonical -> normalized form

    for original_name in unique_names:
        norm = normalized[original_name]
        if not norm:
            # Leere Namen als eigener Cluster
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            continue

        # Suche passenden existierenden Cluster
        best_match = None
        best_score = 0

        for canonical, canon_norm in canonical_normalized.items():
            score = fuzz.token_sort_ratio(norm, canon_norm)
            if score >= threshold and score > best_score:
                best_match = canonical
                best_score = score

        if best_match is not None:
            clusters[best_match].append(original_name)
            name_to_cluster[original_name] = best_match
        else:
            # Neuer Cluster
            clusters[original_name] = [original_name]
            name_to_cluster[original_name] = original_name
            canonical_normalized[original_name] = norm

    # Auch fuer Duplikate in der Eingabe (nicht-unique) Mapping erstellen
    full_mapping = {}
    for name in names:
        if name in name_to_cluster:
            full_mapping[name] = name_to_cluster[name]
        else:
            full_mapping[name] = name

    return ClusterResult(
        clusters=clusters,
        name_to_cluster=full_mapping,
        n_input=len(unique_names),
        n_clusters=len(clusters),
    )
```

Run: `python -m pytest tests/utils/test_entity_resolution.py -v`
Expected: ALL PASSED

#### Step 4: Commit

```bash
git add scripts/utils/entity_resolution.py tests/utils/test_entity_resolution.py
git commit -m "feat: add entity resolution with name normalization and fuzzy clustering"
```

---

### Task 2: Entity Resolution auf echte Daten anwenden

**Files:**
- Create: `scripts/etl/resolve_entities.py`
- Create: `tests/etl/test_resolve_entities.py`
- Output: `data/processed/entity_mapping_buyers.parquet`
- Output: `data/processed/entity_mapping_suppliers.parquet`
- Modify: `data/checksums.sha256`

**Ziel:** Auftraggeber und Auftragnehmer im bereinigten Datensatz deduplizieren. Ergebnis: Mapping-Tabellen (raw_name → canonical_id) als Parquet-Files.

#### Step 1: Tests schreiben

```python
# tests/etl/test_resolve_entities.py
"""Tests fuer Entity Resolution Pipeline."""
import pandas as pd
import numpy as np
from scripts.etl.resolve_entities import (
    resolve_buyers,
    resolve_suppliers,
    EntityResolutionResult,
)


class TestResolveBuyers:
    """Buyer-Deduplizierung."""

    def _make_df(self, n: int = 20) -> pd.DataFrame:
        return pd.DataFrame({
            "CAE_NAME": [
                "Stadt Berlin", "Stadt Berlin", "stadt berlin",
                "München GmbH", "Muenchen GmbH",
            ] + [f"Buyer_{i}" for i in range(n - 5)],
        })

    def test_returns_result(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert isinstance(result, EntityResolutionResult)

    def test_reduces_unique_count(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert result.n_clusters < result.n_input

    def test_mapping_has_all_names(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert len(result.mapping) == df["CAE_NAME"].nunique()

    def test_mapping_is_dataframe(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert isinstance(result.mapping, pd.DataFrame)
        assert "raw_name" in result.mapping.columns
        assert "canonical_name" in result.mapping.columns
        assert "canonical_id" in result.mapping.columns


class TestResolveSuppliers:
    """Supplier-Deduplizierung."""

    def _make_df(self, n: int = 20) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        names = [f"Firma_{i} GmbH" for i in range(n)]
        names[1] = "Firma_0 GmbH"  # Duplikat
        return pd.DataFrame({
            "WIN_NAME": names + [None] * 5,
        })

    def test_returns_result(self):
        df = self._make_df()
        result = resolve_suppliers(df)
        assert isinstance(result, EntityResolutionResult)

    def test_handles_nulls(self):
        df = self._make_df()
        result = resolve_suppliers(df)
        # Nulls sollten nicht in Mapping sein
        assert result.n_input <= df["WIN_NAME"].nunique()
```

Run: `python -m pytest tests/etl/test_resolve_entities.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/etl/resolve_entities.py
"""Entity Resolution Pipeline: Dedupliziert Buyer/Supplier Namen.

Verwendung:
    python scripts/etl/resolve_entities.py
"""
import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from scripts.utils.entity_resolution import cluster_names


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
BUYER_MAPPING_PATH = PROJECT_ROOT / "data" / "processed" / "entity_mapping_buyers.parquet"
SUPPLIER_MAPPING_PATH = PROJECT_ROOT / "data" / "processed" / "entity_mapping_suppliers.parquet"


@dataclass
class EntityResolutionResult:
    """Ergebnis der Entity Resolution."""

    mapping: pd.DataFrame  # Spalten: raw_name, canonical_name, canonical_id
    n_input: int
    n_clusters: int
    reduction_pct: float


def _build_mapping(cluster_result, entity_type: str) -> pd.DataFrame:
    """Baut Mapping-DataFrame aus ClusterResult."""
    rows = []
    for canonical, variants in cluster_result.clusters.items():
        # canonical_id = deterministischer Hash
        canonical_id = hashlib.sha256(
            f"{entity_type}:{canonical}".encode()
        ).hexdigest()[:16]
        for variant in variants:
            rows.append({
                "raw_name": variant,
                "canonical_name": canonical,
                "canonical_id": canonical_id,
            })
    return pd.DataFrame(rows)


def resolve_buyers(
    df: pd.DataFrame,
    threshold: int = 85,
) -> EntityResolutionResult:
    """Dedupliziert Auftraggeber-Namen (CAE_NAME)."""
    unique_names = df["CAE_NAME"].dropna().unique().tolist()
    result = cluster_names(unique_names, threshold=threshold)
    mapping = _build_mapping(result, "buyer")

    return EntityResolutionResult(
        mapping=mapping,
        n_input=result.n_input,
        n_clusters=result.n_clusters,
        reduction_pct=round(1 - result.n_clusters / max(result.n_input, 1), 3),
    )


def resolve_suppliers(
    df: pd.DataFrame,
    threshold: int = 85,
) -> EntityResolutionResult:
    """Dedupliziert Auftragnehmer-Namen (WIN_NAME)."""
    unique_names = df["WIN_NAME"].dropna().unique().tolist()
    result = cluster_names(unique_names, threshold=threshold)
    mapping = _build_mapping(result, "supplier")

    return EntityResolutionResult(
        mapping=mapping,
        n_input=result.n_input,
        n_clusters=result.n_clusters,
        reduction_pct=round(1 - result.n_clusters / max(result.n_input, 1), 3),
    )


if __name__ == "__main__":
    print(f"Lade {CLEAN_PATH}...")
    df = pd.read_parquet(CLEAN_PATH)

    print("\n=== Buyer Entity Resolution ===")
    buyer_result = resolve_buyers(df, threshold=85)
    print(f"  Input: {buyer_result.n_input:,} einzigartige Namen")
    print(f"  Cluster: {buyer_result.n_clusters:,}")
    print(f"  Reduktion: {buyer_result.reduction_pct:.1%}")
    buyer_result.mapping.to_parquet(BUYER_MAPPING_PATH, index=False)
    print(f"  Gespeichert: {BUYER_MAPPING_PATH}")

    print("\n=== Supplier Entity Resolution ===")
    supplier_result = resolve_suppliers(df, threshold=85)
    print(f"  Input: {supplier_result.n_input:,} einzigartige Namen")
    print(f"  Cluster: {supplier_result.n_clusters:,}")
    print(f"  Reduktion: {supplier_result.reduction_pct:.1%}")
    supplier_result.mapping.to_parquet(SUPPLIER_MAPPING_PATH, index=False)
    print(f"  Gespeichert: {SUPPLIER_MAPPING_PATH}")
```

Run: `python -m pytest tests/etl/test_resolve_entities.py -v`
Expected: ALL PASSED

#### Step 3: Auf echten Daten ausfuehren

```bash
python scripts/etl/resolve_entities.py
```

**Hinweis:** Supplier-Resolution (38k+ Namen) kann einige Minuten dauern. Falls >10 Min: Threshold erhoehen (90 statt 85) oder nur Top-1000 clustern und Rest als Singleton behalten.

Expected:
- `data/processed/entity_mapping_buyers.parquet` wird erstellt
- `data/processed/entity_mapping_suppliers.parquet` wird erstellt
- Reduktion bei Buyers: ~5-15%
- Reduktion bei Suppliers: ~3-10%

#### Step 4: Verifizieren

```python
import pandas as pd
buyers = pd.read_parquet("data/processed/entity_mapping_buyers.parquet")
suppliers = pd.read_parquet("data/processed/entity_mapping_suppliers.parquet")
print(f"Buyers: {len(buyers)} Mappings, {buyers['canonical_id'].nunique()} Cluster")
print(f"Suppliers: {len(suppliers)} Mappings, {suppliers['canonical_id'].nunique()} Cluster")
# Stichprobe: bekannte Duplikate pruefen
berlin = buyers[buyers["raw_name"].str.contains("erlin", case=False, na=False)]
print(f"\nBerlin-Eintraege: {len(berlin)}")
print(berlin[["raw_name", "canonical_name"]].head(10).to_string())
```

#### Step 5: Commit

```bash
git add scripts/etl/resolve_entities.py tests/etl/test_resolve_entities.py data/checksums.sha256
git commit -m "feat: add entity resolution pipeline for buyers and suppliers"
```

---

### Task 3: Supabase-Schema als SQL-Migrationen

**Files:**
- Create: `supabase/migrations/001_core_schema.sql`
- Create: `supabase/migrations/002_rls_policies.sql`

**Ziel:** Vollstaendiges Datenbankschema fuer Phase 2, lokal als SQL-Dateien. Kann spaeter mit `supabase db push` oder `psql` ausgefuehrt werden.

#### Step 1: Schema-Design

Basierend auf dem bereinigten Datensatz (76 Spalten) und den Entity-Resolution-Outputs.

```sql
-- supabase/migrations/001_core_schema.sql
-- OSINT Vergabe — Core Schema
-- Erstellt: 2026-02-25
-- Basierend auf: data/processed/ted_cpv45_de_2018_2023_clean.parquet

-- Erweiterungen
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- Tabelle: buyers (Auftraggeber, dedupliziert)
-- ============================================================
CREATE TABLE buyers (
    id TEXT PRIMARY KEY,  -- SHA-256 Prefix aus Entity Resolution
    canonical_name TEXT NOT NULL,
    raw_names TEXT[] NOT NULL DEFAULT '{}',  -- Alle Varianten
    cae_type TEXT,
    main_activity TEXT,
    town TEXT,
    postal_code TEXT,
    nuts_code TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_buyers_canonical_name ON buyers (canonical_name);
CREATE INDEX idx_buyers_nuts_code ON buyers (nuts_code);

-- ============================================================
-- Tabelle: suppliers (Auftragnehmer, dedupliziert)
-- ============================================================
CREATE TABLE suppliers (
    id TEXT PRIMARY KEY,
    canonical_name TEXT NOT NULL,
    raw_names TEXT[] NOT NULL DEFAULT '{}',
    town TEXT,
    postal_code TEXT,
    country_code TEXT,
    is_sme BOOLEAN,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_suppliers_canonical_name ON suppliers (canonical_name);

-- ============================================================
-- Tabelle: tenders (Vergaben, eine Zeile pro Award)
-- ============================================================
CREATE TABLE tenders (
    id BIGSERIAL PRIMARY KEY,
    notice_id BIGINT NOT NULL,  -- ID_NOTICE_CAN
    year INTEGER NOT NULL,
    dt_dispatch DATE,
    dt_award DATE,
    cpv INTEGER NOT NULL,
    procedure_type TEXT,  -- TOP_TYPE
    notice_type INTEGER,  -- ID_TYPE (3=CAN, 6=Modification)
    value_euro DOUBLE PRECISION,
    award_value_euro DOUBLE PRECISION,
    award_est_value_euro DOUBLE PRECISION,
    number_offers INTEGER,
    buyer_id TEXT REFERENCES buyers(id),
    supplier_id TEXT REFERENCES suppliers(id),
    nuts_code TEXT,
    lots_number INTEGER,
    is_framework BOOLEAN,
    is_cancelled BOOLEAN,
    has_corrections BOOLEAN,
    title TEXT,
    data_source TEXT NOT NULL DEFAULT 'ted_csv',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenders_notice_id ON tenders (notice_id);
CREATE INDEX idx_tenders_year ON tenders (year);
CREATE INDEX idx_tenders_cpv ON tenders (cpv);
CREATE INDEX idx_tenders_buyer_id ON tenders (buyer_id);
CREATE INDEX idx_tenders_supplier_id ON tenders (supplier_id);
CREATE INDEX idx_tenders_procedure_type ON tenders (procedure_type);
CREATE INDEX idx_tenders_notice_type ON tenders (notice_type);

-- ============================================================
-- Tabelle: indicator_scores (Integritaets-Indikatoren pro Tender)
-- ============================================================
CREATE TABLE indicator_scores (
    id BIGSERIAL PRIMARY KEY,
    tender_id BIGINT NOT NULL REFERENCES tenders(id),
    scoring_version TEXT NOT NULL,  -- z.B. "1.0.0"
    indicator_id TEXT NOT NULL,  -- z.B. "single_bidder"
    raw_value DOUBLE PRECISION,  -- Rohwert
    normalized_value DOUBLE PRECISION,  -- 0.0-1.0
    is_computable BOOLEAN NOT NULL DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (tender_id, scoring_version, indicator_id)
);

CREATE INDEX idx_indicator_scores_tender ON indicator_scores (tender_id);
CREATE INDEX idx_indicator_scores_version ON indicator_scores (scoring_version);

-- ============================================================
-- Tabelle: composite_scores (Aggregierter Score pro Tender)
-- ============================================================
CREATE TABLE composite_scores (
    id BIGSERIAL PRIMARY KEY,
    tender_id BIGINT NOT NULL REFERENCES tenders(id),
    scoring_version TEXT NOT NULL,
    composite_score DOUBLE PRECISION,  -- 0.0-1.0
    coverage DOUBLE PRECISION,  -- Anteil berechenbarer Indikatoren
    n_indicators_computed INTEGER,
    is_reliable BOOLEAN,  -- coverage >= 0.5
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    superseded_by BIGINT REFERENCES composite_scores(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (tender_id, scoring_version)
);

CREATE INDEX idx_composite_scores_tender ON composite_scores (tender_id);
CREATE INDEX idx_composite_scores_current ON composite_scores (is_current) WHERE is_current = TRUE;

-- ============================================================
-- Tabelle: pipeline_runs (Audit-Trail)
-- ============================================================
CREATE TABLE pipeline_runs (
    id BIGSERIAL PRIMARY KEY,
    run_type TEXT NOT NULL,  -- 'etl', 'scoring', 'entity_resolution'
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'running',  -- 'running', 'completed', 'failed'
    records_processed INTEGER,
    records_failed INTEGER,
    parameters JSONB,  -- Konfiguration des Runs
    error_message TEXT,
    log_file TEXT  -- Pfad zur JSON Lines Log-Datei
);

-- ============================================================
-- Tabelle: quarantine_records (Invalide Records)
-- ============================================================
CREATE TABLE quarantine_records (
    id BIGSERIAL PRIMARY KEY,
    notice_id BIGINT,
    raw_data JSONB NOT NULL,
    validation_errors TEXT[] NOT NULL,
    quarantined_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    pipeline_run_id BIGINT REFERENCES pipeline_runs(id),
    resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_at TIMESTAMPTZ
);

CREATE INDEX idx_quarantine_notice ON quarantine_records (notice_id);
CREATE INDEX idx_quarantine_unresolved ON quarantine_records (resolved) WHERE resolved = FALSE;
```

#### Step 2: RLS-Policies

```sql
-- supabase/migrations/002_rls_policies.sql
-- Row Level Security — von Anfang an aktiviert (Adversarial Review)

-- RLS aktivieren auf allen Tabellen
ALTER TABLE buyers ENABLE ROW LEVEL SECURITY;
ALTER TABLE suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenders ENABLE ROW LEVEL SECURITY;
ALTER TABLE indicator_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE composite_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE pipeline_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE quarantine_records ENABLE ROW LEVEL SECURITY;

-- Leserechte fuer authentifizierte User (Dashboard)
CREATE POLICY "Authentifizierte User koennen Tenders lesen"
    ON tenders FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Buyers lesen"
    ON buyers FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Suppliers lesen"
    ON suppliers FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Scores lesen"
    ON indicator_scores FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Authentifizierte User koennen Composite Scores lesen"
    ON composite_scores FOR SELECT
    USING (auth.role() = 'authenticated');

-- Service-Key fuer Backend-Scripts (INSERT/UPDATE)
-- Service Key umgeht RLS automatisch — kein Policy noetig
-- WICHTIG: Service Key NUR in Backend-Scripts, NIEMALS im Frontend

-- Pipeline-Runs: nur service_role darf schreiben (automatisch via Service Key)
CREATE POLICY "Authentifizierte User koennen Pipeline-Runs lesen"
    ON pipeline_runs FOR SELECT
    USING (auth.role() = 'authenticated');

-- Quarantine: nur service_role
CREATE POLICY "Authentifizierte User koennen Quarantine lesen"
    ON quarantine_records FOR SELECT
    USING (auth.role() = 'authenticated');
```

#### Step 3: Commit

```bash
git add supabase/migrations/001_core_schema.sql supabase/migrations/002_rls_policies.sql
git commit -m "feat: add Supabase schema migrations with RLS policies"
```

---

### Task 4: ETL-Pipeline (lokal testbar)

**Files:**
- Create: `scripts/etl/load_to_db.py`
- Create: `tests/etl/test_load_to_db.py`

**Ziel:** ETL-Pipeline die den bereinigten Datensatz + Entity-Mappings in strukturierte DataFrames transformiert. Lokal gegen SQLite testbar, spaeter gegen Supabase/PostgreSQL.

#### Step 1: Tests schreiben

```python
# tests/etl/test_load_to_db.py
"""Tests fuer ETL-Pipeline (Parquet → strukturierte Tabellen)."""
import numpy as np
import pandas as pd

from scripts.etl.load_to_db import (
    transform_tenders,
    transform_buyers,
    transform_suppliers,
    TransformResult,
)


class TestTransformBuyers:
    """Buyer-Transformation aus Entity-Mapping."""

    def test_creates_buyer_records(self):
        mapping = pd.DataFrame({
            "raw_name": ["Stadt A", "Stadt A GmbH", "Stadt B"],
            "canonical_name": ["Stadt A", "Stadt A", "Stadt B"],
            "canonical_id": ["abc123", "abc123", "def456"],
        })
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A", "Stadt A GmbH", "Stadt B"],
            "CAE_TYPE": ["body_public"] * 3,
            "MAIN_ACTIVITY": ["general_services"] * 3,
            "CAE_TOWN": ["Berlin", "Berlin", "München"],
        })
        result = transform_buyers(df, mapping)
        assert len(result.df) == 2  # 2 kanonische Buyers

    def test_collects_raw_names(self):
        mapping = pd.DataFrame({
            "raw_name": ["A", "A v2"],
            "canonical_name": ["A", "A"],
            "canonical_id": ["id1", "id1"],
        })
        df = pd.DataFrame({
            "CAE_NAME": ["A", "A v2"],
            "CAE_TYPE": [None, None],
            "MAIN_ACTIVITY": [None, None],
            "CAE_TOWN": [None, None],
        })
        result = transform_buyers(df, mapping)
        assert len(result.df) == 1
        # raw_names sollte beide Varianten enthalten
        assert len(result.df.iloc[0]["raw_names"]) == 2


class TestTransformSuppliers:
    """Supplier-Transformation."""

    def test_creates_supplier_records(self):
        mapping = pd.DataFrame({
            "raw_name": ["Firma X", "Firma Y"],
            "canonical_name": ["Firma X", "Firma Y"],
            "canonical_id": ["s1", "s2"],
        })
        df = pd.DataFrame({
            "WIN_NAME": ["Firma X", "Firma Y", None],
            "WIN_TOWN": ["Berlin", "München", None],
        })
        result = transform_suppliers(df, mapping)
        assert len(result.df) == 2


class TestTransformTenders:
    """Tender-Transformation."""

    def test_maps_buyer_and_supplier_ids(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "YEAR": [2020, 2021],
            "DT_DISPATCH": ["01/06/20", "01/06/21"],
            "DT_AWARD": ["01/05/20", None],
            "CPV": [45210000, 45233120],
            "TOP_TYPE": ["OPE", "NIC"],
            "ID_TYPE": [3, 6],
            "VALUE_EURO": [1000000.0, None],
            "AWARD_VALUE_EURO": [950000.0, None],
            "AWARD_EST_VALUE_EURO": [None, None],
            "NUMBER_OFFERS": [3.0, 1.0],
            "CAE_NAME": ["Stadt A", "Stadt B"],
            "WIN_NAME": ["Firma X", None],
            "TAL_LOCATION_NUTS": ["DE300", "DE212"],
            "LOTS_NUMBER": [1.0, 2.0],
            "B_FRA_AGREEMENT": ["N", "Y"],
            "CANCELLED": [0, 0],
            "CORRECTIONS": [0, 1],
            "TITLE": ["Bau X", None],
            "data_source": ["ted_csv", "ted_csv"],
        })
        buyer_map = pd.DataFrame({
            "raw_name": ["Stadt A", "Stadt B"],
            "canonical_id": ["b1", "b2"],
        })
        supplier_map = pd.DataFrame({
            "raw_name": ["Firma X"],
            "canonical_id": ["s1"],
        })
        result = transform_tenders(df, buyer_map, supplier_map)
        assert isinstance(result, TransformResult)
        assert len(result.df) == 2
        assert result.df.iloc[0]["buyer_id"] == "b1"
        assert result.df.iloc[0]["supplier_id"] == "s1"
        assert pd.isna(result.df.iloc[1]["supplier_id"])
```

Run: `python -m pytest tests/etl/test_load_to_db.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/etl/load_to_db.py
"""ETL-Pipeline: Bereinigter Datensatz → strukturierte Tabellen.

Transformiert den flachen Parquet-Datensatz in normalisierte Tabellen
(buyers, suppliers, tenders) mit Entity-Resolution-IDs.

Verwendung:
    python scripts/etl/load_to_db.py
"""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass
class TransformResult:
    """Ergebnis einer Transformation."""

    df: pd.DataFrame
    records_input: int
    records_output: int


def transform_buyers(
    df: pd.DataFrame,
    buyer_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Auftraggeber-Daten in Buyer-Tabelle."""
    # Merge Mapping auf CAE_NAME
    merged = df[["CAE_NAME", "CAE_TYPE", "MAIN_ACTIVITY", "CAE_TOWN"]].drop_duplicates(
        subset=["CAE_NAME"]
    )
    merged = merged.merge(
        buyer_mapping[["raw_name", "canonical_name", "canonical_id"]],
        left_on="CAE_NAME",
        right_on="raw_name",
        how="left",
    )

    # Gruppieren nach canonical_id
    buyers = []
    for canonical_id, group in merged.groupby("canonical_id"):
        raw_names = group["raw_name"].dropna().unique().tolist()
        buyers.append({
            "id": canonical_id,
            "canonical_name": group["canonical_name"].iloc[0],
            "raw_names": raw_names,
            "cae_type": group["CAE_TYPE"].mode().iloc[0] if not group["CAE_TYPE"].isna().all() else None,
            "main_activity": group["MAIN_ACTIVITY"].mode().iloc[0] if not group["MAIN_ACTIVITY"].isna().all() else None,
            "town": group["CAE_TOWN"].mode().iloc[0] if not group["CAE_TOWN"].isna().all() else None,
        })

    result_df = pd.DataFrame(buyers)
    return TransformResult(
        df=result_df,
        records_input=len(df["CAE_NAME"].unique()),
        records_output=len(result_df),
    )


def transform_suppliers(
    df: pd.DataFrame,
    supplier_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Auftragnehmer-Daten in Supplier-Tabelle."""
    win_df = df[["WIN_NAME", "WIN_TOWN", "WIN_COUNTRY_CODE", "B_CONTRACTOR_SME"]].dropna(
        subset=["WIN_NAME"]
    ).drop_duplicates(subset=["WIN_NAME"])

    win_df = win_df.merge(
        supplier_mapping[["raw_name", "canonical_name", "canonical_id"]],
        left_on="WIN_NAME",
        right_on="raw_name",
        how="left",
    )

    suppliers = []
    for canonical_id, group in win_df.groupby("canonical_id"):
        raw_names = group["raw_name"].dropna().unique().tolist()
        suppliers.append({
            "id": canonical_id,
            "canonical_name": group["canonical_name"].iloc[0],
            "raw_names": raw_names,
            "town": group["WIN_TOWN"].mode().iloc[0] if not group["WIN_TOWN"].isna().all() else None,
            "country_code": group["WIN_COUNTRY_CODE"].mode().iloc[0] if not group["WIN_COUNTRY_CODE"].isna().all() else None,
            "is_sme": group["B_CONTRACTOR_SME"].mode().iloc[0] if not group["B_CONTRACTOR_SME"].isna().all() else None,
        })

    result_df = pd.DataFrame(suppliers)
    return TransformResult(
        df=result_df,
        records_input=len(df["WIN_NAME"].dropna().unique()),
        records_output=len(result_df),
    )


def transform_tenders(
    df: pd.DataFrame,
    buyer_mapping: pd.DataFrame,
    supplier_mapping: pd.DataFrame,
) -> TransformResult:
    """Transformiert Tender-Daten mit Entity-IDs."""
    # Buyer-ID mappen
    buyer_map_dict = dict(zip(buyer_mapping["raw_name"], buyer_mapping["canonical_id"]))
    supplier_map_dict = dict(zip(supplier_mapping["raw_name"], supplier_mapping["canonical_id"]))

    result = pd.DataFrame({
        "notice_id": df["ID_NOTICE_CAN"],
        "year": df["YEAR"],
        "dt_dispatch": pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce"),
        "dt_award": pd.to_datetime(df["DT_AWARD"], dayfirst=True, errors="coerce"),
        "cpv": df["CPV"],
        "procedure_type": df["TOP_TYPE"],
        "notice_type": df["ID_TYPE"],
        "value_euro": df["VALUE_EURO"],
        "award_value_euro": df.get("AWARD_VALUE_EURO"),
        "award_est_value_euro": df.get("AWARD_EST_VALUE_EURO"),
        "number_offers": df["NUMBER_OFFERS"],
        "buyer_id": df["CAE_NAME"].map(buyer_map_dict),
        "supplier_id": df["WIN_NAME"].map(supplier_map_dict),
        "nuts_code": df.get("TAL_LOCATION_NUTS"),
        "lots_number": df.get("LOTS_NUMBER"),
        "is_framework": df.get("B_FRA_AGREEMENT", "").apply(
            lambda x: x == "Y" if pd.notna(x) else None
        ),
        "is_cancelled": df["CANCELLED"].apply(lambda x: x == 1),
        "has_corrections": df["CORRECTIONS"].apply(lambda x: x > 0),
        "title": df.get("TITLE"),
        "data_source": df["data_source"],
    })

    return TransformResult(
        df=result,
        records_input=len(df),
        records_output=len(result),
    )
```

Run: `python -m pytest tests/etl/test_load_to_db.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/etl/load_to_db.py tests/etl/test_load_to_db.py
git commit -m "feat: add ETL transformation pipeline with entity ID mapping"
```

---

### Task 5: Gate G2a — Lokale Vorbereitung abgeschlossen

**Files:**
- Modify: `docs/plans/phase1-data-quality-report.md` (Gate G2a Sektion anfuegen)

**Ziel:** Formelles Go/No-Go fuer Supabase-Integration (Phase 2b).

#### Step 1: Alle Tests ausfuehren

```bash
python -m pytest tests/ -v --tb=short
```

Expected: ALLE Tests gruen (~70 Tests)

#### Step 2: Linting

```bash
python -m ruff check scripts/ tests/
python -m black --check scripts/ tests/
```

#### Step 3: Gate-Kriterien pruefen

| # | Kriterium | Wie pruefen |
|---|-----------|-------------|
| G2a-1 | Entity Resolution Buyer ausgefuehrt | `entity_mapping_buyers.parquet` existiert |
| G2a-2 | Entity Resolution Supplier ausgefuehrt | `entity_mapping_suppliers.parquet` existiert |
| G2a-3 | Reduktion dokumentiert | Cluster-Statistiken in Log |
| G2a-4 | Schema-Migrationen vorhanden | `supabase/migrations/001_*.sql` + `002_*.sql` |
| G2a-5 | ETL-Pipeline getestet | Tests gruen |
| G2a-6 | Alle Tests gruen | pytest Output |
| G2a-7 | Linting sauber | ruff + black |

#### Step 4: Gate-Sektion dokumentieren

Am Ende von `docs/plans/phase1-data-quality-report.md` oder als eigenes Dokument.

#### Step 5: Commit

```bash
git add docs/plans/phase1-data-quality-report.md
git commit -m "docs: complete Gate G2a assessment for Phase 2b readiness"
```

---

## Zusammenfassung der Deliverables

| # | Deliverable | Pfad | Task |
|---|-------------|------|------|
| 1 | Entity Resolution Modul | `scripts/utils/entity_resolution.py` | 1 |
| 2 | Entity Resolution Pipeline | `scripts/etl/resolve_entities.py` | 2 |
| 3 | Buyer-Mapping | `data/processed/entity_mapping_buyers.parquet` | 2 |
| 4 | Supplier-Mapping | `data/processed/entity_mapping_suppliers.parquet` | 2 |
| 5 | Supabase-Schema SQL | `supabase/migrations/001_core_schema.sql` | 3 |
| 6 | RLS-Policies SQL | `supabase/migrations/002_rls_policies.sql` | 3 |
| 7 | ETL-Pipeline | `scripts/etl/load_to_db.py` | 4 |
| 8 | Gate G2a Doku | In Datenqualitaets-Report | 5 |

## Was danach kommt (Phase 2b — braucht Supabase-Cloud)

1. Supabase-Projekt erstellen (manuell, EU Frankfurt)
2. Migrationen ausfuehren (`supabase db push`)
3. ETL gegen Supabase laufen lassen
4. RLS testen
5. Embeddings (OpenAI text-embedding-3-small, DPA noetig)

## Neue Dependencies

```
# requirements.in — hinzufuegen:
rapidfuzz>=3.0
```

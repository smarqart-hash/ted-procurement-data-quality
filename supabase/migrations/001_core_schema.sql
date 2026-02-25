-- OSINT Vergabe — Core Schema
-- Erstellt: 2026-02-25
-- Basierend auf: data/processed/ted_cpv45_de_2018_2023_clean.parquet (76 Spalten)

-- Erweiterungen
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- Tabelle: buyers (Auftraggeber, dedupliziert)
-- ============================================================
CREATE TABLE buyers (
    id TEXT PRIMARY KEY,  -- SHA-256 Prefix aus Entity Resolution
    canonical_name TEXT NOT NULL,
    raw_names TEXT[] NOT NULL DEFAULT '{}',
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
    procedure_type TEXT,  -- TOP_TYPE (OPE, NIC, NOC, RES, AWP, ...)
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
    raw_value DOUBLE PRECISION,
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
CREATE INDEX idx_composite_scores_current
    ON composite_scores (is_current)
    WHERE is_current = TRUE;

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
    parameters JSONB,
    error_message TEXT,
    log_file TEXT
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
CREATE INDEX idx_quarantine_unresolved
    ON quarantine_records (resolved)
    WHERE resolved = FALSE;

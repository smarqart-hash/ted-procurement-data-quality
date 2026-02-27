# Lead-Investigation Stufe 2a — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Alle 10 code-basierten Stufe-2a-Aufgaben aus dem Lead-Investigation-Plan umsetzen — Analysen, TED-API-Client, Text-Similarity, Cross-Lead-Overlap.

**Architecture:** Zwei neue Module (`scripts/enrichment/ted_fulltext.py`, `scripts/enrichment/text_similarity.py`) + ein Analyse-Modul (`scripts/analysis/lead_investigation.py`) + ein Notebook (`notebooks/07_lead_investigation.ipynb`). Alle bauen auf existierenden Daten (clean.parquet, integrity_scores.parquet, entity_mappings) und existierenden Funktionen (deepdive.py, cluster_investigation.py).

**Tech Stack:** Python 3.11+, pandas, requests, scikit-learn (TF-IDF), networkx, matplotlib, pytest

**Datenpfade:**
- `data/processed/ted_cpv45_de_2018_2023_clean.parquet` — 115.494 Records (meta)
- `data/processed/integrity_scores.parquet` — v1.2 Scores (scores)
- `data/processed/entity_mapping_buyers.parquet` — Buyer Entity Resolution
- `data/processed/entity_mapping_suppliers.parquet` — Supplier Entity Resolution
- `config/scoring_v1.2.yaml` — Aktuelle Scoring-Config

**Existierende Funktionen (Referenz):**
- `cluster_investigation.find_splitting_clusters(scores, meta)` → Splitting-Cluster mit notice_ids
- `cluster_investigation.find_suspicious_pairs(scores, meta)` → Buyer-Supplier-Paare
- `cluster_investigation.compute_regional_scores(scores, meta)` → Regionale Aggregation
- `deepdive.decompose_regional_scores(scores, meta)` → Indikator-Dekomposition pro Region
- `deepdive.detect_buyer_score_shifts(scores, meta)` → Temporal-Shifts pro Buyer
- `deepdive.validate_ope_top_n(ope_anomalies, meta)` → OPE-Artefakt-Klassifikation
- `deepdive.apply_entity_mapping(meta, buyer_path, supplier_path)` → Entity Resolution

---

## Uebersicht: 10 Tasks

| Task | Lead | Aktion | Typ | Neues Modul? |
|------|------|--------|-----|-------------|
| 1 | Lead 2 | Bremen Preisdekomposition nach CPV | Analyse | lead_investigation.py |
| 2 | Lead 2 | Bremen vs. Stadtstaaten-Benchmark | Analyse | lead_investigation.py |
| 3 | Lead 4 | Frankfurt Dekomposition | Analyse | lead_investigation.py |
| 4 | Lead 5 | Temporal-Shifts Richtungsanalyse | Analyse | lead_investigation.py |
| 5 | Lead 6 | OPE-Stichprobe + TED-Links | Analyse | lead_investigation.py |
| 6 | Alle | Cross-Lead-Buyer-Overlap | Analyse | lead_investigation.py |
| 7 | Lead 1 | TED-API-Client (Volltexte abrufen) | Enrichment | ted_fulltext.py |
| 8 | Lead 3 | Rahmenvertrags-Check (TED-Volltexte) | Enrichment | ted_fulltext.py |
| 9 | Lead 1 | Text-Similarity fuer Splitting-Cluster | Enrichment | text_similarity.py |
| 10 | Alle | Notebook 07: Alle Ergebnisse zusammenfuehren | Notebook | 07_lead_investigation.ipynb |

---

## Task 1: Bremen Preisdekomposition nach CPV-Division

**Lead 2 (Bremen-Preiseffekt), Stufe 2a-4**

**Ziel:** Bremens hohen Preis-Indikator (0.637, 2.5x Bund) nach CPV-Division aufschluesseln. Ist der Effekt breit oder auf 1-2 CPVs konzentriert?

**Files:**
- Create: `scripts/analysis/lead_investigation.py`
- Create: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test schreiben

```python
# tests/analysis/test_lead_investigation.py
"""Tests fuer Lead-Investigation-Analysen (Stufe 2a)."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.lead_investigation import decompose_price_by_cpv


class TestDecomposePriceByCpv:
    """Bremen vs. Bund Preisdekomposition nach CPV-Division."""

    @pytest.fixture
    def sample_data(self):
        """Minimaler Testdatensatz: 2 Regionen, 2 CPVs."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 9),
            "TAL_LOCATION_NUTS": ["DE501", "DE501", "DE501", "DE501",
                                   "DE712", "DE712", "DE712", "DE712"],
            "CPV": ["45210000", "45210000", "45230000", "45230000",
                    "45210000", "45210000", "45230000", "45230000"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 4e6, 1.5e6, 2.5e6, 3.5e6, 4.5e6],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 9),
            "integrity_index": [0.6, 0.7, 0.3, 0.4, 0.2, 0.3, 0.2, 0.3],
            "ind_5_price_anomaly": [0.8, 0.9, 0.2, 0.3, 0.1, 0.2, 0.1, 0.2],
        })
        return scores, meta

    def test_returns_dataframe_with_required_columns(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5")
        assert isinstance(result, pd.DataFrame)
        required = {"cpv_div", "count_region", "count_bund",
                    "mean_price_anomaly_region", "mean_price_anomaly_bund",
                    "delta_price_anomaly"}
        assert required.issubset(set(result.columns))

    def test_filters_correct_region(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5")
        # Nur CPVs die in DE5 vorkommen
        assert len(result) > 0
        assert all(result["count_region"] > 0)

    def test_delta_is_region_minus_bund(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5")
        for _, row in result.iterrows():
            expected_delta = row["mean_price_anomaly_region"] - row["mean_price_anomaly_bund"]
            assert abs(row["delta_price_anomaly"] - expected_delta) < 1e-10

    def test_empty_region_returns_empty(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE9")
        assert len(result) == 0
```

### Step 2: Test ausfuehren, Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestDecomposePriceByCpv -v`
Expected: FAIL (ImportError — Modul existiert noch nicht)

### Step 3: Minimale Implementierung

```python
# scripts/analysis/lead_investigation.py
"""Lead-Investigation: Stufe-2a-Analysen fuer alle 6 Leads.

Arbeitet mit integrity_scores.parquet + clean.parquet.
Keine externen APIs — nur lokale Daten.
"""
import numpy as np
import pandas as pd

from scripts.analysis.cluster_investigation import IND_COLS, IND_LABELS


def decompose_price_by_cpv(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    nuts2_filter: str = "DE5",
    min_count: int = 5,
) -> pd.DataFrame:
    """Zerlegt Preisanomalie-Score nach CPV-Division: Region vs. Bund.

    Beantwortet: Ist der Preiseffekt breit oder auf 1-2 CPVs konzentriert?

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, ind_5_price_anomaly
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CPV, VALUE_EURO
        nuts2_filter: NUTS2-Praefix der Zielregion (z.B. "DE5" fuer Bremen)
        min_count: Mindestanzahl pro CPV-Division in der Region

    Returns:
        DataFrame mit cpv_div, count_region, count_bund,
        mean_price_anomaly_region, mean_price_anomaly_bund, delta_price_anomaly,
        mean_value_region, mean_value_bund — sortiert nach delta absteigend
    """
    merged = scores[["ID_NOTICE_CAN", "ind_5_price_anomaly"]].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CPV", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )
    merged["nuts2"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    merged["cpv_div"] = merged["CPV"].astype(str).str[:5]
    merged = merged.dropna(subset=["ind_5_price_anomaly"])

    region = merged[merged["nuts2"] == nuts2_filter]
    if region.empty:
        return pd.DataFrame()

    # Pro CPV-Division: Region vs. Bund
    region_agg = (
        region.groupby("cpv_div")
        .agg(
            count_region=("ind_5_price_anomaly", "size"),
            mean_price_anomaly_region=("ind_5_price_anomaly", "mean"),
            mean_value_region=("VALUE_EURO", "mean"),
        )
        .reset_index()
    )
    bund_agg = (
        merged.groupby("cpv_div")
        .agg(
            count_bund=("ind_5_price_anomaly", "size"),
            mean_price_anomaly_bund=("ind_5_price_anomaly", "mean"),
            mean_value_bund=("VALUE_EURO", "mean"),
        )
        .reset_index()
    )

    result = region_agg.merge(bund_agg, on="cpv_div", how="left")
    result = result[result["count_region"] >= min_count]
    result["delta_price_anomaly"] = (
        result["mean_price_anomaly_region"] - result["mean_price_anomaly_bund"]
    )
    return result.sort_values("delta_price_anomaly", ascending=False).reset_index(drop=True)
```

### Step 4: Tests gruen verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestDecomposePriceByCpv -v`
Expected: 4 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add Bremen price decomposition by CPV (Lead 2, Stufe 2a-4)"
```

---

## Task 2: Bremen vs. Stadtstaaten-Benchmark

**Lead 2 (Bremen-Preiseffekt), Stufe 2a-5**

**Ziel:** Bremen vs. Hamburg (DE6) und Berlin (DE3) vergleichen. Liegt Bremen im Stadtstaat-Korridor oder ist es ein Ausreisser?

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
# Ergaenzen in tests/analysis/test_lead_investigation.py
from scripts.analysis.lead_investigation import benchmark_stadtstaaten


class TestBenchmarkStadtstaaten:
    """Bremen vs. Hamburg vs. Berlin Vergleich."""

    @pytest.fixture
    def sample_data(self):
        """3 Stadtstaaten + 1 Flaechenland."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 13),
            "TAL_LOCATION_NUTS": [
                "DE501", "DE501", "DE501",   # Bremen
                "DE600", "DE600", "DE600",   # Hamburg
                "DE300", "DE300", "DE300",   # Berlin
                "DE212", "DE212", "DE212",   # Bayern
            ],
            "CPV": ["45210000"] * 12,
            "VALUE_EURO": [1e6] * 12,
            "TOP_TYPE": ["OPE"] * 12,
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 13),
            "integrity_index": [
                0.5, 0.6, 0.7,   # Bremen: mean 0.6
                0.3, 0.4, 0.35,  # Hamburg: mean 0.35
                0.4, 0.35, 0.45, # Berlin: mean 0.4
                0.2, 0.25, 0.3,  # Bayern: mean 0.25
            ],
            **{col: [0.3] * 12 for col in IND_COLS},
        })
        return scores, meta

    def test_returns_three_stadtstaaten(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert len(result) == 3
        assert set(result["nuts2"]) == {"DE3", "DE5", "DE6"}

    def test_contains_indicator_means(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        # Mindestens mean_score + pro-Indikator-Means
        assert "mean_score" in result.columns
        assert "mean_single_bidder" in result.columns

    def test_sorted_by_mean_score_desc(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert result.iloc[0]["mean_score"] >= result.iloc[-1]["mean_score"]

    def test_includes_bund_mean_as_reference(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert "bund_mean_score" in result.columns
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestBenchmarkStadtstaaten -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py

STADTSTAATEN = {"DE3": "Berlin", "DE5": "Bremen", "DE6": "Hamburg"}


def benchmark_stadtstaaten(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_count: int = 10,
) -> pd.DataFrame:
    """Vergleicht die 3 Stadtstaaten (Bremen, Berlin, Hamburg) + Bund-Referenz.

    Pro Stadtstaat: Mean-Score, Mean pro Indikator, Verfahrensart-Mix.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, TOP_TYPE
        min_count: Mindestanzahl pro Stadtstaat

    Returns:
        DataFrame mit nuts2, name, count, mean_score, mean_{ind},
        ope_share, bund_mean_score — sortiert nach mean_score absteigend
    """
    score_cols = ["ID_NOTICE_CAN", "integrity_index"] + [
        c for c in IND_COLS if c in scores.columns
    ]
    merged = scores[score_cols].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "TOP_TYPE"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )
    merged["nuts2"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]

    bund_mean = float(merged["integrity_index"].mean())

    rows = []
    for nuts2, name in STADTSTAATEN.items():
        region = merged[merged["nuts2"] == nuts2]
        if len(region) < min_count:
            continue

        row = {
            "nuts2": nuts2,
            "name": name,
            "count": len(region),
            "mean_score": float(region["integrity_index"].mean()),
            "bund_mean_score": bund_mean,
        }

        # Mean pro Indikator
        for col in IND_COLS:
            if col in region.columns:
                label = IND_LABELS.get(col, col)
                row[f"mean_{label}"] = float(region[col].mean())

        # OPE-Anteil
        if "TOP_TYPE" in region.columns:
            row["ope_share"] = float((region["TOP_TYPE"] == "OPE").mean())

        rows.append(row)

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values("mean_score", ascending=False).reset_index(drop=True)
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestBenchmarkStadtstaaten -v`
Expected: 4 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add Stadtstaaten benchmark Bremen vs Berlin vs Hamburg (Lead 2, 2a-5)"
```

---

## Task 3: Frankfurt Indikator-Dekomposition

**Lead 4 (Frankfurt), Stufe 2a-9**

**Ziel:** Welcher Indikator treibt Frankfurts Score (0.384 vs. 0.231 Bund)? + Top-Buyer identifizieren.

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
from scripts.analysis.lead_investigation import decompose_city_scores


class TestDecomposeCityScores:
    """Indikator-Dekomposition fuer eine Stadt + Top-Buyer."""

    @pytest.fixture
    def sample_data(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 7),
            "CAE_TOWN": ["Frankfurt am Main"] * 3 + ["Muenchen"] * 3,
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer B", "Buyer C", "Buyer C", "Buyer D"],
            "TAL_LOCATION_NUTS": ["DE712"] * 3 + ["DE212"] * 3,
            "TOP_TYPE": ["OPE", "NOC", "OPE", "OPE", "OPE", "OPE"],
            "CPV": ["45210000"] * 6,
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(1, 7),
            "integrity_index": [0.5, 0.6, 0.4, 0.2, 0.3, 0.2],
            "ind_1_single_bidder": [0.3, 0.4, 0.2, 0.1, 0.2, 0.1],
            "ind_5_price_anomaly": [0.8, 0.9, 0.7, 0.1, 0.2, 0.1],
        })
        return scores, meta

    def test_returns_indicator_breakdown(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Frankfurt am Main")
        assert "dominant_indicator" in result
        assert "indicator_means" in result
        assert isinstance(result["indicator_means"], dict)

    def test_returns_top_buyers(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Frankfurt am Main")
        assert "top_buyers" in result
        assert len(result["top_buyers"]) > 0
        # Buyer A hat 2 Records in Frankfurt
        assert result["top_buyers"][0]["CAE_NAME"] == "Buyer A"

    def test_unknown_city_returns_empty(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Atlantis")
        assert result["count"] == 0
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestDecomposeCityScores -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py

def decompose_city_scores(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    city: str = "Frankfurt am Main",
    top_n_buyers: int = 10,
) -> dict:
    """Zerlegt Score einer Stadt in Indikator-Beitraege + Top-Buyer.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, CAE_TOWN, CAE_NAME, TOP_TYPE
        city: Stadtname (exakter Match auf CAE_TOWN)
        top_n_buyers: Anzahl Top-Buyer nach Mean-Score

    Returns:
        dict mit: city, count, mean_score, bund_mean_score,
        indicator_means (dict), dominant_indicator, top_buyers (list of dicts)
    """
    score_cols = ["ID_NOTICE_CAN", "integrity_index"] + [
        c for c in IND_COLS if c in scores.columns
    ]
    merged = scores[score_cols].merge(
        meta[["ID_NOTICE_CAN", "CAE_TOWN", "CAE_NAME", "TOP_TYPE"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    city_data = merged[merged["CAE_TOWN"] == city]
    if city_data.empty:
        return {"city": city, "count": 0, "mean_score": np.nan,
                "bund_mean_score": np.nan, "indicator_means": {},
                "dominant_indicator": "keine", "top_buyers": []}

    bund_mean = float(merged["integrity_index"].mean())

    # Indikator-Means
    indicator_means = {}
    dominant_val = 0.0
    dominant_name = "keine"
    for col in IND_COLS:
        if col in city_data.columns:
            label = IND_LABELS.get(col, col)
            mean_val = float(city_data[col].mean())
            indicator_means[label] = mean_val
            if mean_val > dominant_val:
                dominant_val = mean_val
                dominant_name = label

    # Top-Buyer
    buyer_agg = (
        city_data.groupby("CAE_NAME")
        .agg(count=("integrity_index", "size"),
             mean_score=("integrity_index", "mean"))
        .reset_index()
        .sort_values("mean_score", ascending=False)
        .head(top_n_buyers)
    )
    top_buyers = buyer_agg.to_dict("records")

    return {
        "city": city,
        "count": len(city_data),
        "mean_score": float(city_data["integrity_index"].mean()),
        "bund_mean_score": bund_mean,
        "indicator_means": indicator_means,
        "dominant_indicator": dominant_name,
        "top_buyers": top_buyers,
    }
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestDecomposeCityScores -v`
Expected: 3 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add city score decomposition with top-buyers (Lead 4, 2a-9)"
```

---

## Task 4: Temporal-Shifts Richtungsanalyse

**Lead 5 (Temporal-Shifts), Stufe 2a-10 (teilweise)**

**Ziel:** Top-20 Non-COVID-Shifts nach positivem Delta filtern (Score-Verschlechterung = investigativ relevanter).

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
from scripts.analysis.lead_investigation import filter_investigative_shifts


class TestFilterInvestigativeShifts:
    """Filtert Temporal-Shifts nach investigativer Relevanz."""

    @pytest.fixture
    def shifts(self):
        return pd.DataFrame({
            "CAE_NAME": ["A", "B", "C", "D", "E"],
            "period_before": ["2019-H1", "2020-H1", "2019-H2", "2021-H1", "2022-H1"],
            "period_after": ["2019-H2", "2020-H2", "2020-H1", "2021-H2", "2022-H2"],
            "mean_before": [0.2, 0.3, 0.4, 0.5, 0.1],
            "mean_after": [0.5, 0.1, 0.7, 0.2, 0.6],
            "delta": [0.3, -0.2, 0.3, -0.3, 0.5],
            "n_before": [10, 15, 12, 8, 20],
            "n_after": [10, 15, 12, 8, 20],
            "is_covid_shift": [False, True, True, True, False],
        })

    def test_excludes_covid_shifts(self, shifts):
        result = filter_investigative_shifts(shifts)
        assert all(~result["is_covid_shift"])

    def test_only_positive_delta(self, shifts):
        result = filter_investigative_shifts(shifts)
        assert all(result["delta"] > 0)

    def test_sorted_by_delta_desc(self, shifts):
        result = filter_investigative_shifts(shifts)
        deltas = result["delta"].tolist()
        assert deltas == sorted(deltas, reverse=True)

    def test_top_n_limits_output(self, shifts):
        result = filter_investigative_shifts(shifts, top_n=1)
        assert len(result) <= 1
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestFilterInvestigativeShifts -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py

def filter_investigative_shifts(
    shifts: pd.DataFrame,
    top_n: int = 20,
    min_delta: float = 0.05,
) -> pd.DataFrame:
    """Filtert Temporal-Shifts auf investigativ relevante Faelle.

    Nur: positive Deltas (Score-Verschlechterung) + Non-COVID.

    Args:
        shifts: Output von deepdive.detect_buyer_score_shifts()
        top_n: Maximale Anzahl Ergebnisse
        min_delta: Mindest-Score-Anstieg

    Returns:
        Gefilterte Shifts, sortiert nach delta absteigend
    """
    filtered = shifts[
        (~shifts["is_covid_shift"]) & (shifts["delta"] > min_delta)
    ].copy()
    return (
        filtered.sort_values("delta", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestFilterInvestigativeShifts -v`
Expected: 4 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add investigative temporal-shift filter (Lead 5, 2a-10)"
```

---

## Task 5: OPE-Stichprobe + TED-Links generieren

**Lead 6 (OPE-Paradox), Stufe 2a-11 (teilweise)**

**Ziel:** Aus den ~150 verbleibenden echten OPE-Anomalien (nach v1.2-Filter) 20 zufaellig ziehen + TED-Links fuer manuelle Pruefung generieren.

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
from scripts.analysis.lead_investigation import sample_ope_for_review


class TestSampleOpeForReview:
    """Stichprobe aus OPE-Anomalien mit TED-Links."""

    @pytest.fixture
    def ope_validated(self):
        return pd.DataFrame({
            "ID_NOTICE_CAN": [f"2021-OJS-{i}" for i in range(1, 31)],
            "integrity_index": np.linspace(0.9, 0.5, 30),
            "classification": (
                ["plausible_anomaly"] * 15
                + ["inconclusive"] * 10
                + ["likely_artifact"] * 5
            ),
            "VALUE_EURO": [1e6] * 30,
            "TOP_TYPE": ["OPE"] * 30,
        })

    def test_excludes_likely_artifacts(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=20, seed=42)
        assert all(result["classification"] != "likely_artifact")

    def test_returns_n_or_fewer(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=20, seed=42)
        assert len(result) <= 20

    def test_has_ted_url_column(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=5, seed=42)
        assert "ted_url" in result.columns
        # URL-Format pruefen
        for url in result["ted_url"]:
            assert url.startswith("https://ted.europa.eu/en/notice/-/detail/")

    def test_reproducible_with_seed(self, ope_validated):
        r1 = sample_ope_for_review(ope_validated, n=10, seed=42)
        r2 = sample_ope_for_review(ope_validated, n=10, seed=42)
        assert list(r1["ID_NOTICE_CAN"]) == list(r2["ID_NOTICE_CAN"])
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestSampleOpeForReview -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py

def sample_ope_for_review(
    ope_validated: pd.DataFrame,
    n: int = 20,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht Zufallsstichprobe aus OPE-Anomalien fuer manuelle Pruefung.

    Schliesst likely_artifacts aus. Generiert TED-Links.

    Args:
        ope_validated: Output von deepdive.validate_ope_top_n() —
                       muss 'classification' und 'ID_NOTICE_CAN' enthalten
        n: Stichprobengroesse
        seed: Random-Seed fuer Reproduzierbarkeit

    Returns:
        DataFrame mit Stichprobe + ted_url Spalte
    """
    candidates = ope_validated[
        ope_validated["classification"] != "likely_artifact"
    ].copy()

    sample_size = min(n, len(candidates))
    if sample_size == 0:
        result = candidates.head(0).copy()
        result["ted_url"] = pd.Series(dtype=str)
        return result

    sampled = candidates.sample(n=sample_size, random_state=seed).copy()
    sampled["ted_url"] = sampled["ID_NOTICE_CAN"].apply(
        lambda x: f"https://ted.europa.eu/en/notice/-/detail/{x}"
    )
    return sampled.reset_index(drop=True)
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestSampleOpeForReview -v`
Expected: 4 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add OPE sample with TED links for manual review (Lead 6, 2a-11)"
```

---

## Task 6: Cross-Lead-Buyer-Overlap

**Alle Leads, Anhang A**

**Ziel:** Buyer die in >= 2 Leads auftauchen = hoechste investigative Prioritaet. Overlap-Matrix + Priority-Score.

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
from scripts.analysis.lead_investigation import find_cross_lead_buyers


class TestFindCrossLeadBuyers:
    """Buyer die in mehreren Leads erscheinen."""

    @pytest.fixture
    def lead_data(self):
        splitting = pd.DataFrame({
            "CAE_NAME": ["Buyer A", "Buyer B"],
            "cluster_sum": [5e6, 4e6],
        })
        pairs = pd.DataFrame({
            "CAE_NAME": ["Buyer A", "Buyer C"],
            "WIN_NAME": ["Supplier X", "Supplier Y"],
            "count": [10, 5],
            "mean_score": [0.5, 0.4],
            "total_value": [10e6, 5e6],
        })
        regional = pd.DataFrame({
            "region": ["Frankfurt am Main"],
            "count": [50],
            "mean_score": [0.384],
        })
        shifts = pd.DataFrame({
            "CAE_NAME": ["Buyer A", "Buyer D"],
            "delta": [0.3, 0.2],
            "is_covid_shift": [False, False],
        })
        return splitting, pairs, regional, shifts

    def test_buyer_a_in_three_leads(self, lead_data):
        splitting, pairs, regional, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        buyer_a = result[result["CAE_NAME"] == "Buyer A"]
        assert len(buyer_a) == 1
        assert buyer_a.iloc[0]["n_leads"] == 3

    def test_sorted_by_n_leads_desc(self, lead_data):
        splitting, pairs, regional, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        leads_list = result["n_leads"].tolist()
        assert leads_list == sorted(leads_list, reverse=True)

    def test_has_lead_flags(self, lead_data):
        splitting, pairs, regional, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        assert "in_splitting" in result.columns
        assert "in_pairs" in result.columns
        assert "in_shifts" in result.columns
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestFindCrossLeadBuyers -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py

def find_cross_lead_buyers(
    splitting_clusters: pd.DataFrame,
    suspicious_pairs: pd.DataFrame,
    temporal_shifts: pd.DataFrame,
) -> pd.DataFrame:
    """Findet Buyer die in mehreren Leads erscheinen.

    Buyer mit >= 2 Lead-Treffern haben die hoechste investigative Prioritaet.

    Args:
        splitting_clusters: Output von find_splitting_clusters() — CAE_NAME
        suspicious_pairs: Output von find_suspicious_pairs() — CAE_NAME
        temporal_shifts: Output von detect_buyer_score_shifts() — CAE_NAME

    Returns:
        DataFrame mit CAE_NAME, n_leads, in_splitting, in_pairs, in_shifts,
        sortiert nach n_leads absteigend
    """
    # Buyer-Sets pro Lead
    splitting_buyers = set(splitting_clusters["CAE_NAME"].unique()) if not splitting_clusters.empty else set()
    pairs_buyers = set(suspicious_pairs["CAE_NAME"].unique()) if not suspicious_pairs.empty else set()
    shifts_buyers = set(temporal_shifts["CAE_NAME"].unique()) if not temporal_shifts.empty else set()

    all_buyers = splitting_buyers | pairs_buyers | shifts_buyers

    rows = []
    for buyer in all_buyers:
        in_splitting = buyer in splitting_buyers
        in_pairs = buyer in pairs_buyers
        in_shifts = buyer in shifts_buyers
        n_leads = sum([in_splitting, in_pairs, in_shifts])
        rows.append({
            "CAE_NAME": buyer,
            "n_leads": n_leads,
            "in_splitting": in_splitting,
            "in_pairs": in_pairs,
            "in_shifts": in_shifts,
        })

    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values("n_leads", ascending=False).reset_index(drop=True)
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestFindCrossLeadBuyers -v`
Expected: 3 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add cross-lead buyer overlap analysis (Anhang A)"
```

---

## Task 7: TED-API-Client (Volltexte abrufen)

**Lead 1 (Splitting) + Lead 3 (Rahmenvertraege), Stufe 2a-1 / 2a-8**

**Ziel:** TED Search API v3 Client — Notice-Volltexte abrufen (Beschreibung, Lose, Verfahrenstyp). Basis fuer Text-Similarity (Task 9) und Rahmenvertrags-Check (Task 8).

**Files:**
- Create: `scripts/enrichment/__init__.py`
- Create: `scripts/enrichment/ted_fulltext.py`
- Create: `tests/enrichment/__init__.py`
- Create: `tests/enrichment/test_ted_fulltext.py`

**HINWEIS:** TED API v3 Docs: `https://api.ted.europa.eu/docs/index.html`
- Basis-URL: `https://api.ted.europa.eu/v3/notices/{notice_id}`
- Kein API-Key noetig fuer publizierte Notices
- Rate Limit: ~10 Requests/Sekunde (Fair Use)
- Response: JSON mit Feldern wie `description`, `lots`, `procedure_type`
- Alternativer Endpunkt: `https://api.ted.europa.eu/v3/notices/search` (Bulk-Suche)

### Step 1: Failing Test (Unit-Test mit Mock)

```python
# tests/enrichment/__init__.py
# (leer)

# tests/enrichment/test_ted_fulltext.py
"""Tests fuer TED-Fulltext-Client."""
import json
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from scripts.enrichment.ted_fulltext import (
    fetch_notice_detail,
    fetch_notices_batch,
    extract_notice_text,
    check_framework_agreement,
)


class TestFetchNoticeDetail:
    """Einzelne Notice von TED API abrufen."""

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_json_on_success(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "ND": "2021-OJS-123",
            "description": [{"text": "Bauarbeiten"}],
        }
        mock_get.return_value = mock_resp

        result = fetch_notice_detail("2021-OJS-123")
        assert result["ND"] == "2021-OJS-123"

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_none_on_404(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        result = fetch_notice_detail("nonexistent")
        assert result is None

    @patch("scripts.enrichment.ted_fulltext.requests.get")
    def test_returns_none_on_timeout(self, mock_get):
        import requests as req
        mock_get.side_effect = req.Timeout("timeout")

        result = fetch_notice_detail("2021-OJS-123")
        assert result is None


class TestExtractNoticeText:
    """Text aus Notice-JSON extrahieren."""

    def test_extracts_description_and_title(self):
        notice = {
            "title": [{"text": "Neubau Schule"}],
            "description": [{"text": "Bauarbeiten fuer Schulneubau"}],
            "lots": [
                {"description": [{"text": "Los 1: Rohbau"}]},
                {"description": [{"text": "Los 2: Elektro"}]},
            ],
        }
        text = extract_notice_text(notice)
        assert "Neubau Schule" in text
        assert "Bauarbeiten fuer Schulneubau" in text
        assert "Rohbau" in text

    def test_handles_missing_fields(self):
        notice = {"ND": "test-123"}
        text = extract_notice_text(notice)
        assert isinstance(text, str)


class TestCheckFrameworkAgreement:
    """Rahmenvertrags-Erkennung in Notice-Texten."""

    def test_detects_rahmenvereinbarung(self):
        notice = {
            "description": [{"text": "Rahmenvereinbarung fuer Bauleistungen"}],
        }
        assert check_framework_agreement(notice) is True

    def test_detects_framework_agreement(self):
        notice = {
            "description": [{"text": "Framework agreement for construction"}],
        }
        assert check_framework_agreement(notice) is True

    def test_returns_false_for_normal_notice(self):
        notice = {
            "description": [{"text": "Neubau einer Grundschule"}],
        }
        assert check_framework_agreement(notice) is False

    def test_handles_empty_notice(self):
        assert check_framework_agreement({}) is False


class TestFetchNoticesBatch:
    """Batch-Abruf mehrerer Notices."""

    @patch("scripts.enrichment.ted_fulltext.fetch_notice_detail")
    def test_returns_dict_of_results(self, mock_fetch):
        mock_fetch.side_effect = [
            {"ND": "a", "description": []},
            None,  # 404
            {"ND": "c", "description": []},
        ]
        result = fetch_notices_batch(["a", "b", "c"])
        assert len(result) == 2
        assert "a" in result
        assert "b" not in result
        assert "c" in result
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/enrichment/test_ted_fulltext.py -v`
Expected: FAIL (ImportError)

### Step 3: Implementierung

```python
# scripts/enrichment/__init__.py
# (leer)

# scripts/enrichment/ted_fulltext.py
"""TED API Client: Abruf von Notice-Volltexten fuer Stufe 2a/2b.

TED API v3 Dokumentation: https://api.ted.europa.eu/docs/index.html
Kein API-Key noetig fuer publizierte Notices.
Rate Limit: Fair Use, ~10 req/s empfohlen.
"""
import logging
import re
import time

import requests

logger = logging.getLogger(__name__)

TED_API_BASE = "https://api.ted.europa.eu/v3/notices"
TED_WEB_BASE = "https://ted.europa.eu/en/notice/-/detail"
REQUEST_TIMEOUT = 30
BATCH_DELAY = 0.15  # 150ms zwischen Requests (Fair Use)

# Rahmenvertrags-Signalwoerter (deutsch + englisch)
_FRAMEWORK_PATTERNS = re.compile(
    r"rahmenvereinbarung|rahmenvertrag|framework\s+agreement",
    re.IGNORECASE,
)


def fetch_notice_detail(notice_id: str) -> dict | None:
    """Ruft eine einzelne Notice von der TED API ab.

    Args:
        notice_id: TED Notice-ID (z.B. "2021/S 123-456789" oder "2021-OJS-123")

    Returns:
        JSON-dict der Notice oder None bei Fehler/404
    """
    url = f"{TED_API_BASE}/{notice_id}"
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            return resp.json()
        logger.warning("TED API %s: HTTP %d", notice_id, resp.status_code)
        return None
    except (requests.Timeout, requests.ConnectionError) as exc:
        logger.warning("TED API %s: %s", notice_id, exc)
        return None


def fetch_notices_batch(
    notice_ids: list[str],
    delay: float = BATCH_DELAY,
) -> dict[str, dict]:
    """Ruft mehrere Notices sequentiell ab (mit Rate Limiting).

    Args:
        notice_ids: Liste von Notice-IDs
        delay: Wartezeit zwischen Requests in Sekunden

    Returns:
        dict: notice_id → JSON-dict (nur erfolgreiche Abrufe)
    """
    results = {}
    for i, nid in enumerate(notice_ids):
        data = fetch_notice_detail(nid)
        if data is not None:
            results[nid] = data
        if i < len(notice_ids) - 1:
            time.sleep(delay)
    logger.info("TED Batch: %d/%d erfolgreich", len(results), len(notice_ids))
    return results


def extract_notice_text(notice: dict) -> str:
    """Extrahiert lesbaren Text aus einer TED-Notice (Titel, Beschreibung, Lose).

    Args:
        notice: JSON-dict einer Notice

    Returns:
        Zusammengefuegter Text aller relevanten Felder
    """
    parts = []

    # Titel
    for item in notice.get("title", []):
        if isinstance(item, dict) and "text" in item:
            parts.append(item["text"])
        elif isinstance(item, str):
            parts.append(item)

    # Beschreibung
    for item in notice.get("description", []):
        if isinstance(item, dict) and "text" in item:
            parts.append(item["text"])
        elif isinstance(item, str):
            parts.append(item)

    # Lose
    for lot in notice.get("lots", []):
        for item in lot.get("description", []):
            if isinstance(item, dict) and "text" in item:
                parts.append(item["text"])
            elif isinstance(item, str):
                parts.append(item)

    return " ".join(parts)


def check_framework_agreement(notice: dict) -> bool:
    """Prueft ob eine Notice eine Rahmenvereinbarung enthaelt.

    Args:
        notice: JSON-dict einer Notice

    Returns:
        True wenn Rahmenvertrags-Signal gefunden
    """
    text = extract_notice_text(notice)
    return bool(_FRAMEWORK_PATTERNS.search(text))
```

### Step 4: Tests gruen

Run: `python -m pytest tests/enrichment/test_ted_fulltext.py -v`
Expected: 9 PASSED

### Step 5: Commit

```bash
git add scripts/enrichment/__init__.py scripts/enrichment/ted_fulltext.py tests/enrichment/__init__.py tests/enrichment/test_ted_fulltext.py
git commit -m "feat: add TED API fulltext client with framework detection (Lead 1+3)"
```

---

## Task 8: Rahmenvertrags-Check fuer Buyer-Supplier-Paare

**Lead 3 (Wiederholungspaare), Stufe 2a-8**

**Ziel:** Top-Buyer-Supplier-Paare auf Rahmenvertraege pruefen. >= 50% Rahmenvertrag → Lead abgestuft.

**Files:**
- Modify: `scripts/analysis/lead_investigation.py`
- Modify: `tests/analysis/test_lead_investigation.py`

### Step 1: Failing Test

```python
from unittest.mock import patch
from scripts.analysis.lead_investigation import check_pairs_for_frameworks


class TestCheckPairsForFrameworks:
    """Rahmenvertrags-Check fuer Top-Buyer-Supplier-Paare."""

    @pytest.fixture
    def pairs_with_notices(self):
        """Paare mit zugeordneten Notice-IDs."""
        return pd.DataFrame({
            "CAE_NAME": ["Buyer A", "Buyer B"],
            "WIN_NAME": ["Supplier X", "Supplier Y"],
            "count": [10, 5],
            "mean_score": [0.5, 0.4],
            "total_value": [10e6, 5e6],
        })

    @pytest.fixture
    def meta_with_ids(self):
        return pd.DataFrame({
            "ID_NOTICE_CAN": ["n1", "n2", "n3", "n4"],
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer B", "Buyer B"],
            "WIN_NAME": ["Supplier X", "Supplier X", "Supplier Y", "Supplier Y"],
        })

    @patch("scripts.analysis.lead_investigation.fetch_notices_batch")
    def test_returns_framework_flag(self, mock_fetch, pairs_with_notices, meta_with_ids):
        # Simuliere: n1 = Rahmenvertrag, n2 = normal
        mock_fetch.return_value = {
            "n1": {"description": [{"text": "Rahmenvereinbarung fuer Bauleistungen"}]},
            "n2": {"description": [{"text": "Neubau Schule"}]},
            "n3": {"description": [{"text": "Framework agreement"}]},
            "n4": {"description": [{"text": "Sanierung Sporthalle"}]},
        }
        result = check_pairs_for_frameworks(
            pairs_with_notices, meta_with_ids, max_notices_per_pair=2,
        )
        assert "framework_rate" in result.columns
        assert "n_checked" in result.columns

    @patch("scripts.analysis.lead_investigation.fetch_notices_batch")
    def test_framework_rate_correct(self, mock_fetch, pairs_with_notices, meta_with_ids):
        mock_fetch.return_value = {
            "n1": {"description": [{"text": "Rahmenvereinbarung"}]},
            "n2": {"description": [{"text": "Rahmenvereinbarung"}]},
            "n3": {"description": [{"text": "Neubau"}]},
            "n4": {"description": [{"text": "Neubau"}]},
        }
        result = check_pairs_for_frameworks(
            pairs_with_notices, meta_with_ids, max_notices_per_pair=2,
        )
        # Buyer A: 2/2 = 100%, Buyer B: 0/2 = 0%
        buyer_a = result[result["CAE_NAME"] == "Buyer A"]
        assert buyer_a.iloc[0]["framework_rate"] == 1.0
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestCheckPairsForFrameworks -v`
Expected: FAIL

### Step 3: Implementierung

```python
# Ergaenzen in scripts/analysis/lead_investigation.py
from scripts.enrichment.ted_fulltext import (
    check_framework_agreement,
    fetch_notices_batch,
)


def check_pairs_for_frameworks(
    pairs: pd.DataFrame,
    meta: pd.DataFrame,
    max_notices_per_pair: int = 5,
) -> pd.DataFrame:
    """Prueft Top-Buyer-Supplier-Paare auf Rahmenvertraege via TED API.

    Fuer jedes Paar werden bis zu max_notices_per_pair Notices abgerufen
    und auf Rahmenvertrags-Signalwoerter geprueft.

    Args:
        pairs: Output von find_suspicious_pairs() — CAE_NAME, WIN_NAME, count, ...
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, WIN_NAME
        max_notices_per_pair: Max. Notices pro Paar zum Pruefen

    Returns:
        pairs mit zusaetzlichen Spalten: framework_rate, n_checked, notice_ids_checked
    """
    result = pairs.copy()
    framework_rates = []
    n_checked_list = []
    ids_checked_list = []

    for _, row in pairs.iterrows():
        buyer, supplier = row["CAE_NAME"], row["WIN_NAME"]
        # Notice-IDs fuer dieses Paar finden
        pair_notices = meta[
            (meta["CAE_NAME"] == buyer) & (meta["WIN_NAME"] == supplier)
        ]["ID_NOTICE_CAN"].tolist()

        sample_ids = pair_notices[:max_notices_per_pair]
        if not sample_ids:
            framework_rates.append(np.nan)
            n_checked_list.append(0)
            ids_checked_list.append([])
            continue

        notices = fetch_notices_batch(sample_ids)
        n_checked = len(notices)
        n_framework = sum(
            check_framework_agreement(notice) for notice in notices.values()
        )

        framework_rates.append(n_framework / n_checked if n_checked > 0 else np.nan)
        n_checked_list.append(n_checked)
        ids_checked_list.append(list(notices.keys()))

    result["framework_rate"] = framework_rates
    result["n_checked"] = n_checked_list
    result["notice_ids_checked"] = ids_checked_list
    return result
```

### Step 4: Tests gruen

Run: `python -m pytest tests/analysis/test_lead_investigation.py::TestCheckPairsForFrameworks -v`
Expected: 2 PASSED

### Step 5: Commit

```bash
git add scripts/analysis/lead_investigation.py tests/analysis/test_lead_investigation.py
git commit -m "feat: add framework agreement check for buyer-supplier pairs (Lead 3, 2a-8)"
```

---

## Task 9: Text-Similarity fuer Splitting-Cluster

**Lead 1 (Splitting), Stufe 2b-2**

**Ziel:** TF-IDF-Similarity zwischen Notices innerhalb eines Splitting-Clusters. Hohe Aehnlichkeit = gleicher Leistungsgegenstand → Splitting-Indiz.

**Files:**
- Create: `scripts/enrichment/text_similarity.py`
- Create: `tests/enrichment/test_text_similarity.py`

### Step 1: Failing Test

```python
# tests/enrichment/test_text_similarity.py
"""Tests fuer Text-Similarity (TF-IDF)."""
import numpy as np
import pytest

from scripts.enrichment.text_similarity import (
    compute_tfidf_similarity,
    compute_cluster_similarity,
)


class TestComputeTfidfSimilarity:
    """TF-IDF Cosine Similarity zwischen Texten."""

    def test_identical_texts_similarity_1(self):
        texts = ["Bauarbeiten Neubau Schule", "Bauarbeiten Neubau Schule"]
        matrix = compute_tfidf_similarity(texts)
        assert matrix.shape == (2, 2)
        assert abs(matrix[0, 1] - 1.0) < 0.01

    def test_different_texts_low_similarity(self):
        texts = [
            "Bauarbeiten Neubau Schule Grundstein",
            "Lieferung Bueromoebel Stahl Metall",
        ]
        matrix = compute_tfidf_similarity(texts)
        assert matrix[0, 1] < 0.3

    def test_empty_texts_handled(self):
        texts = ["", "Bauarbeiten"]
        matrix = compute_tfidf_similarity(texts)
        assert matrix.shape == (2, 2)

    def test_single_text_returns_1x1(self):
        matrix = compute_tfidf_similarity(["Nur ein Text"])
        assert matrix.shape == (1, 1)


class TestComputeClusterSimilarity:
    """Intra-Cluster-Similarity fuer Splitting-Analyse."""

    def test_returns_mean_similarity(self):
        texts = {
            "n1": "Neubau Schule Bauarbeiten",
            "n2": "Neubau Schule Sanierung",
            "n3": "Voellig anderes Thema Lieferung",
        }
        result = compute_cluster_similarity(texts)
        assert "mean_similarity" in result
        assert 0.0 <= result["mean_similarity"] <= 1.0

    def test_returns_pairwise_details(self):
        texts = {
            "n1": "Bauarbeiten Schule",
            "n2": "Bauarbeiten Schule",
        }
        result = compute_cluster_similarity(texts)
        assert "pairwise" in result
        assert len(result["pairwise"]) == 1  # 1 Paar bei 2 Notices

    def test_single_notice_returns_nan(self):
        texts = {"n1": "Nur eine Notice"}
        result = compute_cluster_similarity(texts)
        assert np.isnan(result["mean_similarity"])
```

### Step 2: Test Failure verifizieren

Run: `python -m pytest tests/enrichment/test_text_similarity.py -v`
Expected: FAIL

### Step 3: Implementierung

```python
# scripts/enrichment/text_similarity.py
"""Text-Similarity via TF-IDF fuer Splitting-Cluster-Analyse.

Vergleicht Ausschreibungstexte innerhalb eines Clusters.
Hohe Cosine-Similarity → gleicher Leistungsgegenstand → Splitting-Indiz.
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_tfidf_similarity(texts: list[str]) -> np.ndarray:
    """Berechnet paarweise Cosine-Similarity via TF-IDF.

    Args:
        texts: Liste von Texten

    Returns:
        n×n Similarity-Matrix (numpy array)
    """
    if len(texts) < 1:
        return np.array([[]])

    vectorizer = TfidfVectorizer(
        max_features=5000,
        stop_words=None,  # Deutsch — kein eingebauter Stopword-Filter
        min_df=1,
        ngram_range=(1, 2),
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(texts)
    except ValueError:
        # Alle Texte leer
        return np.zeros((len(texts), len(texts)))

    return cosine_similarity(tfidf_matrix)


def compute_cluster_similarity(
    notice_texts: dict[str, str],
) -> dict:
    """Berechnet Intra-Cluster-Similarity fuer einen Splitting-Cluster.

    Args:
        notice_texts: dict notice_id → Volltext

    Returns:
        dict mit: mean_similarity, max_similarity, min_similarity,
        pairwise (list of dicts: id_a, id_b, similarity)
    """
    ids = list(notice_texts.keys())
    texts = [notice_texts[nid] for nid in ids]

    if len(texts) < 2:
        return {
            "mean_similarity": np.nan,
            "max_similarity": np.nan,
            "min_similarity": np.nan,
            "pairwise": [],
        }

    sim_matrix = compute_tfidf_similarity(texts)

    # Obere Dreiecksmatrix (ohne Diagonale)
    pairwise = []
    similarities = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            sim = float(sim_matrix[i, j])
            pairwise.append({
                "id_a": ids[i],
                "id_b": ids[j],
                "similarity": round(sim, 4),
            })
            similarities.append(sim)

    return {
        "mean_similarity": float(np.mean(similarities)),
        "max_similarity": float(np.max(similarities)),
        "min_similarity": float(np.min(similarities)),
        "pairwise": pairwise,
    }
```

### Step 4: Tests gruen

Run: `python -m pytest tests/enrichment/test_text_similarity.py -v`
Expected: 7 PASSED

### Step 5: Commit

```bash
git add scripts/enrichment/text_similarity.py tests/enrichment/test_text_similarity.py
git commit -m "feat: add TF-IDF text similarity for splitting clusters (Lead 1, 2b-2)"
```

---

## Task 10: Notebook 07 — Lead-Investigation Ergebnisse

**Alle Leads**

**Ziel:** Zentrales Notebook das alle Stufe-2a-Analysen ausfuehrt und Ergebnisse visualisiert.

**Files:**
- Create: `notebooks/07_lead_investigation.ipynb`

**HINWEIS:** Dieses Notebook wird NICHT im Test ausgefuehrt (kein pytest). Es dient der explorativen Analyse und ist das Hauptartefakt fuer den Gate-2a-Entscheid.

### Step 1: Notebook erstellen

Das Notebook hat folgende Zellen:

**Zelle 1: Setup + Daten laden**
```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Projekt-Root
ROOT = Path(".").resolve().parent if "notebooks" in str(Path(".").resolve()) else Path(".")

# Daten laden
meta = pd.read_parquet(ROOT / "data/processed/ted_cpv45_de_2018_2023_clean.parquet")
scores = pd.read_parquet(ROOT / "data/processed/integrity_scores.parquet")

# Entity Resolution anwenden
from scripts.analysis.deepdive import apply_entity_mapping
meta = apply_entity_mapping(
    meta,
    str(ROOT / "data/processed/entity_mapping_buyers.parquet"),
    str(ROOT / "data/processed/entity_mapping_suppliers.parquet"),
)

print(f"Records: {len(meta):,}")
print(f"Scores: {len(scores):,}")
print(f"Score-Version: v1.2")
```

**Zelle 2: Lead 2 — Bremen Preisdekomposition**
```python
from scripts.analysis.lead_investigation import decompose_price_by_cpv

bremen_cpv = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5", min_count=5)
print(f"Bremen CPV-Divisionen mit >= 5 Records: {len(bremen_cpv)}")
display(bremen_cpv.head(15))

# Visualisierung: Delta-Balkendiagramm
fig, ax = plt.subplots(figsize=(12, 6))
top_cpv = bremen_cpv.head(10)
colors = ["#d32f2f" if d > 0 else "#1976d2" for d in top_cpv["delta_price_anomaly"]]
ax.barh(top_cpv["cpv_div"], top_cpv["delta_price_anomaly"], color=colors)
ax.set_xlabel("Delta Preisanomalie (Bremen - Bund)")
ax.set_title("Lead 2: Bremen Preisanomalie nach CPV-Division")
ax.axvline(0, color="gray", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(ROOT / "notebooks/fig_07_bremen_cpv_delta.png", dpi=150)
plt.show()
```

**Zelle 3: Lead 2 — Stadtstaaten-Benchmark**
```python
from scripts.analysis.lead_investigation import benchmark_stadtstaaten

benchmark = benchmark_stadtstaaten(scores, meta, min_count=10)
display(benchmark)

# Visualisierung: Indikator-Radar (vereinfacht als Balken)
ind_labels = ["single_bidder", "short_deadline", "procedure_transparency",
              "repeat_winner", "price_anomaly", "contract_splitting", "contract_amendments"]
fig, ax = plt.subplots(figsize=(14, 6))
x = np.arange(len(ind_labels))
width = 0.25
for i, (_, row) in enumerate(benchmark.iterrows()):
    vals = [row.get(f"mean_{label}", 0) for label in ind_labels]
    ax.bar(x + i * width, vals, width, label=row["name"])
ax.set_xticks(x + width)
ax.set_xticklabels(ind_labels, rotation=45, ha="right")
ax.set_ylabel("Mean Indikator-Score")
ax.set_title("Lead 2: Stadtstaaten-Benchmark (Bremen vs. Berlin vs. Hamburg)")
ax.legend()
plt.tight_layout()
plt.savefig(ROOT / "notebooks/fig_07_stadtstaaten_benchmark.png", dpi=150)
plt.show()
```

**Zelle 4: Lead 4 — Frankfurt Dekomposition**
```python
from scripts.analysis.lead_investigation import decompose_city_scores

frankfurt = decompose_city_scores(scores, meta, city="Frankfurt am Main")
print(f"Frankfurt: {frankfurt['count']} Vergaben, Mean Score: {frankfurt['mean_score']:.3f}")
print(f"Bund Mean: {frankfurt['bund_mean_score']:.3f}")
print(f"Dominanter Indikator: {frankfurt['dominant_indicator']}")
print("\nIndikator-Means:")
for ind, val in frankfurt["indicator_means"].items():
    print(f"  {ind}: {val:.3f}")
print("\nTop-Buyer:")
for buyer in frankfurt["top_buyers"][:5]:
    print(f"  {buyer['CAE_NAME']}: {buyer['mean_score']:.3f} ({buyer['count']} Vergaben)")
```

**Zelle 5: Lead 5 — Temporal-Shifts**
```python
from scripts.analysis.deepdive import detect_buyer_score_shifts
from scripts.analysis.lead_investigation import filter_investigative_shifts

all_shifts = detect_buyer_score_shifts(scores, meta, min_tenders=10)
investigative = filter_investigative_shifts(all_shifts, top_n=20)
print(f"Alle Shifts: {len(all_shifts)}")
print(f"Investigativ relevante (Non-COVID, positives Delta): {len(investigative)}")
display(investigative)
```

**Zelle 6: Lead 6 — OPE-Stichprobe**
```python
from scripts.analysis.cluster_investigation import find_ope_anomalies
from scripts.analysis.deepdive import validate_ope_top_n
from scripts.analysis.lead_investigation import sample_ope_for_review

ope = find_ope_anomalies(scores, meta, percentile=0.95)
ope_validated = validate_ope_top_n(ope, meta, top_n=200, min_value_eur=100)
print(f"OPE-Anomalien (P95): {len(ope)}")
print(f"Davon validiert: {len(ope_validated)}")
print(f"Klassifikation:")
print(ope_validated["classification"].value_counts())

sample = sample_ope_for_review(ope_validated, n=20, seed=42)
print(f"\nStichprobe fuer manuelle Pruefung: {len(sample)} Faelle")
display(sample[["ID_NOTICE_CAN", "integrity_index", "classification", "ted_url"]])
```

**Zelle 7: Cross-Lead-Overlap**
```python
from scripts.analysis.cluster_investigation import find_splitting_clusters, find_suspicious_pairs
from scripts.analysis.lead_investigation import find_cross_lead_buyers

splitting = find_splitting_clusters(scores, meta)
pairs = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.35)

overlap = find_cross_lead_buyers(splitting, pairs, all_shifts)
multi_lead = overlap[overlap["n_leads"] >= 2]
print(f"Buyer in >= 2 Leads: {len(multi_lead)}")
display(multi_lead.head(20))
```

**Zelle 8: Zusammenfassung + Gate 2a**
```python
print("=" * 60)
print("GATE 2a — ZUSAMMENFASSUNG")
print("=" * 60)
print()
print(f"Lead 1 (Splitting): {len(splitting)} Cluster")
print(f"Lead 2 (Bremen):    {len(bremen_cpv)} CPV-Divisionen analysiert")
print(f"Lead 3 (Paare):     {len(pairs)} Paare mit >= 3 Vergaben")
print(f"Lead 4 (Frankfurt): {frankfurt['count']} Vergaben, Treiber: {frankfurt['dominant_indicator']}")
print(f"Lead 5 (Shifts):    {len(investigative)} investigative Shifts")
print(f"Lead 6 (OPE):       {len(sample)} Faelle in Stichprobe")
print(f"Cross-Lead:         {len(multi_lead)} Buyer in >= 2 Leads")
print()
print("Naechster Schritt: Manuelle Pruefung der TED-Links + Rechnungshof-Berichte")
```

### Step 2: Notebook ausfuehren und Output pruefen

Run: `jupyter nbconvert --to notebook --execute notebooks/07_lead_investigation.ipynb --ExecutePreprocessor.timeout=120`
Expected: Notebook laeuft durch ohne Fehler, 2 PNG-Figuren generiert

### Step 3: Commit

```bash
git add notebooks/07_lead_investigation.ipynb notebooks/fig_07_*.png
git commit -m "feat: add lead investigation notebook with all Stufe 2a analyses"
```

---

## Abschluss: Gesamttest

### Alle Tests ausfuehren

Run: `python -m pytest tests/ -v --tb=short`
Expected: ~220+ Tests PASSED (197 bestehende + ~25 neue)

### Finaler Commit (falls noetig)

```bash
git add -A
git commit -m "chore: final cleanup after Stufe 2a implementation"
```

---

## Zusammenfassung der Deliverables

| Deliverable | Typ | Funktion |
|-------------|-----|----------|
| `scripts/analysis/lead_investigation.py` | Modul | 6 Funktionen (Preis-CPV, Stadtstaaten, City-Dekomposition, Shifts, OPE-Sample, Cross-Lead) |
| `scripts/enrichment/ted_fulltext.py` | Modul | TED API Client (fetch, batch, text-extract, framework-check) |
| `scripts/enrichment/text_similarity.py` | Modul | TF-IDF Cosine-Similarity fuer Cluster-Vergleich |
| `tests/analysis/test_lead_investigation.py` | Tests | ~20 Tests fuer alle 6 Lead-Funktionen |
| `tests/enrichment/test_ted_fulltext.py` | Tests | ~9 Tests (mit Mocks, kein Live-API-Aufruf) |
| `tests/enrichment/test_text_similarity.py` | Tests | ~7 Tests |
| `notebooks/07_lead_investigation.ipynb` | Notebook | 8 Zellen, 2 Figuren, Gate-2a-Zusammenfassung |

# Stufe 1: Desk Research — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Vier Desk-Research-Analysen implementieren, die die auffaelligen Cluster aus dem Scoring v1.1 einkreisen: OPE-Anomalien, Buyer-Supplier-Netzwerke, Splitting-Vertiefung und regionale Haefung. Ergebnis: ein Analyse-Notebook (05_cluster_investigation.ipynb) mit konkreten Befund-Listen.

**Architecture:** Ein neues Analyse-Notebook plus ein Hilfsmodul (`scripts/analysis/cluster_investigation.py`) mit testbaren Funktionen. Die Logik liegt im Modul, das Notebook visualisiert. Datenquellen: `integrity_scores.parquet` + `ted_cpv45_de_2018_2023_clean.parquet`. Kein Supabase, keine externen APIs.

**Tech Stack:** Python 3.11+, pandas, numpy, matplotlib, seaborn, networkx, pytest

---

## Task 1: Analyse-Modul Grundgeruest + OPE-Anomalie-Funktion — Tests

**Files:**
- Create: `scripts/analysis/cluster_investigation.py`
- Create: `tests/analysis/test_cluster_investigation.py`
- Create: `tests/analysis/__init__.py`

**Step 1: Test-Verzeichnis vorbereiten**

Run: `mkdir -p tests/analysis && touch tests/analysis/__init__.py`

**Step 2: Tests schreiben fuer OPE-Anomalie-Funktion**

In `tests/analysis/test_cluster_investigation.py`:

```python
"""Tests fuer Cluster-Investigation-Analyse."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cluster_investigation import (
    find_ope_anomalies,
)


class TestFindOpeAnomalies:
    """OPE-Vergaben mit hohem Score identifizieren."""

    def test_filters_only_ope(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.5, 0.5, 0.5],
            "ind_1_single_bidder": [0.8, 0.8, 0.8],
            "ind_5_price_anomaly": [0.9, 0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TOP_TYPE": ["OPE", "NOC", "OPE"],
            "CAE_NAME": ["A", "B", "C"],
            "WIN_NAME": ["X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert set(result["TOP_TYPE"]) == {"OPE"}
        assert len(result) == 2

    def test_respects_percentile_threshold(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "integrity_index": [0.1, 0.2, 0.4, 0.5],
            "ind_1_single_bidder": [0.1, 0.2, 0.8, 0.9],
            "ind_5_price_anomaly": [0.1, 0.2, 0.9, 0.95],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "TOP_TYPE": ["OPE", "OPE", "OPE", "OPE"],
            "CAE_NAME": ["A", "B", "C", "D"],
            "WIN_NAME": ["W", "X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 4e6],
        })
        # P50 = 0.3, also nur Records 3 und 4
        result = find_ope_anomalies(scores, meta, percentile=0.5)
        assert len(result) == 2
        assert result.iloc[0]["integrity_index"] >= 0.4

    def test_returns_sorted_by_score_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.5, 0.4],
            "ind_1_single_bidder": [0.3, 0.5, 0.4],
            "ind_5_price_anomaly": [0.3, 0.5, 0.4],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TOP_TYPE": ["OPE", "OPE", "OPE"],
            "CAE_NAME": ["A", "B", "C"],
            "WIN_NAME": ["X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert result.iloc[0]["integrity_index"] == 0.5

    def test_includes_driver_column(self):
        """Ergebnis soll eine Spalte 'driver' mit dem staerksten Indikator haben."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.5],
            "ind_1_single_bidder": [0.3],
            "ind_5_price_anomaly": [0.95],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "TOP_TYPE": ["OPE"],
            "CAE_NAME": ["A"],
            "WIN_NAME": ["X"],
            "VALUE_EURO": [1e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert "driver" in result.columns
        assert "price_anomaly" in result.iloc[0]["driver"]

    def test_empty_when_no_ope(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.5],
            "ind_1_single_bidder": [0.8],
            "ind_5_price_anomaly": [0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "TOP_TYPE": ["NOC"],
            "CAE_NAME": ["A"],
            "WIN_NAME": ["X"],
            "VALUE_EURO": [1e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert len(result) == 0
```

**Step 3: Tests ausfuehren — muessen FEHLSCHLAGEN**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindOpeAnomalies -v`
Expected: FAIL mit `ImportError: cannot import name 'find_ope_anomalies'`

---

## Task 2: OPE-Anomalie-Funktion — Implementation

**Files:**
- Create: `scripts/analysis/cluster_investigation.py`

**Step 1: Modul implementieren**

```python
"""Cluster-Investigation: Funktionen zur Einkreisung auffaelliger Vergabe-Cluster.

Stufe 1 (Desk Research): Arbeitet nur mit vorhandenen Daten,
keine externen APIs oder Datenbanken.
"""
import numpy as np
import pandas as pd


# Indikator-Spalten (v1.1, 7 Stueck)
IND_COLS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]

# Kurzbezeichnungen fuer Ausgabe
IND_LABELS = {
    "ind_1_single_bidder": "single_bidder",
    "ind_2_short_deadline": "short_deadline",
    "ind_3_procedure_transparency": "procedure_transparency",
    "ind_4_repeat_winner": "repeat_winner",
    "ind_5_price_anomaly": "price_anomaly",
    "ind_6_contract_splitting": "contract_splitting",
    "ind_8_contract_amendments": "contract_amendments",
}


def _identify_driver(row: pd.Series) -> str:
    """Bestimmt den staerksten Indikator fuer einen Record."""
    ind_vals = {IND_LABELS[c]: row.get(c, np.nan) for c in IND_COLS if c in row.index}
    valid = {k: v for k, v in ind_vals.items() if pd.notna(v)}
    if not valid:
        return "keine"
    return max(valid, key=valid.get)


def find_ope_anomalies(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    percentile: float = 0.95,
) -> pd.DataFrame:
    """Identifiziert OPE-Vergaben mit hohem Integrity Score.

    Offene Verfahren sollten normalerweise niedrige Scores haben.
    Faelle die trotzdem hoch scoren sind investigativ besonders interessant.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index, ind_*-Spalten
        meta: DataFrame mit ID_NOTICE_CAN, TOP_TYPE, CAE_NAME, WIN_NAME, VALUE_EURO
        percentile: Score-Schwelle (Quantil, 0.0-1.0)

    Returns:
        DataFrame mit OPE-Anomalien, absteigend nach Score, inkl. 'driver'-Spalte
    """
    threshold = scores["integrity_index"].quantile(percentile)
    high_scores = scores[scores["integrity_index"] >= threshold]

    merged = high_scores.merge(meta, on="ID_NOTICE_CAN", how="left")
    ope_only = merged[merged["TOP_TYPE"] == "OPE"].copy()

    if ope_only.empty:
        return ope_only

    ope_only["driver"] = ope_only.apply(_identify_driver, axis=1)
    return ope_only.sort_values("integrity_index", ascending=False).reset_index(drop=True)
```

**Step 2: Tests ausfuehren — muessen BESTEHEN**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindOpeAnomalies -v`
Expected: alle 5 Tests PASS

**Step 3: Commit**

```bash
git add scripts/analysis/cluster_investigation.py tests/analysis/
git commit -m "feat: add OPE anomaly detection for cluster investigation"
```

---

## Task 3: Buyer-Supplier-Netzwerk-Funktion — Tests

**Files:**
- Modify: `tests/analysis/test_cluster_investigation.py`

**Step 1: Tests schreiben**

```python
from scripts.analysis.cluster_investigation import find_suspicious_pairs


class TestFindSuspiciousPairs:
    """Buyer-Supplier-Paare mit hoher Wiederholung + hohem Score."""

    def test_finds_repeated_pairs(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "integrity_index": [0.4, 0.4, 0.4, 0.1, 0.1],
            "ind_4_repeat_winner": [0.9, 0.9, 0.9, 0.1, 0.1],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer A", "Buyer B", "Buyer B"],
            "WIN_NAME": ["Sup X", "Sup X", "Sup X", "Sup Y", "Sup Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 1e6, 2e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert len(result) == 1
        assert result.iloc[0]["CAE_NAME"] == "Buyer A"
        assert result.iloc[0]["WIN_NAME"] == "Sup X"
        assert result.iloc[0]["count"] == 3

    def test_respects_min_count(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "integrity_index": [0.5, 0.5],
            "ind_4_repeat_winner": [0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A", "A"],
            "WIN_NAME": ["X", "X"],
            "VALUE_EURO": [1e6, 2e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3)
        assert len(result) == 0

    def test_includes_total_value(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.4, 0.4, 0.4],
            "ind_4_repeat_winner": [0.9, 0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_NAME": ["A", "A", "A"],
            "WIN_NAME": ["X", "X", "X"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert "total_value" in result.columns
        assert result.iloc[0]["total_value"] == pytest.approx(6e6)

    def test_sorted_by_count_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 8)),
            "integrity_index": [0.4] * 7,
            "ind_4_repeat_winner": [0.9] * 7,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 8)),
            "CAE_NAME": ["A"] * 4 + ["B"] * 3,
            "WIN_NAME": ["X"] * 4 + ["Y"] * 3,
            "VALUE_EURO": [1e6] * 7,
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert len(result) == 2
        assert result.iloc[0]["count"] >= result.iloc[1]["count"]
```

**Step 2: Tests ausfuehren — FAIL erwartet**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindSuspiciousPairs -v`
Expected: FAIL mit `ImportError`

---

## Task 4: Buyer-Supplier-Netzwerk-Funktion — Implementation

**Files:**
- Modify: `scripts/analysis/cluster_investigation.py`

**Step 1: Funktion implementieren**

In `scripts/analysis/cluster_investigation.py` hinzufuegen:

```python
def find_suspicious_pairs(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_count: int = 3,
    min_score: float = 0.35,
) -> pd.DataFrame:
    """Findet Buyer-Supplier-Paare mit hoher Wiederholung und hohem Score.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, WIN_NAME, VALUE_EURO
        min_count: Mindestanzahl gemeinsamer Vergaben
        min_score: Mindest-Mean-Score des Paares

    Returns:
        DataFrame mit CAE_NAME, WIN_NAME, count, mean_score, total_value
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "WIN_NAME", "VALUE_EURO"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    pairs = (
        merged.groupby(["CAE_NAME", "WIN_NAME"])
        .agg(
            count=("integrity_index", "size"),
            mean_score=("integrity_index", "mean"),
            total_value=("VALUE_EURO", "sum"),
        )
        .reset_index()
    )

    filtered = pairs[
        (pairs["count"] >= min_count) & (pairs["mean_score"] >= min_score)
    ]

    return filtered.sort_values("count", ascending=False).reset_index(drop=True)
```

**Step 2: Tests ausfuehren — PASS**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindSuspiciousPairs -v`
Expected: alle 4 Tests PASS

**Step 3: Commit**

```bash
git add scripts/analysis/cluster_investigation.py tests/analysis/test_cluster_investigation.py
git commit -m "feat: add suspicious buyer-supplier pair detection"
```

---

## Task 5: Splitting-Vertiefung — Tests

**Files:**
- Modify: `tests/analysis/test_cluster_investigation.py`

**Step 1: Tests schreiben**

```python
from scripts.analysis.cluster_investigation import find_splitting_clusters


class TestFindSplittingClusters:
    """Auftragssplitting-Kandidaten mit Detailinformationen."""

    def test_identifies_splitting_cluster(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_NAME": ["Buyer A"] * 3,
            "CPV": [45210000] * 3,
            "VALUE_EURO": [2e6, 2e6, 1.5e6],
            "DT_DISPATCH": ["01/03/20", "15/03/20", "01/04/20"],
            "YEAR": [2020, 2020, 2020],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_6_contract_splitting": [0.8, 0.8, 0.7],
            "integrity_index": [0.3, 0.3, 0.3],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert len(result) >= 1
        assert "cluster_sum" in result.columns
        assert "cluster_size" in result.columns

    def test_empty_when_no_splitting(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A", "B"],
            "CPV": [45210000, 45310000],
            "VALUE_EURO": [1e6, 1e6],
            "DT_DISPATCH": ["01/03/20", "01/09/22"],
            "YEAR": [2020, 2022],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.0, 0.0],
            "integrity_index": [0.1, 0.1],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert len(result) == 0

    def test_includes_threshold_proximity(self):
        """Ergebnis soll zeigen wie nah die Cluster-Summe am EU-Schwellenwert liegt."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A"] * 2,
            "CPV": [45210000] * 2,
            "VALUE_EURO": [2.5e6, 2.5e6],
            "DT_DISPATCH": ["01/03/20", "15/03/20"],
            "YEAR": [2020, 2020],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.9, 0.9],
            "integrity_index": [0.3, 0.3],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert "threshold_proximity_pct" in result.columns
```

**Step 2: Tests ausfuehren — FAIL**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindSplittingClusters -v`
Expected: FAIL

---

## Task 6: Splitting-Vertiefung — Implementation

**Files:**
- Modify: `scripts/analysis/cluster_investigation.py`

**Step 1: Funktion implementieren**

```python
# EU-Schwellenwerte Bau pro Periode (identisch mit indicators.py)
_THRESHOLDS = {
    2018: 5_548_000, 2019: 5_548_000,
    2020: 5_350_000, 2021: 5_350_000,
    2022: 5_382_000, 2023: 5_382_000,
}


def find_splitting_clusters(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    min_splitting_score: float = 0.3,
    window_days: int = 60,
) -> pd.DataFrame:
    """Vertieft Splitting-Kandidaten: zeigt Cluster mit Einzelvergaben.

    Findet Gruppen gleicher Buyer + CPV innerhalb eines Zeitfensters,
    deren Summe nahe am EU-Schwellenwert liegt.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, ind_6_contract_splitting
        meta: DataFrame mit ID_NOTICE_CAN, CAE_NAME, CPV, VALUE_EURO, DT_DISPATCH, YEAR
        min_splitting_score: Mindest-Splitting-Score fuer Aufnahme
        window_days: Zeitfenster in Tagen

    Returns:
        DataFrame mit Cluster-Details (buyer, cpv, cluster_sum, cluster_size,
        threshold, threshold_proximity_pct, notice_ids)
    """
    merged = scores[["ID_NOTICE_CAN", "ind_6_contract_splitting"]].merge(
        meta[["ID_NOTICE_CAN", "CAE_NAME", "CPV", "VALUE_EURO", "DT_DISPATCH", "YEAR"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    candidates = merged[merged["ind_6_contract_splitting"] >= min_splitting_score].copy()

    if candidates.empty:
        return pd.DataFrame(columns=[
            "CAE_NAME", "cpv_div", "cluster_sum", "cluster_size",
            "threshold", "threshold_proximity_pct", "notice_ids",
        ])

    candidates["dt_parsed"] = pd.to_datetime(candidates["DT_DISPATCH"], dayfirst=True, errors="coerce")
    candidates["cpv_div"] = candidates["CPV"].astype(str).str[:5]
    candidates = candidates.sort_values("dt_parsed")

    clusters = []
    seen_ids = set()

    for (buyer, cpv_div), group in candidates.groupby(["CAE_NAME", "cpv_div"]):
        if len(group) < 2:
            continue

        dates = group["dt_parsed"].values
        values = group["VALUE_EURO"].values
        ids = group["ID_NOTICE_CAN"].values
        years = group["YEAR"].values

        for i in range(len(group)):
            if ids[i] in seen_ids:
                continue
            dt_i = dates[i]
            if pd.isna(dt_i):
                continue
            window = (
                abs((dates - dt_i).astype("timedelta64[D]").astype(float)) <= window_days
            )
            cluster_ids = ids[window]
            cluster_sum = float(values[window].sum())
            cluster_size = int(window.sum())

            if cluster_size < 2:
                continue

            year_i = int(years[i])
            threshold = _THRESHOLDS.get(year_i, 5_382_000)
            proximity_pct = abs(cluster_sum - threshold) / threshold * 100

            clusters.append({
                "CAE_NAME": buyer,
                "cpv_div": cpv_div,
                "cluster_sum": cluster_sum,
                "cluster_size": cluster_size,
                "threshold": threshold,
                "threshold_proximity_pct": round(proximity_pct, 1),
                "notice_ids": list(cluster_ids),
            })
            for cid in cluster_ids:
                seen_ids.add(cid)

    if not clusters:
        return pd.DataFrame(columns=[
            "CAE_NAME", "cpv_div", "cluster_sum", "cluster_size",
            "threshold", "threshold_proximity_pct", "notice_ids",
        ])

    return (
        pd.DataFrame(clusters)
        .sort_values("threshold_proximity_pct")
        .reset_index(drop=True)
    )
```

**Step 2: Tests ausfuehren — PASS**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestFindSplittingClusters -v`
Expected: alle 3 Tests PASS

**Step 3: Commit**

```bash
git add scripts/analysis/cluster_investigation.py tests/analysis/test_cluster_investigation.py
git commit -m "feat: add splitting cluster detail analysis"
```

---

## Task 7: Regionale Haefung — Tests

**Files:**
- Modify: `tests/analysis/test_cluster_investigation.py`

**Step 1: Tests schreiben**

```python
from scripts.analysis.cluster_investigation import compute_regional_scores


class TestComputeRegionalScores:
    """Aggregierte Scores pro NUTS-Region und Ort."""

    def test_aggregates_by_nuts2(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Aachen", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="nuts2")
        assert "region" in result.columns
        assert "count" in result.columns
        assert "mean_score" in result.columns
        # DEA (NRW) und DE3 (Berlin)
        assert len(result) == 2

    def test_aggregates_by_town(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Koeln", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="town")
        assert len(result) == 2
        koeln = result[result["region"] == "Koeln"]
        assert koeln.iloc[0]["count"] == 2

    def test_min_count_filter(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Aachen", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="town", min_count=2)
        assert len(result) == 0  # Alle haben nur 1 Record

    def test_sorted_by_mean_score_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "integrity_index": [0.1, 0.1, 0.5, 0.5, 0.3, 0.3],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "TAL_LOCATION_NUTS": ["DEA"] * 2 + ["DE3"] * 2 + ["DE7"] * 2,
            "CAE_TOWN": ["Koeln"] * 2 + ["Berlin"] * 2 + ["Kassel"] * 2,
        })
        result = compute_regional_scores(scores, meta, level="nuts2", min_count=2)
        assert result.iloc[0]["mean_score"] >= result.iloc[1]["mean_score"]
```

**Step 2: Tests ausfuehren — FAIL**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestComputeRegionalScores -v`
Expected: FAIL

---

## Task 8: Regionale Haefung — Implementation

**Files:**
- Modify: `scripts/analysis/cluster_investigation.py`

**Step 1: Funktion implementieren**

```python
# NUTS-2 Bundesland-Mapping (3-stellig → Bundesland)
NUTS2_LABELS = {
    "DE1": "Baden-Wuerttemberg",
    "DE2": "Bayern",
    "DE3": "Berlin",
    "DE4": "Brandenburg",
    "DE5": "Bremen",
    "DE6": "Hamburg",
    "DE7": "Hessen",
    "DE8": "Mecklenburg-Vorpommern",
    "DE9": "Niedersachsen",
    "DEA": "Nordrhein-Westfalen",
    "DEB": "Rheinland-Pfalz",
    "DEC": "Saarland",
    "DED": "Sachsen",
    "DEE": "Sachsen-Anhalt",
    "DEF": "Schleswig-Holstein",
    "DEG": "Thueringen",
}


def compute_regional_scores(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
    level: str = "nuts2",
    min_count: int = 10,
) -> pd.DataFrame:
    """Aggregiert Integrity Scores nach Region.

    Args:
        scores: DataFrame mit ID_NOTICE_CAN, integrity_index
        meta: DataFrame mit ID_NOTICE_CAN, TAL_LOCATION_NUTS, CAE_TOWN
        level: "nuts2" (Bundesland, 3 Zeichen) oder "town" (CAE_TOWN)
        min_count: Mindestanzahl Vergaben pro Region

    Returns:
        DataFrame mit region, count, mean_score, std_score, p90_score
    """
    merged = scores[["ID_NOTICE_CAN", "integrity_index"]].merge(
        meta[["ID_NOTICE_CAN", "TAL_LOCATION_NUTS", "CAE_TOWN"]],
        on="ID_NOTICE_CAN",
        how="inner",
    )

    if level == "nuts2":
        merged["region"] = merged["TAL_LOCATION_NUTS"].astype(str).str[:3]
    elif level == "town":
        merged["region"] = merged["CAE_TOWN"]
    else:
        raise ValueError(f"Unbekanntes Level: {level}. Erlaubt: 'nuts2', 'town'")

    grouped = (
        merged.groupby("region")["integrity_index"]
        .agg(["count", "mean", "std", lambda x: x.quantile(0.9)])
    )
    grouped.columns = ["count", "mean_score", "std_score", "p90_score"]
    grouped = grouped.reset_index()

    filtered = grouped[grouped["count"] >= min_count]

    return filtered.sort_values("mean_score", ascending=False).reset_index(drop=True)
```

**Step 2: Tests ausfuehren — PASS**

Run: `python -m pytest tests/analysis/test_cluster_investigation.py::TestComputeRegionalScores -v`
Expected: alle 4 Tests PASS

**Step 3: Commit**

```bash
git add scripts/analysis/cluster_investigation.py tests/analysis/test_cluster_investigation.py
git commit -m "feat: add regional score aggregation (NUTS-2 and town level)"
```

---

## Task 9: Alle Tests — Regressionstest

**Step 1: Alle Tests ausfuehren**

Run: `python -m pytest tests/ -v`
Expected: alle Tests PASS (bestehende + neue)

---

## Task 10: Analyse-Notebook erstellen

**Files:**
- Create: `notebooks/05_cluster_investigation.ipynb`

**Step 1: Notebook erstellen**

Das Notebook hat 4 Abschnitte, die den 4 Analyse-Dimensionen entsprechen.
Jeder Abschnitt erzeugt Visualisierungen und eine konkrete Befund-Liste.

Zellenstruktur:

```
Zelle 0 (Markdown): Titel + Erklaerung
Zelle 1 (Code): Setup + Daten laden
Zelle 2 (Markdown): Abschnitt 1 - OPE-Anomalien
Zelle 3 (Code): OPE-Anomalien berechnen + Top-50 Tabelle
Zelle 4 (Code): Visualisierung: Treiber-Verteilung der OPE-Anomalien
Zelle 5 (Markdown): Abschnitt 2 - Buyer-Supplier-Netzwerke
Zelle 6 (Code): Suspicious Pairs berechnen + Top-30 Tabelle
Zelle 7 (Code): Visualisierung: Netzwerk-Graph Top-Paare
Zelle 8 (Markdown): Abschnitt 3 - Splitting-Cluster
Zelle 9 (Code): Splitting-Cluster berechnen + Detail-Tabelle
Zelle 10 (Markdown): Abschnitt 4 - Regionale Haefung
Zelle 11 (Code): Regionale Scores (NUTS-2 = Bundesland)
Zelle 12 (Code): Regionale Scores (Stadt-Ebene, Top-30)
Zelle 13 (Code): Visualisierung: Bundesland-Barplot
Zelle 14 (Markdown): Zusammenfassung + naechste Schritte
```

Konkreter Code pro Zelle:

**Zelle 1 (Setup):**
```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from scripts.analysis.cluster_investigation import (
    find_ope_anomalies,
    find_suspicious_pairs,
    find_splitting_clusters,
    compute_regional_scores,
    NUTS2_LABELS,
)

scores = pd.read_parquet("../data/processed/integrity_scores.parquet")
clean = pd.read_parquet("../data/processed/ted_cpv45_de_2018_2023_clean.parquet")
meta = clean.drop_duplicates(subset=["ID_NOTICE_CAN"])
print(f"Scores: {len(scores):,}, Meta: {len(meta):,}")
```

**Zelle 3 (OPE-Anomalien):**
```python
ope_anom = find_ope_anomalies(scores, meta, percentile=0.95)
print(f"OPE-Anomalien (>= P95): {len(ope_anom):,}")
print(f"\nTop 50 nach Score:")
display_cols = ["ID_NOTICE_CAN", "integrity_index", "driver", "CAE_NAME", "WIN_NAME", "VALUE_EURO"]
print(ope_anom[display_cols].head(50).to_string())
```

**Zelle 4 (OPE Treiber-Visualisierung):**
```python
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
# Treiber-Verteilung
driver_counts = ope_anom["driver"].value_counts()
driver_counts.plot.barh(ax=axes[0], color="steelblue")
axes[0].set_title("Haupt-Treiber bei OPE-Anomalien")
axes[0].set_xlabel("Anzahl Vergaben")
# Score-Verteilung OPE-Anomalien vs. OPE gesamt
ope_scores = scores.merge(meta[["ID_NOTICE_CAN", "TOP_TYPE"]], on="ID_NOTICE_CAN")
ope_all = ope_scores[ope_scores["TOP_TYPE"] == "OPE"]["integrity_index"]
axes[1].hist(ope_all, bins=80, alpha=0.5, label="Alle OPE", density=True)
axes[1].hist(ope_anom["integrity_index"], bins=40, alpha=0.7, label="OPE Anomalien (>P95)", density=True)
axes[1].legend()
axes[1].set_title("Score-Verteilung: OPE gesamt vs. Anomalien")
axes[1].set_xlabel("Integrity Index")
plt.tight_layout()
plt.savefig("fig_05_ope_anomalies.png", dpi=150, bbox_inches="tight")
plt.show()
```

**Zelle 6 (Suspicious Pairs):**
```python
pairs = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.30)
print(f"Auffaellige Buyer-Supplier-Paare (>= 3 Vergaben, Mean >= 0.30): {len(pairs):,}")
print(f"\nTop 30 nach Haeufigkeit:")
print(pairs.head(30).to_string())
```

**Zelle 7 (Netzwerk-Graph):**
```python
try:
    import networkx as nx
    top_pairs = pairs.head(30)
    G = nx.Graph()
    for _, row in top_pairs.iterrows():
        G.add_edge(
            row["CAE_NAME"][:40],
            row["WIN_NAME"][:40],
            weight=row["count"],
            score=row["mean_score"],
        )
    fig, ax = plt.subplots(figsize=(16, 12))
    pos = nx.spring_layout(G, k=2, seed=42)
    buyers = {row["CAE_NAME"][:40] for _, row in top_pairs.iterrows()}
    node_colors = ["#e74c3c" if n in buyers else "#3498db" for n in G.nodes()]
    edge_weights = [G[u][v]["weight"] for u, v in G.edges()]
    nx.draw(G, pos, ax=ax, with_labels=True, font_size=7,
            node_color=node_colors, node_size=600,
            width=[w * 0.5 for w in edge_weights],
            edge_color="#999999", alpha=0.8)
    ax.set_title("Buyer-Supplier-Netzwerk (Top 30 Paare)\nRot = Buyer, Blau = Supplier")
    plt.tight_layout()
    plt.savefig("fig_05_network.png", dpi=150, bbox_inches="tight")
    plt.show()
except ImportError:
    print("networkx nicht installiert — Netzwerk-Graph uebersprungen")
```

**Zelle 9 (Splitting):**
```python
splitting = find_splitting_clusters(scores, meta, min_splitting_score=0.3)
print(f"Splitting-Cluster: {len(splitting):,}")
if len(splitting) > 0:
    print(f"\nTop 20 (naechste am Schwellenwert):")
    display_cols = ["CAE_NAME", "cpv_div", "cluster_sum", "cluster_size", "threshold", "threshold_proximity_pct"]
    print(splitting[display_cols].head(20).to_string())
```

**Zelle 11 (Regional NUTS-2):**
```python
regional = compute_regional_scores(scores, meta, level="nuts2", min_count=50)
regional["bundesland"] = regional["region"].map(NUTS2_LABELS).fillna(regional["region"])
print(f"Regionen mit >= 50 Vergaben: {len(regional)}")
print(regional[["bundesland", "count", "mean_score", "std_score", "p90_score"]].to_string())
```

**Zelle 12 (Regional Stadt):**
```python
regional_town = compute_regional_scores(scores, meta, level="town", min_count=100)
print(f"\nTop 30 Staedte (>= 100 Vergaben, nach Mean Score):")
print(regional_town.head(30).to_string())
```

**Zelle 13 (Bundesland-Barplot):**
```python
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
# Barplot Bundeslaender
bl_sorted = regional.sort_values("mean_score")
axes[0].barh(bl_sorted["bundesland"], bl_sorted["mean_score"], color="steelblue")
axes[0].axvline(scores["integrity_index"].mean(), color="red", linestyle="--", label=f"Bundesmittel: {scores['integrity_index'].mean():.3f}")
axes[0].set_xlabel("Mean Integrity Index")
axes[0].set_title("Mean Score nach Bundesland")
axes[0].legend()
# Top 15 Staedte
town_top = regional_town.head(15).sort_values("mean_score")
axes[1].barh(town_top["region"], town_top["mean_score"], color="coral")
axes[1].axvline(scores["integrity_index"].mean(), color="red", linestyle="--")
axes[1].set_xlabel("Mean Integrity Index")
axes[1].set_title("Top 15 Staedte (>= 100 Vergaben)")
plt.tight_layout()
plt.savefig("fig_05_regional.png", dpi=150, bbox_inches="tight")
plt.show()
```

**Step 2: Notebook ausfuehren**

Run: `jupyter nbconvert --to notebook --execute notebooks/05_cluster_investigation.ipynb --output 05_cluster_investigation.ipynb --ExecutePreprocessor.timeout=300`

**Step 3: Commit**

```bash
git add notebooks/05_cluster_investigation.ipynb
git add notebooks/fig_05_*.png
git commit -m "analysis: add cluster investigation notebook (Stufe 1 desk research)"
```

---

## Task 11: Abschluss — Tests + Dokumentation

**Step 1: Alle Tests final**

Run: `python -m pytest tests/ -v`
Expected: alle Tests PASS

**Step 2: CLAUDE.md aktualisieren**

In `CLAUDE.md` unter Phasen hinzufuegen:

```markdown
- Phase 4a Cluster-Analyse: ABGESCHLOSSEN — OPE-Anomalien, Buyer-Supplier-Netzwerke, Splitting-Vertiefung, Regionale Haefung
```

**Step 3: Referenz-Dokument verlinken**

In `CLAUDE.md` unter Referenz-Dokumente:

```markdown
- [Phase 4a Cluster-Report](docs/plans/2026-02-26-phase4a-cluster-report.md)
- [Stufe 1 Desk Research](docs/plans/2026-02-26-stufe1-desk-research.md)
```

**Step 4: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: complete Stufe 1 desk research analysis"
```

---

## Zusammenfassung

| Task | Beschreibung | Dateien |
|------|-------------|---------|
| 1-2 | OPE-Anomalie-Erkennung | cluster_investigation.py, tests |
| 3-4 | Buyer-Supplier-Paare | cluster_investigation.py, tests |
| 5-6 | Splitting-Cluster-Details | cluster_investigation.py, tests |
| 7-8 | Regionale Aggregation | cluster_investigation.py, tests |
| 9 | Regressionstest | alle Tests |
| 10 | Analyse-Notebook | 05_cluster_investigation.ipynb |
| 11 | Dokumentation | CLAUDE.md |

**Erwartete Ergebnisse:**
- ~2.750 OPE-Anomalien (Top-50 mit Treiber-Analyse)
- ~200+ auffaellige Buyer-Supplier-Paare
- ~50-100 Splitting-Cluster mit Schwellenwert-Naehe
- 16 Bundesland-Scores + Top-30 Staedte
- 4 Visualisierungen (fig_05_*.png)

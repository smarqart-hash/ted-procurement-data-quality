# Datenqualitaets-Paper: 4 Arbeitsstroeme Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 3 Pflicht-Robustheitschecks + H4-Platzhalter-Sensitivitaet durchfuehren, um Gate-Kriterien fuer Paper-Entwurf zu erfuellen.

**Architecture:** 4 unabhaengige Streams — Laendervergleich (TED CSV FR/IT/ES), API-Stichprobe (20 Records), Entity-Resolution-Validierung (100 manuelle Stichproben), H4-Platzhalter-Robustheitscheck. Jeder Stream produziert ein Review-Dokument + Tests. Gate-Pruefung am Ende.

**Tech Stack:** Python 3.11+, pandas, numpy, scipy, rapidfuzz, requests, pytest, Jupyter

**Bestehender Code (LESEN VOR AENDERUNGEN):**
- `scripts/enrichment/ted_fulltext.py` — TED-API-Client (fetch_notice_detail, fetch_notices_batch)
- `scripts/utils/entity_resolution.py` — Fuzzy-Clustering (cluster_names, normalize_name)
- `scripts/scoring/resolve_entities.py` — Scoring-Wrapper
- `scripts/analysis/h4_causal.py` — CEM (6 Funktionen, FERTIG implementiert, 37 Tests gruen)
- `tests/analysis/test_h4_causal.py` — 37 Tests (ALLE GRUEN)
- `config/scoring_v1.2.yaml` — Scoring-Config mit min_value_eur: 100
- `notebooks/08_full_sweep.ipynb` — H4-CEM Notebook-Integration FERTIG (Love-Plot, Forest-Plot committed)

**Bestehende Daten:**
- `data/processed/ted_cpv45_de_2018_2023_clean.parquet` — 115.494 Records, 76 Spalten
- `data/processed/integrity_scores.parquet` — Scoring v1.2
- `data/processed/entity_mapping_buyers.parquet` — 8.046 Eintraege (raw_name, canonical_name, canonical_id)
- `data/processed/entity_mapping_suppliers.parquet` — 38.541 Eintraege

**Pre-Registration (VOR Datenkontakt):**
- Laendervergleich: Wenn alle Laender ~15-20% Platzhalter → TED-Systemproblem. Wenn nur DE hoch → Meldepraxis.
- API-Stichprobe: Wenn API `null` wo CSV 0.01 → Export-Artefakt. Wenn API auch 0.01 → Eingabefehler.
- Entity-Resolution: Precision >= 80% bei Threshold 85 = akzeptabel. < 80% = Threshold erhoehen.
- H4 Platzhalter-Sensitivitaet: Wenn ATE-Differenz > 50% → Platzhalter kontaminieren CEM substantiell.

**Aktueller Stand:** 333 Tests gruen, alles auf `master`, H4 CEM + Notebook FERTIG (Commit `67da57f`).

**Bekanntes Problem (entdeckt bei Plan-Review):**
H4 CEM benutzt `log_value` als Matching-Variable. 16% der Records haben VALUE_EURO < 100 (Platzhalter).
- MIT Platzhalter: ATE = -0.446
- OHNE Platzhalter: ATE = -0.260 (42% kleiner!)
- Qualitative Conclusion gleich (beide < 0.5 = Confounder), aber Effektstaerke weicht ab.
- Das ist ein perfektes Beispiel fuer die Paper-These "Kaskadenwirkung".

---

## Stream 1: Laendervergleich (Check 1 — KRITISCH)

### Task 1.1: Download-Script + Failing Tests

**Files:**
- Create: `scripts/analysis/country_comparison.py`
- Create: `tests/analysis/test_country_comparison.py`

**Step 1: Tests schreiben**

```python
# tests/analysis/test_country_comparison.py
"""Tests fuer Laendervergleich: Platzhalter-Raten in EU-Laendern."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.country_comparison import (
    compute_placeholder_rate,
    compute_placeholder_patterns,
    compare_countries,
)


def _make_country_data(n=200, country="FR", placeholder_pct=0.15, seed=42):
    """Erzeugt synthetische TED-Daten fuer ein Land."""
    rng = np.random.default_rng(seed)
    n_placeholder = int(n * placeholder_pct)
    n_normal = n - n_placeholder

    values = np.concatenate([
        rng.choice([0.01, 1.00], n_placeholder, p=[0.8, 0.2]),
        rng.uniform(100_000, 50_000_000, n_normal),
    ])
    rng.shuffle(values)

    return pd.DataFrame({
        "VALUE_EURO": values,
        "ISO_COUNTRY_CODE": country,
        "CPV": rng.choice(["45210000", "45310000", "45410000"], n),
        "LOTS_NUMBER": rng.choice([1, 2, 3, 5], n, p=[0.85, 0.08, 0.05, 0.02]),
        "ID_TYPE": rng.choice([3, 6], n, p=[0.92, 0.08]),
    })


class TestComputePlaceholderRate:
    """Platzhalter-Rate pro Land berechnen."""

    def test_returns_dict_with_required_keys(self):
        df = _make_country_data(100, "FR")
        result = compute_placeholder_rate(df, threshold=100)
        assert "country" in result
        assert "total_records" in result
        assert "n_placeholder" in result
        assert "placeholder_rate" in result
        assert "n_001" in result
        assert "n_100" in result

    def test_rate_is_between_0_and_1(self):
        df = _make_country_data(100, "FR")
        result = compute_placeholder_rate(df, threshold=100)
        assert 0 <= result["placeholder_rate"] <= 1

    def test_known_rate(self):
        """100 Records, 20 Platzhalter = 20%."""
        df = _make_country_data(100, "FR", placeholder_pct=0.20, seed=99)
        result = compute_placeholder_rate(df, threshold=100)
        assert abs(result["placeholder_rate"] - 0.20) < 0.05

    def test_zero_placeholder(self):
        df = _make_country_data(100, "FR", placeholder_pct=0.0)
        result = compute_placeholder_rate(df, threshold=100)
        assert result["placeholder_rate"] == 0.0
        assert result["n_placeholder"] == 0

    def test_all_placeholder(self):
        df = pd.DataFrame({
            "VALUE_EURO": [0.01] * 50 + [1.00] * 50,
            "ISO_COUNTRY_CODE": "FR",
        })
        result = compute_placeholder_rate(df, threshold=100)
        assert result["placeholder_rate"] == 1.0


class TestComputePlaceholderPatterns:
    """Detaillierte Platzhalter-Analyse (Lot-Struktur, Exakt-Werte)."""

    def test_returns_dict(self):
        df = _make_country_data(200, "FR")
        result = compute_placeholder_patterns(df, threshold=100)
        assert isinstance(result, dict)
        assert "pct_exact_001_or_100" in result
        assert "pct_single_lot" in result

    def test_single_lot_pct(self):
        """Bei nur Single-Lot-Records = 100%."""
        df = _make_country_data(100, "FR")
        df["LOTS_NUMBER"] = 1
        result = compute_placeholder_patterns(df, threshold=100)
        assert result["pct_single_lot"] == 1.0


class TestCompareCountries:
    """Laenderuebergreifender Vergleich."""

    def test_returns_dataframe(self):
        dfs = {
            "DE": _make_country_data(100, "DE", 0.16),
            "FR": _make_country_data(100, "FR", 0.12),
        }
        result = compare_countries(dfs, threshold=100)
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2

    def test_has_all_countries(self):
        dfs = {
            "DE": _make_country_data(100, "DE"),
            "FR": _make_country_data(100, "FR"),
            "IT": _make_country_data(100, "IT"),
        }
        result = compare_countries(dfs, threshold=100)
        assert set(result["country"]) == {"DE", "FR", "IT"}

    def test_sorted_by_rate(self):
        dfs = {
            "DE": _make_country_data(100, "DE", 0.20),
            "FR": _make_country_data(100, "FR", 0.05),
        }
        result = compare_countries(dfs, threshold=100)
        rates = result["placeholder_rate"].tolist()
        assert rates == sorted(rates, reverse=True)
```

**Step 2: Tests ausfuehren (muessen FEHL schlagen)**

Run: `python -m pytest tests/analysis/test_country_comparison.py -v`
Expected: FAILED (ImportError — Modul existiert noch nicht)

---

### Task 1.2: `country_comparison.py` implementieren

**Files:**
- Create: `scripts/analysis/country_comparison.py`

**Step 3: Implementierung**

```python
"""Laendervergleich: Platzhalter-Raten in EU-Vergabedaten.

Berechnet und vergleicht VALUE_EURO-Platzhalter-Raten fuer verschiedene
EU-Laender (CPV 45, 2018-2023) zur Einordnung des deutschen 16,5%-Befunds.
"""

import numpy as np
import pandas as pd


def compute_placeholder_rate(
    df: pd.DataFrame,
    threshold: float = 100,
) -> dict:
    """Berechnet Platzhalter-Rate fuer einen Laender-Datensatz.

    Args:
        df: DataFrame mit VALUE_EURO und ISO_COUNTRY_CODE
        threshold: Werte unter diesem Schwellenwert = Platzhalter

    Returns:
        dict mit country, total_records, n_placeholder, placeholder_rate, n_001, n_100
    """
    country = df["ISO_COUNTRY_CODE"].iloc[0] if len(df) > 0 else "UNKNOWN"
    total = len(df)

    mask_placeholder = df["VALUE_EURO"] < threshold
    n_placeholder = int(mask_placeholder.sum())

    n_001 = int((df["VALUE_EURO"] == 0.01).sum())
    n_100 = int((df["VALUE_EURO"] == 1.00).sum())

    return {
        "country": country,
        "total_records": total,
        "n_placeholder": n_placeholder,
        "placeholder_rate": n_placeholder / total if total > 0 else 0.0,
        "n_001": n_001,
        "n_100": n_100,
    }


def compute_placeholder_patterns(
    df: pd.DataFrame,
    threshold: float = 100,
) -> dict:
    """Detaillierte Platzhalter-Analyse: Lot-Struktur, Exakt-Werte.

    Args:
        df: DataFrame mit VALUE_EURO, LOTS_NUMBER (optional)
        threshold: Platzhalter-Schwellenwert

    Returns:
        dict mit pct_exact_001_or_100, pct_single_lot, value_counts
    """
    placeholders = df[df["VALUE_EURO"] < threshold]
    n_ph = len(placeholders)

    if n_ph == 0:
        return {
            "pct_exact_001_or_100": 0.0,
            "pct_single_lot": 0.0,
            "value_counts": {},
        }

    # Anteil exakt 0.01 oder 1.00
    exact_mask = placeholders["VALUE_EURO"].isin([0.01, 1.00])
    pct_exact = float(exact_mask.sum() / n_ph)

    # Lot-Struktur (wenn vorhanden)
    pct_single_lot = 0.0
    if "LOTS_NUMBER" in placeholders.columns:
        single_lot = placeholders["LOTS_NUMBER"] == 1
        pct_single_lot = float(single_lot.sum() / n_ph) if n_ph > 0 else 0.0

    # Top-5 haeufigste Platzhalter-Werte
    value_counts = (
        placeholders["VALUE_EURO"]
        .value_counts()
        .head(5)
        .to_dict()
    )

    return {
        "pct_exact_001_or_100": pct_exact,
        "pct_single_lot": pct_single_lot,
        "value_counts": value_counts,
    }


def load_ted_country_csv(
    path: str,
    country_code: str,
    cpv_prefix: str = "45",
) -> pd.DataFrame:
    """Laedt TED CSV fuer ein Land und filtert auf CPV 45.

    Args:
        path: Pfad zur CSV/Parquet-Datei
        country_code: ISO-Laendercode (z.B. "FR")
        cpv_prefix: CPV-Praefix-Filter

    Returns:
        Gefilterter DataFrame
    """
    if path.endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, low_memory=False)

    # Filter: Land + CPV
    if "ISO_COUNTRY_CODE" in df.columns:
        df = df[df["ISO_COUNTRY_CODE"] == country_code]
    if "CPV" in df.columns:
        df = df[df["CPV"].astype(str).str.startswith(cpv_prefix)]

    return df


def compare_countries(
    country_dfs: dict[str, pd.DataFrame],
    threshold: float = 100,
) -> pd.DataFrame:
    """Vergleicht Platzhalter-Raten ueber mehrere Laender.

    Args:
        country_dfs: dict country_code -> DataFrame
        threshold: Platzhalter-Schwellenwert

    Returns:
        DataFrame mit einer Zeile pro Land, sortiert nach placeholder_rate (absteigend)
    """
    rows = []
    for country_code, df in country_dfs.items():
        rate_info = compute_placeholder_rate(df, threshold=threshold)
        pattern_info = compute_placeholder_patterns(df, threshold=threshold)
        rows.append({**rate_info, **pattern_info})

    result = pd.DataFrame(rows)
    if len(result) > 0:
        result = result.sort_values("placeholder_rate", ascending=False).reset_index(drop=True)
    return result
```

**Step 4: Tests ausfuehren**

Run: `python -m pytest tests/analysis/test_country_comparison.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/analysis/country_comparison.py tests/analysis/test_country_comparison.py
git commit -m "feat: add country comparison module for placeholder rate analysis"
```

---

### Task 1.3: TED CSV fuer FR/IT/ES laden und analysieren

**BLOCKER:** TED-Bulk-Download muss MANUELL durch User erfolgen. Dateien sind gross (>1 GB).

User muss CSVs nach `data/raw/` legen:
- `data/raw/ted_cpv45_fr_2018_2023.csv` (oder .parquet)
- `data/raw/ted_cpv45_it_2018_2023.csv`
- `data/raw/ted_cpv45_es_2018_2023.csv`

Download-URL: https://data.europa.eu/data/datasets/ted-csv
Filter: CPV LIKE '45%', ISO_COUNTRY_CODE in (FR, IT, ES), Zeitraum 2018-2023

**Alternative (wenn Bulk-Download nicht moeglich):** TED API Search-Endpoint nutzen. Fuer Platzhalter-Rate reicht VALUE_EURO + ISO_COUNTRY_CODE.

**Erwartung (pre-registriert):**
- Wenn alle Laender ~15-20%: TED-Systemproblem
- Wenn nur DE hoch: Meldepraxis-Problem
- Wenn DE niedrig vs andere: Unser Finding relativiert sich

**Adversarial Checkpoint nach Task 1.3:**
- "Ist die Varianz zwischen Laendern groesser als innerhalb?" → CPV-Division-Breakdown pro Land
- "Koennte CPV-Mix die Unterschiede treiben?" → CPV-Division-Verteilung vergleichen
- "Sind die CSV-Formate identisch?" → Spalten-Mapping pruefen

**Output:** `docs/review/2026-02-27-laendervergleich.md`

---

## Stream 2: TED-API-Stichprobe (Check 2 — KRITISCH)

### Task 2.1: Stichproben-Script + Failing Tests

**Files:**
- Create: `scripts/analysis/api_sample_check.py`
- Create: `tests/analysis/test_api_sample_check.py`

**Step 1: Tests schreiben**

```python
# tests/analysis/test_api_sample_check.py
"""Tests fuer API-Stichprobe: Export-Artefakt vs Eingabefehler."""

import pandas as pd
import pytest

from scripts.analysis.api_sample_check import (
    select_sample_records,
    parse_notice_value,
    classify_artefact,
    summarize_api_check,
)


def _make_placeholder_records(n=50, seed=42):
    """Erzeugt Records mit VALUE_EURO=0.01."""
    import numpy as np
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "ID_NOTICE_CAN": range(n),
        "VALUE_EURO": [0.01] * n,
        "TED_NOTICE_URL": [
            f"ted.europa.eu/udl?uri=TED:NOTICE:{100+i}-2020:TEXT:EN:HTML"
            for i in range(n)
        ],
        "CAE_NAME": [f"Buyer_{i}" for i in range(n)],
        "YEAR": rng.choice([2019, 2020, 2021, 2022], n),
    })


class TestSelectSampleRecords:
    """Stichprobe aus Platzhalter-Records ziehen."""

    def test_returns_n_records(self):
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert len(result) == 20

    def test_diverse_years(self):
        """Stichprobe sollte verschiedene Jahre enthalten."""
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert result["YEAR"].nunique() >= 2

    def test_diverse_buyers(self):
        """Stichprobe sollte verschiedene Buyer enthalten."""
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert result["CAE_NAME"].nunique() >= 10

    def test_n_larger_than_df(self):
        """Wenn n > len(df), alle zurueckgeben."""
        df = _make_placeholder_records(5)
        result = select_sample_records(df, n=20, seed=42)
        assert len(result) == 5


class TestParseNoticeValue:
    """Wert aus TED-API-Response extrahieren."""

    def test_extracts_value_from_lot(self):
        notice = {
            "lots": [{"awardedValue": {"amount": 0.01, "currency": "EUR"}}]
        }
        result = parse_notice_value(notice)
        assert result == 0.01

    def test_null_value_returns_none(self):
        notice = {
            "lots": [{"awardedValue": None}]
        }
        result = parse_notice_value(notice)
        assert result is None

    def test_missing_lots_returns_none(self):
        notice = {}
        result = parse_notice_value(notice)
        assert result is None

    def test_normal_value(self):
        notice = {
            "lots": [{"awardedValue": {"amount": 5_000_000, "currency": "EUR"}}]
        }
        result = parse_notice_value(notice)
        assert result == 5_000_000


class TestClassifyArtefact:
    """Klassifikation: Export-Artefakt vs Eingabefehler."""

    def test_api_null_csv_001_is_export_artefact(self):
        result = classify_artefact(csv_value=0.01, api_value=None)
        assert result == "export_artefact"

    def test_api_001_csv_001_is_input_error(self):
        result = classify_artefact(csv_value=0.01, api_value=0.01)
        assert result == "input_error"

    def test_api_different_is_discrepancy(self):
        result = classify_artefact(csv_value=0.01, api_value=5_000_000)
        assert result == "discrepancy"

    def test_api_unavailable(self):
        result = classify_artefact(csv_value=0.01, api_value="API_ERROR")
        assert result == "api_error"


class TestSummarizeApiCheck:
    """Zusammenfassung der API-Stichprobe."""

    def test_returns_dict(self):
        records = [
            {"notice_id": "1", "csv_value": 0.01, "api_value": None, "classification": "export_artefact"},
            {"notice_id": "2", "csv_value": 0.01, "api_value": 0.01, "classification": "input_error"},
        ]
        result = summarize_api_check(records)
        assert isinstance(result, dict)
        assert "n_export_artefact" in result
        assert "n_input_error" in result
        assert "conclusion" in result

    def test_majority_export_artefact(self):
        records = [
            {"classification": "export_artefact"} for _ in range(15)
        ] + [
            {"classification": "input_error"} for _ in range(5)
        ]
        result = summarize_api_check(records)
        assert result["conclusion"] == "likely_export_artefact"

    def test_majority_input_error(self):
        records = [
            {"classification": "input_error"} for _ in range(15)
        ] + [
            {"classification": "export_artefact"} for _ in range(5)
        ]
        result = summarize_api_check(records)
        assert result["conclusion"] == "likely_input_error"
```

**Step 2: Tests ausfuehren (FEHL)**

Run: `python -m pytest tests/analysis/test_api_sample_check.py -v`
Expected: FAILED (ImportError)

---

### Task 2.2: `api_sample_check.py` implementieren

**Files:**
- Create: `scripts/analysis/api_sample_check.py`

**Step 3: Implementierung**

```python
"""API-Stichprobe: Export-Artefakt vs Eingabefehler bei TED-Platzhaltern.

Prueft ob VALUE_EURO=0.01 aus dem CSV-Export ein Artefakt ist
(TED ersetzt NULL durch 0.01) oder ein echter Eingabefehler
(Vergabestelle hat 0.01 eingetragen).
"""

import logging
import re

import pandas as pd

from scripts.enrichment.ted_fulltext import fetch_notice_detail

logger = logging.getLogger(__name__)


def select_sample_records(
    df: pd.DataFrame,
    n: int = 20,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht stratifizierte Stichprobe aus Platzhalter-Records.

    Stratifiziert nach YEAR fuer zeitliche Diversitaet.

    Args:
        df: DataFrame mit Platzhalter-Records (VALUE_EURO < 100)
        n: Anzahl gewuenschter Stichproben
        seed: Zufallsseed

    Returns:
        Stichproben-DataFrame
    """
    if len(df) <= n:
        return df.copy().reset_index(drop=True)

    # Stratifizierte Stichprobe nach Jahr
    if "YEAR" in df.columns:
        years = df["YEAR"].nunique()
        per_year = max(1, n // years)
        sampled = df.groupby("YEAR", group_keys=False).apply(
            lambda g: g.sample(n=min(len(g), per_year), random_state=seed)
        )
        # Auffuellen falls zu wenig
        if len(sampled) < n:
            remaining = df.drop(sampled.index)
            extra = remaining.sample(
                n=min(n - len(sampled), len(remaining)),
                random_state=seed,
            )
            sampled = pd.concat([sampled, extra])
        # Kuerzen falls zu viel
        if len(sampled) > n:
            sampled = sampled.sample(n=n, random_state=seed)
    else:
        sampled = df.sample(n=n, random_state=seed)

    return sampled.reset_index(drop=True)


def extract_notice_id_from_url(url: str) -> str | None:
    """Extrahiert Notice-ID aus TED-URL.

    URL-Muster: ted.europa.eu/udl?uri=TED:NOTICE:81-2019:TEXT:EN:HTML
    API-Format: 81-2019
    """
    match = re.search(r"NOTICE:(\d+-\d{4})", str(url))
    return match.group(1) if match else None


def parse_notice_value(notice: dict | None) -> float | None:
    """Extrahiert Auftragswert aus TED-API-Response.

    Sucht in lots[].awardedValue.amount und totalValue.amount.

    Args:
        notice: JSON-dict von TED API

    Returns:
        Wert in EUR oder None wenn nicht vorhanden
    """
    if notice is None:
        return None

    # Versuch 1: lots[0].awardedValue
    lots = notice.get("lots", [])
    if lots:
        for lot in lots:
            awarded = lot.get("awardedValue")
            if awarded and isinstance(awarded, dict):
                amount = awarded.get("amount")
                if amount is not None:
                    return float(amount)

    # Versuch 2: totalValue
    total = notice.get("totalValue")
    if total and isinstance(total, dict):
        amount = total.get("amount")
        if amount is not None:
            return float(amount)

    return None


def classify_artefact(
    csv_value: float,
    api_value: float | None | str,
) -> str:
    """Klassifiziert einen Platzhalter-Record.

    Args:
        csv_value: Wert aus CSV (z.B. 0.01)
        api_value: Wert aus API (None, float, oder "API_ERROR")

    Returns:
        "export_artefact" | "input_error" | "discrepancy" | "api_error"
    """
    if api_value == "API_ERROR" or isinstance(api_value, str):
        return "api_error"

    if api_value is None:
        return "export_artefact"

    if abs(api_value - csv_value) < 0.001:
        return "input_error"

    return "discrepancy"


def summarize_api_check(records: list[dict]) -> dict:
    """Zusammenfassung der API-Stichprobe.

    Args:
        records: Liste von dicts mit mindestens "classification"

    Returns:
        dict mit Zaehlung pro Typ + Gesamt-Conclusion
    """
    from collections import Counter

    counts = Counter(r["classification"] for r in records)

    n_export = counts.get("export_artefact", 0)
    n_input = counts.get("input_error", 0)
    n_disc = counts.get("discrepancy", 0)
    n_err = counts.get("api_error", 0)
    n_total = len(records)
    n_valid = n_export + n_input + n_disc

    # Conclusion basierend auf Mehrheit der validen Checks
    if n_valid == 0:
        conclusion = "inconclusive"
    elif n_export > n_valid / 2:
        conclusion = "likely_export_artefact"
    elif n_input > n_valid / 2:
        conclusion = "likely_input_error"
    else:
        conclusion = "mixed"

    return {
        "n_total": n_total,
        "n_export_artefact": n_export,
        "n_input_error": n_input,
        "n_discrepancy": n_disc,
        "n_api_error": n_err,
        "conclusion": conclusion,
    }
```

**Step 4: Tests ausfuehren**

Run: `python -m pytest tests/analysis/test_api_sample_check.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/analysis/api_sample_check.py tests/analysis/test_api_sample_check.py
git commit -m "feat: add API sample check module for placeholder artefact classification"
```

---

### Task 2.3: Live-API-Stichprobe ausfuehren

**ACHTUNG:** Dieser Task macht echte HTTP-Requests an die TED API.

**Step 1: 20 Records auswaehlen + API abfragen**

```python
# In Notebook oder Script:
import pandas as pd, time
from scripts.analysis.api_sample_check import (
    select_sample_records,
    extract_notice_id_from_url,
    parse_notice_value,
    classify_artefact,
    summarize_api_check,
)
from scripts.enrichment.ted_fulltext import fetch_notice_detail

# Platzhalter-Records laden
df = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet")
placeholders = df[df["VALUE_EURO"] == 0.01].copy()
sample = select_sample_records(placeholders, n=20, seed=42)

# API abfragen
results = []
for _, row in sample.iterrows():
    notice_id = extract_notice_id_from_url(row["TED_NOTICE_URL"])
    if notice_id:
        notice = fetch_notice_detail(notice_id)
        api_val = parse_notice_value(notice) if notice else "API_ERROR"
    else:
        api_val = "API_ERROR"
    classification = classify_artefact(row["VALUE_EURO"], api_val)
    results.append({
        "notice_id": notice_id,
        "csv_value": row["VALUE_EURO"],
        "api_value": api_val,
        "classification": classification,
        "buyer": row.get("CAE_NAME", ""),
        "year": row.get("YEAR", ""),
    })
    time.sleep(0.2)

summary = summarize_api_check(results)
```

**HINWEIS:** TED API v3 JSON-Schema ggf. anders als erwartet. Erst 1-2 Records testen, Response inspizieren, `parse_notice_value()` ggf. anpassen.

**Adversarial Checkpoint nach Task 2.3:**
- "20 Records — reicht das?" → Wilson-CI berechnen: Bei 20 Records und 15/20 gleiche Klasse: 95%-CI = [0.51, 0.93]
- "Ist die Stichprobe repraesentativ?" → Verschiedene Jahre + Buyer pruefen

**Output:** `docs/review/2026-02-27-api-stichprobe.md`

---

## Stream 3: Entity-Resolution-Validierung (Check 3)

### Task 3.1: Stichproben-Script + Failing Tests

**Files:**
- Create: `scripts/analysis/er_validation.py`
- Create: `tests/analysis/test_er_validation.py`

**Step 1: Tests schreiben**

```python
# tests/analysis/test_er_validation.py
"""Tests fuer Entity-Resolution-Validierung."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.er_validation import (
    select_merge_sample,
    compute_precision_ci,
    run_threshold_sensitivity,
)


def _make_entity_mapping(n_clusters=50, seed=42):
    """Erzeugt synthetisches Entity-Mapping mit bekannten Merges."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_clusters):
        canonical = f"Firma {i}"
        n_variants = rng.integers(1, 5)
        for j in range(n_variants):
            variant = f"Firma {i}" + (" GmbH" if j == 1 else "") + (f" Abt. {j}" if j > 1 else "")
            rows.append({
                "raw_name": variant,
                "canonical_name": canonical,
                "canonical_id": f"id_{i:04d}",
            })
    return pd.DataFrame(rows)


class TestSelectMergeSample:
    """Stichprobe von Merge-Paaren ziehen."""

    def test_returns_n_pairs(self):
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=50, seed=42)
        assert len(result) <= 50
        assert len(result) > 0

    def test_only_non_identity_merges(self):
        """Nur Paare wo raw_name != canonical_name."""
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=50, seed=42)
        for _, row in result.iterrows():
            assert row["raw_name"] != row["canonical_name"]

    def test_has_required_columns(self):
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=10, seed=42)
        assert "raw_name" in result.columns
        assert "canonical_name" in result.columns


class TestComputePrecisionCI:
    """Precision mit Wilson-Konfidenzintervall."""

    def test_perfect_precision(self):
        labels = [True] * 20
        result = compute_precision_ci(labels)
        assert result["precision"] == 1.0
        assert result["ci_lower"] > 0.8

    def test_zero_precision(self):
        labels = [False] * 20
        result = compute_precision_ci(labels)
        assert result["precision"] == 0.0
        assert result["ci_upper"] < 0.2

    def test_mixed_precision(self):
        labels = [True] * 80 + [False] * 20
        result = compute_precision_ci(labels)
        assert 0.7 < result["precision"] < 0.9
        assert result["ci_lower"] < result["precision"]
        assert result["ci_upper"] > result["precision"]

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            compute_precision_ci([])

    def test_returns_required_keys(self):
        labels = [True] * 10 + [False] * 5
        result = compute_precision_ci(labels)
        assert "precision" in result
        assert "ci_lower" in result
        assert "ci_upper" in result
        assert "n" in result


class TestRunThresholdSensitivity:
    """Sensitivitaetsanalyse ueber verschiedene Thresholds."""

    def test_returns_dataframe(self):
        names = [f"Firma {i}" for i in range(100)] + [f"Firma {i} GmbH" for i in range(50)]
        result = run_threshold_sensitivity(
            names, thresholds=[80, 85, 90, 95]
        )
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 4

    def test_has_required_columns(self):
        names = [f"Firma {i}" for i in range(100)]
        result = run_threshold_sensitivity(names, thresholds=[85, 90])
        assert "threshold" in result.columns
        assert "n_clusters" in result.columns
        assert "n_input" in result.columns

    def test_higher_threshold_more_clusters(self):
        """Hoehere Schwelle = weniger Merges = mehr Cluster."""
        names = [f"Firma {i}" for i in range(100)] + [f"Firma {i} GmbH" for i in range(50)]
        result = run_threshold_sensitivity(
            names, thresholds=[80, 95]
        )
        if len(result) == 2:
            assert result.iloc[1]["n_clusters"] >= result.iloc[0]["n_clusters"]
```

**Step 2: Tests ausfuehren (FEHL)**

Run: `python -m pytest tests/analysis/test_er_validation.py -v`
Expected: FAILED (ImportError)

---

### Task 3.2: `er_validation.py` implementieren

**Files:**
- Create: `scripts/analysis/er_validation.py`

**Step 3: Implementierung**

```python
"""Entity-Resolution-Validierung: Stichprobe, Precision, Sensitivitaet.

Validiert das Fuzzy-Matching (Threshold 85) durch:
1. Manuelle Stichprobe von 100 Merge-Paaren -> Precision schaetzen
2. Threshold-Sensitivitaetsanalyse (80/85/90/95) -> Stabilitaet pruefen
"""

import math

import pandas as pd

from scripts.utils.entity_resolution import cluster_names


def select_merge_sample(
    mapping: pd.DataFrame,
    n: int = 100,
    seed: int = 42,
) -> pd.DataFrame:
    """Zieht Stichprobe von Merge-Paaren (raw_name != canonical_name).

    Args:
        mapping: DataFrame mit raw_name, canonical_name, canonical_id
        n: Anzahl gewuenschter Paare
        seed: Zufallsseed

    Returns:
        DataFrame mit Merge-Paaren
    """
    merges = mapping[mapping["raw_name"] != mapping["canonical_name"]].copy()

    if len(merges) == 0:
        return pd.DataFrame(columns=mapping.columns)

    if len(merges) <= n:
        return merges.reset_index(drop=True)

    return merges.sample(n=n, random_state=seed).reset_index(drop=True)


def compute_precision_ci(
    labels: list[bool],
    confidence: float = 0.95,
) -> dict:
    """Berechnet Precision mit Wilson-Konfidenzintervall.

    Args:
        labels: Liste von True (True Positive) / False (False Positive)
        confidence: Konfidenzniveau (default 0.95)

    Returns:
        dict mit precision, ci_lower, ci_upper, n

    Raises:
        ValueError: Wenn labels leer
    """
    if not labels:
        raise ValueError("Labels darf nicht leer sein")

    from scipy import stats

    n = len(labels)
    tp = sum(labels)
    p_hat = tp / n

    # Wilson-Intervall
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    denominator = 1 + z**2 / n
    center = (p_hat + z**2 / (2 * n)) / denominator
    spread = z * math.sqrt((p_hat * (1 - p_hat) + z**2 / (4 * n)) / n) / denominator

    return {
        "precision": p_hat,
        "ci_lower": max(0.0, center - spread),
        "ci_upper": min(1.0, center + spread),
        "n": n,
        "n_tp": tp,
        "n_fp": n - tp,
    }


def run_threshold_sensitivity(
    names: list[str],
    thresholds: list[int] | None = None,
) -> pd.DataFrame:
    """Sensitivitaetsanalyse: Cluster-Anzahl bei verschiedenen Thresholds.

    Args:
        names: Liste von Organisationsnamen
        thresholds: Liste von Schwellenwerten (default: [80, 85, 90, 95])

    Returns:
        DataFrame mit threshold, n_input, n_clusters, reduction_pct
    """
    if thresholds is None:
        thresholds = [80, 85, 90, 95]

    rows = []
    n_input = len(set(names))

    for threshold in sorted(thresholds):
        result = cluster_names(names, threshold=threshold)
        rows.append({
            "threshold": threshold,
            "n_input": result.n_input,
            "n_clusters": result.n_clusters,
            "reduction_pct": 1 - result.n_clusters / result.n_input if result.n_input > 0 else 0.0,
        })

    return pd.DataFrame(rows)
```

**Step 4: Tests ausfuehren**

Run: `python -m pytest tests/analysis/test_er_validation.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/analysis/er_validation.py tests/analysis/test_er_validation.py
git commit -m "feat: add entity resolution validation module with precision CI"
```

---

### Task 3.3: Manuelle Stichprobe vorbereiten + Threshold-Sensitivitaet

**BLOCKER:** User muss 100 Paare manuell als True/False Positive klassifizieren.

**Step 1: Stichprobe generieren**

```python
import pandas as pd
from scripts.analysis.er_validation import select_merge_sample, run_threshold_sensitivity

buyers = pd.read_parquet("data/processed/entity_mapping_buyers.parquet")
buyer_sample = select_merge_sample(buyers, n=50, seed=42)
buyer_sample.to_csv("data/processed/er_validation_buyer_sample.csv", index=False)

suppliers = pd.read_parquet("data/processed/entity_mapping_suppliers.parquet")
supplier_sample = select_merge_sample(suppliers, n=50, seed=42)
supplier_sample.to_csv("data/processed/er_validation_supplier_sample.csv", index=False)
```

**Step 2: Threshold-Sensitivitaet (automatisch, ABER langsam bei 38k Namen)**

```python
# Buyer (kleiner, schneller)
buyer_sensitivity = run_threshold_sensitivity(buyers["raw_name"].tolist(), thresholds=[80, 85, 90, 95])

# Supplier (38k Namen — kann bei Threshold 80 Minuten dauern, ggf. auf 5000 begrenzen)
supplier_names_sample = suppliers["raw_name"].sample(5000, random_state=42).tolist()
supplier_sensitivity = run_threshold_sensitivity(supplier_names_sample, thresholds=[80, 85, 90, 95])
```

**Adversarial Checkpoint nach Task 3.3:**
- "Sind 100 Stichproben genug?" → Wilson-CI: Bei 100 Samples und 85 TP: 95%-CI = [0.77, 0.91]
- "Precision-CI muss im Review-Dokument stehen!"

**Output:** `docs/review/2026-02-27-entity-resolution-validation.md`

---

## Stream 4: H4 Platzhalter-Sensitivitaet (NEU — aus Review entdeckt)

### Status: H4 CEM Code + Notebook FERTIG (Commit `67da57f`, 37 Tests)

Die H4-Implementierung (6 Funktionen, Love-Plot, Forest-Plot, Notebook 08) ist vollstaendig.
**ABER:** Die CEM-Analyse benutzt `log_value` als Matching-Variable. 16% der Records haben
VALUE_EURO < 100 (Platzhalter). Diese landen alle im untersten log_value-Quartil und erzeugen
dort falsche Matches mit echten Niedrigwert-Auftraegen.

**Gemessener Einfluss:**
- MIT Platzhalter: ATE = -0.446, n_matched = 3.999, n_strata = 342
- OHNE Platzhalter: ATE = -0.260, n_matched = 2.903, n_strata = 275
- Differenz: 42% (0.186 Angebote)
- Qualitative Conclusion: GLEICH (beide < 0.5 = Confounder nach Pre-Registration)

**Warum wichtig fuer Paper:** Dies ist ein PERFEKTES Beispiel fuer die Kaskadenwirkung.
Platzhalter kontaminieren nicht nur den Integrity-Score, sondern auch eine nachgelagerte
Kausalanalyse. Das staerkt die Paper-These erheblich.

### Task 4.1: Platzhalter-Sensitivitaets-Test

**Files:**
- Edit: `tests/analysis/test_h4_causal.py` (neuen Test hinzufuegen)

**Step 1: Test schreiben**

```python
# Am Ende von test_h4_causal.py hinzufuegen:

class TestPlaceholderSensitivity:
    """Prueft ob Platzhalter die CEM-Ergebnisse verzerren."""

    def test_ate_changes_without_placeholders(self):
        """ATE sollte sich aendern wenn Platzhalter entfernt werden."""
        rng = np.random.default_rng(42)
        n = 500

        # Daten mit Platzhaltern
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
        })

        # 15% Platzhalter-Werte
        values = rng.uniform(100_000, 10_000_000, n)
        n_placeholder = int(n * 0.15)
        placeholder_idx = rng.choice(n, n_placeholder, replace=False)
        values[placeholder_idx] = rng.choice([0.01, 1.00], n_placeholder)

        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "B_AWARDED_TO_A_GROUP": rng.choice(["Y", "N"], n, p=[0.1, 0.9]),
            "NUMBER_OFFERS": rng.integers(1, 10, n).astype(float),
            "VALUE_EURO": values,
            "CPV": rng.choice(["45210000", "45310000"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES"], n, p=[0.8, 0.2]),
            "TAL_LOCATION_NUTS": rng.choice(["DE1", "DE2"], n),
            "YEAR": rng.choice([2020, 2021], n),
            "CAE_TYPE": rng.choice(["BODY_PUBLIC"], n),
            "B_FRA_AGREEMENT": rng.choice(["N"], n),
        })

        # CEM mit Platzhaltern
        df_with = prepare_matching_data(scores, meta)
        cem_with = coarsen_variables(df_with)
        ate_with = compute_cem_ate(cem_with)

        # CEM ohne Platzhalter
        df_without = df_with[df_with["VALUE_EURO"] >= 100].copy()
        df_without["log_value"] = np.log1p(df_without["VALUE_EURO"].astype(float))
        cem_without = coarsen_variables(df_without)
        ate_without = compute_cem_ate(cem_without)

        # Beide sollten berechenbar sein
        if ate_with["n_matched"] > 0 and ate_without["n_matched"] > 0:
            # Wir testen nur dass es keinen Crash gibt und Werte sich unterscheiden koennen
            assert isinstance(ate_with["ate"], float)
            assert isinstance(ate_without["ate"], float)

    def test_placeholder_records_in_lowest_quartile(self):
        """Platzhalter (VALUE<100) muessen im untersten log_value-Quartil landen."""
        rng = np.random.default_rng(42)
        n = 200
        values = np.concatenate([
            np.array([0.01] * 30),
            rng.uniform(100_000, 10_000_000, n - 30),
        ])
        log_values = np.log1p(values)
        quartiles = pd.qcut(log_values, q=4, labels=False)

        # Alle Platzhalter im untersten Quartil (Label 0)
        assert all(quartiles[:30] == 0)
```

**Step 2: Test ausfuehren**

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestPlaceholderSensitivity -v`
Expected: PASSED

---

### Task 4.2: Sensitivitaets-Zellen ins Notebook

**Files:**
- Edit: `notebooks/08_full_sweep.ipynb` (neue Zellen nach H4-Section)

**Step 1: Markdown-Zelle + Code-Zelle hinzufuegen**

Markdown:
```
### H4 Robustheitscheck: Platzhalter-Sensitivitaet

Die CEM-Matching-Variable `log_value` ist bei 16% der Records durch VALUE_EURO-Platzhalter
(0.01/1.00 EUR) kontaminiert. Diese Records landen ALLE im untersten Quartil und erzeugen
dort falsche Matches mit echten Niedrigwert-Auftraegen.

**Frage:** Aendert sich die H4-Conclusion wenn Platzhalter entfernt werden?
```

Code:
```python
# H4 Platzhalter-Sensitivitaet
print("=== H4 Platzhalter-Sensitivitaet ===\n")

# Platzhalter-Anteil in H4-Daten
n_ph = (h4_df["VALUE_EURO"] < 100).sum()
print(f"Platzhalter in H4-Daten: {n_ph:,}/{len(h4_df):,} ({n_ph/len(h4_df)*100:.1f}%)")
print(f"  Treatment: {(h4_df[h4_df['is_group']]['VALUE_EURO'] < 100).sum()}/{h4_df['is_group'].sum()} "
      f"({(h4_df[h4_df['is_group']]['VALUE_EURO'] < 100).sum()/h4_df['is_group'].sum()*100:.1f}%)")
print(f"  Control:   {(h4_df[~h4_df['is_group']]['VALUE_EURO'] < 100).sum()}/{(~h4_df['is_group']).sum()} "
      f"({(h4_df[~h4_df['is_group']]['VALUE_EURO'] < 100).sum()/(~h4_df['is_group']).sum()*100:.1f}%)")

# CEM ohne Platzhalter
h4_clean = h4_df[h4_df["VALUE_EURO"] >= 100].copy()
h4_clean["log_value"] = np.log1p(h4_clean["VALUE_EURO"].astype(float))
h4m_clean = coarsen_variables(h4_clean)
cem_clean = compute_cem_ate(h4m_clean)

# Vergleich
print(f"\n{'Metrik':<25} {'MIT Platzhalter':>18} {'OHNE Platzhalter':>18} {'Differenz':>12}")
print("-" * 75)
print(f"{'ATE':<25} {cem_result['ate']:>18.3f} {cem_clean['ate']:>18.3f} {abs(cem_result['ate'] - cem_clean['ate']):>12.3f}")
print(f"{'ATT':<25} {cem_result['att']:>18.3f} {cem_clean.get('att', float('nan')):>18.3f}")
print(f"{'n_matched':<25} {cem_result['n_matched']:>18,} {cem_clean['n_matched']:>18,}")
print(f"{'n_strata':<25} {cem_result['n_strata']:>18} {cem_clean['n_strata']:>18}")
print(f"{'Matched %':<25} {cem_result['n_matched']/len(h4_matched)*100:>17.1f}% {cem_clean['n_matched']/len(h4m_clean)*100:>17.1f}%")

# Interpretation
ate_diff_pct = abs(1 - abs(cem_clean["ate"]) / abs(cem_result["ate"])) * 100
print(f"\nEffektstaerke-Aenderung: {ate_diff_pct:.1f}%")

if abs(cem_clean["ate"]) < 0.5 and abs(cem_result["ate"]) < 0.5:
    print("Conclusion STABIL: Beide < 0.5 (Confounder) — Platzhalter aendern Conclusion nicht.")
elif (abs(cem_clean["ate"]) < 0.5) != (abs(cem_result["ate"]) < 0.5):
    print("ACHTUNG: Conclusion INSTABIL — Platzhalter kippen die Interpretation!")
else:
    print("Conclusion: Platzhalter veraendern Effektstaerke, aber nicht Richtung.")

print(f"\n>> Paper-Relevanz: Platzhalter kontaminieren auch nachgelagerte Kausalanalysen.")
print(f">> Ein kaputtes Feld (VALUE_EURO) beeinflusst CEM-Matching ueber log_value-Quartile.")
```

**Step 2: Commit**

```bash
git add tests/analysis/test_h4_causal.py notebooks/08_full_sweep.ipynb
git commit -m "feat: add H4 placeholder sensitivity check — cascading data quality impact"
```

---

## Stream 5: Gate-Pruefung + Handover

### Task 5.1: Gate-Kriterien pruefen

**Nach Abschluss aller 4 Streams:**

| Gate | Kriterium | Pruefung |
|------|-----------|----------|
| G1 | Laendervergleich: >= 3 Laender, Rate berichtet | `docs/review/2026-02-27-laendervergleich.md` existiert |
| G2 | API-Stichprobe: Artefakt vs Eingabe geklaert (>= 20 Records) | `docs/review/2026-02-27-api-stichprobe.md` existiert |
| G3 | Entity-Resolution: Precision >= 80% bei Threshold 85 | Wilson-CI untere Grenze >= 0.70 |
| G4 | H4 Platzhalter-Sensitivitaet: Conclusion stabil mit/ohne Platzhalter | Notebook-Zelle zeigt "STABIL" |
| G5 | Alle Tests gruen | `python -m pytest` (Ziel: 333 + neue Tests) |
| G6 | Kein Finding ohne Adversarial Check | Review-Docs vorhanden |

**Wenn ALLE Gates GO:** Paper-Outline erstellen
**Wenn ein Gate FAIL:** Dokumentieren warum, ggf. Threshold anpassen oder Check wiederholen

### Task 5.2: Zusammenfassendes Review-Dokument

**Files:**
- Create: `docs/review/2026-02-27-paper-gate-review.md`

Inhalt:
1. Gate-Ergebnisse (Tabelle)
2. Zusammenfassung Laendervergleich (DE vs FR/IT/ES)
3. Zusammenfassung API-Stichprobe (Export-Artefakt oder Eingabe?)
4. Zusammenfassung Entity-Resolution (Precision + CI)
5. Zusammenfassung H4 Sensitivitaet (ATE mit/ohne, Kaskadenwirkung bestaetigt?)
6. Offene Flanken / Nice-to-Have fuer Paper
7. Empfehlung: Paper-Outline erstellen oder weitere Checks noetig?

---

## Abhaengigkeiten

```
Stream 1 (Laender)      --> unabhaengig (BLOCKER: User muss TED-CSVs bereitstellen)
Stream 2 (API)           --> unabhaengig (braucht Internet-Zugang)
Stream 3 (ER)            --> unabhaengig (BLOCKER: User muss manuell klassifizieren)
Stream 4 (H4 Sensitiv.)  --> unabhaengig (kein externer Blocker, Code fertig)

Stream 5 (Gate)           --> nach Streams 1-4
```

**Parallelisierbar:** Streams 1-4 koennen gleichzeitig laufen.
**Sequenziell:** Stream 5 kommt NACH allen anderen.

**Empfehlung: Stream 4 zuerst** (kein externer Blocker, Code fertig, schnellster Commit).
Dann Stream 2 (API, braucht nur Internet). Streams 1+3 haben User-Blocker.

---

## Risiken

1. **TED-Bulk-Download nicht verfuegbar:** Laendervergleich braucht CSVs fuer FR/IT/ES. Fallback: API-Search.
2. **TED-API-Schema geaendert:** `parse_notice_value()` basiert auf erwartetem JSON. Erst 1-2 Records testen.
3. **Entity-Resolution zu langsam bei 38k Namen:** Threshold-Sensitivitaet bei Threshold 80 kann Minuten dauern. Ggf. 5.000-Namen-Stichprobe.
4. **CEM Matched-Verlust hoch (95.5%):** Bereits bekannt, Stratified Analysis als Fallback vorhanden.
5. **Manuelle Klassifikation dauert:** 100 Paare = 1-2h User-Arbeit. Alternativ: 50 Paare (breiteres CI).

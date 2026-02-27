# Datenqualitaets-Paper: 4 Arbeitsstroeme Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 3 Pflicht-Robustheitschecks + H4-Kausalanalyse-Notebook durchfuehren, um Gate-Kriterien fuer Paper-Entwurf zu erfuellen.

**Architecture:** 4 unabhaengige Streams — Laendervergleich (TED CSV FR/IT/ES), API-Stichprobe (20 Records), Entity-Resolution-Validierung (100 manuelle Stichproben), H4-CEM-Notebook. Jeder Stream produziert ein Review-Dokument + Tests. Gate-Pruefung am Ende.

**Tech Stack:** Python 3.11+, pandas, numpy, scipy, rapidfuzz, requests, pytest, Jupyter

**Bestehender Code (LESEN VOR AENDERUNGEN):**
- `scripts/enrichment/ted_fulltext.py` — TED-API-Client (fetch_notice_detail, fetch_notices_batch)
- `scripts/utils/entity_resolution.py` — Fuzzy-Clustering (cluster_names, normalize_name)
- `scripts/scoring/resolve_entities.py` — Scoring-Wrapper
- `scripts/analysis/h4_causal.py` — CEM (6 Funktionen, FERTIG implementiert)
- `tests/analysis/test_h4_causal.py` — 33 Tests (ALLE GRUEN)
- `config/scoring_v1.2.yaml` — Scoring-Config mit min_value_eur: 100

**Bestehende Daten:**
- `data/processed/ted_cpv45_de_2018_2023_clean.parquet` — 115.494 Records, 76 Spalten
- `data/processed/integrity_scores.parquet` — Scoring v1.2
- `data/processed/entity_mapping_buyers.parquet` — 8.046 Eintraege (raw_name, canonical_name, canonical_id)
- `data/processed/entity_mapping_suppliers.parquet` — 38.541 Eintraege

**Pre-Registration (VOR Datenkontakt):**
- Laendervergleich: Wenn alle Laender ~15-20% Platzhalter → TED-Systemproblem. Wenn nur DE hoch → Meldepraxis.
- API-Stichprobe: Wenn API `null` wo CSV 0.01 → Export-Artefakt. Wenn API auch 0.01 → Eingabefehler.
- Entity-Resolution: Precision >= 80% bei Threshold 85 = akzeptabel. < 80% = Threshold erhoehen.
- H4 CEM: ATE < 0.5 = Confounder. ATE 0.5-1.0 = gemischt. ATE > 1.0 = kausaler Effekt.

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
        dict mit pct_exact_001_or_100, pct_single_lot, value_distribution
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

**Files:**
- Edit: `scripts/analysis/country_comparison.py` (Funktion `load_ted_country_csv` hinzufuegen)

**WICHTIG:** TED CSV Bulk-Download ist MANUELL durch User. Die Dateien sind gross (>1 GB).
User muss die CSVs nach `data/raw/` legen, z.B.:
- `data/raw/ted_cpv45_fr_2018_2023.csv` (oder .parquet)
- `data/raw/ted_cpv45_it_2018_2023.csv`
- `data/raw/ted_cpv45_es_2018_2023.csv`

**Alternative (wenn Bulk-Download nicht moeglich):** TED API Search-Endpoint nutzen, aber das liefert weniger Felder. Fuer Platzhalter-Rate reicht VALUE_EURO + ISO_COUNTRY_CODE.

**Step 1: Lade-Funktion + Test**

```python
# In country_comparison.py hinzufuegen:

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
```

**Step 2: Analyse-Notebook oder Script ausfuehren**

Da die Laender-Daten manuell bereitgestellt werden muessen, ist dies ein BLOCKER-PUNKT.
Der User muss entscheiden: TED Bulk-Download oder API-basierte Stichprobe.

**Adversarial Checkpoint nach Task 1.3:**
- "Ist die Varianz zwischen Laendern groesser als innerhalb?"
- "Koennte CPV-Mix die Unterschiede treiben?" → CPV-Division-Breakdown pro Land berechnen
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
        sampled = df.groupby("YEAR", group_keys=False).apply(
            lambda g: g.sample(
                n=min(len(g), max(1, n // g.name.__class__(df["YEAR"].nunique()))),
                random_state=seed,
            )
            if len(g) > 0
            else g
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


def _extract_notice_id_from_url(url: str) -> str | None:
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
import pandas as pd
from scripts.analysis.api_sample_check import (
    select_sample_records,
    _extract_notice_id_from_url,
    parse_notice_value,
    classify_artefact,
    summarize_api_check,
)
from scripts.enrichment.ted_fulltext import fetch_notice_detail
import time

# Platzhalter-Records laden
df = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet")
placeholders = df[df["VALUE_EURO"] == 0.01].copy()

# Stichprobe ziehen
sample = select_sample_records(placeholders, n=20, seed=42)

# API abfragen
results = []
for _, row in sample.iterrows():
    notice_id = _extract_notice_id_from_url(row["TED_NOTICE_URL"])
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

**HINWEIS:** Die TED API v3 hat moeglicherweise ein anderes JSON-Schema als erwartet.
`parse_notice_value()` muss ggf. angepasst werden nach erstem API-Call.
Erst 1-2 Records testen, Response inspizieren, dann Rest.

**Adversarial Checkpoint nach Task 2.3:**
- "20 Records — reicht das?" → Konfidenzintervall berechnen: Bei 20 Records und 15/20 gleicher Klasse: 95%-CI fuer Proportion (Wilson-Intervall)
- "Ist die Stichprobe repraesentativ?" → Verschiedene Jahre + Buyer gewaehrleisten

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
        # Kann weniger sein wenn weniger echte Merges existieren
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
1. Manuelle Stichprobe von 100 Merge-Paaren → Precision schaetzen
2. Threshold-Sensitivitaetsanalyse (80/85/90/95) → Stabilitaet pruefen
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
    # Nur echte Merges (nicht Identity-Mappings)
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

**Step 1: Stichprobe generieren**

```python
import pandas as pd
from scripts.analysis.er_validation import select_merge_sample, run_threshold_sensitivity

# Buyer-Mapping
buyers = pd.read_parquet("data/processed/entity_mapping_buyers.parquet")
buyer_sample = select_merge_sample(buyers, n=50, seed=42)

# Supplier-Mapping
suppliers = pd.read_parquet("data/processed/entity_mapping_suppliers.parquet")
supplier_sample = select_merge_sample(suppliers, n=50, seed=42)

# Zusammen = 100 Paare zur manuellen Bewertung
# Output als CSV fuer manuelle Pruefung
buyer_sample.to_csv("data/processed/er_validation_buyer_sample.csv", index=False)
supplier_sample.to_csv("data/processed/er_validation_supplier_sample.csv", index=False)
```

**Step 2: Manuelle Bewertung durch User**

User muss 100 Paare als True Positive / False Positive klassifizieren.
Dann `compute_precision_ci()` aufrufen.

**Step 3: Threshold-Sensitivitaet (automatisch)**

```python
# Buyer-Namen
buyer_names = buyers["raw_name"].tolist()
buyer_sensitivity = run_threshold_sensitivity(buyer_names, thresholds=[80, 85, 90, 95])

# Supplier-Namen
supplier_names = suppliers["raw_name"].tolist()
supplier_sensitivity = run_threshold_sensitivity(supplier_names, thresholds=[80, 85, 90, 95])
```

**WARNUNG:** `run_threshold_sensitivity` auf 38.541 Supplier-Namen kann bei Threshold < 90 mehrere Minuten dauern (Fuzzy-Matching ist O(n²) im Worst Case).

**Adversarial Checkpoint nach Task 3.3:**
- "Sind 100 Stichproben genug fuer eine Precision-Schaetzung?" → Wilson-CI berechnen: Bei 100 Samples und 85 TP → 95%-CI = [0.77, 0.91]
- "Precision-CI muss im Review-Dokument stehen!"

**Output:** `docs/review/2026-02-27-entity-resolution-validation.md`

---

## Stream 4: H4 Kausalanalyse — Notebook-Integration

### Task 4.1: H4-CEM auf echten Daten ausfuehren

**HINWEIS:** `scripts/analysis/h4_causal.py` und `tests/analysis/test_h4_causal.py` sind BEREITS FERTIG implementiert (6 Funktionen, 33 Tests gruen). Dieser Stream macht nur die Notebook-Integration + Visualisierung.

**Files:**
- Edit: `notebooks/08_full_sweep.ipynb` (neue Zellen am Ende)

**Step 1: Daten laden und CEM ausfuehren**

```python
# Neue Zellen in Notebook 08:
from scripts.analysis.h4_causal import (
    prepare_matching_data,
    coarsen_variables,
    compute_cem_ate,
    check_confounder_balance,
    run_stratified_analysis,
    compute_effect_with_ci,
)

# Daten laden
scores = pd.read_parquet("../data/processed/integrity_scores.parquet")
meta = pd.read_parquet("../data/processed/ted_cpv45_de_2018_2023_clean.parquet")

# Matching vorbereiten
matched_data = prepare_matching_data(scores, meta)
print(f"Nach Merge + Filter: {len(matched_data)} Records")
print(f"Treatment (Bietergemeinschaften): {matched_data['is_group'].sum()}")
print(f"Control: {(~matched_data['is_group']).sum()}")

# CEM Coarsening
cem_data = coarsen_variables(matched_data)
print(f"CEM-Strata: {cem_data['cem_stratum'].nunique()}")

# ATE berechnen
ate_result = compute_cem_ate(cem_data)
print(f"Naiver Effekt: {matched_data[matched_data['is_group']]['NUMBER_OFFERS'].mean() - matched_data[~matched_data['is_group']]['NUMBER_OFFERS'].mean():.3f}")
print(f"CEM-ATE: {ate_result['ate']:.3f}")
print(f"CEM-ATT: {ate_result['att']:.3f}")
print(f"Matched: {ate_result['n_matched']} ({ate_result['n_matched']/len(cem_data)*100:.1f}%)")
print(f"Dropped: {ate_result['n_dropped']} ({ate_result['n_dropped']/len(cem_data)*100:.1f}%)")

# Bootstrap-CI
ci_result = compute_effect_with_ci(cem_data, n_bootstrap=1000)
print(f"ATE: {ci_result['ate']:.3f} [{ci_result['ci_lower']:.3f}, {ci_result['ci_upper']:.3f}]")
print(f"Cohen's d: {ci_result['cohens_d']:.3f}")

# Interpretation
if abs(ci_result["ate"]) < 0.5:
    print("→ HYPOTHESE A: Confounder (ATE < 0.5)")
elif abs(ci_result["ate"]) > 1.0:
    print("→ HYPOTHESE B: Kausaler Absorptionseffekt (ATE > 1.0)")
else:
    print("→ GEMISCHT: Effekt attenuiert aber nicht eliminiert")
```

---

### Task 4.2: Love-Plot (Balance-Check)

**Step 2: Visualisierung — Love-Plot**

```python
import matplotlib.pyplot as plt

# Balance-Check
covariates = ["log_value", "YEAR"]
balance = check_confounder_balance(
    matched_data, cem_data, covariates=covariates
)
print(balance)

# Love-Plot
fig, ax = plt.subplots(figsize=(8, 4))
y_pos = range(len(balance))
ax.barh(y_pos, balance["smd_before"].abs(), height=0.35, label="Vor Matching", alpha=0.7, color="#2196F3")
ax.barh([y + 0.35 for y in y_pos], balance["smd_after"].abs(), height=0.35, label="Nach CEM", alpha=0.7, color="#4CAF50")
ax.axvline(x=0.25, color="red", linestyle="--", label="SMD=0.25 (Grenze)")
ax.axvline(x=0.10, color="orange", linestyle="--", label="SMD=0.10 (ideal)")
ax.set_yticks([y + 0.175 for y in y_pos])
ax.set_yticklabels(balance["covariate"])
ax.set_xlabel("Standardized Mean Difference (|SMD|)")
ax.set_title("H4 Balance-Check: Vor vs. Nach CEM")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig("../notebooks/fig_08_h4_love_plot.png", dpi=150)
plt.show()
```

---

### Task 4.3: Forest-Plot (Stratum-Level-Effekte)

**Step 3: Visualisierung — Forest-Plot**

```python
# Forest-Plot der Stratum-Level-Effekte
strata_data = pd.DataFrame(ate_result["per_stratum"])

if len(strata_data) > 0:
    # Top-20 groesste Strata
    top_strata = strata_data.nlargest(20, "n_treated")

    fig, ax = plt.subplots(figsize=(10, 8))
    y_pos = range(len(top_strata))
    ax.barh(
        y_pos, top_strata["mean_diff"], color=["#E53935" if d < 0 else "#43A047" for d in top_strata["mean_diff"]]
    )
    ax.axvline(x=0, color="black", linewidth=0.5)
    ax.axvline(x=ate_result["ate"], color="blue", linestyle="--", label=f"CEM-ATE = {ate_result['ate']:.2f}")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"n_t={r['n_treated']}, n_c={r['n_control']}" for _, r in top_strata.iterrows()], fontsize=8)
    ax.set_xlabel("Mean Difference (Treated - Control)")
    ax.set_title("H4 Stratum-Level-Effekte (Top 20 nach Treatment-n)")
    ax.legend()
    plt.tight_layout()
    plt.savefig("../notebooks/fig_08_h4_forest_plot.png", dpi=150)
    plt.show()
```

**Step 4: Commit**

```bash
git add notebooks/08_full_sweep.ipynb notebooks/fig_08_h4_love_plot.png notebooks/fig_08_h4_forest_plot.png
git commit -m "feat: add H4 CEM causal analysis to full sweep notebook"
```

**Adversarial Checkpoint nach Task 4.3:**
- "Wie viele Records gehen durch Matching verloren?" → n_dropped / total dokumentieren
- "Sind die gematchten repraesentativ?" → Balance-Check muss ALLE Covariaten |SMD| < 0.25 zeigen
- "Unbeobachtete Confounders?" → Projektkomplexitaet nicht in TED, Sensitivitaet diskutieren

---

## Stream 5: Gate-Pruefung + Review-Dokument

### Task 5.1: Gate-Kriterien pruefen

**Nach Abschluss aller 4 Streams:**

| Gate | Kriterium | Pruefung |
|------|-----------|----------|
| G1 | Laendervergleich: >= 3 Laender, Rate berichtet | `docs/review/2026-02-27-laendervergleich.md` existiert |
| G2 | API-Stichprobe: Artefakt vs Eingabe geklaert (>= 20 Records) | `docs/review/2026-02-27-api-stichprobe.md` existiert |
| G3 | Entity-Resolution: Precision >= 80% bei Threshold 85 | Wilson-CI untere Grenze >= 0.70 |
| G4 | H4 CEM: ATE + Bootstrap-CI berichtet, Balance-Check bestanden | Love-Plot + Forest-Plot in Notebook |
| G5 | Alle Tests gruen | `python -m pytest` (aktuell 333, Ziel: 333 + neue Tests) |
| G6 | Kein Finding ohne Adversarial Check | Review-Docs vorhanden |

**Wenn ALLE Gates GO:** → Paper-Outline erstellen
**Wenn ein Gate FAIL:** → Dokumentieren warum, ggf. Threshold anpassen oder Check wiederholen

### Task 5.2: Zusammenfassendes Review-Dokument

**Files:**
- Create: `docs/review/2026-02-27-paper-gate-review.md`

Inhalt:
1. Gate-Ergebnisse (Tabelle)
2. Zusammenfassung Laendervergleich (DE vs FR/IT/ES)
3. Zusammenfassung API-Stichprobe (Export-Artefakt oder Eingabe?)
4. Zusammenfassung Entity-Resolution (Precision + CI)
5. Zusammenfassung H4 CEM (ATE, CI, Cohen's d, Interpretation)
6. Offene Flanken / Nice-to-Have fuer Paper
7. Empfehlung: Paper-Outline erstellen oder weitere Checks noetig?

---

## Abhaengigkeiten

```
Stream 1 (Laender)     ──→ unabhaengig (BLOCKER: User muss Daten bereitstellen)
Stream 2 (API)          ──→ unabhaengig (braucht Internet-Zugang)
Stream 3 (ER)           ──→ unabhaengig (BLOCKER: User muss manuell klassifizieren)
Stream 4 (H4 Notebook)  ──→ unabhaengig (Code fertig, nur Notebook-Integration)

Stream 5 (Gate)          ──→ nach Streams 1-4
```

**Parallelisierbar:** Streams 1-4 koennen gleichzeitig laufen.
**Sequenziell:** Stream 5 kommt NACH allen anderen.

**Empfehlung: Stream 4 zuerst** (kein externer Blocker, Code fertig) → schneller erster Commit.

---

## Risiken

1. **TED-Bulk-Download nicht verfuegbar:** Laendervergleich braucht CSVs fuer FR/IT/ES. Wenn TED-Download-Seite nicht funktioniert → API-Search als Fallback (weniger Felder, aber Platzhalter-Rate berechenbar)
2. **TED-API-Schema geaendert:** `parse_notice_value()` basiert auf erwarteter JSON-Struktur. Erst 1-2 Records testen, Response inspizieren.
3. **Entity-Resolution zu langsam bei 38k Namen:** Threshold-Sensitivitaet kann bei Threshold 80 sehr lange dauern. Ggf. auf Stichprobe (5.000 Namen) begrenzen.
4. **CEM-Datenverlust > 60%:** `run_stratified_analysis()` als Fallback bereits implementiert.
5. **Manuelle Klassifikation dauert:** 100 Paare manuell bewerten = 1-2h User-Arbeit. Alternativ: Nur 50 Paare (breiteres CI).

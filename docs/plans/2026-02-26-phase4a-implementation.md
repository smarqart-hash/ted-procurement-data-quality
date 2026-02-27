# Phase 4a: Scoring-Iteration — Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Drei Scoring-Verbesserungen: Ind 3/7 zusammenfuehren, Entity Resolution integrieren, Temporal-Baseline einfuehren. Config-Version 1.0.0 → 1.1.0.

**Architecture:** Bestehende Scoring-Pipeline (`scripts/scoring/`) wird erweitert. Neue Module: `resolve_entities.py` (Scoring-spezifisch), `temporal.py` (Kohorten-Logik). Indikatoren in `indicators.py` bekommen optionalen `cohort_col`-Parameter. Config in `scoring_v1.1.yaml`.

**Tech Stack:** Python 3.11+, pandas, numpy, rapidfuzz, pytest

**Design-Dokument:** `docs/plans/2026-02-26-phase4a-scoring-iteration.md`

---

## Task 1: Korrelationsanalyse Ind 3/7 (Notebook)

**Files:**
- Create: `notebooks/04_ind_correlation.ipynb`
- Read: `data/processed/integrity_scores.parquet`

**Step 1: Notebook erstellen mit Korrelationsmatrix**

```python
# Zelle 1: Setup
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

scores = pd.read_parquet("data/processed/integrity_scores.parquet")
ind_cols = [c for c in scores.columns if c.startswith("ind_")]
print(f"Records: {len(scores):,}, Indikatoren: {len(ind_cols)}")

# Zelle 2: Pearson + Spearman Korrelation
pearson = scores[ind_cols].corr(method="pearson")
spearman = scores[ind_cols].corr(method="spearman")

# Zelle 3: Heatmap
fig, axes = plt.subplots(1, 2, figsize=(16, 7))
sns.heatmap(pearson, annot=True, fmt=".2f", cmap="RdYlBu_r", ax=axes[0], vmin=-1, vmax=1)
axes[0].set_title("Pearson Korrelation")
sns.heatmap(spearman, annot=True, fmt=".2f", cmap="RdYlBu_r", ax=axes[1], vmin=-1, vmax=1)
axes[1].set_title("Spearman Korrelation")
plt.tight_layout()

# Zelle 4: Fokus Ind 3/7
corr_37_pearson = pearson.loc["ind_3_procedure_type", "ind_7_no_publication"]
corr_37_spearman = spearman.loc["ind_3_procedure_type", "ind_7_no_publication"]
print(f"Ind 3/7 Pearson: {corr_37_pearson:.3f}")
print(f"Ind 3/7 Spearman: {corr_37_spearman:.3f}")

# Zelle 5: Kreuztabelle TOP_TYPE vs Ind 7
# Lese Clean-Daten fuer TOP_TYPE
clean = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet")
merged = scores.merge(
    clean[["ID_NOTICE_CAN", "TOP_TYPE"]].drop_duplicates(subset=["ID_NOTICE_CAN"]),
    on="ID_NOTICE_CAN", how="left"
)
ct = pd.crosstab(merged["TOP_TYPE"], merged["ind_7_no_publication"])
print(ct)

# Zelle 6: Entscheidung
if corr_37_pearson > 0.8 or corr_37_spearman > 0.8:
    print("ERGEBNIS: Hohe Korrelation → Zusammenfuehren empfohlen")
else:
    print(f"ERGEBNIS: Korrelation moderat → Zusammenfuehrung pruefen")
print("Konzeptionell: NOC/AWP treiben BEIDE Indikatoren → Doppelzaehlung")
```

**Step 2: Notebook ausfuehren und Ergebnis pruefen**

Run: `jupyter nbconvert --to notebook --execute notebooks/04_ind_correlation.ipynb --output 04_ind_correlation.ipynb`

**Step 3: Commit**

```bash
git add notebooks/04_ind_correlation.ipynb
git commit -m "analysis: add indicator correlation analysis (Ind 3/7 overlap)"
```

---

## Task 2: Ind 3/7 zusammenfuehren — Tests

**Files:**
- Modify: `scripts/scoring/indicators.py`
- Modify: `tests/scoring/test_indicators.py`

**Step 1: Tests schreiben fuer neuen Indikator**

In `tests/scoring/test_indicators.py` hinzufuegen:

```python
from scripts.scoring.indicators import compute_procedure_transparency


class TestProcedureTransparency:
    """Kombinierter Indikator: max(Verfahrenstyp, Keine Bekanntmachung)."""

    def test_open_procedure_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.0

    def test_noc_takes_max(self):
        """NOC: Ind3=0.8, Ind7=1.0 → max=1.0."""
        df = pd.DataFrame({"TOP_TYPE": ["NOC"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 1.0

    def test_awp_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 1.0

    def test_nic_takes_procedure_score(self):
        """NIC: Ind3=0.5, Ind7=0.0 → max=0.5."""
        df = pd.DataFrame({"TOP_TYPE": ["NIC"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.5

    def test_restricted_takes_procedure_score(self):
        """RES: Ind3=0.3, Ind7=0.0 → max=0.3."""
        df = pd.DataFrame({"TOP_TYPE": ["RES"]})
        scores = compute_procedure_transparency(df)
        assert scores.iloc[0] == 0.3

    def test_null_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_procedure_transparency(df)
        assert pd.isna(scores.iloc[0])
```

**Step 2: Tests ausfuehren — muessen FEHLSCHLAGEN**

Run: `python -m pytest tests/scoring/test_indicators.py::TestProcedureTransparency -v`
Expected: FAIL mit `ImportError: cannot import name 'compute_procedure_transparency'`

---

## Task 3: Ind 3/7 zusammenfuehren — Implementation

**Files:**
- Modify: `scripts/scoring/indicators.py`

**Step 1: Neuen Indikator implementieren**

In `scripts/scoring/indicators.py` hinzufuegen (nach `compute_no_publication`):

```python
def compute_procedure_transparency(df: pd.DataFrame) -> pd.Series:
    """Kombinierter Indikator: Verfahrenstransparenz.

    Zusammenfuehrung von Ind 3 (Verfahrenstyp) und Ind 7 (Keine Bekanntmachung).
    Score = max(procedure_type_score, no_publication_score).
    Vermeidet Doppelzaehlung bei NOC/AWP.
    """
    proc_score = compute_procedure_type(df)
    pub_score = compute_no_publication(df)
    # max() ignoriert NaN korrekt: NaN vs 0.5 = 0.5
    combined = pd.concat([proc_score, pub_score], axis=1)
    return combined.max(axis=1)
```

**Step 2: Tests ausfuehren — muessen BESTEHEN**

Run: `python -m pytest tests/scoring/test_indicators.py::TestProcedureTransparency -v`
Expected: alle 6 Tests PASS

**Step 3: Bestehende Tests pruefen (Regression)**

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: alle bestehenden + neue Tests PASS

**Step 4: Commit**

```bash
git add scripts/scoring/indicators.py tests/scoring/test_indicators.py
git commit -m "feat: add procedure_transparency indicator (merges Ind 3+7)"
```

---

## Task 4: Scoring-Pipeline auf 7 Indikatoren umstellen

**Files:**
- Modify: `scripts/scoring/compute_scores.py`
- Modify: `tests/scoring/test_compute_scores.py`
- Create: `config/scoring_v1.1.yaml` (Kopie von v1, angepasst)

**Step 1: Tests anpassen fuer 7 Indikatoren**

In `tests/scoring/test_compute_scores.py` — neuer Test:

```python
class TestCompositeScore7Indicators:
    """Integritaets-Index mit 7 Indikatoren (v1.1)."""

    def test_seven_indicators_equal_weight(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.7],
            "ind_2_short_deadline": [0.3],
            "ind_3_procedure_transparency": [0.5],
            "ind_4_repeat_winner": [0.2],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == 1.0  # 7/7
        expected_mean = (0.7 + 0.3 + 0.5 + 0.2 + 0.1 + 0.0 + 0.0) / 7
        assert result.iloc[0]["integrity_index"] == pytest.approx(expected_mean, rel=1e-3)
```

**Step 2: Tests ausfuehren — FAIL erwartet**

Run: `python -m pytest tests/scoring/test_compute_scores.py::TestCompositeScore7Indicators -v`
Expected: FAIL (coverage rechnet mit 8 Spalten statt 7)

**Step 3: compute_scores.py anpassen**

In `scripts/scoring/compute_scores.py`:

1. Import von `compute_procedure_transparency` hinzufuegen
2. `INDICATOR_COLUMNS` aktualisieren (7 statt 8):

```python
INDICATOR_COLUMNS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_transparency",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_8_contract_amendments",
]
```

3. In `compute_all_indicators()`: Ind 3 + 7 ersetzen durch:

```python
result["ind_3_procedure_transparency"] = compute_procedure_transparency(df).values
# Ind 7 entfaellt (in Ind 3 integriert)
```

**Step 4: Config erstellen**

Erstelle `config/scoring_v1.1.yaml` als Kopie von `scoring_v1.yaml` mit:
- `version: "1.1.0"`
- `procedure_switch` und `no_publication` ersetzen durch `procedure_transparency`
- Gewichte: 7x ~0.143 (= 1/7)
- Neue Felder: `entity_resolution_threshold: 85`, `temporal_window_months: 12`

**Step 5: config_loader.py anpassen**

In `scripts/scoring/config_loader.py`:
- `CONFIG_PATH` auf `scoring_v1.1.yaml` aendern

**Step 6: Tests ausfuehren — alle PASS**

Run: `python -m pytest tests/scoring/ -v`
Expected: alle Tests PASS (alte Tests fuer Ind 3 und Ind 7 bleiben als Regressionstests, da die Funktionen weiterhin existieren)

**Step 7: Commit**

```bash
git add scripts/scoring/compute_scores.py scripts/scoring/config_loader.py
git add tests/scoring/test_compute_scores.py config/scoring_v1.1.yaml
git commit -m "feat: merge Ind 3+7 into procedure_transparency, update to v1.1"
```

---

## Task 5: Entity Resolution Integration — Tests

**Files:**
- Create: `scripts/scoring/resolve_entities.py`
- Create: `tests/scoring/test_resolve_entities.py`

**Step 1: Tests schreiben**

```python
"""Tests fuer Entity Resolution im Scoring-Kontext."""
import pandas as pd
from scripts.scoring.resolve_entities import resolve_scoring_entities


class TestResolveScoringEntities:
    """Entity Resolution fuer Scoring-Pipeline."""

    def test_adds_resolved_columns(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", "Stadt München"],
            "WIN_NAME": ["Siemens GmbH", "Siemens AG"],
        })
        result = resolve_scoring_entities(df)
        assert "CAE_NAME_RESOLVED" in result.columns
        assert "WIN_NAME_RESOLVED" in result.columns

    def test_original_columns_preserved(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin"],
            "WIN_NAME": ["Firma X"],
            "VALUE_EURO": [1e6],
        })
        result = resolve_scoring_entities(df)
        assert "CAE_NAME" in result.columns
        assert "WIN_NAME" in result.columns
        assert "VALUE_EURO" in result.columns

    def test_similar_names_get_same_canonical(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Berliner Wasserbetriebe", "Berliner Wasserbetriebe AöR"],
            "WIN_NAME": ["Firma X", "Firma X"],
        })
        result = resolve_scoring_entities(df, threshold=80)
        assert result.iloc[0]["CAE_NAME_RESOLVED"] == result.iloc[1]["CAE_NAME_RESOLVED"]

    def test_different_names_stay_different(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", "Siemens AG"],
            "WIN_NAME": ["Firma X", "Firma Y"],
        })
        result = resolve_scoring_entities(df, threshold=90)
        assert result.iloc[0]["CAE_NAME_RESOLVED"] != result.iloc[1]["CAE_NAME_RESOLVED"]

    def test_null_names_preserved(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", None],
            "WIN_NAME": [None, "Firma X"],
        })
        result = resolve_scoring_entities(df)
        assert pd.isna(result.iloc[1]["CAE_NAME_RESOLVED"])
        assert pd.isna(result.iloc[0]["WIN_NAME_RESOLVED"])
```

**Step 2: Tests ausfuehren — FAIL erwartet**

Run: `python -m pytest tests/scoring/test_resolve_entities.py -v`
Expected: FAIL mit `ModuleNotFoundError`

---

## Task 6: Entity Resolution Integration — Implementation

**Files:**
- Create: `scripts/scoring/resolve_entities.py`
- Modify: `scripts/scoring/compute_scores.py`

**Step 1: Modul implementieren**

```python
"""Entity Resolution fuer Scoring-Pipeline.

Wrapper um scripts.utils.entity_resolution fuer den Scoring-Kontext.
Fuegt CAE_NAME_RESOLVED und WIN_NAME_RESOLVED hinzu.
"""
import pandas as pd

from scripts.utils.entity_resolution import cluster_names


def resolve_scoring_entities(
    df: pd.DataFrame,
    threshold: int = 85,
) -> pd.DataFrame:
    """Fuegt resolved-Spalten fuer CAE_NAME und WIN_NAME hinzu.

    Args:
        df: DataFrame mit CAE_NAME und WIN_NAME Spalten
        threshold: Fuzzy-Matching Schwellenwert (0-100)

    Returns:
        DataFrame mit zusaetzlichen CAE_NAME_RESOLVED und WIN_NAME_RESOLVED Spalten
    """
    result = df.copy()

    for col, resolved_col in [
        ("CAE_NAME", "CAE_NAME_RESOLVED"),
        ("WIN_NAME", "WIN_NAME_RESOLVED"),
    ]:
        if col not in df.columns:
            result[resolved_col] = pd.NA
            continue

        # Nur nicht-null Namen clustern
        mask = df[col].notna()
        names = df.loc[mask, col].tolist()

        if not names:
            result[resolved_col] = pd.NA
            continue

        cluster_result = cluster_names(names, threshold=threshold)

        # Mapping anwenden
        result[resolved_col] = pd.NA
        result.loc[mask, resolved_col] = df.loc[mask, col].map(
            cluster_result.name_to_cluster
        )

    return result
```

**Step 2: Tests ausfuehren — PASS erwartet**

Run: `python -m pytest tests/scoring/test_resolve_entities.py -v`
Expected: alle 5 Tests PASS

**Step 3: compute_scores.py anpassen — Entity Resolution vor Indikator-Berechnung**

In `scripts/scoring/compute_scores.py`:

1. Import hinzufuegen: `from scripts.scoring.resolve_entities import resolve_scoring_entities`
2. In `compute_all_indicators()`: Ind 4, 6, 8 auf resolved-Spalten umstellen
3. Im `__main__`-Block: `resolve_scoring_entities()` vor Aggregation aufrufen

Aenderung in `compute_all_indicators()`:

```python
# Ind 4: nutze resolved-Spalten wenn vorhanden
repeat_col_buyer = "CAE_NAME_RESOLVED" if "CAE_NAME_RESOLVED" in df.columns else "CAE_NAME"
repeat_col_winner = "WIN_NAME_RESOLVED" if "WIN_NAME_RESOLVED" in df.columns else "WIN_NAME"
df_for_repeat = df.rename(columns={repeat_col_buyer: "CAE_NAME", repeat_col_winner: "WIN_NAME"}) if repeat_col_buyer != "CAE_NAME" else df
result["ind_4_repeat_winner"] = compute_repeat_winner(df_for_repeat).values
```

Analog fuer Ind 6 (CAE_NAME) und Ind 8 (CAE_NAME in df_full).

**Step 4: Alle Scoring-Tests ausfuehren**

Run: `python -m pytest tests/scoring/ -v`
Expected: alle Tests PASS

**Step 5: Commit**

```bash
git add scripts/scoring/resolve_entities.py tests/scoring/test_resolve_entities.py
git add scripts/scoring/compute_scores.py
git commit -m "feat: integrate entity resolution into scoring pipeline (Ind 4/6/8)"
```

---

## Task 7: Temporal-Baseline — Tests

**Files:**
- Modify: `scripts/scoring/indicators.py`
- Modify: `tests/scoring/test_indicators.py`

**Step 1: Tests fuer Temporal-Kohorten-Hilfsfunktion**

In `tests/scoring/test_indicators.py` hinzufuegen:

```python
from scripts.scoring.indicators import assign_temporal_cohort


class TestTemporalCohort:
    """Zuordnung von 12-Monats-Kohorten."""

    def test_same_month_same_cohort(self):
        dates = pd.to_datetime(["2020-06-01", "2020-06-15"])
        cohorts = assign_temporal_cohort(dates)
        assert cohorts.iloc[0] == cohorts.iloc[1]

    def test_twelve_months_apart_different_cohort(self):
        dates = pd.to_datetime(["2020-01-01", "2021-02-01"])
        cohorts = assign_temporal_cohort(dates)
        assert cohorts.iloc[0] != cohorts.iloc[1]

    def test_covid_flag(self):
        dates = pd.to_datetime(["2019-12-01", "2020-06-01", "2022-01-01"])
        _, covid_flags = assign_temporal_cohort(dates, return_covid=True)
        assert not covid_flags.iloc[0]  # Pre-COVID
        assert covid_flags.iloc[1]  # COVID
        assert not covid_flags.iloc[2]  # Post-COVID

    def test_nat_returns_nan_cohort(self):
        dates = pd.to_datetime(["2020-06-01", pd.NaT])
        cohorts = assign_temporal_cohort(dates)
        assert pd.notna(cohorts.iloc[0])
        assert pd.isna(cohorts.iloc[1])
```

**Step 2: Tests fuer temporal-normalisierte Indikatoren**

```python
class TestSingleBidderTemporal:
    """Ind 1 mit Temporal-Baseline."""

    def test_temporal_normalization_changes_scores(self):
        """Scores sollten sich aendern wenn temporal normalisiert wird."""
        rng = np.random.default_rng(42)
        n = 200
        # 2020: viele Einzelbieter (COVID), 2022: wenige
        offers_2020 = rng.choice([1, 1, 1, 2, 3], size=n // 2)
        offers_2022 = rng.choice([1, 3, 5, 7, 10], size=n // 2)
        df = pd.DataFrame({
            "NUMBER_OFFERS": np.concatenate([offers_2020, offers_2022]),
            "CPV": [45210000] * n,
            "DT_DISPATCH": (
                ["01/06/20"] * (n // 2) + ["01/06/22"] * (n // 2)
            ),
        })
        scores_static = compute_single_bidder(df)
        scores_temporal = compute_single_bidder(df, use_temporal=True)
        # Scores sollten sich unterscheiden (temporal normalisierung)
        assert not np.allclose(
            scores_static.dropna().values,
            scores_temporal.dropna().values,
            rtol=0.01,
        )
```

**Step 3: Tests ausfuehren — FAIL erwartet**

Run: `python -m pytest tests/scoring/test_indicators.py::TestTemporalCohort -v`
Run: `python -m pytest tests/scoring/test_indicators.py::TestSingleBidderTemporal -v`
Expected: FAIL

---

## Task 8: Temporal-Baseline — Implementation

**Files:**
- Modify: `scripts/scoring/indicators.py`

**Step 1: Kohorten-Funktion implementieren**

In `scripts/scoring/indicators.py` hinzufuegen:

```python
COVID_START = pd.Timestamp("2020-03-01")
COVID_END = pd.Timestamp("2021-12-31")


def assign_temporal_cohort(
    dates: pd.Series,
    window_months: int = 12,
    return_covid: bool = False,
) -> pd.Series | tuple[pd.Series, pd.Series]:
    """Weist jedem Datum eine Zeitkohorte zu (YYYY-Halbjahr).

    Einfache Implementierung: Halbjahres-Kohorten (H1/H2) statt
    echtes Rolling-Window (performanter, ausreichend granular).

    Returns:
        cohorts: Series mit Kohorte (z.B. "2020-H1")
        covid_flags: (optional) Series mit bool
    """
    dates = pd.to_datetime(dates, errors="coerce")
    cohorts = dates.dt.year.astype(str) + "-H" + ((dates.dt.month > 6).astype(int) + 1).astype(str)
    cohorts = cohorts.where(dates.notna(), other=pd.NA)

    if return_covid:
        covid_flags = (dates >= COVID_START) & (dates <= COVID_END)
        covid_flags = covid_flags.where(dates.notna(), other=pd.NA)
        return cohorts, covid_flags
    return cohorts
```

**Step 2: Indikatoren 1, 2, 4, 5 um `use_temporal` erweitern**

Fuer jeden betroffenen Indikator: optionaler Parameter `use_temporal=False`.
Wenn `True`: Gruppierung um Temporal-Kohorte erweitern.
Fallback auf statische Gruppe wenn Kohorte < 10 Records.

Beispiel fuer `compute_single_bidder`:

```python
def compute_single_bidder(df: pd.DataFrame, use_temporal: bool = False) -> pd.Series:
    """Indikator 1: Einzelbieter mit CPV-Normalisierung (Z-Score).

    Wenn use_temporal=True: Normalisierung innerhalb CPV + Halbjahres-Kohorte.
    Fallback auf CPV-only wenn Kohorte < 10 Records.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["NUMBER_OFFERS"].notna()

    if mask.sum() == 0:
        return scores

    cpv_div = df["CPV"].astype(str).str[:5]

    if use_temporal and "DT_DISPATCH" in df.columns:
        dt = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
        cohort = assign_temporal_cohort(dt)
        group_key = cpv_div + "_" + cohort.fillna("UNK")
    else:
        group_key = cpv_div

    for key, group_idx in df[mask].groupby(group_key[mask]).groups.items():
        group_offers = df.loc[group_idx, "NUMBER_OFFERS"]
        if len(group_offers) < 5:
            # Zu kleine Gruppe: Fallback auf binaeren Score
            # Bei temporal: koennte auf CPV-only fallen, aber binaer ist sicherer
            scores.loc[group_idx] = (group_offers == 1).astype(float)
        else:
            ranks = group_offers.rank(pct=True, method="average")
            scores.loc[group_idx] = 1.0 - ranks

    return scores.clip(0.0, 1.0)
```

Analog fuer `compute_short_deadline`, `compute_repeat_winner`, `compute_price_anomaly`.

**Step 3: Tests ausfuehren — PASS erwartet**

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: alle Tests PASS (alte + neue)

**Step 4: compute_scores.py: use_temporal=True setzen**

In `compute_all_indicators()` die Aufrufe anpassen:

```python
result["ind_1_single_bidder"] = compute_single_bidder(df, use_temporal=True).values
result["ind_2_short_deadline"] = compute_short_deadline(df, use_temporal=True).values
result["ind_4_repeat_winner"] = compute_repeat_winner(df_for_repeat, use_temporal=True).values
result["ind_5_price_anomaly"] = compute_price_anomaly(df, use_temporal=True).values
```

COVID-Flag im Output:

```python
dt = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
_, covid = assign_temporal_cohort(dt, return_covid=True)
result["is_covid"] = covid.values
```

**Step 5: Alle Tests ausfuehren**

Run: `python -m pytest tests/ -v`
Expected: alle Tests PASS

**Step 6: Commit**

```bash
git add scripts/scoring/indicators.py scripts/scoring/compute_scores.py
git add tests/scoring/test_indicators.py
git commit -m "feat: add temporal baseline (12M cohorts) for Ind 1/2/4/5"
```

---

## Task 9: Config v1.1.0 finalisieren

**Files:**
- Modify: `config/scoring_v1.1.yaml`

**Step 1: Config pruefen und finalisieren**

Config muss enthalten:
- `version: "1.1.0"`
- 7 Indikatoren mit Gewicht 1/7 ≈ 0.143
- `entity_resolution_threshold: 85`
- `temporal_window: "half_year"` (Halbjahres-Kohorten)
- `covid_period: "2020-03 bis 2021-12"`
- Changelog-Eintrag

**Step 2: Config-Loader Test pruefen**

Run: `python -m pytest tests/scoring/test_config_loader.py -v`
Expected: PASS

**Step 3: Commit**

```bash
git add config/scoring_v1.1.yaml
git commit -m "chore: finalize scoring config v1.1.0"
```

---

## Task 10: Scoring-Neuberechnung + Validierung

**Files:**
- Modify: `notebooks/04_ind_correlation.ipynb` (Delta-Analyse hinzufuegen)
- Read: `data/processed/integrity_scores.parquet` (alt, umbenennen)

**Step 1: Alten Score sichern**

```bash
cp data/processed/integrity_scores.parquet data/processed/integrity_scores_v1.0.parquet
```

**Step 2: Scoring-Pipeline neu ausfuehren**

Run: `python scripts/scoring/compute_scores.py`

Expected Output:
- Scoring-Config: v1.1.0, 7 Indikatoren
- Neue `data/processed/integrity_scores.parquet`

**Step 3: Delta-Analyse im Notebook**

Zellen hinzufuegen die v1.0 vs v1.1 Scores vergleichen:
- Score-Differenzen Histogramm
- Korrelation v1.0 vs v1.1 (sollte >0.9 sein)
- Rangkorrelation (relative Reihenfolge stabil?)
- COVID-Kohorte: Scores im Vergleich zu Non-COVID

**Step 4: Sanity Checks**

- [ ] Mean Integrity Index aehnlich zu v1.0 (~0.2)
- [ ] Coverage >= 90%
- [ ] 100% reliable (>=50% Indikatoren)
- [ ] Score-Range 0-1
- [ ] OPE < NOC im Durchschnitt
- [ ] Korrelation v1.0/v1.1 > 0.9

**Step 5: Commit**

```bash
git add notebooks/04_ind_correlation.ipynb
git add data/processed/integrity_scores_v1.0.parquet
git commit -m "feat: recompute scores with v1.1 pipeline, add delta analysis"
```

---

## Task 11: Dokumentation + Abschluss-Commit

**Files:**
- Modify: `CLAUDE.md` (Projektstruktur + Status aktualisieren)
- Create: `docs/plans/2026-02-26-phase4a-handover.md`

**Step 1: CLAUDE.md aktualisieren**

- Scoring-Config Version: 1.1.0
- 7 statt 8 Indikatoren (procedure_transparency)
- Entity Resolution im Scoring aktiv
- Temporal-Baseline aktiv

**Step 2: Handover schreiben**

Was wurde gemacht, was sind die Ergebnisse, was kommt als Naechstes (Phase 4b Dashboard).

**Step 3: Alle Tests final**

Run: `python -m pytest tests/ -v`
Expected: alle Tests PASS

**Step 4: Commit**

```bash
git add CLAUDE.md docs/plans/
git commit -m "docs: complete Phase 4a scoring iteration"
```

---

## Zusammenfassung

| Task | Beschreibung | Dateien |
|------|-------------|---------|
| 1 | Korrelationsanalyse Notebook | notebooks/04_ind_correlation.ipynb |
| 2-3 | Ind 3/7 zusammenfuehren | indicators.py, test_indicators.py |
| 4 | Pipeline auf 7 Indikatoren | compute_scores.py, config v1.1 |
| 5-6 | Entity Resolution Integration | resolve_entities.py, compute_scores.py |
| 7-8 | Temporal-Baseline | indicators.py, compute_scores.py |
| 9 | Config finalisieren | scoring_v1.1.yaml |
| 10 | Neuberechnung + Validierung | Notebook, Parquet |
| 11 | Dokumentation | CLAUDE.md, Handover |

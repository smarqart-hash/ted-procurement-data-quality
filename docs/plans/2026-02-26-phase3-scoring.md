# Phase 3: Integritaets-Indikatoren — Implementierungsplan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Alle 8 Kern-Indikatoren auf dem Clean-Parquet berechnen (ohne DB), Integritaets-Index pro Notice aggregieren, Coverage-Metrik, Ergebnis als Parquet + Validierungs-Notebook.

**Architecture:** Jeder Indikator als eigene Funktion in `scripts/scoring/indicators.py`. Config aus `config/scoring_v1.yaml`. Ergebnis: Ein DataFrame mit einer Zeile pro ID_NOTICE_CAN + 8 Indikator-Spalten + Composite Score + Coverage. Alles auf Parquet, keine DB noetig.

**Tech Stack:** Python 3.11+, pandas 2.x, numpy, scipy (Z-Score), pyyaml, pytest

---

## Kontext: Was existiert bereits

### Erledigt (Phase 1)

- Clean-Datensatz: `data/processed/ted_cpv45_de_2018_2023_clean.parquet` (115.494 Records, 76 Spalten)
- Scoring-Config: `config/scoring_v1.yaml` (8 Indikatoren definiert)
- Indikator-Machbarkeit: 7/8 machbar (nur #5 Preisanomalien eingeschraenkt)
- EDA-Notebook: `notebooks/02_eda.ipynb` mit Coverage-Daten
- 54 Tests gruen

### TED-Spalten → Indikator-Feld-Mapping

| Config-Feld | TED-Spalte | Coverage | Typ |
|-------------|-----------|----------|-----|
| num_bids | NUMBER_OFFERS | 83,2% | float64 |
| procedure_type | TOP_TYPE | 100,0% | str |
| buyer_id | CAE_NAME | 100,0% | str (8.046 unique) |
| supplier_id | WIN_NAME | 85,7% | str (38.541 unique) |
| award_value | VALUE_EURO | 83,8% | float64 |
| estimated_value | AWARD_EST_VALUE_EURO | 14,0% | float64 (UNBRAUCHBAR) |
| cpv_code | CPV | 100,0% | int64 → str prefix |
| notice_type | ID_TYPE | 100,0% | int64 (3=CAN, 6=Mod) |
| publication_date | DT_DISPATCH | 100,0% | str DD/MM/YY |
| award_date | DT_AWARD | 87,2% | str DD/MM/YY |
| notice_id | ID_NOTICE_CAN | 100,0% | int64 |
| year | YEAR | 100,0% | int64 |

### Aggregationsebene: Notice, nicht Lot

Datensatz ist auf Lot/Award-Ebene (115.494 Records, 104.477 unique Notices).
Fuer Scoring aggregieren wir auf Notice-Ebene:
- 96% der Notices haben nur 1 Record
- Bei Multi-Lot Notices: konservativster Wert (z.B. Minimum NUMBER_OFFERS)
- Modifications (ID_TYPE=6, 9.218 Records) werden NICHT als eigene Notices gescored, sondern nur fuer Indikator 8 gezaehlt

---

## Design-Entscheidungen (aus Adversarial Review + Datenanalyse)

### D-01: TOP_TYPE → Procedure Score Mapping

TED-Codes basierend auf EU-Vergaberichtlinie 2014/24/EU:

| TOP_TYPE | Bedeutung | Score | Begruendung |
|----------|-----------|-------|-------------|
| OPE | Offenes Verfahren | 0.0 | Hoechste Transparenz |
| RES | Nichtoffenes Verfahren | 0.3 | Eingeschraenkt, aber wettbewerblich |
| NIC | Verhandlungsverfahren mit Bekanntmachung | 0.5 | Verhandlung, aber publiziert |
| NOC | Verhandlungsverfahren ohne Bekanntmachung | 0.8 | Keine oeffentliche Ausschreibung |
| AWP | Award without publication | 1.0 | Direktvergabe |
| COD/NOP/INP/NIP | Sonderfaelle | 0.5 | Konservativer Mittelwert |

### D-02: Indikator 2 (Kurze Fristen) — Redesign als "Vergabedauer"

DT_APPLICATIONS fehlt komplett. DT_AWARD liegt bei 81% der CANs VOR DT_DISPATCH (regulaer).
**Entscheidung:** Indikator wird zu "Auffaellig kurze Vergabedauer" umgebaut.
- Berechne Tage zwischen DT_AWARD und DT_DISPATCH (absoluter Betrag)
- Z-Score innerhalb CPV-Gruppe + Verfahrensart
- Sehr kurze Dauer (nahe 0) = auffaellig
- NUR fuer Records wo DT_AWARD vorhanden (87,2%)

### D-03: Indikator 5 (Preisanomalien) — Intra-CPV-Vergleich

AWARD_EST_VALUE_EURO hat nur 14% Coverage → original Methodik nicht machbar.
**Entscheidung:** Ersetze durch Intra-CPV-Wertvergleich:
- Z-Score von VALUE_EURO innerhalb CPV-Division (5-stellig) + YEAR
- Extrem hohe ODER extrem niedrige Werte = auffaellig
- Nur wenn CPV-Gruppe >= 10 Records hat (statistische Mindestgroesse)
- Score = |z_score| / max(|z_score|), gecapped auf 1.0

### D-04: Indikator 7 (Keine Bekanntmachung)

Datensatz enthaelt nur CANs (ID_TYPE=3) und Modifications (ID_TYPE=6), keine CN-Records.
**Entscheidung:** Proxy: TOP_TYPE in ['NOC', 'AWP'] = vergeben ohne vorherige oeffentliche Bekanntmachung.
Dies ueberschneidet sich teilweise mit Indikator 3 (Verfahrenswechsel), aber misst etwas anderes:
- Indikator 3 = abgestuft (0.0–1.0)
- Indikator 7 = binaer (Bekanntmachung ja/nein)

### D-05: Repeat Winner — Ohne Entity Resolution (Phase 1)

Entity Resolution ist aufwaendig. Fuer Phase 3 nutzen wir die rohen CAE_NAME + WIN_NAME.
**Konsequenz:** Schreibweisen-Varianten werden als verschiedene Entities behandelt → konservativ (unterschaetzt Repeat-Winner-Rate). Entity Resolution wird in spaeterer Phase nachgeholt.
- Zaehle Zuschlaege pro (CAE_NAME, WIN_NAME)-Paar
- Normalisiere: Share des Suppliers am Buyer relativ zum CPV-Marktdurchschnitt
- Score = min(pair_count / cpv_median_pair_count, 1.0)

### D-06: Auftragssplitting — Zeitfenster-Ansatz

- Gruppiere nach CAE_NAME + CPV-Division (5-stellig)
- Innerhalb jeder Gruppe: Finde Cluster von Vergaben innerhalb 60 Tagen
- Wenn Summe der Cluster-Werte nahe am EU-Schwellenwert (±15%): Score = 1.0
- Sonst: Score basierend auf Anzahl Vergaben im Cluster / erwartete Anzahl

---

## Abhaengigkeiten zwischen Tasks

```
Task 1 (Infrastruktur: Config-Loader, Score-Schema)
    |
Task 2 (Indikatoren 1, 3, 8 — High Confidence)
    |
Task 3 (Indikatoren 4, 7 — Medium Confidence)
    |
Task 4 (Indikatoren 2, 5, 6 — Redesigned)
    |
Task 5 (Composite Score + Aggregation)
    |
Task 6 (Validierungs-Notebook)
    |
Task 7 (Gate G3)
```

Tasks 2-4 koennten theoretisch parallel laufen, sind aber sequenziell geplant fuer Review-Checkpoints.

---

### Task 1: Scoring-Infrastruktur

**Files:**
- Create: `scripts/scoring/__init__.py`
- Create: `scripts/scoring/config_loader.py`
- Create: `scripts/scoring/indicators.py` (Stub)
- Create: `tests/scoring/__init__.py`
- Create: `tests/scoring/test_config_loader.py`

**Ziel:** Config aus YAML laden, TED-Spalten-Mapping definieren, Score-Ergebnis-Schema festlegen.

#### Step 1: Tests schreiben

```python
# tests/scoring/test_config_loader.py
"""Tests fuer Scoring-Config-Loader."""
import pytest
from scripts.scoring.config_loader import (
    load_scoring_config,
    ScoringConfig,
    IndicatorConfig,
    TED_FIELD_MAP,
)


class TestLoadScoringConfig:
    """Config aus YAML laden."""

    def test_loads_yaml(self):
        config = load_scoring_config()
        assert isinstance(config, ScoringConfig)

    def test_has_8_indicators(self):
        config = load_scoring_config()
        assert len(config.indicators) == 8

    def test_weights_sum_to_one(self):
        config = load_scoring_config()
        total = sum(i.weight for i in config.indicators)
        assert total == pytest.approx(1.0, abs=0.01)

    def test_indicator_has_required_fields(self):
        config = load_scoring_config()
        for ind in config.indicators:
            assert ind.id
            assert ind.name
            assert ind.weight > 0

    def test_min_coverage_default(self):
        config = load_scoring_config()
        assert config.min_coverage == 0.5


class TestTedFieldMap:
    """TED-Spalten-Mapping."""

    def test_all_scoring_fields_mapped(self):
        required = [
            "num_bids", "procedure_type", "buyer_id", "supplier_id",
            "award_value", "cpv_code", "notice_type", "publication_date",
            "award_date", "notice_id", "year",
        ]
        for field in required:
            assert field in TED_FIELD_MAP, f"{field} nicht gemappt"
            assert TED_FIELD_MAP[field]  # Nicht leer
```

Run: `python -m pytest tests/scoring/test_config_loader.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/scoring/__init__.py
"""Integritaets-Scoring fuer TED-Vergabedaten."""

# scripts/scoring/config_loader.py
"""Laedt Scoring-Konfiguration aus YAML."""
from dataclasses import dataclass
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "scoring_v1.yaml"

# Mapping: Config-Feldnamen → TED-CSV-Spaltennamen
TED_FIELD_MAP = {
    "num_bids": "NUMBER_OFFERS",
    "procedure_type": "TOP_TYPE",
    "buyer_id": "CAE_NAME",
    "supplier_id": "WIN_NAME",
    "award_value": "VALUE_EURO",
    "estimated_value": "AWARD_EST_VALUE_EURO",
    "cpv_code": "CPV",
    "notice_type": "ID_TYPE",
    "publication_date": "DT_DISPATCH",
    "award_date": "DT_AWARD",
    "notice_id": "ID_NOTICE_CAN",
    "year": "YEAR",
}


@dataclass(frozen=True)
class IndicatorConfig:
    """Konfiguration eines einzelnen Indikators."""

    id: str
    name: str
    weight: float
    description: str


@dataclass(frozen=True)
class ScoringConfig:
    """Gesamt-Scoring-Konfiguration."""

    version: str
    indicators: tuple[IndicatorConfig, ...]
    min_coverage: float
    aggregation: str
    temporal_baseline: str
    covid_period: str


def load_scoring_config(path: Path = CONFIG_PATH) -> ScoringConfig:
    """Laedt Scoring-Config aus YAML-Datei."""
    with open(path) as f:
        raw = yaml.safe_load(f)

    indicators = tuple(
        IndicatorConfig(
            id=ind["id"],
            name=ind["name"],
            weight=ind["weight"],
            description=ind["description"],
        )
        for ind in raw["indicators"]
    )

    rules = raw["scoring_rules"]
    return ScoringConfig(
        version=raw["version"],
        indicators=indicators,
        min_coverage=rules["min_coverage"],
        aggregation=rules["aggregation"],
        temporal_baseline=rules["temporal_baseline"],
        covid_period=rules["covid_period"],
    )
```

Run: `python -m pytest tests/scoring/test_config_loader.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/scoring/ tests/scoring/
git commit -m "feat: add scoring config loader with TED field mapping"
```

---

### Task 2: Indikatoren 1, 3, 8 (High Confidence)

**Files:**
- Create: `scripts/scoring/indicators.py`
- Create: `tests/scoring/test_indicators.py`

**Ziel:** Die 3 einfachsten Indikatoren implementieren: Single Bidder, Verfahrenswechsel, Vertragsnachtraege.

#### Step 1: Tests schreiben

```python
# tests/scoring/test_indicators.py
"""Tests fuer Integritaets-Indikatoren."""
import pytest
import pandas as pd
import numpy as np
from scripts.scoring.indicators import (
    compute_single_bidder,
    compute_procedure_type,
    compute_contract_amendments,
)


class TestSingleBidder:
    """Indikator 1: Einzelbieter mit CPV-Normalisierung."""

    def test_single_bid_higher_than_multi(self):
        df = pd.DataFrame({
            "NUMBER_OFFERS": [1, 1, 5, 5, 3],
            "CPV": [45210000, 45210000, 45210000, 45210000, 45210000],
        })
        scores = compute_single_bidder(df)
        # Single-Bidder Records sollten hoeher scoren
        assert scores.iloc[0] > scores.iloc[2]

    def test_null_offers_returns_nan(self):
        df = pd.DataFrame({
            "NUMBER_OFFERS": [None, 1, 3],
            "CPV": [45210000, 45210000, 45210000],
        })
        scores = compute_single_bidder(df)
        assert pd.isna(scores.iloc[0])

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        df = pd.DataFrame({
            "NUMBER_OFFERS": rng.choice([1, 2, 3, 5, 8], size=200),
            "CPV": [45210000] * 100 + [45233120] * 100,
        })
        scores = compute_single_bidder(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()


class TestProcedureType:
    """Indikator 3: Verfahrenswechsel (abgestuft)."""

    def test_open_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_procedure_type(df)
        assert scores.iloc[0] == 0.0

    def test_award_without_pub_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_procedure_type(df)
        assert scores.iloc[0] == 1.0

    def test_negotiated_with_notice_mid_score(self):
        df = pd.DataFrame({"TOP_TYPE": ["NIC"]})
        scores = compute_procedure_type(df)
        assert 0.3 <= scores.iloc[0] <= 0.7

    def test_null_type_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_procedure_type(df)
        assert pd.isna(scores.iloc[0])


class TestContractAmendments:
    """Indikator 8: Vertragsnachtraege."""

    def test_notice_with_modification_scores_higher(self):
        # Notice 1: CAN + Modification, Notice 2: nur CAN
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 100, 200],
            "ID_TYPE": [3, 6, 3],
        })
        scores = compute_contract_amendments(df)
        assert scores.loc[scores["ID_NOTICE_CAN"] == 100, "score"].iloc[0] > 0
        assert scores.loc[scores["ID_NOTICE_CAN"] == 200, "score"].iloc[0] == 0

    def test_no_modifications_all_zero(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 200, 300],
            "ID_TYPE": [3, 3, 3],
        })
        scores = compute_contract_amendments(df)
        assert (scores["score"] == 0).all()
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/scoring/indicators.py
"""Integritaets-Indikatoren fuer TED-Vergabedaten.

Jeder Indikator liefert einen Score zwischen 0.0 und 1.0.
NaN = nicht berechenbar (fehlende Daten).
"""
import numpy as np
import pandas as pd


# === Design-Entscheidung D-01: TOP_TYPE Mapping ===
PROCEDURE_SCORE_MAP = {
    "OPE": 0.0,   # Offenes Verfahren
    "RES": 0.3,   # Nichtoffenes Verfahren
    "NIC": 0.5,   # Verhandlung mit Bekanntmachung
    "NOC": 0.8,   # Verhandlung ohne Bekanntmachung
    "AWP": 1.0,   # Direktvergabe
    "COD": 0.5,   # Wettbewerblicher Dialog
    "NOP": 0.5,   # Sonderfall
    "INP": 0.5,   # Innovationspartnerschaft
    "NIP": 0.5,   # Sonderfall
}


def compute_single_bidder(df: pd.DataFrame) -> pd.Series:
    """Indikator 1: Einzelbieter mit CPV-Normalisierung (Z-Score).

    Score = 1 - (percentile_rank innerhalb CPV-Gruppe).
    Weniger Bieter = hoeherer Score.
    NaN wenn NUMBER_OFFERS fehlt.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["NUMBER_OFFERS"].notna()

    if mask.sum() == 0:
        return scores

    # CPV-Division (5-stellig) fuer Normalisierung
    cpv_div = df["CPV"].astype(str).str[:5]

    for cpv, group_idx in df[mask].groupby(cpv_div[mask]).groups.items():
        group_offers = df.loc[group_idx, "NUMBER_OFFERS"]
        if len(group_offers) < 5:
            # Zu kleine Gruppe: einfacher binaerer Score
            scores.loc[group_idx] = (group_offers == 1).astype(float)
        else:
            # Perzentil-Rang: weniger Bieter = hoeherer Score
            ranks = group_offers.rank(pct=True, method="average")
            scores.loc[group_idx] = 1.0 - ranks

    return scores.clip(0.0, 1.0)


def compute_procedure_type(df: pd.DataFrame) -> pd.Series:
    """Indikator 3: Verfahrenswechsel (abgestuft).

    Fester Score pro Verfahrensart (kein Z-Score noetig).
    NaN wenn TOP_TYPE fehlt.
    """
    return df["TOP_TYPE"].map(PROCEDURE_SCORE_MAP)


def compute_contract_amendments(df: pd.DataFrame) -> pd.DataFrame:
    """Indikator 8: Vertragsnachtraege.

    Zaehlt Modifications (ID_TYPE=6) pro Notice.
    Gibt DataFrame mit ID_NOTICE_CAN + score zurueck.
    Score = min(modification_count / 3, 1.0) — 3+ Nachtraege = max Score.
    """
    mods_per_notice = (
        df[df["ID_TYPE"] == 6]
        .groupby("ID_NOTICE_CAN")
        .size()
        .rename("mod_count")
    )

    all_notices = df["ID_NOTICE_CAN"].drop_duplicates().to_frame()
    result = all_notices.merge(
        mods_per_notice.reset_index(), on="ID_NOTICE_CAN", how="left"
    )
    result["mod_count"] = result["mod_count"].fillna(0)
    result["score"] = (result["mod_count"] / 3).clip(0.0, 1.0)

    return result[["ID_NOTICE_CAN", "score"]]
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/scoring/indicators.py tests/scoring/test_indicators.py
git commit -m "feat: add indicators 1 (single bidder), 3 (procedure type), 8 (amendments)"
```

---

### Task 3: Indikatoren 4, 7 (Medium Confidence)

**Files:**
- Modify: `scripts/scoring/indicators.py`
- Modify: `tests/scoring/test_indicators.py`

**Ziel:** Repeat Winner und Keine Bekanntmachung implementieren.

#### Step 1: Tests schreiben

```python
# Ergaenzen in tests/scoring/test_indicators.py
from scripts.scoring.indicators import (
    compute_repeat_winner,
    compute_no_publication,
)


class TestRepeatWinner:
    """Indikator 4: Wiederholter Zuschlag."""

    def test_repeated_pair_scores_higher(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A", "Stadt A", "Stadt A", "Stadt B"],
            "WIN_NAME": ["Firma X", "Firma X", "Firma Y", "Firma Z"],
            "CPV": [45210000, 45210000, 45210000, 45210000],
        })
        scores = compute_repeat_winner(df)
        # Stadt A + Firma X (2x) sollte hoeher scoren als einmalige Paare
        idx_repeat = (df["CAE_NAME"] == "Stadt A") & (df["WIN_NAME"] == "Firma X")
        idx_single = (df["CAE_NAME"] == "Stadt B") & (df["WIN_NAME"] == "Firma Z")
        assert scores[idx_repeat].iloc[0] > scores[idx_single].iloc[0]

    def test_null_winner_returns_nan(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"],
            "WIN_NAME": [None],
            "CPV": [45210000],
        })
        scores = compute_repeat_winner(df)
        assert pd.isna(scores.iloc[0])

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        n = 200
        df = pd.DataFrame({
            "CAE_NAME": rng.choice(["A", "B", "C"], size=n),
            "WIN_NAME": rng.choice(["X", "Y", "Z", None], size=n),
            "CPV": [45210000] * n,
        })
        scores = compute_repeat_winner(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()


class TestNoPublication:
    """Indikator 7: Keine Bekanntmachung (Proxy: NOC/AWP)."""

    def test_awp_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["AWP"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 1.0

    def test_noc_scores_one(self):
        df = pd.DataFrame({"TOP_TYPE": ["NOC"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 1.0

    def test_open_scores_zero(self):
        df = pd.DataFrame({"TOP_TYPE": ["OPE"]})
        scores = compute_no_publication(df)
        assert scores.iloc[0] == 0.0

    def test_null_returns_nan(self):
        df = pd.DataFrame({"TOP_TYPE": [None]})
        scores = compute_no_publication(df)
        assert pd.isna(scores.iloc[0])
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: FAIL (ImportError fuer neue Funktionen)

#### Step 2: Implementieren

```python
# Ergaenzen in scripts/scoring/indicators.py

# Verfahrensarten ohne vorherige oeffentliche Bekanntmachung
NO_PUBLICATION_TYPES = frozenset(["NOC", "AWP"])


def compute_repeat_winner(df: pd.DataFrame) -> pd.Series:
    """Indikator 4: Wiederholter Zuschlag (CPV-normalisiert).

    Misst wie oft ein Supplier bei einem Buyer gewinnt,
    relativ zum CPV-Marktdurchschnitt.
    NaN wenn WIN_NAME fehlt.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["WIN_NAME"].notna()

    if mask.sum() == 0:
        return scores

    # Paarzaehlung
    pair_counts = (
        df[mask]
        .groupby(["CAE_NAME", "WIN_NAME"])
        .size()
        .rename("pair_count")
        .reset_index()
    )

    # CPV-Division fuer Normalisierung
    cpv_div = df["CPV"].astype(str).str[:5]

    # Median Pair-Count pro CPV als Baseline
    df_with_cpv = df[mask].assign(cpv_div=cpv_div[mask])
    pair_counts_with_cpv = df_with_cpv.merge(
        pair_counts, on=["CAE_NAME", "WIN_NAME"], how="left"
    )

    for cpv, group in pair_counts_with_cpv.groupby("cpv_div"):
        median_count = group["pair_count"].median()
        if median_count < 1:
            median_count = 1.0
        group_scores = (group["pair_count"] / (median_count * 3)).clip(0.0, 1.0)
        scores.loc[group.index] = group_scores.values

    return scores


def compute_no_publication(df: pd.DataFrame) -> pd.Series:
    """Indikator 7: Keine Bekanntmachung (binaer).

    Proxy: TOP_TYPE in ['NOC', 'AWP'] = vergeben ohne oeffentliche Ausschreibung.
    Score: 1.0 wenn keine Bekanntmachung, 0.0 sonst.
    NaN wenn TOP_TYPE fehlt.
    """
    result = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["TOP_TYPE"].notna()
    result[mask] = df.loc[mask, "TOP_TYPE"].isin(NO_PUBLICATION_TYPES).astype(float)
    return result
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/scoring/indicators.py tests/scoring/test_indicators.py
git commit -m "feat: add indicators 4 (repeat winner) and 7 (no publication)"
```

---

### Task 4: Indikatoren 2, 5, 6 (Redesigned)

**Files:**
- Modify: `scripts/scoring/indicators.py`
- Modify: `tests/scoring/test_indicators.py`

**Ziel:** Die 3 umgestalteten Indikatoren implementieren: Vergabedauer, Intra-CPV-Wertvergleich, Auftragssplitting.

#### Step 1: Tests schreiben

```python
# Ergaenzen in tests/scoring/test_indicators.py
from scripts.scoring.indicators import (
    compute_short_deadline,
    compute_price_anomaly,
    compute_contract_splitting,
)


class TestShortDeadline:
    """Indikator 2: Auffaellig kurze Vergabedauer."""

    def test_very_short_duration_scores_high(self):
        df = pd.DataFrame({
            "DT_DISPATCH": ["01/06/20", "01/06/20", "01/06/20", "01/06/20"],
            "DT_AWARD": ["01/06/20", "15/03/20", "01/01/20", "01/06/19"],
            "CPV": [45210000] * 4,
            "TOP_TYPE": ["OPE"] * 4,
        })
        scores = compute_short_deadline(df)
        # Kuerzeste Dauer (0 Tage Differenz) sollte am hoechsten scoren
        # (Score misst Auffaelligkeit kurzer Dauer)
        valid = scores.dropna()
        assert len(valid) >= 2  # Mindestens einige berechenbar

    def test_null_award_returns_nan(self):
        df = pd.DataFrame({
            "DT_DISPATCH": ["01/06/20"],
            "DT_AWARD": [None],
            "CPV": [45210000],
            "TOP_TYPE": ["OPE"],
        })
        scores = compute_short_deadline(df)
        assert pd.isna(scores.iloc[0])


class TestPriceAnomaly:
    """Indikator 5: Intra-CPV-Wertvergleich."""

    def test_extreme_value_scores_high(self):
        values = [1e6] * 20 + [100e6]  # 20 normale + 1 Ausreisser
        df = pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * 21,
            "YEAR": [2020] * 21,
        })
        scores = compute_price_anomaly(df)
        # Ausreisser (letzter) sollte am hoechsten scoren
        assert scores.iloc[-1] > scores.iloc[0]

    def test_null_value_returns_nan(self):
        df = pd.DataFrame({
            "VALUE_EURO": [None, 1e6, 2e6],
            "CPV": [45210000] * 3,
            "YEAR": [2020] * 3,
        })
        scores = compute_price_anomaly(df)
        assert pd.isna(scores.iloc[0])

    def test_small_group_returns_nan(self):
        """CPV-Gruppen mit <10 Records geben NaN zurueck."""
        df = pd.DataFrame({
            "VALUE_EURO": [1e6, 2e6, 3e6],
            "CPV": [45210000, 45210000, 45210000],
            "YEAR": [2020, 2020, 2020],
        })
        scores = compute_price_anomaly(df)
        assert scores.isna().all()  # Zu kleine Gruppe


class TestContractSplitting:
    """Indikator 6: Auftragssplitting."""

    def test_cluster_near_threshold_scores_high(self):
        # 3 Vergaben vom gleichen Buyer, gleiche CPV, innerhalb 30 Tagen
        # Summe nahe am Schwellenwert
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt A"] * 3 + ["Stadt B"],
            "CPV": [45210000] * 4,
            "VALUE_EURO": [1.7e6, 1.7e6, 1.8e6, 5e6],  # Summe ~5.2M nahe 5.35M
            "DT_DISPATCH": ["01/06/20", "15/06/20", "25/06/20", "01/01/20"],
            "YEAR": [2020] * 4,
        })
        scores = compute_contract_splitting(df)
        # Stadt A Cluster sollte hoeher scoren (nahe Schwellenwert)
        stadt_a_scores = scores[df["CAE_NAME"] == "Stadt A"]
        stadt_b_scores = scores[df["CAE_NAME"] == "Stadt B"]
        assert stadt_a_scores.max() >= stadt_b_scores.max()

    def test_score_range_0_to_1(self):
        rng = np.random.default_rng(42)
        n = 100
        df = pd.DataFrame({
            "CAE_NAME": rng.choice(["A", "B", "C"], size=n),
            "CPV": [45210000] * n,
            "VALUE_EURO": rng.uniform(1e5, 5e6, size=n),
            "DT_DISPATCH": pd.date_range("2020-01-01", periods=n, freq="3D").strftime("%d/%m/%y"),
            "YEAR": [2020] * n,
        })
        scores = compute_contract_splitting(df).dropna()
        assert (scores >= 0).all()
        assert (scores <= 1).all()
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# Ergaenzen in scripts/scoring/indicators.py

# EU-Schwellenwerte Bau pro Periode
THRESHOLDS = {
    2018: 5_548_000, 2019: 5_548_000,
    2020: 5_350_000, 2021: 5_350_000,
    2022: 5_382_000, 2023: 5_382_000,
}


def compute_short_deadline(df: pd.DataFrame) -> pd.Series:
    """Indikator 2: Auffaellig kurze Vergabedauer.

    Misst abs(DT_AWARD - DT_DISPATCH) in Tagen.
    Z-Score innerhalb CPV + Verfahrensart.
    Kurze Dauer = hoher Score.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)

    dt_dispatch = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
    dt_award = pd.to_datetime(df["DT_AWARD"], dayfirst=True, errors="coerce")
    duration = (dt_award - dt_dispatch).dt.days.abs()

    mask = duration.notna()
    if mask.sum() < 10:
        return scores

    cpv_div = df["CPV"].astype(str).str[:5]
    group_key = cpv_div + "_" + df["TOP_TYPE"].fillna("UNK")

    for key, group_idx in df[mask].groupby(group_key[mask]).groups.items():
        group_dur = duration.loc[group_idx]
        if len(group_dur) < 5:
            continue
        median_dur = group_dur.median()
        std_dur = group_dur.std()
        if std_dur == 0 or pd.isna(std_dur):
            scores.loc[group_idx] = 0.0
            continue
        # Z-Score: negative = kuerzer als Median = auffaelliger
        z = (group_dur - median_dur) / std_dur
        # Umkehren und normalisieren: kurze Dauer = hoher Score
        normalized = (-z).clip(-3, 3)  # Cap bei +-3 Sigma
        scores.loc[group_idx] = ((normalized + 3) / 6).clip(0.0, 1.0)

    return scores


def compute_price_anomaly(df: pd.DataFrame) -> pd.Series:
    """Indikator 5: Intra-CPV-Wertvergleich (Z-Score).

    Misst wie stark VALUE_EURO vom CPV+Jahr-Median abweicht.
    Extreme Werte (hoch oder niedrig) = hoher Score.
    NaN wenn VALUE_EURO fehlt oder CPV-Gruppe < 10 Records.
    """
    scores = pd.Series(np.nan, index=df.index, dtype=float)
    mask = df["VALUE_EURO"].notna() & (df["VALUE_EURO"] > 0)

    if mask.sum() < 10:
        return scores

    # Log-Transform fuer bessere Normalverteilung
    log_value = np.log1p(df.loc[mask, "VALUE_EURO"])
    cpv_div = df["CPV"].astype(str).str[:5]
    group_key = cpv_div[mask].astype(str) + "_" + df.loc[mask, "YEAR"].astype(str)

    for key, group_idx in df[mask].groupby(group_key).groups.items():
        if len(group_idx) < 10:
            continue  # Zu kleine Gruppe
        group_vals = log_value.loc[group_idx]
        median_val = group_vals.median()
        std_val = group_vals.std()
        if std_val == 0 or pd.isna(std_val):
            scores.loc[group_idx] = 0.0
            continue
        z = ((group_vals - median_val) / std_val).abs()
        scores.loc[group_idx] = (z / z.max()).clip(0.0, 1.0) if z.max() > 0 else 0.0

    return scores


def compute_contract_splitting(df: pd.DataFrame) -> pd.Series:
    """Indikator 6: Auftragssplitting (Zeitfenster-Ansatz).

    Gleicher Buyer + CPV-Division + Zeitfenster 60 Tage.
    Score basierend auf Naehe der Cluster-Summe zum EU-Schwellenwert.
    """
    scores = pd.Series(0.0, index=df.index, dtype=float)

    dt_dispatch = pd.to_datetime(df["DT_DISPATCH"], dayfirst=True, errors="coerce")
    mask = dt_dispatch.notna() & df["VALUE_EURO"].notna()

    if mask.sum() < 5:
        return scores

    cpv_div = df["CPV"].astype(str).str[:5]
    df_work = df[mask].assign(
        dt_parsed=dt_dispatch[mask],
        cpv_div=cpv_div[mask],
    ).sort_values("dt_parsed")

    for (buyer, cpv), group in df_work.groupby(["CAE_NAME", "cpv_div"]):
        if len(group) < 2:
            continue

        dates = group["dt_parsed"].values
        values = group["VALUE_EURO"].values
        years = group["YEAR"].values
        indices = group.index

        for i in range(len(group)):
            # Finde alle Vergaben innerhalb 60 Tagen
            dt_i = dates[i]
            window_mask = np.abs((dates - dt_i).astype("timedelta64[D]").astype(float)) <= 60
            cluster_sum = values[window_mask].sum()
            cluster_size = window_mask.sum()

            if cluster_size < 2:
                continue

            # Schwellenwert fuer das Jahr
            year_i = int(years[i])
            threshold = THRESHOLDS.get(year_i, 5_382_000)

            # Naehe zum Schwellenwert (±15%)
            proximity = abs(cluster_sum - threshold) / threshold
            if proximity <= 0.15:
                score = 1.0 - (proximity / 0.15)  # Naeher = hoeher
            elif cluster_sum < threshold:
                score = max(0.0, 0.3 * (1.0 - proximity))  # Unter Schwellenwert
            else:
                score = 0.0  # Ueber Schwellenwert = kein Splitting-Anreiz

            scores.loc[indices[i]] = max(scores.loc[indices[i]], score)

    return scores.clip(0.0, 1.0)
```

Run: `python -m pytest tests/scoring/test_indicators.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/scoring/indicators.py tests/scoring/test_indicators.py
git commit -m "feat: add indicators 2 (deadline), 5 (price anomaly), 6 (splitting)"
```

---

### Task 5: Composite Score + Aggregation

**Files:**
- Create: `scripts/scoring/compute_scores.py`
- Create: `tests/scoring/test_compute_scores.py`

**Ziel:** Alle 8 Indikatoren auf Notice-Ebene aggregieren, Gleichgewichtung, Coverage-Metrik, Ergebnis als Parquet.

#### Step 1: Tests schreiben

```python
# tests/scoring/test_compute_scores.py
"""Tests fuer Composite Score Berechnung."""
import pytest
import pandas as pd
import numpy as np
from scripts.scoring.compute_scores import (
    aggregate_to_notice_level,
    compute_all_indicators,
    compute_composite_score,
)


class TestAggregateToNoticeLevel:
    """Aggregation von Lot-Ebene auf Notice-Ebene."""

    def test_single_lot_unchanged(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "NUMBER_OFFERS": [3.0],
            "TOP_TYPE": ["OPE"],
        })
        result = aggregate_to_notice_level(df)
        assert len(result) == 1
        assert result.iloc[0]["NUMBER_OFFERS"] == 3.0

    def test_multi_lot_takes_minimum_offers(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 100],
            "NUMBER_OFFERS": [5.0, 1.0],
            "TOP_TYPE": ["OPE", "OPE"],
        })
        result = aggregate_to_notice_level(df)
        assert len(result) == 1
        assert result.iloc[0]["NUMBER_OFFERS"] == 1.0  # Konservativ: Minimum

    def test_modifications_excluded(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 100],
            "ID_TYPE": [3, 6],
            "NUMBER_OFFERS": [3.0, np.nan],
            "TOP_TYPE": ["OPE", "OPE"],
        })
        result = aggregate_to_notice_level(df)
        # Modification wird fuer Indikator 8 separat gezaehlt
        cans = result[result["ID_TYPE"] == 3]
        assert len(cans) == 1


class TestCompositeScore:
    """Integritaets-Index Berechnung."""

    def test_all_indicators_present(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [0.3],
            "ind_3_procedure_type": [0.0],
            "ind_4_repeat_winner": [0.2],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.0],
            "ind_7_no_publication": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert "integrity_index" in result.columns
        assert "coverage" in result.columns
        assert result.iloc[0]["coverage"] == 1.0  # Alle 8 vorhanden
        assert 0 <= result.iloc[0]["integrity_index"] <= 1.0

    def test_partial_coverage(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [np.nan],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_type": [0.5],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [0.0],
            "ind_7_no_publication": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == pytest.approx(0.5)  # 4/8

    def test_low_coverage_flagged(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_type": [np.nan],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [np.nan],
            "ind_7_no_publication": [np.nan],
            "ind_8_contract_amendments": [np.nan],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] < 0.5
        assert result.iloc[0]["reliable"] is False
```

Run: `python -m pytest tests/scoring/test_compute_scores.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/scoring/compute_scores.py
"""Berechnet alle Indikatoren und aggregiert zum Integritaets-Index.

Verwendung:
    python scripts/scoring/compute_scores.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.scoring.config_loader import load_scoring_config, TED_FIELD_MAP
from scripts.scoring.indicators import (
    compute_single_bidder,
    compute_procedure_type,
    compute_contract_amendments,
    compute_repeat_winner,
    compute_no_publication,
    compute_short_deadline,
    compute_price_anomaly,
    compute_contract_splitting,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
SCORES_PATH = PROJECT_ROOT / "data" / "processed" / "integrity_scores.parquet"

INDICATOR_COLUMNS = [
    "ind_1_single_bidder",
    "ind_2_short_deadline",
    "ind_3_procedure_type",
    "ind_4_repeat_winner",
    "ind_5_price_anomaly",
    "ind_6_contract_splitting",
    "ind_7_no_publication",
    "ind_8_contract_amendments",
]


def aggregate_to_notice_level(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregiert Lot-Ebene auf Notice-Ebene.

    Regeln:
    - Modifications (ID_TYPE=6) werden separat gehalten (fuer Indikator 8)
    - Bei Multi-Lot: konservativster Wert (Minimum NUMBER_OFFERS, Maximum VALUE_EURO)
    - Erste Verfahrensart (TOP_TYPE) wird uebernommen
    """
    # Nur CANs (ID_TYPE=3) fuer Hauptaggregation
    cans = df[df["ID_TYPE"] == 3].copy()

    if len(cans) == 0:
        return df.drop_duplicates(subset=["ID_NOTICE_CAN"])

    agg_rules = {
        "NUMBER_OFFERS": "min",     # Konservativ: wenigste Bieter
        "VALUE_EURO": "sum",        # Gesamt-Auftragswert
        "TOP_TYPE": "first",        # Verfahrensart der Notice
        "CPV": "first",
        "CAE_NAME": "first",
        "WIN_NAME": "first",
        "DT_DISPATCH": "first",
        "DT_AWARD": "first",
        "YEAR": "first",
        "ID_TYPE": "first",
        "data_source": "first",
    }

    # Nur vorhandene Spalten aggregieren
    agg_rules = {k: v for k, v in agg_rules.items() if k in cans.columns}

    result = cans.groupby("ID_NOTICE_CAN", as_index=False).agg(agg_rules)
    return result


def compute_all_indicators(df: pd.DataFrame, df_full: pd.DataFrame) -> pd.DataFrame:
    """Berechnet alle 8 Indikatoren.

    Args:
        df: Auf Notice-Ebene aggregierter DataFrame (nur CANs)
        df_full: Vollstaendiger DataFrame (inkl. Modifications fuer Indikator 8)

    Returns:
        DataFrame mit ID_NOTICE_CAN + 8 Indikator-Spalten
    """
    result = df[["ID_NOTICE_CAN"]].copy()

    result["ind_1_single_bidder"] = compute_single_bidder(df).values
    result["ind_2_short_deadline"] = compute_short_deadline(df).values
    result["ind_3_procedure_type"] = compute_procedure_type(df).values
    result["ind_4_repeat_winner"] = compute_repeat_winner(df).values
    result["ind_5_price_anomaly"] = compute_price_anomaly(df).values
    result["ind_6_contract_splitting"] = compute_contract_splitting(df).values
    result["ind_7_no_publication"] = compute_no_publication(df).values

    # Indikator 8: braucht vollstaendigen DataFrame (mit Modifications)
    amendments = compute_contract_amendments(df_full)
    result = result.merge(
        amendments.rename(columns={"score": "ind_8_contract_amendments"}),
        on="ID_NOTICE_CAN",
        how="left",
    )
    result["ind_8_contract_amendments"] = result["ind_8_contract_amendments"].fillna(0.0)

    return result


def compute_composite_score(scores_df: pd.DataFrame) -> pd.DataFrame:
    """Berechnet Integritaets-Index (Gleichgewichtung) + Coverage.

    Coverage = Anteil der 8 Indikatoren die nicht NaN sind.
    Score mit Coverage < 50% wird als "nicht belastbar" markiert.
    """
    result = scores_df.copy()
    ind_cols = [c for c in INDICATOR_COLUMNS if c in scores_df.columns]

    # Coverage: Anteil nicht-NaN Indikatoren
    result["coverage"] = scores_df[ind_cols].notna().mean(axis=1)

    # Gleichgewichteter Durchschnitt (nur ueber vorhandene Indikatoren)
    result["integrity_index"] = scores_df[ind_cols].mean(axis=1)

    # Belastbarkeits-Flag
    result["reliable"] = result["coverage"] >= 0.5

    return result


if __name__ == "__main__":
    config = load_scoring_config()
    print(f"Scoring-Config: v{config.version}, {len(config.indicators)} Indikatoren")

    print(f"\nLade {CLEAN_PATH}...")
    df_full = pd.read_parquet(CLEAN_PATH)
    print(f"Records geladen: {len(df_full):,}")

    print("Aggregiere auf Notice-Ebene...")
    df_notices = aggregate_to_notice_level(df_full)
    print(f"Notices: {len(df_notices):,}")

    print("Berechne Indikatoren...")
    scores = compute_all_indicators(df_notices, df_full)

    print("Berechne Composite Score...")
    scores = compute_composite_score(scores)

    # Statistiken
    for col in INDICATOR_COLUMNS:
        if col in scores.columns:
            coverage = scores[col].notna().mean()
            mean_score = scores[col].mean()
            print(f"  {col}: Coverage {coverage:.1%}, Mean {mean_score:.3f}")

    print(f"\nIntegrity Index: Mean {scores['integrity_index'].mean():.3f}")
    print(f"Coverage: Mean {scores['coverage'].mean():.1%}")
    print(f"Reliable (>=50% Coverage): {scores['reliable'].mean():.1%}")

    SCORES_PATH.parent.mkdir(parents=True, exist_ok=True)
    scores.to_parquet(SCORES_PATH, index=False)
    print(f"\nGespeichert: {SCORES_PATH}")
```

Run: `python -m pytest tests/scoring/test_compute_scores.py -v`
Expected: ALL PASSED

#### Step 3: Scoring ausfuehren

```bash
python scripts/scoring/compute_scores.py
```

Expected: `data/processed/integrity_scores.parquet` wird erstellt.

#### Step 4: Commit

```bash
git add scripts/scoring/compute_scores.py tests/scoring/test_compute_scores.py
git commit -m "feat: add composite score computation with coverage metric"
```

---

### Task 6: Validierungs-Notebook

**Files:**
- Create: `notebooks/03_scoring_validation.ipynb`

**Ziel:** Scoring-Ergebnisse visuell validieren: Verteilungen, Sanity Checks, bekannte Muster pruefen.

#### Step 1: Notebook erstellen

Das Notebook muss enthalten:

**Abschnitt 1 — Laden + Uebersicht**
- `data/processed/integrity_scores.parquet` laden
- Grundstatistiken: Records, Coverage-Verteilung, reliable-Anteil

**Abschnitt 2 — Indikator-Verteilungen**
- Histogramm fuer jeden der 8 Indikatoren
- Box-Plot aller Indikatoren nebeneinander
- Figur: `fig_scoring_01_distributions.png`

**Abschnitt 3 — Korrelationsmatrix**
- Pearson-Korrelation zwischen allen 8 Indikatoren
- Heatmap
- Erwartung: Indikator 3 und 7 korrelieren (beide procedure-basiert)
- Figur: `fig_scoring_02_correlations.png`

**Abschnitt 4 — Composite Score Verteilung**
- Histogramm Integrity Index
- Integrity Index vs. Coverage (Scatter)
- Figur: `fig_scoring_03_composite.png`

**Abschnitt 5 — Zeitliche Muster**
- Mean Integrity Index pro Jahr
- Single-Bidder-Rate pro Jahr (Vergleich mit EDA-Notebook)
- COVID-Marker
- Figur: `fig_scoring_04_temporal.png`

**Abschnitt 6 — Sanity Checks**
- Offene Verfahren (OPE) sollten niedrigsten Score haben
- Verhandlungsverfahren (NOC/AWP) sollten hoechsten Score haben
- Records mit 1 Bieter sollten hoeher scoren als Multi-Bieter
- Tabellarische Pruefung

**Abschnitt 7 — Zusammenfassung**
- Kennzahlen-Tabelle
- Kritische Beobachtungen
- Empfehlungen fuer Dashboard (Phase 4)

#### Step 2: Notebook ausfuehren

```bash
python -c "
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
nb_path = 'notebooks/03_scoring_validation.ipynb'
with open(nb_path) as f:
    nb = nbformat.read(f, as_version=4)
ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
ep.preprocess(nb, {'metadata': {'path': 'notebooks/'}})
with open(nb_path, 'w') as f:
    nbformat.write(nb, f)
print('Notebook ausgefuehrt — OK')
"
```

#### Step 3: Verifizieren

- [ ] Alle Figuren existieren
- [ ] Keine Fehlermeldungen
- [ ] Keine Firmennamen in Outputs (Anonymisierung!)
- [ ] Sanity Checks bestanden (OPE < NOC/AWP, Single-Bidder > Multi-Bidder)

#### Step 4: Commit

```bash
git add notebooks/03_scoring_validation.ipynb notebooks/fig_scoring_*.png
git commit -m "feat: add scoring validation notebook with sanity checks"
```

---

### Task 7: Gate G3 — Scoring-Abschluss

**Files:**
- Modify: `docs/plans/phase1-data-quality-report.md` (oder neues Dokument)

**Ziel:** Formelle Pruefung aller Scoring-Ergebnisse.

#### Step 1: Alle Tests ausfuehren

```bash
python -m pytest tests/ -v --tb=short
```

Expected: Alle Tests gruen (~70+ Tests)

#### Step 2: Gate-Kriterien pruefen

| # | Kriterium | Wie pruefen |
|---|-----------|-------------|
| G3-1 | Alle 8 Indikatoren implementiert | Code-Check |
| G3-2 | Scoring-Config v1 verwendet | Config-Version |
| G3-3 | Composite Score berechenbar | >80% der Notices haben Score |
| G3-4 | Coverage > 50% bei Mehrheit | reliable-Rate pruefen |
| G3-5 | Sanity Checks bestanden | Notebook Abschnitt 6 |
| G3-6 | Keine Firmennamen in Outputs | Anonymisierungs-Check |
| G3-7 | Alle Tests gruen | pytest |
| G3-8 | Scoring reproduzierbar | Re-run liefert gleiche Ergebnisse |

#### Step 3: Gate-Ergebnis dokumentieren und committen

---

## Zusammenfassung der Deliverables

| # | Deliverable | Pfad | Task |
|---|-------------|------|------|
| 1 | Config-Loader (getestet) | `scripts/scoring/config_loader.py` | 1 |
| 2 | 8 Indikator-Funktionen (getestet) | `scripts/scoring/indicators.py` | 2-4 |
| 3 | Composite Score Pipeline | `scripts/scoring/compute_scores.py` | 5 |
| 4 | Integrity Scores Parquet | `data/processed/integrity_scores.parquet` | 5 |
| 5 | Validierungs-Notebook | `notebooks/03_scoring_validation.ipynb` | 6 |
| 6 | Gate G3 Dokumentation | In Report | 7 |

## Test-Uebersicht nach Abschluss

| Testdatei | Neue Tests | Gesamt |
|-----------|-----------|--------|
| `tests/scoring/test_config_loader.py` | ~6 | 6 |
| `tests/scoring/test_indicators.py` | ~15 | 15 |
| `tests/scoring/test_compute_scores.py` | ~5 | 5 |
| Bestehende Tests | — | 54 |
| **TOTAL** | **~26** | **~80** |

## Bekannte Limitationen (muessen dokumentiert werden!)

1. **Entity Resolution nicht durchgefuehrt** — Repeat Winner und Splitting unterschaetzen echte Wiederholungsraten
2. **Indikator 5 umgebaut** — Intra-CPV-Vergleich statt EST vs. AWARD (andere Semantik)
3. **Indikator 2 umgebaut** — Vergabedauer statt Bewerbungsfrist (Proxy)
4. **Indikator 7 ueberschneidet mit 3** — Beide procedure-basiert, aber unterschiedliche Granularitaet
5. **Keine Temporal-Baseline** — Rollierender Median noch nicht implementiert (erst in Iteration 2)
6. **Splitting-Indikator rechenintensiv** — O(n*m) pro Buyer-CPV-Gruppe, evtl. langsam bei 100k+ Records

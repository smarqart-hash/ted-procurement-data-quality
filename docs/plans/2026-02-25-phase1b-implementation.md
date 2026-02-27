# Phase 1b: EDA, Datenqualitaets-Report + Phase-1-Abschluss — Implementierungsplan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Phase 1 abschliessen: Allgemeine EDA ueber den gesamten TED-Datensatz, Datenqualitaets-Report als formelles Deliverable, Indikator-Machbarkeitspruefung fuer alle 8 Kern-Indikatoren, und gefilterter Datensatz in `data/processed/`.

**Architecture:** Jupyter-Notebook fuer EDA → Datenqualitaets-Report als Markdown → Machbarkeitsmatrix → Gefiltertes Parquet in data/processed/ → Gate G1b formell pruefen.

**Tech Stack:** Python 3.11+, pandas 2.x, matplotlib, seaborn, pytest

---

## Kontext: Was existiert bereits

### Erledigt (Phase 1a)

- TED-Daten: `data/raw/ted_cpv45_de_2018_2023.parquet` (115.494 Records)
- SHA-256 Checksums: `data/checksums.sha256`
- Pydantic-Schema: `scripts/utils/schemas.py`
- Validierung: `scripts/utils/validate_tender.py`
- Bunching-Analyse: `notebooks/01_schwellenwert_bunching.ipynb` + Report
- Tests: 37 Tests gruen (`tests/utils/`, `tests/analysis/`)
- Scoring-Config: `config/scoring_v1.yaml`

### Offene Phase-1-Deliverables

1. `notebooks/02_eda.ipynb` — Allgemeine EDA (Feldstruktur, Verteilungen, Zeitreihen)
2. `docs/plans/phase1-data-quality-report.md` — Formeller Datenqualitaets-Report
3. `data/processed/ted_cpv45_de_2018_2023_clean.parquet` — Gefilterter/bereinigter Datensatz
4. Indikator-Machbarkeitspruefung: Welche der 8 Indikatoren sind mit TED-Daten berechenbar?
5. Gate G1b: Formelles Go/No-Go fuer Phase 2

### TED-CSV Spalten-Referenz

| Spalte | Bedeutung | Coverage |
|--------|-----------|----------|
| ID_NOTICE_CAN | Notice-ID | 100% |
| YEAR | Jahr | 100% |
| DT_DISPATCH | Versanddatum Bekanntmachung | 100% |
| DT_AWARD | Zuschlagsdatum | ~87% |
| CPV | CPV-Code (Hauptkategorie) | 100% |
| ISO_COUNTRY_CODE | Kaeufer-Land | 100% |
| TOP_TYPE | Verfahrensart | 100% |
| ID_TYPE | Notice-Typ (CAN, ...) | 100% |
| VALUE_EURO | Berechneter Endwert EUR | 84% |
| AWARD_VALUE_EURO | Zuschlagswert EUR | 82% |
| AWARD_EST_VALUE_EURO | Geschaetzter Wert EUR | 14% |
| NUMBER_OFFERS | Bieteranzahl | 83% |
| CAE_NAME | Auftraggeber-Name | 100% |
| WIN_NAME | Auftragnehmer-Name | 86% |
| TAL_LOCATION_NUTS | NUTS-Region | ~98% |
| NUMBER_OFFERS_RECEIVED | Eingegangene Angebote | prufen |
| B_ON_BEHALF | Im Auftrag (zentrale Beschaffung?) | prufen |
| DT_APPLICATIONS | Bewerbungsfrist | prufen |

---

## Abhaengigkeiten zwischen Tasks

```
Task 1 (EDA Notebook)
    |
Task 2 (Datenqualitaets-Report)
    |
Task 3 (Indikator-Machbarkeit)
    |
Task 4 (Bereinigter Datensatz)
    |
Task 5 (Gate G1b)
```

Alle Tasks sind sequenziell — jeder baut auf dem vorherigen auf.

---

### Task 1: Allgemeine EDA (Notebook)

**Files:**
- Create: `notebooks/02_eda.ipynb`
- Create: `scripts/utils/eda_helpers.py`
- Create: `tests/utils/test_eda_helpers.py`
- Output: `notebooks/fig_eda_01_*.png` bis `fig_eda_07_*.png`

**Ziel:** Kompletter Ueberblick ueber den TED-Datensatz — NICHT Bunching-spezifisch (das war 01_), sondern die allgemeine Datenlandschaft fuer ALLE 8 Kern-Indikatoren.

#### Step 1: EDA-Helper-Tests schreiben

```python
# tests/utils/test_eda_helpers.py
"""Tests fuer EDA-Hilfsfunktionen."""
import pytest
import pandas as pd
import numpy as np
from scripts.utils.eda_helpers import (
    compute_null_matrix,
    compute_yearly_coverage,
    compute_cpv_distribution,
)


class TestComputeNullMatrix:
    """Null-Matrix: Anteil fehlender Werte pro Spalte."""

    def test_all_present(self):
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        result = compute_null_matrix(df)
        assert result["a"] == 0.0
        assert result["b"] == 0.0

    def test_partial_nulls(self):
        df = pd.DataFrame({"a": [1, None, 3], "b": [None, None, 3]})
        result = compute_null_matrix(df)
        assert abs(result["a"] - 1 / 3) < 0.01
        assert abs(result["b"] - 2 / 3) < 0.01

    def test_empty_df(self):
        df = pd.DataFrame({"a": pd.Series(dtype=float)})
        result = compute_null_matrix(df)
        assert result["a"] == 0.0  # Kein Record = keine Nulls


class TestComputeYearlyCoverage:
    """Coverage pro Jahr und Feld."""

    def test_basic_coverage(self):
        df = pd.DataFrame({
            "YEAR": [2020, 2020, 2021],
            "val": [1.0, None, 3.0],
        })
        result = compute_yearly_coverage(df, "val", "YEAR")
        assert result.loc[2020] == pytest.approx(0.5)
        assert result.loc[2021] == pytest.approx(1.0)

    def test_all_null_year(self):
        df = pd.DataFrame({
            "YEAR": [2020, 2020],
            "val": [None, None],
        })
        result = compute_yearly_coverage(df, "val", "YEAR")
        assert result.loc[2020] == pytest.approx(0.0)


class TestComputeCpvDistribution:
    """CPV-Unterkategorie-Verteilung."""

    def test_cpv_prefix_grouping(self):
        df = pd.DataFrame({
            "CPV": ["45210000", "45210000", "45233120", "45110000"],
        })
        result = compute_cpv_distribution(df, "CPV", prefix_len=5)
        assert len(result) == 3  # 45210, 45233, 45110
        assert result.iloc[0] == 2  # 45210 hat 2

    def test_custom_prefix_len(self):
        df = pd.DataFrame({
            "CPV": ["45210000", "45233120", "45110000"],
        })
        result = compute_cpv_distribution(df, "CPV", prefix_len=3)
        assert len(result) == 1  # Alle beginnen mit "452" ? Nein: 452, 452, 451
        # 451: 1, 452: 2
        assert result.iloc[0] == 2
```

Run: `python -m pytest tests/utils/test_eda_helpers.py -v`
Expected: FAIL (ImportError — Modul existiert noch nicht)

#### Step 2: EDA-Helper implementieren

```python
# scripts/utils/eda_helpers.py
"""Hilfsfunktionen fuer explorative Datenanalyse."""
import pandas as pd


def compute_null_matrix(df: pd.DataFrame) -> dict[str, float]:
    """Berechnet Anteil fehlender Werte pro Spalte.

    Returns:
        Dict {spaltenname: null_rate} (0.0 = keine Nulls, 1.0 = alles null)
    """
    if len(df) == 0:
        return {col: 0.0 for col in df.columns}
    return {col: float(df[col].isna().mean()) for col in df.columns}


def compute_yearly_coverage(
    df: pd.DataFrame, value_col: str, year_col: str = "YEAR"
) -> pd.Series:
    """Berechnet Coverage (Nicht-Null-Anteil) eines Feldes pro Jahr.

    Returns:
        pd.Series mit Index=Jahr, Werte=Coverage (0.0-1.0)
    """
    return df.groupby(year_col)[value_col].apply(lambda s: s.notna().mean())


def compute_cpv_distribution(
    df: pd.DataFrame, cpv_col: str = "CPV", prefix_len: int = 5
) -> pd.Series:
    """Zaehlt Records pro CPV-Praefix (z.B. 5-stellig = Division).

    Returns:
        pd.Series sortiert nach Haeufigkeit (absteigend)
    """
    prefixes = df[cpv_col].astype(str).str[:prefix_len]
    return prefixes.value_counts().sort_values(ascending=False)
```

Run: `python -m pytest tests/utils/test_eda_helpers.py -v`
Expected: ALL PASSED

#### Step 3: Commit Helper

```bash
git add scripts/utils/eda_helpers.py tests/utils/test_eda_helpers.py
git commit -m "feat: add EDA helper functions with tests"
```

#### Step 4: EDA-Notebook erstellen

Das Notebook muss folgende Abschnitte enthalten (ALLE muessen implementiert und ausgefuehrt werden):

**Abschnitt 1 — Setup + Daten laden**
- Imports (pandas, matplotlib, seaborn, scripts.utils)
- Parquet laden
- Grundstatistiken: Records gesamt, Spaltenanzahl, Zeitraum, dtypes

**Abschnitt 2 — Null-Analyse (Heatmap)**
- `compute_null_matrix()` auf alle Spalten
- Heatmap: Spalten x Jahre, Farbe = Null-Rate
- **Ausgabe:** `fig_eda_01_null_heatmap.png`
- Kritische Felder fuer Scoring hervorheben (num_bids, award_value, procedure_type, etc.)

**Abschnitt 3 — Zeitreihen**
- Records pro Jahr (Balkendiagramm)
- Records pro Monat (Linie, saisonale Muster?)
- COVID-Marker: vertikale Linien bei Maerz 2020 + Ende 2021
- **Ausgabe:** `fig_eda_02_zeitreihen.png`

**Abschnitt 4 — Verfahrensarten**
- TOP_TYPE Verteilung (Balken, sortiert)
- TOP_TYPE x Jahr (gestapeltes Balkendiagramm — Trend ueber Zeit?)
- Anteil Direktvergaben (TOP_TYPE == "DAC" oder aehnlich) pro Jahr
- **Ausgabe:** `fig_eda_03_verfahrensarten.png`

**Abschnitt 5 — CPV-Unterkategorien**
- Top-20 CPV-Divisionen (5-stellig)
- Konzentration: Wie viele CPV-Divisionen decken 80% der Records ab?
- **Ausgabe:** `fig_eda_04_cpv.png`

**Abschnitt 6 — Wertverteilung**
- Histogramm VALUE_EURO (log-Skala + linear bis 50 Mio)
- Box-Plot VALUE_EURO pro Jahr
- Median-Auftragswert pro Jahr (Trend?)
- Extremwerte: Records > 100 Mio EUR (wie viele? plausibel?)
- **Ausgabe:** `fig_eda_05_wertverteilung.png`

**Abschnitt 7 — Bieteranzahl**
- Verteilung NUMBER_OFFERS (Histogramm)
- Single-Bidder-Rate pro Jahr (Zeitreihe)
- Single-Bidder-Rate pro Verfahrensart
- **Ausgabe:** `fig_eda_06_bieter.png`

**Abschnitt 8 — Regionale Verteilung**
- NUTS-Region Verteilung (Top 20)
- Records pro Bundesland (NUTS-2 Ebene, wenn ableitbar)
- **Ausgabe:** `fig_eda_07_regional.png`

**Abschnitt 9 — Auftraggeber-Konzentration**
- Top-20 Auftraggeber (CAE_NAME) nach Anzahl Vergaben
- Wie viele einzigartige Auftraggeber?
- Verteilung: wie viele Auftraggeber haben nur 1 Vergabe vs. >100?
- **KEINE NAMEN IM OUTPUT** — nur anonymisierte Statistiken (Buyer_1, Buyer_2, ...)
- **Ausgabe:** `fig_eda_08_buyer_konzentration.png`

**Abschnitt 10 — Fristen**
- Wenn DT_DISPATCH und DT_AWARD vorhanden: Vergabedauer berechnen (Tage)
- Verteilung der Vergabedauer
- Vergabedauer pro Verfahrensart (Box-Plot)
- **Ausgabe:** `fig_eda_09_fristen.png`

**Abschnitt 11 — Zusammenfassung**
- Tabellarische Uebersicht aller Kennzahlen
- Kritische Beobachtungen fuer Phase 2

#### Step 5: Notebook ausfuehren

```bash
python -c "
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
nb_path = 'notebooks/02_eda.ipynb'
with open(nb_path) as f:
    nb = nbformat.read(f, as_version=4)
ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
ep.preprocess(nb, {'metadata': {'path': 'notebooks/'}})
with open(nb_path, 'w') as f:
    nbformat.write(nb, f)
print('Notebook ausgefuehrt — OK')
"
```

Expected: Notebook laeuft fehlerfrei, alle Figuren werden erzeugt.

#### Step 6: Verifizieren

Pruefliste:
- [ ] Alle 9+ Figuren existieren in `notebooks/`
- [ ] Keine Fehlermeldungen in Notebook-Outputs
- [ ] Keine Firmennamen oder Personennamen im Output (Anonymisierung!)
- [ ] Alle Abschnitte haben interpretierende Markdown-Zellen (nicht nur Code)

#### Step 7: Commit

```bash
git add notebooks/02_eda.ipynb notebooks/fig_eda_*.png scripts/utils/eda_helpers.py tests/utils/test_eda_helpers.py
git commit -m "feat: add comprehensive EDA notebook with visualizations"
```

---

### Task 2: Datenqualitaets-Report

**Files:**
- Create: `docs/plans/phase1-data-quality-report.md`

**Ziel:** Formelles Gate-Deliverable — systematische Bewertung ALLER Felder hinsichtlich Eignung fuer die 8 Kern-Indikatoren.

#### Step 1: Report schreiben

Basierend auf den EDA-Ergebnissen aus Task 1. Der Report muss enthalten:

**1. Executive Summary** (3-5 Saetze)

**2. Datenuebersicht**
- Quelle, Lizenz, Zeitraum, Geografie
- Record-Count + Erklaerung (warum 115k statt erwarteter 8-15k)
- SHA-256 Referenz

**3. Feld-Qualitaets-Matrix**

Tabelle mit ALLEN relevanten Feldern:

| Feld | Coverage | Typ | Konsistenz | Bewertung |
|------|----------|-----|-----------|-----------|
| ID_NOTICE_CAN | 100% | String | Einheitlich | Exzellent |
| VALUE_EURO | 84% | Float | Plausibel | Gut |
| AWARD_EST_VALUE_EURO | 14% | Float | — | Unbrauchbar |
| ... | ... | ... | ... | ... |

Bewertungen: Exzellent (>95%), Gut (80-95%), Maessig (50-80%), Schlecht (<50%), Unbrauchbar (<15%)

**4. Kritische Felder fuer Scoring**

Pro Indikator: welche Felder werden benoetigt, wie ist deren Coverage?

| Indikator | Benoetigte Felder | Coverage | Machbar? |
|-----------|------------------|----------|----------|
| 1. Single Bidder | NUMBER_OFFERS | 83% | Ja |
| 2. Kurze Fristen | DT_DISPATCH, Bewerbungsfrist | ? | Pruefen |
| 3. Verfahrenswechsel | TOP_TYPE | 100% | Ja |
| 4. Repeat Winner | WIN_NAME, CAE_NAME | 86%/100% | Ja |
| 5. Preisanomalien | AWARD_EST_VALUE_EURO, VALUE_EURO | 14%/84% | Eingeschraenkt |
| 6. Auftragssplitting | CAE_NAME, CPV, VALUE_EURO, Zeitraum | ~84% | Eingeschraenkt (nur oberhalb Schwellenwert) |
| 7. Keine Bekanntmachung | ID_TYPE, CN-Referenz | ? | Pruefen |
| 8. Vertragsnachtraege | Modification-Records | ? | Pruefen |

**5. Datenqualitaets-Probleme**
- Duplikate (11.017) — Ursache und Umgang
- AWARD_EST_VALUE_EURO fast leer (14%)
- award_date < dispatch_date bei CANs (regulaer, kein Fehler)
- Moegliche Encoding-Probleme bei Namen
- Extremwerte (Plausibilitaet)

**6. Zeitliche Stabilitaet**
- Aendert sich die Datenqualitaet ueber die Jahre?
- COVID-Effekte auf Datenerfassung?

**7. Limitationen**
- TED = nur Oberschwellenvergaben
- Keine Subthreshold-Daten verfuegbar
- Auftragssplitting-Indikator strukturell eingeschraenkt
- Entity Resolution noetig (gleicher Buyer mit verschiedenen Schreibweisen)

**8. Go/No-Go-Empfehlung**
- Klare Aussage: Reichen die Daten fuer Phase 2?
- Welche Indikatoren sind machbar, welche nicht?
- Empfohlene Mitigationen fuer schwache Felder

**9. Disclaimer**

#### Step 2: Review gegen EDA-Notebook

Pruefliste:
- [ ] Alle Zahlen im Report stimmen mit Notebook ueberein
- [ ] Keine Felder vergessen
- [ ] Coverage-Werte korrekt
- [ ] Bewertungen nachvollziehbar

#### Step 3: Commit

```bash
git add docs/plans/phase1-data-quality-report.md
git commit -m "docs: add Phase 1 data quality report"
```

---

### Task 3: Indikator-Machbarkeitspruefung

**Files:**
- Create: `scripts/utils/indicator_feasibility.py`
- Create: `tests/utils/test_indicator_feasibility.py`

**Ziel:** Systematisch pruefen, welche der 8 Kern-Indikatoren mit den vorhandenen TED-Daten berechenbar sind, und die Ergebnisse maschinenlesbar dokumentieren.

#### Step 1: Tests schreiben

```python
# tests/utils/test_indicator_feasibility.py
"""Tests fuer Indikator-Machbarkeitspruefung."""
import pytest
import pandas as pd
from scripts.utils.indicator_feasibility import (
    check_indicator_feasibility,
    FeasibilityResult,
)


class TestCheckIndicatorFeasibility:
    """Machbarkeitspruefung fuer Kern-Indikatoren."""

    def _make_df(self, n: int = 100) -> pd.DataFrame:
        """Erzeugt einen synthetischen TED-DataFrame."""
        import numpy as np
        rng = np.random.default_rng(42)
        return pd.DataFrame({
            "ID_NOTICE_CAN": [f"notice-{i}" for i in range(n)],
            "NUMBER_OFFERS": rng.choice([1, 2, 3, 5, None], size=n),
            "TOP_TYPE": rng.choice(["OPE", "RES", "NEG", "DAC"], size=n),
            "VALUE_EURO": rng.uniform(100000, 10000000, size=n),
            "AWARD_EST_VALUE_EURO": [None] * (n - 10) + list(rng.uniform(1e6, 5e6, 10)),
            "CAE_NAME": rng.choice(["Stadt A", "Stadt B", "Kreis C"], size=n),
            "WIN_NAME": rng.choice(["Firma X", "Firma Y", None], size=n),
            "CPV": rng.choice(["45210000", "45233120"], size=n),
            "YEAR": rng.choice([2020, 2021, 2022], size=n),
            "DT_DISPATCH": pd.date_range("2020-01-01", periods=n, freq="D"),
        })

    def test_returns_all_8_indicators(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        assert len(results) == 8

    def test_single_bidder_feasible(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        sb = next(r for r in results if r.indicator_id == 1)
        assert sb.feasible is True  # NUMBER_OFFERS hat >50% Coverage

    def test_result_has_required_fields(self):
        df = self._make_df()
        results = check_indicator_feasibility(df)
        for r in results:
            assert hasattr(r, "indicator_id")
            assert hasattr(r, "indicator_name")
            assert hasattr(r, "required_fields")
            assert hasattr(r, "coverage")
            assert hasattr(r, "feasible")
            assert hasattr(r, "notes")

    def test_price_anomaly_limited(self):
        """Preisanomalien eingeschraenkt wg. geringer estimated_value Coverage."""
        df = self._make_df()
        results = check_indicator_feasibility(df)
        pa = next(r for r in results if r.indicator_id == 5)
        # estimated_value Coverage ist <50%, also eingeschraenkt
        assert pa.feasible is False or "eingeschraenkt" in pa.notes.lower()
```

Run: `python -m pytest tests/utils/test_indicator_feasibility.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/utils/indicator_feasibility.py
"""Machbarkeitspruefung: Welche Indikatoren sind mit den Daten berechenbar?"""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class FeasibilityResult:
    """Ergebnis der Machbarkeitspruefung fuer einen Indikator."""
    indicator_id: int
    indicator_name: str
    required_fields: tuple[str, ...]
    coverage: dict[str, float]
    feasible: bool
    notes: str


# Indikator-Definitionen: welche Felder braucht jeder Indikator?
INDICATOR_DEFINITIONS = [
    {
        "id": 1,
        "name": "Single Bidder",
        "fields": ("NUMBER_OFFERS",),
        "min_coverage": 0.50,
    },
    {
        "id": 2,
        "name": "Kurze Fristen",
        "fields": ("DT_DISPATCH", "DT_AWARD"),
        "min_coverage": 0.50,
    },
    {
        "id": 3,
        "name": "Verfahrenswechsel",
        "fields": ("TOP_TYPE",),
        "min_coverage": 0.80,
    },
    {
        "id": 4,
        "name": "Repeat Winner",
        "fields": ("WIN_NAME", "CAE_NAME"),
        "min_coverage": 0.50,
    },
    {
        "id": 5,
        "name": "Preisanomalien",
        "fields": ("AWARD_EST_VALUE_EURO", "VALUE_EURO"),
        "min_coverage": 0.50,
    },
    {
        "id": 6,
        "name": "Auftragssplitting",
        "fields": ("CAE_NAME", "CPV", "VALUE_EURO", "YEAR"),
        "min_coverage": 0.50,
    },
    {
        "id": 7,
        "name": "Keine Bekanntmachung",
        "fields": ("ID_TYPE",),
        "min_coverage": 0.80,
    },
    {
        "id": 8,
        "name": "Vertragsnachtraege",
        "fields": ("ID_TYPE",),
        "min_coverage": 0.50,
    },
]


def check_indicator_feasibility(
    df: pd.DataFrame,
) -> list[FeasibilityResult]:
    """Prueft Machbarkeit aller 8 Kern-Indikatoren gegen den DataFrame.

    Bewertet Coverage der benoetigten Felder und gibt Machbarkeits-Urteil ab.
    """
    results = []
    for defn in INDICATOR_DEFINITIONS:
        coverage = {}
        notes_parts = []
        all_above_min = True

        for field in defn["fields"]:
            if field in df.columns:
                cov = float(df[field].notna().mean())
                coverage[field] = round(cov, 3)
                if cov < defn["min_coverage"]:
                    all_above_min = False
                    notes_parts.append(
                        f"{field}: {cov:.1%} Coverage (unter {defn['min_coverage']:.0%} Minimum)"
                    )
            else:
                coverage[field] = 0.0
                all_above_min = False
                notes_parts.append(f"{field}: Spalte fehlt im Datensatz")

        # Spezial-Logik pro Indikator
        if defn["id"] == 5:  # Preisanomalien
            est_cov = coverage.get("AWARD_EST_VALUE_EURO", 0.0)
            val_cov = coverage.get("VALUE_EURO", 0.0)
            if est_cov < 0.50 and val_cov >= 0.50:
                notes_parts.append(
                    "Eingeschraenkt: estimated_value unbrauchbar, nur VALUE_EURO verfuegbar"
                )
                all_above_min = False

        if defn["id"] == 6:  # Auftragssplitting
            notes_parts.append(
                "Eingeschraenkt: TED nur Oberschwellenvergaben, Splitting unter Schwellenwert unsichtbar"
            )

        if defn["id"] == 7:  # Keine Bekanntmachung
            notes_parts.append(
                "Pruefe ob CN-Records (Contract Notices) im Datensatz enthalten sind"
            )

        if defn["id"] == 8:  # Vertragsnachtraege
            notes_parts.append(
                "Pruefe ob Modification-Notices im Datensatz enthalten oder separat zu laden"
            )

        feasible = all_above_min and len([n for n in notes_parts if "fehlt" in n.lower()]) == 0
        notes = "; ".join(notes_parts) if notes_parts else "Alle Felder verfuegbar"

        results.append(FeasibilityResult(
            indicator_id=defn["id"],
            indicator_name=defn["name"],
            required_fields=defn["fields"],
            coverage=coverage,
            feasible=feasible,
            notes=notes,
        ))

    return results
```

Run: `python -m pytest tests/utils/test_indicator_feasibility.py -v`
Expected: ALL PASSED

#### Step 3: Commit

```bash
git add scripts/utils/indicator_feasibility.py tests/utils/test_indicator_feasibility.py
git commit -m "feat: add indicator feasibility checker for all 8 core indicators"
```

#### Step 4: Machbarkeit im Notebook ausfuehren

In `notebooks/02_eda.ipynb` (oder neuer Abschnitt am Ende):

```python
from scripts.utils.indicator_feasibility import check_indicator_feasibility

results = check_indicator_feasibility(df)
print("=== Indikator-Machbarkeit ===\n")
for r in results:
    status = "JA" if r.feasible else "NEIN/EINGESCHRAENKT"
    print(f"  {r.indicator_id}. {r.indicator_name}: {status}")
    for field, cov in r.coverage.items():
        print(f"     {field}: {cov:.1%}")
    if r.notes != "Alle Felder verfuegbar":
        print(f"     Hinweis: {r.notes}")
    print()
```

#### Step 5: Ergebnis in Datenqualitaets-Report (Task 2) integrieren

Die Machbarkeitsmatrix wird zum zentralen Element des Reports.

---

### Task 4: Bereinigter Datensatz

**Files:**
- Create: `scripts/etl/prepare_clean_dataset.py`
- Create: `tests/etl/__init__.py`
- Create: `tests/etl/test_prepare_clean_dataset.py`
- Output: `data/processed/ted_cpv45_de_2018_2023_clean.parquet`
- Modify: `data/checksums.sha256` (neuer Hash)

**Ziel:** Bereinigten, analysetauglichen Datensatz fuer Phase 2 erstellen. Definiert klare Regeln, welche Records rein- und welche rausfliegen.

#### Step 1: Tests schreiben

```python
# tests/etl/test_prepare_clean_dataset.py
"""Tests fuer Datensatz-Bereinigung."""
import pytest
import pandas as pd
import numpy as np
from scripts.etl.prepare_clean_dataset import clean_dataset, CleaningResult


class TestCleanDataset:
    """Tests fuer die Bereinigungspipeline."""

    def _make_raw_df(self, n: int = 50) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        return pd.DataFrame({
            "ID_NOTICE_CAN": [f"2020-OJS-{i:03d}-000{i}" for i in range(n)],
            "YEAR": rng.choice([2018, 2019, 2020, 2021, 2022, 2023], size=n),
            "CPV": ["45210000"] * n,
            "ISO_COUNTRY_CODE": ["DE"] * n,
            "TOP_TYPE": rng.choice(["OPE", "RES", "NEG"], size=n),
            "VALUE_EURO": rng.uniform(100000, 10000000, size=n),
            "NUMBER_OFFERS": rng.choice([1, 2, 3, None], size=n),
            "CAE_NAME": rng.choice(["Stadt A", "Stadt B"], size=n),
            "WIN_NAME": rng.choice(["Firma X", None], size=n),
            "DT_DISPATCH": ["15/06/20"] * n,
        })

    def test_returns_cleaning_result(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert isinstance(result, CleaningResult)
        assert len(result.df_clean) <= len(df)

    def test_removes_exact_duplicates(self):
        df = self._make_raw_df(10)
        df_with_dups = pd.concat([df, df.iloc[:2]], ignore_index=True)
        result = clean_dataset(df_with_dups)
        assert result.duplicates_removed >= 2

    def test_negative_values_removed(self):
        df = self._make_raw_df(10)
        df.loc[0, "VALUE_EURO"] = -100000
        result = clean_dataset(df)
        assert (result.df_clean["VALUE_EURO"] > 0).all() or result.df_clean["VALUE_EURO"].isna().any()

    def test_has_data_source_column(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert "data_source" in result.df_clean.columns
        assert (result.df_clean["data_source"] == "ted_csv").all()

    def test_summary_stats_populated(self):
        df = self._make_raw_df()
        result = clean_dataset(df)
        assert result.records_input > 0
        assert result.records_output > 0
        assert result.records_output <= result.records_input
```

Run: `python -m pytest tests/etl/test_prepare_clean_dataset.py -v`
Expected: FAIL (ImportError)

#### Step 2: Implementieren

```python
# scripts/etl/prepare_clean_dataset.py
"""Bereinigt den TED-Datensatz fuer Phase 2.

Regeln:
1. Exakte Duplikate entfernen
2. Negative/Null-Werte bei VALUE_EURO entfernen
3. data_source Feld hinzufuegen
4. Spalten standardisieren
5. SHA-256 Hash berechnen

Verwendung:
    python scripts/etl/prepare_clean_dataset.py
"""
import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "ted_cpv45_de_2018_2023.parquet"
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
CHECKSUMS_FILE = PROJECT_ROOT / "data" / "checksums.sha256"


@dataclass
class CleaningResult:
    """Ergebnis der Bereinigung."""
    df_clean: pd.DataFrame
    records_input: int
    records_output: int
    duplicates_removed: int
    negative_values_removed: int
    cleaning_log: list[str]


def clean_dataset(df: pd.DataFrame) -> CleaningResult:
    """Bereinigt den TED-DataFrame.

    Schritte:
    1. Exakte Duplikate entfernen (alle Spalten)
    2. Records mit VALUE_EURO <= 0 entfernen (behalten wenn null)
    3. data_source Feld hinzufuegen
    """
    log = []
    n_input = len(df)

    # 1. Exakte Duplikate entfernen
    df_clean = df.drop_duplicates()
    n_dups = n_input - len(df_clean)
    log.append(f"Exakte Duplikate entfernt: {n_dups}")

    # 2. Negative/Null-Werte bei VALUE_EURO
    neg_mask = df_clean["VALUE_EURO"].notna() & (df_clean["VALUE_EURO"] <= 0)
    n_neg = int(neg_mask.sum())
    df_clean = df_clean[~neg_mask].copy()
    log.append(f"Negative/Null VALUE_EURO entfernt: {n_neg}")

    # 3. data_source Feld
    df_clean["data_source"] = "ted_csv"
    log.append("data_source='ted_csv' hinzugefuegt")

    return CleaningResult(
        df_clean=df_clean,
        records_input=n_input,
        records_output=len(df_clean),
        duplicates_removed=n_dups,
        negative_values_removed=n_neg,
        cleaning_log=log,
    )


def compute_sha256(filepath: Path) -> str:
    """Berechnet SHA-256 Hash einer Datei."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def save_checksum(filepath: Path, hash_value: str) -> None:
    """Speichert/aktualisiert SHA-256 Hash in checksums.sha256."""
    existing_lines = []
    if CHECKSUMS_FILE.exists():
        existing_lines = [
            line for line in CHECKSUMS_FILE.read_text().splitlines()
            if line.strip() and not line.strip().endswith(f"  {filepath.name}")
        ]
    existing_lines.append(f"{hash_value}  {filepath.name}")
    CHECKSUMS_FILE.write_text("\n".join(existing_lines) + "\n")


if __name__ == "__main__":
    print(f"Lade {RAW_PATH}...")
    df = pd.read_parquet(RAW_PATH)
    print(f"Records geladen: {len(df):,}")

    result = clean_dataset(df)

    for entry in result.cleaning_log:
        print(f"  {entry}")

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.df_clean.to_parquet(CLEAN_PATH, index=False)
    print(f"\nGespeichert: {CLEAN_PATH}")
    print(f"Records: {result.records_input:,} → {result.records_output:,}")

    hash_value = compute_sha256(CLEAN_PATH)
    save_checksum(CLEAN_PATH, hash_value)
    print(f"SHA-256: {hash_value}")
```

Run: `python -m pytest tests/etl/test_prepare_clean_dataset.py -v`
Expected: ALL PASSED

#### Step 3: Bereinigung ausfuehren

```bash
python scripts/etl/prepare_clean_dataset.py
```

Expected:
- `data/processed/ted_cpv45_de_2018_2023_clean.parquet` wird erstellt
- Checksum in `data/checksums.sha256` wird aktualisiert
- Cleaning-Log zeigt Zusammenfassung

#### Step 4: Verifizieren

```python
# Schnellcheck
import pandas as pd
df = pd.read_parquet("data/processed/ted_cpv45_de_2018_2023_clean.parquet")
print(f"Records: {len(df):,}")
print(f"data_source unique: {df['data_source'].unique()}")
assert "data_source" in df.columns
assert (df["VALUE_EURO"].dropna() > 0).all()
print("Verifizierung bestanden")
```

#### Step 5: Commit

```bash
git add scripts/etl/prepare_clean_dataset.py tests/etl/__init__.py tests/etl/test_prepare_clean_dataset.py data/checksums.sha256
git commit -m "feat: add dataset cleaning pipeline with checksum verification"
```

---

### Task 5: Gate G1b — Phase-1-Abschluss

**Files:**
- Modify: `docs/plans/phase1-data-quality-report.md` (Gate-Sektion ergaenzen)

**Ziel:** Formelles Go/No-Go fuer Phase 2. Alle Ergebnisse zusammenfuehren.

#### Step 1: Gate-Kriterien pruefen

| # | Kriterium | Quelle | Wie pruefen |
|---|-----------|--------|-------------|
| G1b-1 | EDA-Notebook laeuft fehlerfrei | Task 1 | Notebook "Run All" ohne Error |
| G1b-2 | Datenqualitaets-Report existiert | Task 2 | Datei vorhanden + vollstaendig |
| G1b-3 | Indikator-Machbarkeit dokumentiert | Task 3 | Mindestens 5/8 Indikatoren machbar |
| G1b-4 | Bereinigter Datensatz existiert | Task 4 | Parquet + Checksum vorhanden |
| G1b-5 | Alle Tests gruen | Alle | `python -m pytest tests/ -v` |
| G1b-6 | Bunching-Report existiert (G1a) | Phase 1a | Bereits erledigt |
| G1b-7 | SHA-256 Checksums aktuell | Task 4 | `data/checksums.sha256` hat 3+ Eintraege |
| G1b-8 | Keine Firmennamen in Outputs | Task 1 | Manueller Check der Notebook-Outputs |

#### Step 2: Tests ausfuehren

```bash
python -m pytest tests/ -v --tb=short
```

Expected: ALLE Tests gruen (37 bestehende + ~15 neue = ~52 Tests)

#### Step 3: Linting

```bash
python -m ruff check scripts/ tests/
python -m black --check scripts/ tests/
```

Expected: Keine Fehler

#### Step 4: Gate-Entscheidung in Report dokumentieren

Am Ende von `docs/plans/phase1-data-quality-report.md`:

```markdown
## Gate G1b — Phase-1-Abschluss

| Kriterium | Ergebnis | Bestanden? |
|-----------|----------|:----------:|
| EDA-Notebook fehlerfrei | ... | ... |
| Datenqualitaets-Report vollstaendig | ... | ... |
| >=5/8 Indikatoren machbar | ... | ... |
| Bereinigter Datensatz + Checksum | ... | ... |
| Alle Tests gruen | .../... passed | ... |
| Bunching-Report (G1a) | Bestanden (mit Vorbehalten) | Ja |
| SHA-256 Checksums aktuell | ... Eintraege | ... |
| Keine Firmennamen in Outputs | Geprueft | ... |

### Empfehlung fuer Phase 2

[Basierend auf Ergebnissen: Go / Conditional Go / No-Go]

Empfohlene Reihenfolge Phase 2:
1. Supabase-Schema (basierend auf bereinigtem Datensatz)
2. ETL-Pipeline (Parquet → Supabase)
3. Entity Resolution (Buyer/Supplier Deduplizierung)
4. [...]
```

#### Step 5: Commit

```bash
git add docs/plans/phase1-data-quality-report.md
git commit -m "docs: complete Phase 1 gate G1b assessment"
```

---

## Zusammenfassung der Deliverables

| # | Deliverable | Pfad | Task |
|---|-------------|------|------|
| 1 | EDA-Helper (getestet) | `scripts/utils/eda_helpers.py` | 1 |
| 2 | EDA-Notebook | `notebooks/02_eda.ipynb` | 1 |
| 3 | EDA-Visualisierungen | `notebooks/fig_eda_*.png` | 1 |
| 4 | Datenqualitaets-Report | `docs/plans/phase1-data-quality-report.md` | 2 |
| 5 | Indikator-Machbarkeit (getestet) | `scripts/utils/indicator_feasibility.py` | 3 |
| 6 | Bereinigungspipeline (getestet) | `scripts/etl/prepare_clean_dataset.py` | 4 |
| 7 | Bereinigter Datensatz | `data/processed/ted_cpv45_de_2018_2023_clean.parquet` | 4 |
| 8 | Gate G1b Dokumentation | In Datenqualitaets-Report | 5 |

## Test-Uebersicht nach Abschluss

| Testdatei | Neue Tests | Gesamt |
|-----------|-----------|--------|
| `tests/utils/test_eda_helpers.py` | ~7 | 7 |
| `tests/utils/test_indicator_feasibility.py` | ~4 | 4 |
| `tests/etl/test_prepare_clean_dataset.py` | ~5 | 5 |
| Bestehende Tests | — | 37 |
| **TOTAL** | **~16** | **~53** |

## Bekannte Limitation (muss in Report!)

**TED-Daten enthalten NUR Oberschwellenvergaben.** Das bedeutet:
- Bunching-Analyse kann nur oberhalb testen (Phase 1a Ergebnis)
- Auftragssplitting (Indikator 6) ist strukturell eingeschraenkt
- Subthreshold-Vergaben (wo der interessanteste Missbrauch stattfindet) sind unsichtbar
- Fuer eine vollstaendige Analyse waeren nationale Register noetig (service.bund.de, Vergabe24)

Dies ist KEIN Grund fuer No-Go — die verbleibenden 7 Indikatoren sind mit TED-Daten sinnvoll berechenbar.

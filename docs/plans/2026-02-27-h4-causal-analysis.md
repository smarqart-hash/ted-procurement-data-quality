# H4 Kausale Vertiefung: Bietergemeinschaften und Wettbewerbsintensitaet

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Klaeren, ob Bietergemeinschaften den Wettbewerb REDUZIEREN (kausaler Effekt) oder ob sie bei komplexen Auftraegen entstehen, die OHNEHIN weniger Bieter anziehen (Confounder).

**Bisheriges Finding:** Bietergemeinschaften haben im Schnitt 4.17 statt 5.94 Angebote (Mann-Whitney p=4.8e-14, large effect 1.766). Aber: naive Gruppenmittelwerte, keine Confounder-Kontrolle.

**Methodik:** Coarsened Exact Matching (CEM) + Stratified Analysis als Fallback. CEM ist nichtparametrisch, erzwingt Balance by Design, braucht kein logistisches Modell (kein PSM-Misspecification-Risiko).

**Tech Stack:** Python 3.11+, pandas, numpy, scipy, pytest

**Pre-Registration der erwarteten Ergebnisse:**
- **Wenn Hypothese A (Confounder):** ATE nach CEM < 0.5 Angebote (von aktuell 1.77). VALUE_EURO treibt den Effekt.
- **Wenn Hypothese B (Absorption):** ATE > 1.0 Angebote auch nach CEM. Konsistent ueber alle Strata.
- **Gemischt:** ATE 0.5–1.0, bestimmte CPV-Divisionen oder VALUE-Quartile treiben ueberproportional.

---

## Verfuegbare Kontrollvariablen

| Variable | Spalte | Coverage | CEM-Coarsening |
|----------|--------|----------|----------------|
| Auftragsvolumen | VALUE_EURO | 83.8% | log1p → Quartile |
| CPV-Division | CPV (5-stellig) | 100% | Exakt |
| Verfahrensart | TOP_TYPE | 100% | Exakt (nur OPE+RES) |
| Region | TAL_LOCATION_NUTS | 98.3% | NUTS-2 (3-stellig), exakt |
| Jahr | YEAR | 100% | Exakt |
| Auftraggeber-Typ | CAE_TYPE | 100% | Exakt |
| Rahmenvereinbarung | B_FRA_AGREEMENT | 100% | Exakt |

---

## Task 1: Failing Tests schreiben

**Files:**
- Create: `tests/analysis/test_h4_causal.py`

Tests fuer alle 6 Funktionen des Moduls. Mindestens:
- `TestPrepareMatchingData`: merge, dropna, log_value, cpv_div, is_group
- `TestCoarsenVariables`: cem_stratum erzeugt, Quartile korrekt
- `TestComputeCemAte`: ATE berechnet, n_matched > 0, kein Match → NaN
- `TestRunStratifiedAnalysis`: pro-Stratum-Effekte, Bonferroni
- `TestConfounderBalance`: SMD vor/nach, balanced-Flag
- `TestEffectWithCI`: Bootstrap-CI enthaelt wahren Effekt bei synthetischen Daten

Run: `python -m pytest tests/analysis/test_h4_causal.py -v` (alle FAILED)

---

## Task 2: `prepare_matching_data()` implementieren

**Files:**
- Create: `scripts/analysis/h4_causal.py`

```python
def prepare_matching_data(
    scores: pd.DataFrame,
    meta: pd.DataFrame,
) -> pd.DataFrame:
    """Merged scores + meta, erstellt Treatment + Kontrollvariablen.

    - is_group: B_AWARDED_TO_A_GROUP == "Y"
    - log_value: np.log1p(VALUE_EURO)
    - cpv_div: CPV[:5]
    - nuts2: TAL_LOCATION_NUTS[:3]
    - Dropna auf Treatment + Outcome (NUMBER_OFFERS)
    - Filtert auf TOP_TYPE in ["OPE", "RES"]
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestPrepareMatchingData -v`

**Abhaengigkeiten:** Task 1

---

## Task 3: `coarsen_variables()` implementieren

**Files:**
- Edit: `scripts/analysis/h4_causal.py`

```python
def coarsen_variables(
    df: pd.DataFrame,
    value_bins: int = 4,
    year_bins: list[tuple] | None = None,
) -> pd.DataFrame:
    """Coarsened Exact Matching Variablen.

    - log_value → pd.qcut in value_bins Quartile
    - cpv_div, TOP_TYPE, nuts2, YEAR, CAE_TYPE, B_FRA_AGREEMENT: exakt
    - cem_stratum = String-Konkat aller coarsened Variablen
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestCoarsenVariables -v`

**Abhaengigkeiten:** Task 2

---

## Task 4: `compute_cem_ate()` implementieren

**Files:**
- Edit: `scripts/analysis/h4_causal.py`

```python
def compute_cem_ate(
    df: pd.DataFrame,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    stratum_col: str = "cem_stratum",
) -> dict:
    """CEM-basierter Average Treatment Effect.

    - Gruppiert nach cem_stratum
    - Behaelt nur Strata mit Treatment UND Control
    - Pro Stratum: Mean-Differenz (Treatment - Control)
    - ATE = gewichteter Durchschnitt (Gewicht = Stratum-n)
    - ATT = gewichtet nur nach Treatment-n pro Stratum

    Returns: dict mit ate, att, n_matched, n_dropped, n_strata, per_stratum
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestComputeCemAte -v`

**Abhaengigkeiten:** Task 3

---

## Task 5: `test_confounder_balance()` implementieren

**Files:**
- Edit: `scripts/analysis/h4_causal.py`

```python
def test_confounder_balance(
    df: pd.DataFrame,
    matched_df: pd.DataFrame,
    covariates: list[str],
    treatment_col: str = "is_group",
) -> pd.DataFrame:
    """Standardized Mean Difference vor und nach Matching.

    SMD = (mean_treatment - mean_control) / pooled_std
    SMD < 0.1 = gut, 0.1-0.25 = akzeptabel, >0.25 = schlecht

    Returns: DataFrame mit covariate, smd_before, smd_after, balanced
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestConfounderBalance -v`

**Abhaengigkeiten:** Task 4

---

## Task 6: `run_stratified_analysis()` als Fallback

**Files:**
- Edit: `scripts/analysis/h4_causal.py`

```python
def run_stratified_analysis(
    df: pd.DataFrame,
    strat_cols: list[str] | None = None,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    min_stratum_size: int = 10,
) -> pd.DataFrame:
    """Stratifizierte Analyse als CEM-Fallback.

    - Default-Strata: cpv_div x value_quartile
    - Pro Stratum: Mean-Diff, Mann-Whitney p
    - Bonferroni-Korrektur

    Returns: DataFrame mit stratum, n_treated, n_control, mean_diff, p_value, p_corrected
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestRunStratifiedAnalysis -v`

**Abhaengigkeiten:** Task 2 (parallel zu Tasks 3-5 moeglich)

---

## Task 7: `compute_effect_with_ci()` + Sensitivity

**Files:**
- Edit: `scripts/analysis/h4_causal.py`

```python
def compute_effect_with_ci(
    df: pd.DataFrame,
    outcome_col: str = "NUMBER_OFFERS",
    treatment_col: str = "is_group",
    stratum_col: str = "cem_stratum",
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> dict:
    """Bootstrap-CI und Cohen's d fuer CEM-ATE.

    Returns: dict mit ate, ci_lower, ci_upper, cohens_d, n_matched
    """
```

Run: `python -m pytest tests/analysis/test_h4_causal.py::TestEffectWithCI -v`

**Abhaengigkeiten:** Task 4

---

## Task 8: Notebook-Integration + Visualisierung

**Files:**
- Edit: `notebooks/08_full_sweep.ipynb` (neue Zellen nach H4-Section)

Zellen:
1. **CEM-Ergebnis:** Naive vs. CEM-ATE Vergleich
2. **Love-Plot:** SMD vor/nach Matching (Balkendiagramm)
3. **Forest-Plot:** Stratum-Level-Effekte mit CI
4. **Zusammenfassung:** Interpretation — Confounder oder kausaler Effekt?

Figuren: `fig_08_h4_love_plot.png`, `fig_08_h4_forest_plot.png`

Run: `python -m nbconvert --execute notebooks/08_full_sweep.ipynb`

**Abhaengigkeiten:** Tasks 4, 5, 7

---

## Abhaengigkeiten

```
Task 1 (Tests)      ──→ parallel zu Task 2
Task 2 (prepare)    ──→ Task 3, Task 6
Task 3 (coarsen)    ──→ Task 4
Task 4 (CEM-ATE)    ──→ Task 5, Task 7, Task 8
Task 6 (stratified) ──→ Task 8 (parallel zu 3-5)
Task 8 (Notebook)   ──→ braucht 4, 5, 7
```

## Risiken

1. **CEM-Datenverlust >60%:** Fallback auf Stratified Analysis (Task 6), schrittweises Matching
2. **Sparse Strata:** min_stratum_size=10 Filter, NUTS-2 statt NUTS-3
3. **Unbeobachtete Confounders:** Projektkomplexitaet nicht in TED → Sensitivity-Analyse quantifiziert

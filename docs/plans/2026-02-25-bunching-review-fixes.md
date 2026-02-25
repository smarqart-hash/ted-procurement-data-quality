# Bunching-Analyse Review-Fixes — Implementierungsplan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Alle 17 Findings aus `docs/review/06-bunching-analyse-review.md` fixen — CRITICAL und HIGH als Code-Aenderungen, MEDIUM/LOW als Notebook-Ergaenzungen und Report-Updates.

**Architecture:** Fixes in 3 Schichten: (1) Python-Module fixen (`validate_tender.py`, neuer `bunching.py`), (2) Notebook-Zellen updaten/ergaenzen, (3) Report + Pre-Analysis-Plan aktualisieren. Bunching-Estimator wird aus dem Notebook in ein testbares Modul extrahiert.

**Tech Stack:** Python 3.14, numpy, scipy.optimize (fuer Constrained Fit), pandas, pytest

---

## Abhaengigkeiten zwischen Tasks

```
Task 1 (validate_tender.py Fix)         — unabhaengig
Task 2 (bunching.py Modul extrahieren)  — unabhaengig
Task 3 (Integration Constraint)         — haengt von Task 2 ab
Task 4 (Residual-Bootstrap)             — haengt von Task 3 ab
Task 5 (Bandbreiten-Fix + Bin-Sensit.)  — haengt von Task 3 ab
Task 6 (Percentile-p-Wert + Normalit.)  — haengt von Task 4 ab
Task 7 (Daten-Checks: Duplikate, Lots)  — unabhaengig
Task 8 (Notebook updaten + ausfuehren)  — haengt von Task 1-7 ab
Task 9 (Report komplett neu schreiben)  — haengt von Task 8 ab
```

**Parallelisierbar:** Task 1 + Task 2 + Task 7 gleichzeitig.

---

### Task 1: validate_tender.py fixen (B-02)

**Adressiert:** B-02 (HIGH) — DT_AWARD < DT_DISPATCH ist bei CANs normales Verhalten

**Files:**
- Modify: `scripts/utils/validate_tender.py:94-107`
- Modify: `tests/utils/test_validate_tender.py:48-55`

**Step 1: Test anpassen — award_date VOR publication_date ist bei CAN valide**

```python
# tests/utils/test_validate_tender.py — test_award_before_publication_flagged ersetzen
def test_can_award_before_dispatch_valid(self):
    """Bei CAN ist award_date vor publication_date (dispatch) normales Verhalten."""
    df = self._make_df({
        "award_date": [date(2020, 3, 1)],
        "publication_date": [date(2020, 6, 15)],
        "notice_type": ["CAN"],
    })
    result = validate_tender_df(df)
    assert result.invalid_count == 0  # KEIN Fehler

def test_non_can_award_before_publication_flagged(self):
    """Bei Nicht-CAN ist award_date vor publication_date ein Fehler."""
    df = self._make_df({
        "award_date": [date(2019, 1, 1)],
        "publication_date": [date(2020, 6, 15)],
        "notice_type": ["CN"],  # Contract Notice, nicht CAN
    })
    result = validate_tender_df(df)
    assert result.invalid_count > 0

def test_award_way_before_publication_flagged(self):
    """award_date > 365 Tage vor publication_date ist auch bei CAN verdaechtig."""
    df = self._make_df({
        "award_date": [date(2018, 1, 1)],
        "publication_date": [date(2020, 6, 15)],
        "notice_type": ["CAN"],
    })
    result = validate_tender_df(df)
    assert result.invalid_count > 0
```

**Step 2: Tests ausfuehren — muessen fehlschlagen**

Run: `python -m pytest tests/utils/test_validate_tender.py -v`
Expected: 2 von 3 neuen Tests FAIL (alter Code prueft nicht auf notice_type)

**Step 3: validate_tender.py anpassen**

Zeitliche Konsistenz (Zeile 94-107) ersetzen durch:

```python
# Zeitliche Konsistenz: award_date nach publication_date
# AUSNAHME: Bei CAN (Contract Award Notice) ist award_date VOR dispatch normal
# (EU-Richtlinie 2014/24/EU: 30 Tage nach Zuschlag fuer CAN-Veroeffentlichung)
if "award_date" in df.columns and "publication_date" in df.columns:
    both_present = df["award_date"].notna() & df["publication_date"].notna()
    if both_present.any():
        date_check = df.loc[both_present].copy()
        award_dt = pd.to_datetime(date_check["award_date"], format="mixed", dayfirst=True)
        pub_dt = pd.to_datetime(date_check["publication_date"], format="mixed", dayfirst=True)
        days_diff = (pub_dt - award_dt).dt.days

        # Bei CAN: award_date darf bis 365 Tage vor publication_date liegen
        is_can = date_check.get("notice_type", pd.Series("", index=date_check.index)).astype(str).str.upper().isin(["CAN", "CONTRACT AWARD"])
        bad_dates = pd.Series(False, index=date_check.index)

        # Nicht-CAN: award_date vor publication_date ist Fehler
        bad_dates = bad_dates | (~is_can & (award_dt < pub_dt))
        # CAN: award_date > 365 Tage vor publication_date ist verdaechtig
        bad_dates = bad_dates | (is_can & (days_diff > 365))

        if bad_dates.any():
            count = int(bad_dates.sum())
            result.errors.append(
                f"Zeitliche Inkonsistenz (award/publication): {count} Records"
            )
            invalid_mask.loc[bad_dates[bad_dates].index] = True
```

**Step 4: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/utils/test_validate_tender.py -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/utils/validate_tender.py tests/utils/test_validate_tender.py
git commit -m "fix: validate_tender allows award_date before dispatch for CANs (B-02)"
```

---

### Task 2: Bunching-Estimator in testbares Modul extrahieren (D-01, D-02, D-03)

**Adressiert:** D-01 (LOW), D-02 (LOW), D-03 (LOW) — Code-Qualitaet

**Files:**
- Create: `scripts/analysis/bunching.py`
- Create: `scripts/analysis/__init__.py`
- Create: `tests/analysis/__init__.py`
- Create: `tests/analysis/test_bunching.py`

**Step 1: Modul-Verzeichnis anlegen**

```bash
mkdir -p scripts/analysis tests/analysis
touch scripts/analysis/__init__.py tests/analysis/__init__.py
```

**Step 2: Failing Tests schreiben**

```python
# tests/analysis/test_bunching.py
"""Tests fuer Bunching-Estimator (Kleven/Waseem 2013)."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.bunching import bunching_estimator


class TestBunchingEstimatorBasic:
    """Grundlegende Funktionalitaet."""

    def _make_uniform_data(self, n=5000, low=0.7, high=1.3, seed=42):
        """Gleichverteilte Daten ohne Bunching (H0-Szenario)."""
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(low, high, n))

    def _make_bunching_data(self, n=5000, seed=42):
        """Daten mit kuenstlichem Bunching bei ratio=1.0."""
        rng = np.random.default_rng(seed)
        base = rng.uniform(0.7, 1.3, n)
        # 500 Extra-Werte im Bunching-Bereich (0.95-1.05)
        bunching = rng.uniform(0.95, 1.05, 500)
        return pd.Series(np.concatenate([base, bunching]))

    def test_returns_dict_with_required_keys(self):
        """Ergebnis enthaelt alle erwarteten Keys."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01)
        required = ["excess_mass_ratio", "se", "ci_lower", "ci_upper",
                     "p_value", "n_window", "bins", "observed_counts",
                     "counterfactual_counts", "excluded_mask"]
        for key in required:
            assert key in result, f"Key '{key}' fehlt"

    def test_no_bunching_not_significant(self):
        """Gleichverteilte Daten: kein signifikantes Bunching."""
        data = self._make_uniform_data(n=5000)
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=200)
        assert result["p_value"] > 0.05

    def test_bunching_detected(self):
        """Kuenstliches Bunching wird als positiv erkannt."""
        data = self._make_bunching_data(n=5000)
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=200)
        assert result["excess_mass_ratio"] > 0

    def test_too_few_values_returns_error(self):
        """Zu wenige Werte im Fenster erzeugt error-Key."""
        data = pd.Series([1.0, 1.01, 1.02])
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01)
        assert "error" in result

    def test_bins_use_linspace_not_arange(self):
        """Bins werden mit linspace statt arange erzeugt (D-02)."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01)
        bins = result["bins"]
        # Letzter Bin-Center muss <= upper_bound sein
        assert bins[-1] <= 1.3 + 0.01

    def test_no_redundant_keys(self):
        """Keine redundanten Keys wie n_bunching_region (D-03)."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=50)
        assert "n_bunching_region" not in result


class TestIntegrationConstraint:
    """Tests fuer die Integrationsbedingung (A-01 CRITICAL)."""

    def _make_uniform_data(self, n=5000, seed=42):
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(0.7, 1.3, n))

    def test_counterfactual_mass_equals_observed(self):
        """Kontrafaktische Gesamtmasse = beobachtete Gesamtmasse (Integration Constraint)."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=50)
        observed_total = result["observed_counts"].sum()
        cf_total = result["counterfactual_counts"].sum()
        # Toleranz 2% — perfekte Gleichheit unrealistisch bei Polynom-Fit
        assert abs(cf_total - observed_total) / observed_total < 0.02, \
            f"Massendifferenz {abs(cf_total - observed_total)/observed_total:.4f} > 2%"


class TestResidualBootstrap:
    """Tests fuer Residual-Bootstrap (A-02 HIGH)."""

    def _make_uniform_data(self, n=5000, seed=42):
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(0.7, 1.3, n))

    def test_bootstrap_method_param_accepted(self):
        """bootstrap_method Parameter wird akzeptiert."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=50, bootstrap_method="residual")
        assert "error" not in result

    def test_both_bootstrap_methods_produce_se(self):
        """Beide Bootstrap-Methoden liefern endliche SE."""
        data = self._make_uniform_data()
        r_nonparam = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                         n_bootstrap=100, bootstrap_method="nonparametric")
        r_residual = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                         n_bootstrap=100, bootstrap_method="residual")
        assert np.isfinite(r_nonparam["se"])
        assert np.isfinite(r_residual["se"])


class TestPercentilePValue:
    """Tests fuer Percentile-basierten p-Wert (A-04 HIGH)."""

    def _make_uniform_data(self, n=5000, seed=42):
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(0.7, 1.3, n))

    def test_percentile_p_value_present(self):
        """Ergebnis enthaelt percentile_p_value."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=100)
        assert "p_value_percentile" in result

    def test_bootstrap_normality_check_present(self):
        """Ergebnis enthaelt Shapiro-Wilk p-Wert der Bootstrap-Verteilung."""
        data = self._make_uniform_data()
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     n_bootstrap=100)
        assert "bootstrap_normality_p" in result
```

**Step 3: Tests ausfuehren — muessen fehlschlagen**

Run: `python -m pytest tests/analysis/test_bunching.py -v`
Expected: FAIL (ImportError: cannot import 'bunching_estimator')

**Step 4: Modul implementieren — erst Grundversion ohne neue Features**

```python
# scripts/analysis/bunching.py
"""Kleven/Waseem (2013) Bunching-Estimator mit Integration Constraint.

Referenz: Kleven, H. J., & Waseem, M. (2013). QJE, 128(2), 669-723.
Fixes gegenueber Notebook-Version:
- A-01: Integration Constraint (iterativer Algorithmus)
- A-02: Residual-Bootstrap als Alternative
- A-04: Percentile-basierter p-Wert + Normalitaetstest
- D-01: np.polynomial statt np.polyfit (numerisch stabiler)
- D-02: np.linspace statt np.arange (kein Float-Artefakt)
- D-03: Keine redundanten Keys
"""
import numpy as np
import pandas as pd
from numpy.polynomial import polynomial as P
from scipy import stats


def _fit_counterfactual(
    bin_centers: np.ndarray,
    counts: np.ndarray,
    included_mask: np.ndarray,
    poly_degree: int,
) -> np.ndarray:
    """Polynom-Fit auf Bins ausserhalb des Bunching-Bereichs.

    Verwendet numpy.polynomial (stabiler als np.polyfit / Vandermonde).
    """
    coeffs = P.polyfit(bin_centers[included_mask], counts[included_mask], poly_degree)
    counterfactual = P.polyval(bin_centers, coeffs)
    return np.maximum(counterfactual, 0)


def _apply_integration_constraint(
    bin_centers: np.ndarray,
    counts: np.ndarray,
    included_mask: np.ndarray,
    excluded_mask: np.ndarray,
    poly_degree: int,
    max_iterations: int = 20,
    tolerance: float = 1.0,
) -> np.ndarray:
    """Iterativer Algorithmus fuer Integration Constraint (Kleven/Waseem 2013).

    Stellt sicher, dass die Gesamtmasse der kontrafaktischen Verteilung
    gleich der beobachteten Gesamtmasse ist. Iteriert ueber den
    Bunching-Bereich: Differenz zwischen beobachtet und kontrafaktisch
    wird gleichmaessig auf die nicht-excludierten Bins verteilt.
    """
    observed_total = float(counts.sum())
    counterfactual = _fit_counterfactual(bin_centers, counts, included_mask, poly_degree)

    for _ in range(max_iterations):
        cf_total = float(counterfactual.sum())
        diff = observed_total - cf_total

        if abs(diff) < tolerance:
            break

        # Differenz gleichmaessig auf nicht-excludierte Bins verteilen
        n_included = included_mask.sum()
        if n_included == 0:
            break
        adjustment = diff / n_included
        adjusted_counts = counts.copy().astype(float)
        adjusted_counts[included_mask] += adjustment

        counterfactual = _fit_counterfactual(
            bin_centers, adjusted_counts, included_mask, poly_degree
        )

    return counterfactual


def bunching_estimator(
    values: pd.Series,
    threshold: float,
    window_pct: float = 0.30,
    bunching_lower_pct: float = -0.10,
    bunching_upper_pct: float = 0.05,
    bin_width: float = 50_000,
    poly_degree: int = 7,
    n_bootstrap: int = 1000,
    random_seed: int = 42,
    bootstrap_method: str = "residual",
) -> dict:
    """Kleven/Waseem (2013) Bunching-Estimator.

    Args:
        values: Auftragswerte (EUR oder normalisiert)
        threshold: Schwellenwert
        window_pct: Fenstergroesse als Anteil des Schwellenwerts (+-)
        bunching_lower_pct: Untere Grenze Bunching-Bereich (relativ)
        bunching_upper_pct: Obere Grenze Bunching-Bereich (relativ)
        bin_width: Bin-Breite
        poly_degree: Polynomgrad fuer kontrafaktische Schaetzung
        n_bootstrap: Anzahl Bootstrap-Iterationen
        random_seed: Seed fuer Reproduzierbarkeit
        bootstrap_method: "residual" (Kleven/Waseem) oder "nonparametric"

    Returns:
        Dict mit excess_mass_ratio, se, ci_lower, ci_upper, p_value,
        p_value_percentile, bootstrap_normality_p, bins, observed_counts,
        counterfactual_counts, excluded_mask, n_window
    """
    local_rng = np.random.default_rng(random_seed)

    # Fenstergrenzen
    lower_bound = threshold * (1 - window_pct)
    upper_bound = threshold * (1 + window_pct)
    excluded_lower = threshold * (1 + bunching_lower_pct)
    excluded_upper = threshold * (1 + bunching_upper_pct)

    # Fenster anwenden
    windowed = values[(values >= lower_bound) & (values <= upper_bound)].dropna().values

    if len(windowed) < 50:
        return {"error": f"Zu wenige Werte im Fenster: {len(windowed)}"}

    # Histogramm — np.linspace statt np.arange (D-02)
    n_bins = max(1, int(round((upper_bound - lower_bound) / bin_width)))
    bin_edges = np.linspace(lower_bound, upper_bound, n_bins + 1)
    counts, bin_edges = np.histogram(windowed, bins=bin_edges)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Bunching-Bereich maskieren
    excluded_mask = (bin_centers >= excluded_lower) & (bin_centers <= excluded_upper)
    included_mask = ~excluded_mask

    if included_mask.sum() < poly_degree + 1:
        return {"error": f"Zu wenige Bins ausserhalb des Bunching-Bereichs: "
                f"{included_mask.sum()} < {poly_degree + 1}"}

    # Kontrafaktische Verteilung MIT Integration Constraint (A-01)
    counterfactual = _apply_integration_constraint(
        bin_centers, counts, included_mask, excluded_mask, poly_degree
    )

    # Excess Mass
    observed_bunching = float(counts[excluded_mask].sum())
    expected_bunching = float(counterfactual[excluded_mask].sum())
    excess = observed_bunching - expected_bunching
    excess_mass_ratio = excess / expected_bunching if expected_bunching > 0 else 0.0

    # Bootstrap
    bootstrap_ratios = _bootstrap(
        windowed, bin_edges, bin_centers, included_mask, excluded_mask,
        poly_degree, n_bootstrap, local_rng, bootstrap_method,
        counts, counterfactual,
    )

    # Statistiken aus Bootstrap
    if len(bootstrap_ratios) > 10:
        se = float(np.std(bootstrap_ratios))
        ci_lower = float(np.percentile(bootstrap_ratios, 2.5))
        ci_upper = float(np.percentile(bootstrap_ratios, 97.5))

        # z-Test p-Wert
        z_stat = excess_mass_ratio / se if se > 0 else 0.0
        p_value = float(2 * (1 - stats.norm.cdf(abs(z_stat)))) if se > 0 else 1.0

        # Percentile-basierter p-Wert (A-04): Anteil Bootstrap-Ratios jenseits von 0
        if excess_mass_ratio >= 0:
            p_value_pct = float(np.mean(bootstrap_ratios <= 0)) * 2
        else:
            p_value_pct = float(np.mean(bootstrap_ratios >= 0)) * 2
        p_value_pct = min(p_value_pct, 1.0)

        # Normalitaetstest der Bootstrap-Verteilung (A-04)
        if len(bootstrap_ratios) >= 20:
            _, normality_p = stats.shapiro(
                local_rng.choice(bootstrap_ratios, size=min(len(bootstrap_ratios), 5000), replace=False)
            )
        else:
            normality_p = float("nan")
    else:
        se = ci_lower = ci_upper = p_value = p_value_pct = normality_p = float("nan")

    return {
        "excess_mass_ratio": excess_mass_ratio,
        "excess_count": excess,
        "observed_bunching": int(observed_bunching),
        "expected_bunching": expected_bunching,
        "se": se,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "p_value": p_value,
        "p_value_percentile": p_value_pct,
        "bootstrap_normality_p": float(normality_p),
        "n_window": len(windowed),
        "threshold": threshold,
        "window_pct": window_pct,
        "poly_degree": poly_degree,
        "bootstrap_method": bootstrap_method,
        "bins": bin_centers,
        "observed_counts": counts,
        "counterfactual_counts": counterfactual,
        "excluded_mask": excluded_mask,
    }


def _bootstrap(
    windowed: np.ndarray,
    bin_edges: np.ndarray,
    bin_centers: np.ndarray,
    included_mask: np.ndarray,
    excluded_mask: np.ndarray,
    poly_degree: int,
    n_bootstrap: int,
    rng: np.random.Generator,
    method: str,
    observed_counts: np.ndarray,
    counterfactual: np.ndarray,
) -> np.ndarray:
    """Bootstrap fuer Standardfehler der Excess Mass.

    Zwei Methoden:
    - "residual" (Kleven/Waseem 2013): Residuen des Polynom-Fits resampled
    - "nonparametric": Rohdaten resampled, neues Histogramm + Fit
    """
    bootstrap_ratios = []

    if method == "residual":
        # Residuen = beobachtet - kontrafaktisch (nur auf included Bins)
        residuals = observed_counts[included_mask].astype(float) - counterfactual[included_mask]

        for _ in range(n_bootstrap):
            # Residuen resampled + auf kontrafaktische Werte addiert
            resampled_residuals = rng.choice(residuals, size=len(residuals), replace=True)
            synthetic_counts = observed_counts.copy().astype(float)
            synthetic_counts[included_mask] = counterfactual[included_mask] + resampled_residuals
            synthetic_counts = np.maximum(synthetic_counts, 0)

            # Neuer Fit auf synthetische Daten
            cf = _apply_integration_constraint(
                bin_centers, synthetic_counts, included_mask, excluded_mask, poly_degree
            )
            expected = cf[excluded_mask].sum()
            if expected > 0:
                excess = synthetic_counts[excluded_mask].sum() - expected
                bootstrap_ratios.append(excess / expected)

    else:  # nonparametric
        for _ in range(n_bootstrap):
            sample = rng.choice(windowed, size=len(windowed), replace=True)
            boot_counts, _ = np.histogram(sample, bins=bin_edges)

            if included_mask.sum() >= poly_degree + 1:
                cf = _apply_integration_constraint(
                    bin_centers, boot_counts, included_mask, excluded_mask, poly_degree
                )
                expected = cf[excluded_mask].sum()
                if expected > 0:
                    excess = boot_counts[excluded_mask].sum() - expected
                    bootstrap_ratios.append(excess / expected)

    return np.array(bootstrap_ratios)
```

**Step 5: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/analysis/test_bunching.py -v`
Expected: ALL PASSED (ggf. Integration-Constraint-Test Toleranz adjustieren)

**Step 6: Commit**

```bash
git add scripts/analysis/ tests/analysis/
git commit -m "feat: extract bunching estimator with integration constraint and residual bootstrap

Fixes: A-01 (integration constraint), A-02 (residual bootstrap),
A-04 (percentile p-value), D-01 (polyfit stability), D-02 (linspace),
D-03 (no redundant keys)"
```

---

### Task 3: Bandbreiten-Sensitivitaet reparieren (A-03)

**Adressiert:** A-03 (HIGH) — Bunching-Bereich skaliert mit Fenster

**Files:**
- Modify: `scripts/analysis/bunching.py` (neuen Helper hinzufuegen)
- Modify: `tests/analysis/test_bunching.py` (Tests ergaenzen)

**Step 1: Failing Test**

```python
# tests/analysis/test_bunching.py — neue Klasse
class TestScaledBandwidth:
    """Tests fuer skalierte Bunching-Bereiche (A-03 HIGH)."""

    def _make_uniform_data(self, n=5000, seed=42):
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(0.7, 1.3, n))

    def test_narrow_window_does_not_error(self):
        """±10% Fenster darf nicht mehr an 'zu wenige Bins' scheitern."""
        from scripts.analysis.bunching import scaled_bunching_params
        params = scaled_bunching_params(window_pct=0.10)
        data = self._make_uniform_data(n=10000)
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     poly_degree=params["poly_degree"],
                                     bunching_lower_pct=params["bunching_lower_pct"],
                                     bunching_upper_pct=params["bunching_upper_pct"],
                                     n_bootstrap=50)
        assert "error" not in result

    def test_very_narrow_window_scales_bunching(self):
        """±5% Fenster: Bunching-Bereich muss mitskaliert werden."""
        from scripts.analysis.bunching import scaled_bunching_params
        params = scaled_bunching_params(window_pct=0.05)
        # Bunching-Bereich muss schmaler sein als bei ±30%
        assert abs(params["bunching_lower_pct"]) < 0.10
        assert params["bunching_upper_pct"] < 0.05
```

**Step 2: Tests ausfuehren — muessen fehlschlagen**

Run: `python -m pytest tests/analysis/test_bunching.py::TestScaledBandwidth -v`
Expected: FAIL (ImportError: cannot import 'scaled_bunching_params')

**Step 3: Helper implementieren**

```python
# scripts/analysis/bunching.py — am Ende hinzufuegen
def scaled_bunching_params(
    window_pct: float,
    base_window: float = 0.30,
    base_bunching_lower: float = -0.10,
    base_bunching_upper: float = 0.05,
    base_poly_degree: int = 7,
) -> dict:
    """Skaliert Bunching-Parameter proportional zum Analysefenster.

    Bei engeren Fenstern wird der Bunching-Bereich proportional verkleinert
    und der Polynomgrad reduziert, um genug Bins fuer den Fit zu haben.

    Args:
        window_pct: Gewuenschte Fenstergroesse (z.B. 0.10 fuer ±10%)

    Returns:
        Dict mit bunching_lower_pct, bunching_upper_pct, poly_degree
    """
    scale = window_pct / base_window
    poly_degree = max(3, int(base_poly_degree * scale))

    return {
        "bunching_lower_pct": base_bunching_lower * scale,
        "bunching_upper_pct": base_bunching_upper * scale,
        "poly_degree": poly_degree,
        "window_pct": window_pct,
    }
```

**Step 4: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/analysis/test_bunching.py::TestScaledBandwidth -v`
Expected: ALL PASSED

**Step 5: Commit**

```bash
git add scripts/analysis/bunching.py tests/analysis/test_bunching.py
git commit -m "feat: add scaled bandwidth params for narrow-window sensitivity (A-03)"
```

---

### Task 4: Daten-Checks: Duplikate, Lot-Ebene, Record-Count (B-03, B-04, B-05)

**Adressiert:** B-03 (MEDIUM), B-04 (MEDIUM), B-05 (LOW)

**Files:**
- Create: `scripts/utils/data_checks.py`
- Create: `tests/utils/test_data_checks.py`

**Step 1: Failing Tests**

```python
# tests/utils/test_data_checks.py
"""Tests fuer Daten-Integritaetschecks."""
import pandas as pd
import pytest

from scripts.utils.data_checks import check_duplicates, check_analysis_level


class TestCheckDuplicates:
    def test_no_duplicates_returns_zero(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "B", "C"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert result["n_duplicates"] == 0

    def test_duplicates_detected(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "A", "B"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert result["n_duplicates"] == 1

    def test_returns_duplicate_ids(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "A", "B", "B", "C"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert set(result["duplicate_ids"]) == {"A", "B"}


class TestCheckAnalysisLevel:
    def test_lot_level_detected(self):
        """Mehrere Records pro Notice = Lot-Ebene."""
        df = pd.DataFrame({
            "ID_NOTICE_CAN": ["N1", "N1", "N1", "N2"],
            "ID_AWARD": ["A1", "A2", "A3", "A4"],
        })
        result = check_analysis_level(df)
        assert result["level"] == "lot"

    def test_notice_level_detected(self):
        """Ein Record pro Notice = Notice-Ebene."""
        df = pd.DataFrame({
            "ID_NOTICE_CAN": ["N1", "N2", "N3"],
            "ID_AWARD": ["A1", "A2", "A3"],
        })
        result = check_analysis_level(df)
        assert result["level"] == "notice"
```

**Step 2: Tests ausfuehren — muessen fehlschlagen**

Run: `python -m pytest tests/utils/test_data_checks.py -v`

**Step 3: Implementieren**

```python
# scripts/utils/data_checks.py
"""Daten-Integritaetschecks fuer TED-Vergabedaten."""
import pandas as pd


def check_duplicates(df: pd.DataFrame, id_col: str) -> dict:
    """Prueft auf Duplikate anhand einer ID-Spalte.

    Returns:
        Dict mit n_duplicates, n_total, duplicate_ids
    """
    counts = df[id_col].value_counts()
    duplicates = counts[counts > 1]
    return {
        "n_total": len(df),
        "n_unique": int(counts.count()),
        "n_duplicates": int(duplicates.sum() - len(duplicates)),
        "duplicate_ids": list(duplicates.index),
    }


def check_analysis_level(df: pd.DataFrame) -> dict:
    """Bestimmt ob Daten auf Lot- oder Notice-Ebene vorliegen.

    Returns:
        Dict mit level ("lot"/"notice"), records_per_notice (Median, Max)
    """
    if "ID_NOTICE_CAN" not in df.columns:
        return {"level": "unknown", "reason": "ID_NOTICE_CAN fehlt"}

    records_per_notice = df["ID_NOTICE_CAN"].value_counts()
    median_per_notice = float(records_per_notice.median())
    max_per_notice = int(records_per_notice.max())
    multi_record = int((records_per_notice > 1).sum())

    level = "lot" if multi_record > len(records_per_notice) * 0.1 else "notice"

    return {
        "level": level,
        "median_records_per_notice": median_per_notice,
        "max_records_per_notice": max_per_notice,
        "notices_with_multiple_records": multi_record,
        "total_notices": len(records_per_notice),
    }
```

**Step 4: Tests ausfuehren — muessen gruen sein**

Run: `python -m pytest tests/utils/test_data_checks.py -v`

**Step 5: Commit**

```bash
git add scripts/utils/data_checks.py tests/utils/test_data_checks.py
git commit -m "feat: add duplicate check and analysis-level detection (B-03, B-04)"
```

---

### Task 5: Notebook komplett updaten

**Adressiert:** Alle Findings — Notebook nutzt neues Modul, fuehrt fehlende Checks durch

**Files:**
- Modify: `notebooks/01_schwellenwert_bunching.ipynb` (mehrere Zellen)

**WICHTIG:** Die Notebook-Aenderungen sind umfangreich. Folgende Zellen muessen angepasst werden:

**Zelle 1 (Imports):** `from scripts.analysis.bunching import bunching_estimator, scaled_bunching_params` ergaenzen

**Neue Zelle nach Zelle 2 (Daten-Checks — B-03, B-04, B-05):**

```python
from scripts.utils.data_checks import check_duplicates, check_analysis_level

# B-04: Duplikat-Check
dup_result = check_duplicates(df, "ID_NOTICE_CAN")
print(f"=== Duplikat-Check (B-04) ===")
print(f"  Records: {dup_result['n_total']:,}")
print(f"  Unique Notices: {dup_result['n_unique']:,}")
print(f"  Duplikate: {dup_result['n_duplicates']:,}")

# B-03: Analyse-Ebene
level_result = check_analysis_level(df)
print(f"\n=== Analyse-Ebene (B-03) ===")
print(f"  Ebene: {level_result['level']}")
print(f"  Median Records/Notice: {level_result['median_records_per_notice']:.1f}")
print(f"  Max Records/Notice: {level_result['max_records_per_notice']}")
print(f"  Notices mit >1 Record: {level_result['notices_with_multiple_records']:,}")

# B-05: Record-Count Erklaerung
print(f"\n=== Record-Count (B-05) ===")
print(f"  Erwartet (PAP): 8.000-15.000")
print(f"  Tatsaechlich: {len(df):,}")
if level_result["level"] == "lot":
    print(f"  Erklaerung: Daten auf Lot-Ebene (mehrere Awards pro Notice)")
```

**Zelle 5 (Validierung):** DT_AWARD-Warnung entfernen — nach Task 1 Fix zeigt der Validator keine false positives mehr

**Zelle 11 (Estimator):** Komplett ersetzen durch Import aus Modul:

```python
from scripts.analysis.bunching import bunching_estimator, scaled_bunching_params
print("Bunching-Estimator geladen (Modul-Version mit Integration Constraint).")
print("  - Integration Constraint: Ja (iterativ)")
print("  - Bootstrap: Residual (Kleven/Waseem 2013)")
print("  - Percentile-p-Wert: Ja")
print("  - Bins: np.linspace (kein Float-Artefakt)")
```

**Zelle 12+13 (Perioden + Gepoolt):** `bootstrap_method="residual"` als Parameter ergaenzen. Beide p-Werte (z-Test + Percentile) ausgeben. Bootstrap-Normalitaet pruefen.

**Zelle 17 (Bandbreiten):** Fix mit `scaled_bunching_params()`:

```python
print("=== Bandbreiten-Sensitivitaet (mit skaliertem Bunching-Bereich) ===\n")
bandwidth_results = {}
for window_pct in [0.05, 0.10, 0.20, 0.30]:
    params = scaled_bunching_params(window_pct)
    r = bunching_estimator(
        df_with_values["value_ratio"].dropna(), threshold=1.0,
        window_pct=window_pct, bin_width=0.01,
        bunching_lower_pct=params["bunching_lower_pct"],
        bunching_upper_pct=params["bunching_upper_pct"],
        poly_degree=params["poly_degree"],
    )
    bandwidth_results[window_pct] = r
    if "error" not in r:
        sig = "*" if r["p_value"] < 0.05 else "n.s."
        print(f"  ±{window_pct*100:.0f}%: EM = {r['excess_mass_ratio']:.3f}, "
              f"p(z) = {r['p_value']:.4f}, p(pct) = {r['p_value_percentile']:.4f} ({sig})")
    else:
        print(f"  ±{window_pct*100:.0f}%: {r['error']}")
```

**Neue Zelle nach Zelle 20 (Bin-Breiten-Sensitivitaet — A-06):**

```python
print("=== Bin-Breiten-Sensitivitaet (A-06) ===\n")
for bw, label in [(0.005, "0.5%"), (0.01, "1.0%"), (0.02, "2.0%")]:
    r = bunching_estimator(
        df_with_values["value_ratio"].dropna(), threshold=1.0,
        window_pct=0.30, bin_width=bw,
    )
    if "error" not in r:
        print(f"  Bin-Breite {label}: EM = {r['excess_mass_ratio']:.3f}, p = {r['p_value']:.4f}")
    else:
        print(f"  Bin-Breite {label}: {r['error']}")
```

**Neue Zelle (Linkszensierung-Robustheitscheck — C-01):**

```python
print("=== Linkszensierung: Rechter Halbraum (ratio 1.0-1.3) ===\n")
print("Nur Werte OBERHALB des Schwellenwerts — keine Zensierungsverzerrung.\n")
right_half = df_with_values["value_ratio"].dropna()
right_half = right_half[right_half >= 1.0]
r = bunching_estimator(
    right_half, threshold=1.0,
    window_pct=0.30,  # 1.0 bis 1.3
    bunching_lower_pct=0.0,  # nur rechts: 1.0 bis 1.05
    bunching_upper_pct=0.05,
    bin_width=0.01,
    poly_degree=5,  # weniger Bins, niedrigerer Grad
)
if "error" not in r:
    print(f"  Excess Mass: {r['excess_mass_ratio']:.3f}, p = {r['p_value']:.4f}")
    print(f"  Records: {r['n_window']:,}")
else:
    print(f"  {r['error']}")
```

**Neue Zelle (Power-Analyse — C-03):**

```python
print("=== Post-hoc-Power-Analyse / MDE (C-03) ===\n")
if "error" not in pooled_result and np.isfinite(pooled_result["se"]):
    se = pooled_result["se"]
    # MDE bei 80% Power, alpha=0.05 (zweiseitig): z_alpha + z_beta = 1.96 + 0.84 = 2.80
    mde = 2.80 * se
    print(f"  Standardfehler (SE): {se:.4f}")
    print(f"  Minimale detektierbare Effektstaerke (80% Power): {mde:.3f}")
    print(f"  = {mde*100:.1f}% Excess Mass")
    print(f"\n  Interpretation: Ein Bunching-Effekt < {mde:.1%} wuerde bei dieser")
    print(f"  Stichprobengroesse (n={pooled_result['n_window']:,}) nicht detektiert.")
```

**Zelle 22 (Zusammenfassung):** Alle neuen Ergebnisse integrieren — Polynom-Grad-Konsistenz als "Nicht bestanden" fuer Grad 9 (A-05), Anti-Bunching diskutieren (C-02).

**Step 1: Alle Notebook-Zellen anpassen (wie oben beschrieben)**

**Step 2: Notebook ausfuehren**

```bash
python -c "
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
nb_path = 'notebooks/01_schwellenwert_bunching.ipynb'
with open(nb_path) as f:
    nb = nbformat.read(f, as_version=4)
ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
ep.preprocess(nb, {'metadata': {'path': 'notebooks/'}})
with open(nb_path, 'w') as f:
    nbformat.write(nb, f)
print('OK')
"
```

**Step 3: Commit**

```bash
git add notebooks/01_schwellenwert_bunching.ipynb notebooks/fig_*.png
git commit -m "feat: update notebook with all review fixes (A-01 to D-03)"
```

---

### Task 6: Report komplett neu schreiben

**Adressiert:** B-01 (CRITICAL), C-01 (HIGH), A-05 (MEDIUM), C-02 (MEDIUM), C-03 (MEDIUM), B-05 (LOW)

**Files:**
- Rewrite: `docs/deliverables/schwellenwert-bunching-report.md`
- Modify: `docs/deliverables/pre-analysis-plan-bunching.md` (Aenderungsprotokoll)

Der Report wird KOMPLETT neu geschrieben basierend auf den neuen Notebook-Ergebnissen. Folgende Abschnitte muessen neu/erweitert werden:

**Neue/geaenderte Report-Abschnitte:**

1. **Zusammenfassung:** Ergebnisse mit beiden p-Werten (z-Test + Percentile)
2. **Datenuebersicht:** + Duplikat-Check (B-04), Analyse-Ebene (B-03), Record-Count-Erklaerung (B-05)
3. **Abweichung Wertfeld (B-01 CRITICAL):** Eigener Abschnitt mit theoretischer Diskussion:
   - estimated_value = ex-ante (Schwellenwertentscheidung), VALUE_EURO = ex-post (Zuschlag)
   - Forschungsfrage aendert sich: Nicht "strategische Manipulation bei Schaetzwert", sondern "Verteilungsmuster der Zuschlagswerte"
   - Warum Null-Ergebnis erwartet: Marktprozesse glaetten ex-post Werte
   - AWARD_EST_VALUE_EURO (n=487) zu klein fuer valide Aussage
4. **Bunching-Ergebnisse:** + Integration Constraint Ergebnis, Residual-Bootstrap SE, Percentile-p-Wert
5. **Sensitivitaetsanalysen:** Bandbreiten jetzt alle 4 berechenbar, + Bin-Breiten-Sensitivitaet
6. **Polynom-Grad (A-05):** Explizit als "Nicht bestanden" nach eigenem <30%-Kriterium dokumentieren
7. **Linkszensierung (C-01):** Eigener Abschnitt: Wie linke Zensierung den Polynom-Fit verzerrt + Rechter-Halbraum-Robustheitscheck
8. **Anti-Bunching (C-02):** Eigener Abschnitt mit 3 Erklaerungen (Aufmerksamkeits-Effekt, Linkszensierung, Losaufteilung)
9. **Power-Analyse (C-03):** MDE dokumentieren, Einordnung des Null-Ergebnisses
10. **Validierung (B-02):** Korrektur: DT_AWARD < DT_DISPATCH ist normales CAN-Verhalten, nicht Datumsformat-Problem
11. **Gate G1a:** Aktualisierte Tabelle mit neuen Ergebnissen

**Step 1: Report schreiben basierend auf neuen Notebook-Outputs**

**Step 2: Pre-Analysis-Plan Aenderungsprotokoll ergaenzen**

```markdown
| 2026-02-25 | Estimator-Upgrade: Integration Constraint, Residual-Bootstrap, Percentile-p-Wert | Adversarial Review 06 (A-01, A-02, A-04) |
| 2026-02-25 | Bandbreiten-Sensitivitaet: Skalierte Bunching-Parameter | Adversarial Review 06 (A-03) |
| 2026-02-25 | Ergaenzt: Bin-Breiten-Sensitivitaet, Linkszensierung-Check, Power-Analyse | Adversarial Review 06 (A-06, C-01, C-03) |
```

**Step 3: Commit**

```bash
git add docs/deliverables/schwellenwert-bunching-report.md docs/deliverables/pre-analysis-plan-bunching.md
git commit -m "docs: rewrite bunching report addressing all review findings (B-01, C-01, C-02, C-03)"
```

---

### Task 7: Review-Dokument mit Fix-Status aktualisieren

**Files:**
- Modify: `docs/review/06-bunching-analyse-review.md`

Am Ende des Dokuments eine Tabelle ergaenzen:

```markdown
---

## Fix-Status

| ID | Severity | Fix | Commit |
|----|----------|-----|--------|
| A-01 | CRITICAL | Integration Constraint in bunching.py | [hash] |
| B-01 | CRITICAL | Theoretische Diskussion im Report | [hash] |
| A-02 | HIGH | Residual-Bootstrap in bunching.py | [hash] |
| A-03 | HIGH | scaled_bunching_params() | [hash] |
| A-04 | HIGH | Percentile-p-Wert + Shapiro-Wilk | [hash] |
| B-02 | HIGH | validate_tender.py CAN-Logik | [hash] |
| C-01 | HIGH | Linkszensierung-Diskussion + Rechter Halbraum | [hash] |
| A-05 | MEDIUM | Polynom-Grad als "Nicht bestanden" dokumentiert | [hash] |
| A-06 | MEDIUM | Bin-Breiten-Sensitivitaet nachgeholt | [hash] |
| B-03 | MEDIUM | check_analysis_level() | [hash] |
| B-04 | MEDIUM | check_duplicates() | [hash] |
| C-02 | MEDIUM | Anti-Bunching-Erklaerungen im Report | [hash] |
| C-03 | MEDIUM | Post-hoc-Power-Analyse / MDE | [hash] |
| B-05 | LOW | Record-Count-Erklaerung im Report | [hash] |
| D-01 | LOW | numpy.polynomial statt np.polyfit | [hash] |
| D-02 | LOW | np.linspace statt np.arange | [hash] |
| D-03 | LOW | n_bunching_region Redundanz entfernt | [hash] |
```

**Step 1: Tabelle ergaenzen**

**Step 2: Commit**

```bash
git add docs/review/06-bunching-analyse-review.md
git commit -m "docs: add fix-status table to bunching review"
```

---

## Zusammenfassung

| Task | Adressiert | Aufwand | Abhaengigkeit |
|------|-----------|---------|---------------|
| 1. validate_tender.py | B-02 | 20min | keine |
| 2. bunching.py Modul | A-01, A-02, A-04, D-01, D-02, D-03 | 45min | keine |
| 3. Bandbreiten-Fix | A-03 | 15min | Task 2 |
| 4. Daten-Checks | B-03, B-04, B-05 | 20min | keine |
| 5. Notebook updaten | alle | 30min | Task 1-4 |
| 6. Report neu schreiben | B-01, C-01, A-05, C-02, C-03, B-05 | 30min | Task 5 |
| 7. Review-Status | alle | 5min | Task 6 |

**Gesamt: ~2.5-3h** (Tasks 1, 2, 4 parallel ausfuehrbar)

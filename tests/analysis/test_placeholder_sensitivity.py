"""Tests fuer Platzhalter-Schwellenwert-Sensitivitaetsanalyse.

RED-Phase: Tests definieren erwartetes Verhalten fuer
run_value_threshold_sensitivity() — verschiedene Cutoffs (<1, <10, <100, <1000)
und deren Auswirkung auf PH-Rate und Score-Verteilung.
"""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.placeholder_sensitivity import (
    run_value_threshold_sensitivity,
)


def _make_test_data(n=1000, seed=42):
    """Erzeugt synthetische TED-Daten mit bekannter Platzhalter-Verteilung.

    Verteilung:
    - 100x 0.01 EUR (10%)
    - 50x 1.00 EUR (5%)
    - 10x 50.00 EUR (1%)
    - 840x 100_000-50_000_000 EUR (84%)
    """
    rng = np.random.default_rng(seed)

    values = np.concatenate([
        np.full(100, 0.01),
        np.full(50, 1.00),
        np.full(10, 50.00),
        rng.uniform(100_000, 50_000_000, 840),
    ])
    rng.shuffle(values)

    return pd.DataFrame({
        "VALUE_EURO": values,
        "ISO_COUNTRY_CODE": "DE",
        "CPV": rng.choice(["45210000", "45310000"], n),
    })


class TestRunValueThresholdSensitivity:
    """Schwellenwert-Sensitivitaet fuer Platzhalter-Filter."""

    def test_returns_dataframe(self):
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df)
        assert isinstance(result, pd.DataFrame)

    def test_expected_columns(self):
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df)
        expected_cols = {
            "threshold",
            "n_affected",
            "pct_affected",
            "pct_bimodal",
        }
        assert expected_cols.issubset(set(result.columns))

    def test_default_thresholds(self):
        """Standard-Cutoffs: 1, 10, 100, 1000."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df)
        assert list(result["threshold"]) == [1, 10, 100, 1000]

    def test_custom_thresholds(self):
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df, thresholds=[5, 50])
        assert list(result["threshold"]) == [5, 50]

    def test_n_affected_monotonic(self):
        """n_affected muss monoton steigen mit threshold."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df)
        n_vals = result["n_affected"].tolist()
        assert n_vals == sorted(n_vals), (
            f"n_affected nicht monoton steigend: {n_vals}"
        )

    def test_pct_affected_between_0_and_1(self):
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df)
        assert (result["pct_affected"] >= 0).all()
        assert (result["pct_affected"] <= 1).all()

    def test_known_values_threshold_1(self):
        """Bei Cutoff <1: nur 0.01 EUR (100 von 1000 = 10%)."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df, thresholds=[1])
        row = result.iloc[0]
        assert row["n_affected"] == 100
        assert abs(row["pct_affected"] - 0.10) < 0.001

    def test_known_values_threshold_10(self):
        """Bei Cutoff <10: 0.01 + 1.00 (150 von 1000 = 15%)."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df, thresholds=[10])
        row = result.iloc[0]
        assert row["n_affected"] == 150
        assert abs(row["pct_affected"] - 0.15) < 0.001

    def test_known_values_threshold_100(self):
        """Bei Cutoff <100: 0.01 + 1.00 + 50.00 (160 von 1000 = 16%)."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df, thresholds=[100])
        row = result.iloc[0]
        assert row["n_affected"] == 160
        assert abs(row["pct_affected"] - 0.16) < 0.001

    def test_bimodal_pct_at_threshold_100(self):
        """Bei Cutoff <100: 150/160 = 93.75% sind exakt 0.01 oder 1.00."""
        df = _make_test_data()
        result = run_value_threshold_sensitivity(df, thresholds=[100])
        row = result.iloc[0]
        expected_bimodal = 150 / 160  # 0.9375
        assert abs(row["pct_bimodal"] - expected_bimodal) < 0.001

    def test_empty_dataframe(self):
        """Leerer DataFrame -> leeres Ergebnis."""
        df = pd.DataFrame(columns=["VALUE_EURO", "ISO_COUNTRY_CODE", "CPV"])
        result = run_value_threshold_sensitivity(df)
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0  # Zeilen fuer jeden Threshold, aber n_affected=0
        assert (result["n_affected"] == 0).all()

    def test_no_placeholders(self):
        """Daten ohne Platzhalter -> n_affected=0 fuer niedrige Thresholds."""
        rng = np.random.default_rng(42)
        df = pd.DataFrame({
            "VALUE_EURO": rng.uniform(100_000, 50_000_000, 500),
            "ISO_COUNTRY_CODE": "FR",
            "CPV": "45210000",
        })
        result = run_value_threshold_sensitivity(df, thresholds=[1, 10, 100])
        assert (result["n_affected"] == 0).all()
        assert (result["pct_affected"] == 0.0).all()

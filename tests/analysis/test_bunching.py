# tests/analysis/test_bunching.py
"""Tests fuer Bunching-Estimator (Kleven/Waseem 2013)."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.bunching import bunching_estimator, scaled_bunching_params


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


class TestScaledBandwidth:
    """Tests fuer skalierte Bunching-Bereiche (A-03 HIGH)."""

    def _make_uniform_data(self, n=5000, seed=42):
        rng = np.random.default_rng(seed)
        return pd.Series(rng.uniform(0.7, 1.3, n))

    def test_narrow_window_does_not_error(self):
        """+-10% Fenster darf nicht an 'zu wenige Bins' scheitern."""
        params = scaled_bunching_params(window_pct=0.10)
        data = self._make_uniform_data(n=10000)
        result = bunching_estimator(data, threshold=1.0, bin_width=0.01,
                                     poly_degree=params["poly_degree"],
                                     bunching_lower_pct=params["bunching_lower_pct"],
                                     bunching_upper_pct=params["bunching_upper_pct"],
                                     n_bootstrap=50)
        assert "error" not in result

    def test_very_narrow_window_scales_bunching(self):
        """+-5% Fenster: Bunching-Bereich muss mitskaliert werden."""
        params = scaled_bunching_params(window_pct=0.05)
        # Bunching-Bereich muss schmaler sein als bei +-30%
        assert abs(params["bunching_lower_pct"]) < 0.10
        assert params["bunching_upper_pct"] < 0.05

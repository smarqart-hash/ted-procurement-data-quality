"""Tests fuer Laendervergleich: Platzhalter-Raten in EU-Laendern."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.country_comparison import (
    compute_placeholder_rate,
    compute_placeholder_patterns,
    compare_countries,
    compute_mde_proportion,
    compute_wilson_ci,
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

    def test_large_dataset(self):
        """Vergleich mit grossen Datensaetzen (Vollpopulation-Simulation)."""
        dfs = {
            "DE": _make_country_data(10000, "DE", 0.165, seed=1),
            "FR": _make_country_data(5000, "FR", 0.0, seed=2),
            "IT": _make_country_data(5000, "IT", 0.0, seed=3),
            "ES": _make_country_data(5000, "ES", 0.0, seed=4),
        }
        result = compare_countries(dfs, threshold=100)
        assert len(result) == 4
        # DE sollte hoechste Rate haben
        assert result.iloc[0]["country"] == "DE"
        # FR/IT/ES sollten 0% haben
        non_de = result[result["country"] != "DE"]
        assert (non_de["placeholder_rate"] == 0.0).all()


class TestComputeMdeProportion:
    """Minimal Detectable Effect fuer Proportions-Vergleich."""

    def test_returns_float(self):
        result = compute_mde_proportion(n=50)
        assert isinstance(result, float)

    def test_mde_positive(self):
        result = compute_mde_proportion(n=50)
        assert result > 0

    def test_mde_decreases_with_n(self):
        """Groesseres n -> kleineres MDE."""
        mde_50 = compute_mde_proportion(n=50)
        mde_500 = compute_mde_proportion(n=500)
        mde_5000 = compute_mde_proportion(n=5000)
        assert mde_50 > mde_500 > mde_5000

    def test_mde_at_n50_plausible(self):
        """Bei n=50, alpha=0.05, power=0.8, p0=0: MDE ~3% (1+ Treffer noetig)."""
        mde = compute_mde_proportion(n=50, alpha=0.05, power=0.8)
        # Bei p0=0: k_crit=1, 80% Power bei p1~3.2%
        assert 0.01 < mde < 0.10

    def test_mde_at_n5000_small(self):
        """Bei n=5000: MDE sollte <3% sein."""
        mde = compute_mde_proportion(n=5000, alpha=0.05, power=0.8)
        assert mde < 0.03


class TestComputeWilsonCi:
    """Wilson-Konfidenzintervall fuer Proportionen."""

    def test_returns_tuple(self):
        lower, upper = compute_wilson_ci(k=0, n=50)
        assert isinstance(lower, float)
        assert isinstance(upper, float)

    def test_zero_successes(self):
        """0 Treffer bei n=50: CI beginnt bei 0."""
        lower, upper = compute_wilson_ci(k=0, n=50)
        assert lower == 0.0
        assert 0.0 < upper < 0.10

    def test_all_successes(self):
        """Alle Treffer: CI endet bei 1."""
        lower, upper = compute_wilson_ci(k=50, n=50)
        assert upper == 1.0
        assert lower > 0.90

    def test_known_value(self):
        """0 von 150 -> CI obere Grenze ~2.5% (wie im Paper)."""
        lower, upper = compute_wilson_ci(k=0, n=150)
        assert lower == 0.0
        assert abs(upper - 0.025) < 0.005  # ~2.5% wie im Paper

    def test_ci_contains_point_estimate(self):
        """CI muss den Punktschaetzer enthalten."""
        lower, upper = compute_wilson_ci(k=10, n=100)
        point = 10 / 100
        assert lower <= point <= upper

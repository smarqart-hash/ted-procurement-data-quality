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

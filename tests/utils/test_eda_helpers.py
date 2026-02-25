"""Tests fuer EDA-Hilfsfunktionen."""

import pandas as pd
import pytest

from scripts.utils.eda_helpers import (
    compute_cpv_distribution,
    compute_null_matrix,
    compute_yearly_coverage,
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
        df = pd.DataFrame(
            {
                "YEAR": [2020, 2020, 2021],
                "val": [1.0, None, 3.0],
            }
        )
        result = compute_yearly_coverage(df, "val", "YEAR")
        assert result.loc[2020] == pytest.approx(0.5)
        assert result.loc[2021] == pytest.approx(1.0)

    def test_all_null_year(self):
        df = pd.DataFrame(
            {
                "YEAR": [2020, 2020],
                "val": [None, None],
            }
        )
        result = compute_yearly_coverage(df, "val", "YEAR")
        assert result.loc[2020] == pytest.approx(0.0)


class TestComputeCpvDistribution:
    """CPV-Unterkategorie-Verteilung."""

    def test_cpv_prefix_grouping(self):
        df = pd.DataFrame(
            {
                "CPV": ["45210000", "45210000", "45233120", "45110000"],
            }
        )
        result = compute_cpv_distribution(df, "CPV", prefix_len=5)
        assert len(result) == 3  # 45210, 45233, 45110
        assert result.iloc[0] == 2  # 45210 hat 2

    def test_custom_prefix_len(self):
        df = pd.DataFrame(
            {
                "CPV": ["45210000", "45233120", "45110000"],
            }
        )
        result = compute_cpv_distribution(df, "CPV", prefix_len=3)
        # 451: 1, 452: 2
        assert len(result) == 2
        assert result.iloc[0] == 2

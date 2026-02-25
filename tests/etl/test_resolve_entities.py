"""Tests fuer Entity Resolution Pipeline."""

import numpy as np
import pandas as pd

from scripts.etl.resolve_entities import (
    EntityResolutionResult,
    resolve_buyers,
    resolve_suppliers,
)


class TestResolveBuyers:
    """Buyer-Deduplizierung."""

    def _make_df(self, n: int = 20) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "CAE_NAME": [
                    "Stadt Berlin",
                    "Stadt Berlin",
                    "stadt berlin",
                    "München GmbH",
                    "Muenchen GmbH",
                ]
                + [f"Buyer_{i}" for i in range(n - 5)],
            }
        )

    def test_returns_result(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert isinstance(result, EntityResolutionResult)

    def test_reduces_unique_count(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert result.n_clusters < result.n_input

    def test_mapping_has_all_names(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert len(result.mapping) == df["CAE_NAME"].nunique()

    def test_mapping_is_dataframe(self):
        df = self._make_df()
        result = resolve_buyers(df)
        assert isinstance(result.mapping, pd.DataFrame)
        assert "raw_name" in result.mapping.columns
        assert "canonical_name" in result.mapping.columns
        assert "canonical_id" in result.mapping.columns


class TestResolveSuppliers:
    """Supplier-Deduplizierung."""

    def _make_df(self, n: int = 20) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        names = [f"Firma_{i} GmbH" for i in range(n)]
        names[1] = "Firma_0 GmbH"  # Duplikat
        return pd.DataFrame(
            {
                "WIN_NAME": names + [None] * 5,
            }
        )

    def test_returns_result(self):
        df = self._make_df()
        result = resolve_suppliers(df)
        assert isinstance(result, EntityResolutionResult)

    def test_handles_nulls(self):
        df = self._make_df()
        result = resolve_suppliers(df)
        assert result.n_input <= df["WIN_NAME"].nunique()

"""Tests fuer Entity-Resolution-Validierung."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.er_validation import (
    select_merge_sample,
    compute_precision_ci,
    run_threshold_sensitivity,
)


def _make_entity_mapping(n_clusters=50, seed=42):
    """Erzeugt synthetisches Entity-Mapping mit bekannten Merges."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_clusters):
        canonical = f"Firma {i}"
        n_variants = rng.integers(1, 5)
        for j in range(n_variants):
            variant = f"Firma {i}" + (" GmbH" if j == 1 else "") + (f" Abt. {j}" if j > 1 else "")
            rows.append({
                "raw_name": variant,
                "canonical_name": canonical,
                "canonical_id": f"id_{i:04d}",
            })
    return pd.DataFrame(rows)


class TestSelectMergeSample:
    """Stichprobe von Merge-Paaren ziehen."""

    def test_returns_n_pairs(self):
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=50, seed=42)
        assert len(result) <= 50
        assert len(result) > 0

    def test_only_non_identity_merges(self):
        """Nur Paare wo raw_name != canonical_name."""
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=50, seed=42)
        for _, row in result.iterrows():
            assert row["raw_name"] != row["canonical_name"]

    def test_has_required_columns(self):
        mapping = _make_entity_mapping(100)
        result = select_merge_sample(mapping, n=10, seed=42)
        assert "raw_name" in result.columns
        assert "canonical_name" in result.columns


class TestComputePrecisionCI:
    """Precision mit Wilson-Konfidenzintervall."""

    def test_perfect_precision(self):
        labels = [True] * 20
        result = compute_precision_ci(labels)
        assert result["precision"] == 1.0
        assert result["ci_lower"] > 0.8

    def test_zero_precision(self):
        labels = [False] * 20
        result = compute_precision_ci(labels)
        assert result["precision"] == 0.0
        assert result["ci_upper"] < 0.2

    def test_mixed_precision(self):
        labels = [True] * 80 + [False] * 20
        result = compute_precision_ci(labels)
        assert 0.7 < result["precision"] < 0.9
        assert result["ci_lower"] < result["precision"]
        assert result["ci_upper"] > result["precision"]

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            compute_precision_ci([])

    def test_returns_required_keys(self):
        labels = [True] * 10 + [False] * 5
        result = compute_precision_ci(labels)
        assert "precision" in result
        assert "ci_lower" in result
        assert "ci_upper" in result
        assert "n" in result


class TestRunThresholdSensitivity:
    """Sensitivitaetsanalyse ueber verschiedene Thresholds."""

    def test_returns_dataframe(self):
        names = [f"Firma {i}" for i in range(100)] + [f"Firma {i} GmbH" for i in range(50)]
        result = run_threshold_sensitivity(
            names, thresholds=[80, 85, 90, 95]
        )
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 4

    def test_has_required_columns(self):
        names = [f"Firma {i}" for i in range(100)]
        result = run_threshold_sensitivity(names, thresholds=[85, 90])
        assert "threshold" in result.columns
        assert "n_clusters" in result.columns
        assert "n_input" in result.columns

    def test_higher_threshold_more_clusters(self):
        """Hoehere Schwelle = weniger Merges = mehr Cluster."""
        names = [f"Firma {i}" for i in range(100)] + [f"Firma {i} GmbH" for i in range(50)]
        result = run_threshold_sensitivity(
            names, thresholds=[80, 95]
        )
        if len(result) == 2:
            assert result.iloc[1]["n_clusters"] >= result.iloc[0]["n_clusters"]

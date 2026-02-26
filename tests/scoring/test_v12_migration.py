"""Integrations-Smoke-Test: Scoring v1.1 → v1.2 Diff."""
import numpy as np
import pandas as pd
import pytest
from scripts.scoring.indicators import compute_price_anomaly, compute_contract_splitting


class TestV12Migration:
    """Dokumentiert erwartete Veraenderungen durch VALUE_EURO-Filter."""

    @pytest.fixture
    def sample_with_placeholders(self):
        """Dataset das Platzhalter-Verteilung simuliert (~11% bei 0.01)."""
        rng = np.random.default_rng(42)
        n = 200
        values = np.concatenate([
            np.full(22, 0.01),  # ~11% Platzhalter
            rng.uniform(1e5, 5e6, size=n - 22),  # Echte Werte
        ])
        return pd.DataFrame({
            "VALUE_EURO": values,
            "CPV": [45210000] * n,
            "YEAR": [2020] * n,
            "CAE_NAME": [f"Buyer_{i % 10}" for i in range(n)],
            "DT_DISPATCH": pd.date_range(
                "2020-01-01", periods=n, freq="D",
            ).strftime("%d/%m/%y"),
        })

    def test_ind5_fewer_scored_records(self, sample_with_placeholders):
        """v1.2: Weniger Records haben einen Ind-5-Score (Platzhalter → NaN)."""
        df = sample_with_placeholders
        scores_v11 = compute_price_anomaly(df)
        scores_v12 = compute_price_anomaly(df, min_value_eur=100)
        # v1.2 hat MEHR NaN-Werte (Platzhalter gefiltert)
        assert scores_v12.isna().sum() > scores_v11.isna().sum()

    def test_ind5_score_distribution_changes(self, sample_with_placeholders):
        """v1.2: Score-Verteilung aendert sich (Platzhalter entfernt).

        Mean kann steigen oder sinken — die Platzhalter verzerren den
        CPV-Median und die Standardabweichung. Entscheidend ist, dass
        sich die Verteilung signifikant aendert.
        """
        df = sample_with_placeholders
        scores_v11 = compute_price_anomaly(df)
        scores_v12 = compute_price_anomaly(df, min_value_eur=100)
        mean_v11 = scores_v11.dropna().mean()
        mean_v12 = scores_v12.dropna().mean()
        # Scores muessen sich unterscheiden (Verteilung aendert sich)
        assert abs(mean_v12 - mean_v11) > 0.01

    def test_ind6_placeholder_records_get_zero(self, sample_with_placeholders):
        """v1.2: Platzhalter-Records in Ind 6 → Score 0."""
        df = sample_with_placeholders
        scores = compute_contract_splitting(df, min_value_eur=100)
        placeholder_mask = df["VALUE_EURO"] < 100
        assert (scores[placeholder_mask] == 0.0).all()

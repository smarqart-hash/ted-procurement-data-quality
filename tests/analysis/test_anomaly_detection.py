"""Tests fuer ML-basierte Anomaly Detection."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.anomaly_detection import compare_if_vs_linear, fit_isolation_forest


class TestIsolationForest:
    def test_returns_anomaly_column(self):
        rng = np.random.RandomState(42)
        n = 200
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": rng.rand(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = fit_isolation_forest(scores)
        assert "is_anomaly" in result.columns
        assert "anomaly_score" in result.columns
        assert result["is_anomaly"].dtype == bool

    def test_detects_planted_anomaly(self):
        rng = np.random.RandomState(42)
        n = 500
        # Normale Daten: niedrige Scores
        normal = rng.rand(n - 5, 7) * 0.3
        # Anomalien: alle Indikatoren hoch
        anomalies = np.full((5, 7), 0.95)
        data = np.vstack([normal, anomalies])

        ind_cols = [
            "ind_1_single_bidder",
            "ind_2_short_deadline",
            "ind_3_procedure_transparency",
            "ind_4_repeat_winner",
            "ind_5_price_anomaly",
            "ind_6_contract_splitting",
            "ind_8_contract_amendments",
        ]
        scores = pd.DataFrame(data, columns=ind_cols)
        scores["ID_NOTICE_CAN"] = range(n)
        scores["integrity_index"] = scores[ind_cols].mean(axis=1)

        result = fit_isolation_forest(scores, contamination=0.02)
        anomaly_ids = set(result.loc[result["is_anomaly"], "ID_NOTICE_CAN"])
        planted_ids = set(range(n - 5, n))
        overlap = anomaly_ids & planted_ids
        assert len(overlap) >= 3

    def test_nan_handling(self):
        """NaN-Werte sollten mit Median imputiert werden."""
        rng = np.random.RandomState(42)
        n = 100
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": [np.nan] * 20 + list(rng.rand(80)),
            "ind_5_price_anomaly": [np.nan] * 30 + list(rng.rand(70)),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = fit_isolation_forest(scores)
        assert len(result) == n
        assert not result["anomaly_score"].isna().any()


class TestCompareIfVsLinear:
    def test_returns_discrepancy_column(self):
        rng = np.random.RandomState(42)
        n = 200
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": rng.rand(n),
            "ind_2_short_deadline": rng.rand(n),
            "ind_3_procedure_transparency": rng.rand(n),
            "ind_4_repeat_winner": rng.rand(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_6_contract_splitting": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = compare_if_vs_linear(scores)
        assert "discrepancy" in result.columns
        assert "if_rank" in result.columns
        assert "linear_rank" in result.columns

    def test_detects_unusual_combinations(self):
        """IF sollte Records finden die multivariat auffaellig sind."""
        rng = np.random.RandomState(42)
        n = 500
        ind_cols = [
            "ind_1_single_bidder",
            "ind_2_short_deadline",
            "ind_3_procedure_transparency",
            "ind_4_repeat_winner",
            "ind_5_price_anomaly",
            "ind_6_contract_splitting",
            "ind_8_contract_amendments",
        ]
        data = rng.rand(n, 7) * 0.3
        # Anomalien: alle Indikatoren extrem hoch
        data[-3:, :] = 0.95

        scores = pd.DataFrame(data, columns=ind_cols)
        scores["ID_NOTICE_CAN"] = range(n)
        scores["integrity_index"] = scores[ind_cols].mean(axis=1)

        result = compare_if_vs_linear(scores, contamination=0.02)
        # Gepflanzte Anomalien sollten vom IF als Anomalien erkannt werden
        planted = result[result["ID_NOTICE_CAN"].isin(range(n - 3, n))]
        assert len(planted) > 0
        # IF sollte sie hoch ranken (niedrige if_rank = hoch)
        assert planted["if_rank"].max() <= 20

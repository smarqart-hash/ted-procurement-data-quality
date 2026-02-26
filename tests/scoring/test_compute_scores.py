"""Tests fuer Composite Score Berechnung."""
import pytest
import pandas as pd
import numpy as np
from scripts.scoring.compute_scores import (
    aggregate_to_notice_level,
    compute_all_indicators,
    compute_composite_score,
)


class TestAggregateToNoticeLevel:
    """Aggregation von Lot-Ebene auf Notice-Ebene."""

    def test_single_lot_unchanged(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "NUMBER_OFFERS": [3.0],
            "TOP_TYPE": ["OPE"],
            "ID_TYPE": [3],
        })
        result = aggregate_to_notice_level(df)
        assert len(result) == 1
        assert result.iloc[0]["NUMBER_OFFERS"] == 3.0

    def test_multi_lot_takes_minimum_offers(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 100],
            "NUMBER_OFFERS": [5.0, 1.0],
            "TOP_TYPE": ["OPE", "OPE"],
            "ID_TYPE": [3, 3],
        })
        result = aggregate_to_notice_level(df)
        assert len(result) == 1
        assert result.iloc[0]["NUMBER_OFFERS"] == 1.0  # Konservativ: Minimum

    def test_modifications_excluded(self):
        df = pd.DataFrame({
            "ID_NOTICE_CAN": [100, 100],
            "ID_TYPE": [3, 6],
            "NUMBER_OFFERS": [3.0, np.nan],
            "TOP_TYPE": ["OPE", "OPE"],
        })
        result = aggregate_to_notice_level(df)
        # Nur CANs (ID_TYPE=3) in Ergebnis
        assert len(result) == 1
        assert result.iloc[0]["ID_TYPE"] == 3


class TestCompositeScore:
    """Integritaets-Index Berechnung."""

    def test_all_indicators_present(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [0.3],
            "ind_3_procedure_transparency": [0.0],
            "ind_4_repeat_winner": [0.2],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert "integrity_index" in result.columns
        assert "coverage" in result.columns
        assert result.iloc[0]["coverage"] == 1.0  # 7/7
        assert 0 <= result.iloc[0]["integrity_index"] <= 1.0

    def test_partial_coverage(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [np.nan],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_transparency": [0.5],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == pytest.approx(3 / 7)  # 3/7

    def test_low_coverage_flagged(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_transparency": [np.nan],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [np.nan],
            "ind_8_contract_amendments": [np.nan],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] < 0.5
        assert not result.iloc[0]["reliable"]


class TestCompositeScore7Indicators:
    """Integritaets-Index mit 7 Indikatoren (v1.1)."""

    def test_seven_indicators_equal_weight(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.7],
            "ind_2_short_deadline": [0.3],
            "ind_3_procedure_transparency": [0.5],
            "ind_4_repeat_winner": [0.2],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == 1.0  # 7/7
        expected_mean = (0.7 + 0.3 + 0.5 + 0.2 + 0.1 + 0.0 + 0.0) / 7
        assert result.iloc[0]["integrity_index"] == pytest.approx(expected_mean, rel=1e-3)


class TestComputeAllIndicatorsWithFilter:
    """Ind 5/6 erhalten min_value_eur aus Config."""

    def test_placeholder_filtered_in_composite(self):
        """Platzhalter-Records bekommen NaN fuer Ind 5, Score sinkt."""
        df = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(25)),
            "NUMBER_OFFERS": [3] * 25,
            "VALUE_EURO": [0.01] * 5 + [1e6] * 20,
            "CPV": [45210000] * 25,
            "TOP_TYPE": ["OPE"] * 25,
            "CAE_NAME": ["Stadt A"] * 25,
            "WIN_NAME": ["Firma X"] * 25,
            "DT_DISPATCH": ["01/06/20"] * 25,
            "DT_AWARD": ["01/09/20"] * 25,
            "YEAR": [2020] * 25,
            "ID_TYPE": [3] * 25,
            "data_source": ["ted_api"] * 25,
        })
        scores = compute_all_indicators(df, df, min_value_eur=100)
        # Platzhalter-Records: Ind 5 = NaN
        placeholder_mask = df["VALUE_EURO"] < 100
        assert scores.loc[placeholder_mask, "ind_5_price_anomaly"].isna().all()


class TestCoverageFlip:
    """Adversarial Review M-3: reliable-Flag aendert sich bei Ind-5-Ausfall."""

    def test_coverage_drops_when_ind5_becomes_nan(self):
        """Records verlieren reliable-Status wenn Ind 5 → NaN."""
        # Record mit genau 4/7 Indikatoren (57.1% → reliable)
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_transparency": [0.5],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [0.3],
            "ind_6_contract_splitting": [0.0],
            "ind_8_contract_amendments": [np.nan],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == pytest.approx(4 / 7)
        assert result.iloc[0]["reliable"]  # 57.1% >= 50%

        # Wenn Ind 5 NaN wird → 3/7 (42.8% < 50% → unreliable)
        scores_df["ind_5_price_anomaly"] = np.nan
        result2 = compute_composite_score(scores_df)
        assert result2.iloc[0]["coverage"] == pytest.approx(3 / 7)
        assert not result2.iloc[0]["reliable"]

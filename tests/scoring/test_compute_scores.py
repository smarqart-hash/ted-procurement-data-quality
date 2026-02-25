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
            "ind_3_procedure_type": [0.0],
            "ind_4_repeat_winner": [0.2],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.0],
            "ind_7_no_publication": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert "integrity_index" in result.columns
        assert "coverage" in result.columns
        assert result.iloc[0]["coverage"] == 1.0  # Alle 8 vorhanden
        assert 0 <= result.iloc[0]["integrity_index"] <= 1.0

    def test_partial_coverage(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [np.nan],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_type": [0.5],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [0.0],
            "ind_7_no_publication": [0.0],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] == pytest.approx(0.5)  # 4/8

    def test_low_coverage_flagged(self):
        scores_df = pd.DataFrame({
            "ID_NOTICE_CAN": [100],
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [np.nan],
            "ind_3_procedure_type": [np.nan],
            "ind_4_repeat_winner": [np.nan],
            "ind_5_price_anomaly": [np.nan],
            "ind_6_contract_splitting": [np.nan],
            "ind_7_no_publication": [np.nan],
            "ind_8_contract_amendments": [np.nan],
        })
        result = compute_composite_score(scores_df)
        assert result.iloc[0]["coverage"] < 0.5
        assert not result.iloc[0]["reliable"]

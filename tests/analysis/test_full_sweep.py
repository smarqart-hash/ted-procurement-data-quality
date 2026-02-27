"""Tests fuer Full-Sweep-Analysen: Confounder, neue Hypothesen, Interaktionen."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.full_sweep import (
    analyze_central_purchasing,
    analyze_framework_impact,
)


class TestAnalyzeFrameworkImpact:
    def test_returns_expected_columns(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "ind_4_repeat_winner": [0.8, 0.6, 0.9, 0.3],
            "integrity_index": [0.5, 0.4, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "B_FRA_AGREEMENT": ["Y", "N", "Y", "N"],
        })
        result = analyze_framework_impact(scores, meta)
        assert "is_framework" in result.columns
        assert "group" in result.columns
        assert "mean_ind4" in result.columns
        assert "mean_integrity" in result.columns
        assert "count" in result.columns

    def test_framework_higher_repeat_winner(self):
        """Rahmenvereinbarungen sollten hoehere Repeat-Winner-Scores haben."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(100),
            "ind_4_repeat_winner": [0.8] * 50 + [0.2] * 50,
            "integrity_index": [0.5] * 100,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(100),
            "B_FRA_AGREEMENT": ["Y"] * 50 + ["N"] * 50,
        })
        result = analyze_framework_impact(scores, meta)
        fw = result[result["is_framework"]]["mean_ind4"].iloc[0]
        no_fw = result[~result["is_framework"]]["mean_ind4"].iloc[0]
        assert fw > no_fw

    def test_mann_whitney_p_value(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_4_repeat_winner": [0.9] * 10 + [0.1] * 10,
            "integrity_index": [0.5] * 20,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "B_FRA_AGREEMENT": ["Y"] * 10 + ["N"] * 10,
        })
        result = analyze_framework_impact(scores, meta)
        assert "p_value_ind4" in result.columns
        assert result["p_value_ind4"].iloc[0] < 0.05


class TestAnalyzeCentralPurchasing:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "ind_4_repeat_winner": [0.8, 0.6, 0.9, 0.3],
            "ind_6_contract_splitting": [0.5, 0.1, 0.4, 0.0],
            "integrity_index": [0.5, 0.4, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "B_ON_BEHALF": ["Y", "N", "Y", "N"],
            "B_AWARDED_BY_CENTRAL_BODY": ["Y", "N", "N", "N"],
        })
        result = analyze_central_purchasing(scores, meta)
        assert "is_central" in result.columns
        assert "mean_ind4" in result.columns
        assert "mean_ind6" in result.columns
        assert len(result) == 2

    def test_central_flag_combines_both_fields(self):
        """is_central = B_ON_BEHALF=Y ODER B_AWARDED_BY_CENTRAL_BODY=Y"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_4_repeat_winner": [0.5, 0.5, 0.5],
            "ind_6_contract_splitting": [0.5, 0.5, 0.5],
            "integrity_index": [0.5, 0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "B_ON_BEHALF": ["Y", "N", "N"],
            "B_AWARDED_BY_CENTRAL_BODY": ["N", "Y", "N"],
        })
        result = analyze_central_purchasing(scores, meta)
        central_count = result.loc[result["is_central"], "count"].iloc[0]
        assert central_count == 2

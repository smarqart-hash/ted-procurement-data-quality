"""Tests fuer Full-Sweep-Analysen: Confounder, neue Hypothesen, Interaktionen."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.full_sweep import analyze_framework_impact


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

# tests/utils/test_data_checks.py
"""Tests fuer Daten-Integritaetschecks."""

import pandas as pd

from scripts.utils.data_checks import check_analysis_level, check_duplicates


class TestCheckDuplicates:
    def test_no_duplicates_returns_zero(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "B", "C"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert result["n_duplicates"] == 0

    def test_duplicates_detected(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "A", "B"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert result["n_duplicates"] == 1

    def test_returns_duplicate_ids(self):
        df = pd.DataFrame({"ID_NOTICE_CAN": ["A", "A", "B", "B", "C"]})
        result = check_duplicates(df, "ID_NOTICE_CAN")
        assert set(result["duplicate_ids"]) == {"A", "B"}


class TestCheckAnalysisLevel:
    def test_lot_level_detected(self):
        """Mehrere Records pro Notice = Lot-Ebene."""
        df = pd.DataFrame(
            {
                "ID_NOTICE_CAN": ["N1", "N1", "N1", "N2"],
                "ID_AWARD": ["A1", "A2", "A3", "A4"],
            }
        )
        result = check_analysis_level(df)
        assert result["level"] == "lot"

    def test_notice_level_detected(self):
        """Ein Record pro Notice = Notice-Ebene."""
        df = pd.DataFrame(
            {
                "ID_NOTICE_CAN": ["N1", "N2", "N3"],
                "ID_AWARD": ["A1", "A2", "A3"],
            }
        )
        result = check_analysis_level(df)
        assert result["level"] == "notice"

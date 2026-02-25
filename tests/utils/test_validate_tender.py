# tests/utils/test_validate_tender.py
"""Tests fuer Tender-Plausibilitaetspruefungen."""

from datetime import date

import pandas as pd

from scripts.utils.validate_tender import validate_tender_df


class TestValidateTenderDf:
    """Tests fuer DataFrame-Validierung."""

    def _make_df(self, overrides=None):
        """Erzeugt einen minimalen gueltigen DataFrame."""
        base = {
            "notice_id": ["2020-OJS-123-456789"],
            "publication_date": [date(2020, 6, 15)],
            "cpv_code": ["45210000"],
            "country_code": ["DE"],
            "notice_type": ["CAN"],
            "procedure_type": ["open"],
            "estimated_value": [5500000.0],
            "award_value": [5200000.0],
        }
        if overrides:
            base.update(overrides)
        return pd.DataFrame(base)

    def test_valid_df_passes(self):
        """Gueltiger DataFrame besteht Validierung."""
        df = self._make_df()
        result = validate_tender_df(df)
        assert result.is_valid
        assert result.invalid_count == 0

    def test_missing_notice_id_flagged(self):
        """Fehlende notice_id wird als Fehler gezaehlt."""
        df = self._make_df({"notice_id": [None]})
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_negative_value_flagged(self):
        """Negativer estimated_value wird gemeldet."""
        df = self._make_df({"estimated_value": [-100000.0]})
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_can_award_before_dispatch_valid(self):
        """Bei CAN ist award_date vor publication_date (dispatch) normales Verhalten."""
        df = self._make_df(
            {
                "award_date": [date(2020, 3, 1)],
                "publication_date": [date(2020, 6, 15)],
                "notice_type": ["CAN"],
            }
        )
        result = validate_tender_df(df)
        assert result.invalid_count == 0  # KEIN Fehler

    def test_non_can_award_before_publication_flagged(self):
        """Bei Nicht-CAN ist award_date vor publication_date ein Fehler."""
        df = self._make_df(
            {
                "award_date": [date(2019, 1, 1)],
                "publication_date": [date(2020, 6, 15)],
                "notice_type": ["CN"],  # Contract Notice, nicht CAN
            }
        )
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_award_way_before_publication_flagged(self):
        """award_date > 365 Tage vor publication_date ist auch bei CAN verdaechtig."""
        df = self._make_df(
            {
                "award_date": [date(2018, 1, 1)],
                "publication_date": [date(2020, 6, 15)],
                "notice_type": ["CAN"],
            }
        )
        result = validate_tender_df(df)
        assert result.invalid_count > 0

    def test_abort_on_high_invalid_rate(self):
        """Mehr als 5% ungueltige Records erzeugt Warnung."""
        # 2 von 3 Records ungueltig = 66%
        df = pd.DataFrame(
            {
                "notice_id": ["valid-1", None, None],
                "publication_date": [date(2020, 6, 15)] * 3,
                "cpv_code": ["45210000"] * 3,
                "country_code": ["DE"] * 3,
                "notice_type": ["CAN"] * 3,
                "procedure_type": ["open"] * 3,
                "estimated_value": [5500000.0, None, None],
                "award_value": [None, None, None],
            }
        )
        result = validate_tender_df(df)
        assert result.abort_recommended

    def test_null_report_generated(self):
        """Null-Report zaehlt fehlende Werte pro Feld."""
        df = self._make_df(
            {
                "estimated_value": [None],
                "num_bids": [None],
            }
        )
        result = validate_tender_df(df)
        assert "estimated_value" in result.null_report
        assert result.null_report["estimated_value"] == 1.0  # 100% null

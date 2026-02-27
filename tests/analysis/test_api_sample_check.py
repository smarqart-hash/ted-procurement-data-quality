"""Tests fuer API-Stichprobe: Export-Artefakt vs Eingabefehler."""

import pandas as pd
import pytest

from scripts.analysis.api_sample_check import (
    select_sample_records,
    parse_notice_value,
    classify_artefact,
    summarize_api_check,
)


def _make_placeholder_records(n=50, seed=42):
    """Erzeugt Records mit VALUE_EURO=0.01."""
    import numpy as np
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "ID_NOTICE_CAN": range(n),
        "VALUE_EURO": [0.01] * n,
        "TED_NOTICE_URL": [
            f"ted.europa.eu/udl?uri=TED:NOTICE:{100+i}-2020:TEXT:EN:HTML"
            for i in range(n)
        ],
        "CAE_NAME": [f"Buyer_{i}" for i in range(n)],
        "YEAR": rng.choice([2019, 2020, 2021, 2022], n),
    })


class TestSelectSampleRecords:
    """Stichprobe aus Platzhalter-Records ziehen."""

    def test_returns_n_records(self):
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert len(result) == 20

    def test_diverse_years(self):
        """Stichprobe sollte verschiedene Jahre enthalten."""
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert result["YEAR"].nunique() >= 2

    def test_diverse_buyers(self):
        """Stichprobe sollte verschiedene Buyer enthalten."""
        df = _make_placeholder_records(50)
        result = select_sample_records(df, n=20, seed=42)
        assert result["CAE_NAME"].nunique() >= 10

    def test_n_larger_than_df(self):
        """Wenn n > len(df), alle zurueckgeben."""
        df = _make_placeholder_records(5)
        result = select_sample_records(df, n=20, seed=42)
        assert len(result) == 5


class TestParseNoticeValue:
    """Wert aus TED-API-Response extrahieren."""

    def test_extracts_value_from_lot(self):
        notice = {
            "lots": [{"awardedValue": {"amount": 0.01, "currency": "EUR"}}]
        }
        result = parse_notice_value(notice)
        assert result == 0.01

    def test_null_value_returns_none(self):
        notice = {
            "lots": [{"awardedValue": None}]
        }
        result = parse_notice_value(notice)
        assert result is None

    def test_missing_lots_returns_none(self):
        notice = {}
        result = parse_notice_value(notice)
        assert result is None

    def test_normal_value(self):
        notice = {
            "lots": [{"awardedValue": {"amount": 5_000_000, "currency": "EUR"}}]
        }
        result = parse_notice_value(notice)
        assert result == 5_000_000


class TestClassifyArtefact:
    """Klassifikation: Export-Artefakt vs Eingabefehler."""

    def test_api_null_csv_001_is_export_artefact(self):
        result = classify_artefact(csv_value=0.01, api_value=None)
        assert result == "export_artefact"

    def test_api_001_csv_001_is_input_error(self):
        result = classify_artefact(csv_value=0.01, api_value=0.01)
        assert result == "input_error"

    def test_api_different_is_discrepancy(self):
        result = classify_artefact(csv_value=0.01, api_value=5_000_000)
        assert result == "discrepancy"

    def test_api_unavailable(self):
        result = classify_artefact(csv_value=0.01, api_value="API_ERROR")
        assert result == "api_error"


class TestSummarizeApiCheck:
    """Zusammenfassung der API-Stichprobe."""

    def test_returns_dict(self):
        records = [
            {"notice_id": "1", "csv_value": 0.01, "api_value": None, "classification": "export_artefact"},
            {"notice_id": "2", "csv_value": 0.01, "api_value": 0.01, "classification": "input_error"},
        ]
        result = summarize_api_check(records)
        assert isinstance(result, dict)
        assert "n_export_artefact" in result
        assert "n_input_error" in result
        assert "conclusion" in result

    def test_majority_export_artefact(self):
        records = [
            {"classification": "export_artefact"} for _ in range(15)
        ] + [
            {"classification": "input_error"} for _ in range(5)
        ]
        result = summarize_api_check(records)
        assert result["conclusion"] == "likely_export_artefact"

    def test_majority_input_error(self):
        records = [
            {"classification": "input_error"} for _ in range(15)
        ] + [
            {"classification": "export_artefact"} for _ in range(5)
        ]
        result = summarize_api_check(records)
        assert result["conclusion"] == "likely_input_error"

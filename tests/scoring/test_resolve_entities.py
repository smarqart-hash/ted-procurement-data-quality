"""Tests fuer Entity Resolution im Scoring-Kontext."""
import pandas as pd
import pytest
from scripts.scoring.resolve_entities import resolve_scoring_entities


class TestResolveScoringEntities:
    """Entity Resolution fuer Scoring-Pipeline."""

    def test_adds_resolved_columns(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", "Stadt Muenchen"],
            "WIN_NAME": ["Siemens GmbH", "Siemens AG"],
        })
        result = resolve_scoring_entities(df)
        assert "CAE_NAME_RESOLVED" in result.columns
        assert "WIN_NAME_RESOLVED" in result.columns

    def test_original_columns_preserved(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin"],
            "WIN_NAME": ["Firma X"],
            "VALUE_EURO": [1e6],
        })
        result = resolve_scoring_entities(df)
        assert "CAE_NAME" in result.columns
        assert "WIN_NAME" in result.columns
        assert "VALUE_EURO" in result.columns

    def test_similar_names_get_same_canonical(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Berliner Wasserbetriebe", "Berliner Wasserbetriebe AoeR"],
            "WIN_NAME": ["Firma X", "Firma X"],
        })
        result = resolve_scoring_entities(df, threshold=80)
        assert result.iloc[0]["CAE_NAME_RESOLVED"] == result.iloc[1]["CAE_NAME_RESOLVED"]

    def test_different_names_stay_different(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", "Siemens AG"],
            "WIN_NAME": ["Firma X", "Firma Y"],
        })
        result = resolve_scoring_entities(df, threshold=90)
        assert result.iloc[0]["CAE_NAME_RESOLVED"] != result.iloc[1]["CAE_NAME_RESOLVED"]

    def test_null_names_preserved(self):
        df = pd.DataFrame({
            "CAE_NAME": ["Stadt Berlin", None],
            "WIN_NAME": [None, "Firma X"],
        })
        result = resolve_scoring_entities(df)
        assert pd.isna(result.iloc[1]["CAE_NAME_RESOLVED"])
        assert pd.isna(result.iloc[0]["WIN_NAME_RESOLVED"])

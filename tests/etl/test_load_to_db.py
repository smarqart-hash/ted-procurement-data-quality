"""Tests fuer ETL-Pipeline (Parquet -> strukturierte Tabellen)."""

import pandas as pd

from scripts.etl.load_to_db import (
    TransformResult,
    transform_buyers,
    transform_suppliers,
    transform_tenders,
)


class TestTransformBuyers:
    """Buyer-Transformation aus Entity-Mapping."""

    def test_creates_buyer_records(self):
        mapping = pd.DataFrame(
            {
                "raw_name": ["Stadt A", "Stadt A GmbH", "Stadt B"],
                "canonical_name": ["Stadt A", "Stadt A", "Stadt B"],
                "canonical_id": ["abc123", "abc123", "def456"],
            }
        )
        df = pd.DataFrame(
            {
                "CAE_NAME": ["Stadt A", "Stadt A GmbH", "Stadt B"],
                "CAE_TYPE": ["body_public"] * 3,
                "MAIN_ACTIVITY": ["general_services"] * 3,
                "CAE_TOWN": ["Berlin", "Berlin", "München"],
            }
        )
        result = transform_buyers(df, mapping)
        assert len(result.df) == 2  # 2 kanonische Buyers

    def test_collects_raw_names(self):
        mapping = pd.DataFrame(
            {
                "raw_name": ["A", "A v2"],
                "canonical_name": ["A", "A"],
                "canonical_id": ["id1", "id1"],
            }
        )
        df = pd.DataFrame(
            {
                "CAE_NAME": ["A", "A v2"],
                "CAE_TYPE": [None, None],
                "MAIN_ACTIVITY": [None, None],
                "CAE_TOWN": [None, None],
            }
        )
        result = transform_buyers(df, mapping)
        assert len(result.df) == 1
        assert len(result.df.iloc[0]["raw_names"]) == 2


class TestTransformSuppliers:
    """Supplier-Transformation."""

    def test_creates_supplier_records(self):
        mapping = pd.DataFrame(
            {
                "raw_name": ["Firma X", "Firma Y"],
                "canonical_name": ["Firma X", "Firma Y"],
                "canonical_id": ["s1", "s2"],
            }
        )
        df = pd.DataFrame(
            {
                "WIN_NAME": ["Firma X", "Firma Y", None],
                "WIN_TOWN": ["Berlin", "München", None],
                "WIN_COUNTRY_CODE": ["DE", "DE", None],
                "B_CONTRACTOR_SME": ["Y", "N", None],
            }
        )
        result = transform_suppliers(df, mapping)
        assert len(result.df) == 2


class TestTransformTenders:
    """Tender-Transformation."""

    def test_maps_buyer_and_supplier_ids(self):
        df = pd.DataFrame(
            {
                "ID_NOTICE_CAN": [1, 2],
                "YEAR": [2020, 2021],
                "DT_DISPATCH": ["01/06/20", "01/06/21"],
                "DT_AWARD": ["01/05/20", None],
                "CPV": [45210000, 45233120],
                "TOP_TYPE": ["OPE", "NIC"],
                "ID_TYPE": [3, 6],
                "VALUE_EURO": [1000000.0, None],
                "AWARD_VALUE_EURO": [950000.0, None],
                "AWARD_EST_VALUE_EURO": [None, None],
                "NUMBER_OFFERS": [3.0, 1.0],
                "CAE_NAME": ["Stadt A", "Stadt B"],
                "WIN_NAME": ["Firma X", None],
                "TAL_LOCATION_NUTS": ["DE300", "DE212"],
                "LOTS_NUMBER": [1.0, 2.0],
                "B_FRA_AGREEMENT": ["N", "Y"],
                "CANCELLED": [0, 0],
                "CORRECTIONS": [0, 1],
                "TITLE": ["Bau X", None],
                "data_source": ["ted_csv", "ted_csv"],
            }
        )
        buyer_map = pd.DataFrame(
            {
                "raw_name": ["Stadt A", "Stadt B"],
                "canonical_id": ["b1", "b2"],
            }
        )
        supplier_map = pd.DataFrame(
            {
                "raw_name": ["Firma X"],
                "canonical_id": ["s1"],
            }
        )
        result = transform_tenders(df, buyer_map, supplier_map)
        assert isinstance(result, TransformResult)
        assert len(result.df) == 2
        assert result.df.iloc[0]["buyer_id"] == "b1"
        assert result.df.iloc[0]["supplier_id"] == "s1"
        assert pd.isna(result.df.iloc[1]["supplier_id"])

    def test_parses_dates(self):
        df = pd.DataFrame(
            {
                "ID_NOTICE_CAN": [1],
                "YEAR": [2020],
                "DT_DISPATCH": ["15/06/20"],
                "DT_AWARD": ["01/05/20"],
                "CPV": [45210000],
                "TOP_TYPE": ["OPE"],
                "ID_TYPE": [3],
                "VALUE_EURO": [1000000.0],
                "AWARD_VALUE_EURO": [950000.0],
                "AWARD_EST_VALUE_EURO": [None],
                "NUMBER_OFFERS": [3.0],
                "CAE_NAME": ["Stadt A"],
                "WIN_NAME": ["Firma X"],
                "TAL_LOCATION_NUTS": ["DE300"],
                "LOTS_NUMBER": [1.0],
                "B_FRA_AGREEMENT": ["N"],
                "CANCELLED": [0],
                "CORRECTIONS": [0],
                "TITLE": ["Bau"],
                "data_source": ["ted_csv"],
            }
        )
        buyer_map = pd.DataFrame({"raw_name": ["Stadt A"], "canonical_id": ["b1"]})
        supplier_map = pd.DataFrame({"raw_name": ["Firma X"], "canonical_id": ["s1"]})
        result = transform_tenders(df, buyer_map, supplier_map)
        assert pd.notna(result.df.iloc[0]["dt_dispatch"])

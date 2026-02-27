"""Tests fuer Cluster-Investigation-Analyse."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cluster_investigation import (
    check_pairs_placeholder_exposure,
    compute_regional_scores,
    find_ope_anomalies,
    find_splitting_clusters,
    find_suspicious_pairs,
)


class TestFindOpeAnomalies:
    """OPE-Vergaben mit hohem Score identifizieren."""

    def test_filters_only_ope(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.5, 0.5, 0.5],
            "ind_1_single_bidder": [0.8, 0.8, 0.8],
            "ind_5_price_anomaly": [0.9, 0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TOP_TYPE": ["OPE", "NOC", "OPE"],
            "CAE_NAME": ["A", "B", "C"],
            "WIN_NAME": ["X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert set(result["TOP_TYPE"]) == {"OPE"}
        assert len(result) == 2

    def test_respects_percentile_threshold(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "integrity_index": [0.1, 0.2, 0.4, 0.5],
            "ind_1_single_bidder": [0.1, 0.2, 0.8, 0.9],
            "ind_5_price_anomaly": [0.1, 0.2, 0.9, 0.95],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4],
            "TOP_TYPE": ["OPE", "OPE", "OPE", "OPE"],
            "CAE_NAME": ["A", "B", "C", "D"],
            "WIN_NAME": ["W", "X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 4e6],
        })
        # P50 = 0.3, also nur Records 3 und 4
        result = find_ope_anomalies(scores, meta, percentile=0.5)
        assert len(result) == 2
        assert result.iloc[0]["integrity_index"] >= 0.4

    def test_returns_sorted_by_score_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.5, 0.4],
            "ind_1_single_bidder": [0.3, 0.5, 0.4],
            "ind_5_price_anomaly": [0.3, 0.5, 0.4],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TOP_TYPE": ["OPE", "OPE", "OPE"],
            "CAE_NAME": ["A", "B", "C"],
            "WIN_NAME": ["X", "Y", "Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert result.iloc[0]["integrity_index"] == 0.5

    def test_includes_driver_column(self):
        """Ergebnis soll eine Spalte 'driver' mit dem staerksten Indikator haben."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.5],
            "ind_1_single_bidder": [0.3],
            "ind_5_price_anomaly": [0.95],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "TOP_TYPE": ["OPE"],
            "CAE_NAME": ["A"],
            "WIN_NAME": ["X"],
            "VALUE_EURO": [1e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert "driver" in result.columns
        assert "price_anomaly" in result.iloc[0]["driver"]

    def test_empty_when_no_ope(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.5],
            "ind_1_single_bidder": [0.8],
            "ind_5_price_anomaly": [0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "TOP_TYPE": ["NOC"],
            "CAE_NAME": ["A"],
            "WIN_NAME": ["X"],
            "VALUE_EURO": [1e6],
        })
        result = find_ope_anomalies(scores, meta, percentile=0.0)
        assert len(result) == 0


class TestFindSuspiciousPairs:
    """Buyer-Supplier-Paare mit hoher Wiederholung + hohem Score."""

    def test_finds_repeated_pairs(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "integrity_index": [0.4, 0.4, 0.4, 0.1, 0.1],
            "ind_4_repeat_winner": [0.9, 0.9, 0.9, 0.1, 0.1],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "CAE_NAME": ["Buyer A", "Buyer A", "Buyer A", "Buyer B", "Buyer B"],
            "WIN_NAME": ["Sup X", "Sup X", "Sup X", "Sup Y", "Sup Z"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 1e6, 2e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert len(result) == 1
        assert result.iloc[0]["CAE_NAME"] == "Buyer A"
        assert result.iloc[0]["WIN_NAME"] == "Sup X"
        assert result.iloc[0]["count"] == 3

    def test_respects_min_count(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "integrity_index": [0.5, 0.5],
            "ind_4_repeat_winner": [0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A", "A"],
            "WIN_NAME": ["X", "X"],
            "VALUE_EURO": [1e6, 2e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3)
        assert len(result) == 0

    def test_includes_total_value(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.4, 0.4, 0.4],
            "ind_4_repeat_winner": [0.9, 0.9, 0.9],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_NAME": ["A", "A", "A"],
            "WIN_NAME": ["X", "X", "X"],
            "VALUE_EURO": [1e6, 2e6, 3e6],
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert "total_value" in result.columns
        assert result.iloc[0]["total_value"] == pytest.approx(6e6)

    def test_sorted_by_count_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 8)),
            "integrity_index": [0.4] * 7,
            "ind_4_repeat_winner": [0.9] * 7,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 8)),
            "CAE_NAME": ["A"] * 4 + ["B"] * 3,
            "WIN_NAME": ["X"] * 4 + ["Y"] * 3,
            "VALUE_EURO": [1e6] * 7,
        })
        result = find_suspicious_pairs(scores, meta, min_count=3, min_score=0.3)
        assert len(result) == 2
        assert result.iloc[0]["count"] >= result.iloc[1]["count"]


class TestFindSplittingClusters:
    """Auftragssplitting-Kandidaten mit Detailinformationen."""

    def test_identifies_splitting_cluster(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_NAME": ["Buyer A"] * 3,
            "CPV": [45210000] * 3,
            "VALUE_EURO": [2e6, 2e6, 1.5e6],
            "DT_DISPATCH": ["01/03/20", "15/03/20", "01/04/20"],
            "YEAR": [2020, 2020, 2020],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_6_contract_splitting": [0.8, 0.8, 0.7],
            "integrity_index": [0.3, 0.3, 0.3],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert len(result) >= 1
        assert "cluster_sum" in result.columns
        assert "cluster_size" in result.columns

    def test_empty_when_no_splitting(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A", "B"],
            "CPV": [45210000, 45310000],
            "VALUE_EURO": [1e6, 1e6],
            "DT_DISPATCH": ["01/03/20", "01/09/22"],
            "YEAR": [2020, 2022],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.0, 0.0],
            "integrity_index": [0.1, 0.1],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert len(result) == 0

    def test_includes_threshold_proximity(self):
        """Ergebnis soll zeigen wie nah die Cluster-Summe am EU-Schwellenwert liegt."""
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "CAE_NAME": ["A"] * 2,
            "CPV": [45210000] * 2,
            "VALUE_EURO": [2.5e6, 2.5e6],
            "DT_DISPATCH": ["01/03/20", "15/03/20"],
            "YEAR": [2020, 2020],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.9, 0.9],
            "integrity_index": [0.3, 0.3],
        })
        result = find_splitting_clusters(scores, meta, min_splitting_score=0.5)
        assert "threshold_proximity_pct" in result.columns


class TestComputeRegionalScores:
    """Aggregierte Scores pro NUTS-Region und Ort."""

    def test_aggregates_by_nuts2(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Aachen", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="nuts2", min_count=1)
        assert "region" in result.columns
        assert "count" in result.columns
        assert "mean_score" in result.columns
        # DEA (NRW) und DE3 (Berlin)
        assert len(result) == 2

    def test_aggregates_by_town(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Koeln", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="town", min_count=1)
        assert len(result) == 2
        koeln = result[result["region"] == "Koeln"]
        assert koeln.iloc[0]["count"] == 2

    def test_min_count_filter(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.4, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "TAL_LOCATION_NUTS": ["DEA37", "DEA33", "DE300"],
            "CAE_TOWN": ["Koeln", "Aachen", "Berlin"],
        })
        result = compute_regional_scores(scores, meta, level="town", min_count=2)
        assert len(result) == 0  # Alle haben nur 1 Record

    def test_sorted_by_mean_score_descending(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "integrity_index": [0.1, 0.1, 0.5, 0.5, 0.3, 0.3],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": list(range(1, 7)),
            "TAL_LOCATION_NUTS": ["DEA"] * 2 + ["DE3"] * 2 + ["DE7"] * 2,
            "CAE_TOWN": ["Koeln"] * 2 + ["Berlin"] * 2 + ["Kassel"] * 2,
        })
        result = compute_regional_scores(scores, meta, level="nuts2", min_count=2)
        assert result.iloc[0]["mean_score"] >= result.iloc[1]["mean_score"]


class TestPairsPlaceholderExposure:
    """Tests fuer check_pairs_placeholder_exposure()."""

    def test_returns_exposure_stats(self):
        """Ergebnis enthaelt erwartete Schluessel."""
        pairs = pd.DataFrame({
            "CAE_NAME": ["BuyerA", "BuyerB"],
            "WIN_NAME": ["SupA", "SupB"],
            "count": [5, 3],
            "mean_score": [0.5, 0.4],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "CAE_NAME": ["BuyerA"] * 5 + ["BuyerB"] * 3 + ["BuyerC"] * 12,
            "WIN_NAME": ["SupA"] * 5 + ["SupB"] * 3 + ["SupC"] * 12,
            "VALUE_EURO": [0.01] * 3 + [50000.0] * 2  # BuyerA: 3 PH
                + [50000.0] * 3  # BuyerB: 0 PH
                + [0.01] * 4 + [50000.0] * 8,  # BuyerC: Baseline
        })
        result = check_pairs_placeholder_exposure(pairs, meta)
        expected_keys = {
            "total_pairs", "pairs_with_any_ph", "pairs_ph_rate",
            "notices_in_pairs", "ph_notices_in_pairs", "ph_rate_in_pairs",
            "ph_rate_baseline", "fishers_p",
        }
        assert expected_keys.issubset(set(result.keys()))

    def test_pair_level_detection(self):
        """Paar mit PH-Notices wird korrekt erkannt."""
        pairs = pd.DataFrame({
            "CAE_NAME": ["BuyerA", "BuyerB"],
            "WIN_NAME": ["SupA", "SupB"],
            "count": [4, 4],
            "mean_score": [0.5, 0.4],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(8),
            "CAE_NAME": ["BuyerA"] * 4 + ["BuyerB"] * 4,
            "WIN_NAME": ["SupA"] * 4 + ["SupB"] * 4,
            "VALUE_EURO": [0.01, 0.01, 50000.0, 50000.0,  # BuyerA: 2 PH
                           50000.0, 50000.0, 50000.0, 50000.0],  # BuyerB: 0 PH
        })
        result = check_pairs_placeholder_exposure(pairs, meta)
        assert result["total_pairs"] == 2
        assert result["pairs_with_any_ph"] == 1  # Nur BuyerA
        assert result["pairs_ph_rate"] == pytest.approx(0.5)

    def test_empty_pairs(self):
        """Leere Paare → leeres Ergebnis."""
        pairs = pd.DataFrame(columns=["CAE_NAME", "WIN_NAME", "count", "mean_score"])
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "CAE_NAME": ["X"],
            "WIN_NAME": ["Y"],
            "VALUE_EURO": [50000.0],
        })
        result = check_pairs_placeholder_exposure(pairs, meta)
        assert result["total_pairs"] == 0

    def test_overrepresentation_detected(self):
        """PH-ueberrepraesentierte Paare → Fisher p < 0.05."""
        # Alle Paar-Notices sind PH, Baseline nur 10%
        pairs = pd.DataFrame({
            "CAE_NAME": ["BuyerA"],
            "WIN_NAME": ["SupA"],
            "count": [20],
            "mean_score": [0.6],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(200),
            "CAE_NAME": ["BuyerA"] * 20 + ["Other"] * 180,
            "WIN_NAME": ["SupA"] * 20 + ["OtherS"] * 180,
            # Paar: 20/20 PH. Baseline: 0/180 PH
            "VALUE_EURO": [0.01] * 20 + [50000.0] * 180,
        })
        result = check_pairs_placeholder_exposure(pairs, meta)
        assert result["fishers_p"] < 0.05
        assert result["ph_rate_in_pairs"] > result["ph_rate_baseline"]

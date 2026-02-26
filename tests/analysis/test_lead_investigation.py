"""Tests fuer Lead-Investigation-Analysen (Stufe 2a)."""
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cluster_investigation import IND_COLS
from scripts.analysis.lead_investigation import (
    benchmark_stadtstaaten,
    check_pairs_for_frameworks,
    decompose_city_scores,
    decompose_price_by_cpv,
    filter_investigative_shifts,
    find_cross_lead_buyers,
    sample_ope_for_review,
)


class TestDecomposePriceByCpv:
    """Bremen vs. Bund Preisdekomposition nach CPV-Division."""

    @pytest.fixture
    def sample_data(self):
        """Minimaler Testdatensatz: 2 Regionen, 2 CPVs."""
        meta = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 9),
                "TAL_LOCATION_NUTS": [
                    "DE501",
                    "DE501",
                    "DE501",
                    "DE501",
                    "DE712",
                    "DE712",
                    "DE712",
                    "DE712",
                ],
                "CPV": [
                    "45210000",
                    "45210000",
                    "45230000",
                    "45230000",
                    "45210000",
                    "45210000",
                    "45230000",
                    "45230000",
                ],
                "VALUE_EURO": [1e6, 2e6, 3e6, 4e6, 1.5e6, 2.5e6, 3.5e6, 4.5e6],
            }
        )
        scores = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 9),
                "integrity_index": [0.6, 0.7, 0.3, 0.4, 0.2, 0.3, 0.2, 0.3],
                "ind_5_price_anomaly": [0.8, 0.9, 0.2, 0.3, 0.1, 0.2, 0.1, 0.2],
            }
        )
        return scores, meta

    def test_returns_dataframe_with_required_columns(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5")
        assert isinstance(result, pd.DataFrame)
        required = {
            "cpv_div",
            "count_region",
            "count_bund",
            "mean_price_anomaly_region",
            "mean_price_anomaly_bund",
            "delta_price_anomaly",
        }
        assert required.issubset(set(result.columns))

    def test_filters_correct_region(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5", min_count=1)
        assert len(result) > 0
        assert all(result["count_region"] > 0)

    def test_delta_is_region_minus_bund(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE5")
        for _, row in result.iterrows():
            expected_delta = (
                row["mean_price_anomaly_region"] - row["mean_price_anomaly_bund"]
            )
            assert abs(row["delta_price_anomaly"] - expected_delta) < 1e-10

    def test_empty_region_returns_empty(self, sample_data):
        scores, meta = sample_data
        result = decompose_price_by_cpv(scores, meta, nuts2_filter="DE9")
        assert len(result) == 0


class TestBenchmarkStadtstaaten:
    """Bremen vs. Hamburg vs. Berlin Vergleich."""

    @pytest.fixture
    def sample_data(self):
        """3 Stadtstaaten + 1 Flaechenland."""
        meta = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 13),
                "TAL_LOCATION_NUTS": [
                    "DE501",
                    "DE501",
                    "DE501",  # Bremen
                    "DE600",
                    "DE600",
                    "DE600",  # Hamburg
                    "DE300",
                    "DE300",
                    "DE300",  # Berlin
                    "DE212",
                    "DE212",
                    "DE212",  # Bayern
                ],
                "CPV": ["45210000"] * 12,
                "VALUE_EURO": [1e6] * 12,
                "TOP_TYPE": ["OPE"] * 12,
            }
        )
        scores = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 13),
                "integrity_index": [
                    0.5,
                    0.6,
                    0.7,  # Bremen: mean 0.6
                    0.3,
                    0.4,
                    0.35,  # Hamburg: mean 0.35
                    0.4,
                    0.35,
                    0.45,  # Berlin: mean 0.4
                    0.2,
                    0.25,
                    0.3,  # Bayern: mean 0.25
                ],
                **{col: [0.3] * 12 for col in IND_COLS},
            }
        )
        return scores, meta

    def test_returns_three_stadtstaaten(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert len(result) == 3
        assert set(result["nuts2"]) == {"DE3", "DE5", "DE6"}

    def test_contains_indicator_means(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert "mean_score" in result.columns
        assert "mean_single_bidder" in result.columns

    def test_sorted_by_mean_score_desc(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert result.iloc[0]["mean_score"] >= result.iloc[-1]["mean_score"]

    def test_includes_bund_mean_as_reference(self, sample_data):
        scores, meta = sample_data
        result = benchmark_stadtstaaten(scores, meta, min_count=2)
        assert "bund_mean_score" in result.columns


class TestDecomposeCityScores:
    """Indikator-Dekomposition fuer eine Stadt + Top-Buyer."""

    @pytest.fixture
    def sample_data(self):
        meta = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 7),
                "CAE_TOWN": ["Frankfurt am Main"] * 3 + ["Muenchen"] * 3,
                "CAE_NAME": [
                    "Buyer A",
                    "Buyer A",
                    "Buyer B",
                    "Buyer C",
                    "Buyer C",
                    "Buyer D",
                ],
                "TAL_LOCATION_NUTS": ["DE712"] * 3 + ["DE212"] * 3,
                "TOP_TYPE": ["OPE", "NOC", "OPE", "OPE", "OPE", "OPE"],
                "CPV": ["45210000"] * 6,
            }
        )
        scores = pd.DataFrame(
            {
                "ID_NOTICE_CAN": range(1, 7),
                "integrity_index": [0.5, 0.6, 0.4, 0.2, 0.3, 0.2],
                "ind_1_single_bidder": [0.3, 0.4, 0.2, 0.1, 0.2, 0.1],
                "ind_5_price_anomaly": [0.8, 0.9, 0.7, 0.1, 0.2, 0.1],
            }
        )
        return scores, meta

    def test_returns_indicator_breakdown(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Frankfurt am Main")
        assert "dominant_indicator" in result
        assert "indicator_means" in result
        assert isinstance(result["indicator_means"], dict)

    def test_returns_top_buyers(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Frankfurt am Main")
        assert "top_buyers" in result
        assert len(result["top_buyers"]) > 0
        # Buyer A hat 2 Records in Frankfurt
        assert result["top_buyers"][0]["CAE_NAME"] == "Buyer A"

    def test_unknown_city_returns_empty(self, sample_data):
        scores, meta = sample_data
        result = decompose_city_scores(scores, meta, city="Atlantis")
        assert result["count"] == 0


class TestFilterInvestigativeShifts:
    """Filtert Temporal-Shifts nach investigativer Relevanz."""

    @pytest.fixture
    def shifts(self):
        return pd.DataFrame(
            {
                "CAE_NAME": ["A", "B", "C", "D", "E"],
                "period_before": [
                    "2019-H1",
                    "2020-H1",
                    "2019-H2",
                    "2021-H1",
                    "2022-H1",
                ],
                "period_after": [
                    "2019-H2",
                    "2020-H2",
                    "2020-H1",
                    "2021-H2",
                    "2022-H2",
                ],
                "mean_before": [0.2, 0.3, 0.4, 0.5, 0.1],
                "mean_after": [0.5, 0.1, 0.7, 0.2, 0.6],
                "delta": [0.3, -0.2, 0.3, -0.3, 0.5],
                "n_before": [10, 15, 12, 8, 20],
                "n_after": [10, 15, 12, 8, 20],
                "is_covid_shift": [False, True, True, True, False],
            }
        )

    def test_excludes_covid_shifts(self, shifts):
        result = filter_investigative_shifts(shifts)
        assert all(~result["is_covid_shift"])

    def test_only_positive_delta(self, shifts):
        result = filter_investigative_shifts(shifts)
        assert all(result["delta"] > 0)

    def test_sorted_by_delta_desc(self, shifts):
        result = filter_investigative_shifts(shifts)
        deltas = result["delta"].tolist()
        assert deltas == sorted(deltas, reverse=True)

    def test_top_n_limits_output(self, shifts):
        result = filter_investigative_shifts(shifts, top_n=1)
        assert len(result) <= 1


class TestSampleOpeForReview:
    """Stichprobe aus OPE-Anomalien mit TED-Links."""

    @pytest.fixture
    def ope_validated(self):
        return pd.DataFrame(
            {
                "ID_NOTICE_CAN": [f"2021-OJS-{i}" for i in range(1, 31)],
                "integrity_index": np.linspace(0.9, 0.5, 30),
                "classification": (
                    ["plausible_anomaly"] * 15
                    + ["inconclusive"] * 10
                    + ["likely_artifact"] * 5
                ),
                "VALUE_EURO": [1e6] * 30,
                "TOP_TYPE": ["OPE"] * 30,
            }
        )

    def test_excludes_likely_artifacts(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=20, seed=42)
        assert all(result["classification"] != "likely_artifact")

    def test_returns_n_or_fewer(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=20, seed=42)
        assert len(result) <= 20

    def test_has_ted_url_column(self, ope_validated):
        result = sample_ope_for_review(ope_validated, n=5, seed=42)
        assert "ted_url" in result.columns
        for url in result["ted_url"]:
            assert url.startswith("https://ted.europa.eu/en/notice/-/detail/")

    def test_reproducible_with_seed(self, ope_validated):
        r1 = sample_ope_for_review(ope_validated, n=10, seed=42)
        r2 = sample_ope_for_review(ope_validated, n=10, seed=42)
        assert list(r1["ID_NOTICE_CAN"]) == list(r2["ID_NOTICE_CAN"])


class TestFindCrossLeadBuyers:
    """Buyer die in mehreren Leads erscheinen."""

    @pytest.fixture
    def lead_data(self):
        splitting = pd.DataFrame(
            {
                "CAE_NAME": ["Buyer A", "Buyer B"],
                "cluster_sum": [5e6, 4e6],
            }
        )
        pairs = pd.DataFrame(
            {
                "CAE_NAME": ["Buyer A", "Buyer C"],
                "WIN_NAME": ["Supplier X", "Supplier Y"],
                "count": [10, 5],
                "mean_score": [0.5, 0.4],
                "total_value": [10e6, 5e6],
            }
        )
        shifts = pd.DataFrame(
            {
                "CAE_NAME": ["Buyer A", "Buyer D"],
                "delta": [0.3, 0.2],
                "is_covid_shift": [False, False],
            }
        )
        return splitting, pairs, shifts

    def test_buyer_a_in_three_leads(self, lead_data):
        splitting, pairs, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        buyer_a = result[result["CAE_NAME"] == "Buyer A"]
        assert len(buyer_a) == 1
        assert buyer_a.iloc[0]["n_leads"] == 3

    def test_sorted_by_n_leads_desc(self, lead_data):
        splitting, pairs, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        leads_list = result["n_leads"].tolist()
        assert leads_list == sorted(leads_list, reverse=True)

    def test_has_lead_flags(self, lead_data):
        splitting, pairs, shifts = lead_data
        result = find_cross_lead_buyers(splitting, pairs, shifts)
        assert "in_splitting" in result.columns
        assert "in_pairs" in result.columns
        assert "in_shifts" in result.columns


class TestCheckPairsForFrameworks:
    """Rahmenvertrags-Check fuer Top-Buyer-Supplier-Paare."""

    @pytest.fixture
    def pairs_with_notices(self):
        """Paare mit zugeordneten Notice-IDs."""
        return pd.DataFrame(
            {
                "CAE_NAME": ["Buyer A", "Buyer B"],
                "WIN_NAME": ["Supplier X", "Supplier Y"],
                "count": [10, 5],
                "mean_score": [0.5, 0.4],
                "total_value": [10e6, 5e6],
            }
        )

    @pytest.fixture
    def meta_with_ids(self):
        return pd.DataFrame(
            {
                "ID_NOTICE_CAN": ["n1", "n2", "n3", "n4"],
                "CAE_NAME": ["Buyer A", "Buyer A", "Buyer B", "Buyer B"],
                "WIN_NAME": [
                    "Supplier X",
                    "Supplier X",
                    "Supplier Y",
                    "Supplier Y",
                ],
            }
        )

    @patch("scripts.analysis.lead_investigation.fetch_notices_batch")
    def test_returns_framework_flag(
        self, mock_fetch, pairs_with_notices, meta_with_ids
    ):
        mock_fetch.return_value = {
            "n1": {"description": [{"text": "Rahmenvereinbarung fuer Bauleistungen"}]},
            "n2": {"description": [{"text": "Neubau Schule"}]},
            "n3": {"description": [{"text": "Framework agreement"}]},
            "n4": {"description": [{"text": "Sanierung Sporthalle"}]},
        }
        result = check_pairs_for_frameworks(
            pairs_with_notices,
            meta_with_ids,
            max_notices_per_pair=2,
        )
        assert "framework_rate" in result.columns
        assert "n_checked" in result.columns

    @patch("scripts.analysis.lead_investigation.fetch_notices_batch")
    def test_framework_rate_correct(
        self, mock_fetch, pairs_with_notices, meta_with_ids
    ):
        # Mock gibt pro Aufruf nur die angeforderten IDs zurueck
        def side_effect(ids, **kwargs):
            notices = {
                "n1": {"description": [{"text": "Rahmenvereinbarung"}]},
                "n2": {"description": [{"text": "Rahmenvereinbarung"}]},
                "n3": {"description": [{"text": "Neubau"}]},
                "n4": {"description": [{"text": "Neubau"}]},
            }
            return {nid: notices[nid] for nid in ids if nid in notices}

        mock_fetch.side_effect = side_effect
        result = check_pairs_for_frameworks(
            pairs_with_notices,
            meta_with_ids,
            max_notices_per_pair=2,
        )
        # Buyer A: n1+n2 = 2/2 Rahmenvereinbarung = 100%
        buyer_a = result[result["CAE_NAME"] == "Buyer A"]
        assert buyer_a.iloc[0]["framework_rate"] == 1.0
        # Buyer B: n3+n4 = 0/2 = 0%
        buyer_b = result[result["CAE_NAME"] == "Buyer B"]
        assert buyer_b.iloc[0]["framework_rate"] == 0.0

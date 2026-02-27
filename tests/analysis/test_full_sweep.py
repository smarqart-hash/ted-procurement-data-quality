"""Tests fuer Full-Sweep-Analysen: Confounder, neue Hypothesen, Interaktionen."""
import numpy as np
import pandas as pd
import pytest

from scripts.analysis.full_sweep import (
    analyze_award_criteria,
    analyze_bidder_groups,
    analyze_central_purchasing,
    analyze_context_flags,
    analyze_criteria_matched,
    analyze_criteria_procedure_interaction,
    analyze_criteria_temporal,
    analyze_eu_funds,
    analyze_framework_impact,
    analyze_geographic_proximity,
    analyze_lot_award_splitting,
    analyze_placeholder_indicator_correlation,
    analyze_single_bidder_by_procedure,
    clean_pairs_from_confounders,
    compute_lowball_amendment_interaction,
    enrich_ope_sample,
    harden_all_findings,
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


class TestAnalyzeLotAwardSplitting:
    def test_returns_categories(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "ind_6_contract_splitting": [0.8, 0.3, 0.0],
            "integrity_index": [0.5, 0.3, 0.1],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "NUMBER_AWARDS": [3, 1, 1],
            "LOTS_NUMBER": [3, 1, 1],
        })
        result = analyze_lot_award_splitting(scores, meta)
        assert "category" in result.columns
        assert set(result["category"]) == {"single_award", "lot_award"}

    def test_multi_award_higher_splitting_score(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_6_contract_splitting": [0.7] * 10 + [0.1] * 10,
            "integrity_index": [0.5] * 20,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "NUMBER_AWARDS": [3] * 10 + [1] * 10,
            "LOTS_NUMBER": [3] * 10 + [1] * 10,
        })
        result = analyze_lot_award_splitting(scores, meta)
        lot_mean = result.loc[result["category"] == "lot_award", "mean_ind6"].iloc[0]
        single_mean = result.loc[
            result["category"] == "single_award", "mean_ind6"
        ].iloc[0]
        assert lot_mean > single_mean

    def test_excess_awards_detected(self):
        """NUMBER_AWARDS > LOTS_NUMBER = echtes Signal"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "ind_6_contract_splitting": [0.5, 0.5],
            "integrity_index": [0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "NUMBER_AWARDS": [5, 2],
            "LOTS_NUMBER": [3, 2],
        })
        result = analyze_lot_award_splitting(scores, meta)
        assert "excess_award" in set(result["category"])


class TestAnalyzeAwardCriteria:
    def test_returns_crosstab(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [1.0, 0.0, 1.0, 0.0],
            "integrity_index": [0.6, 0.3, 0.5, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "CRIT_CODE": ["L", "L", "M", "M"],
            "NUMBER_OFFERS": [1, 5, 1, 3],
        })
        result = analyze_award_criteria(scores, meta)
        assert "crit_code" in result.columns
        assert "is_single_bidder" in result.columns
        assert "mean_integrity" in result.columns

    def test_lowest_price_single_bidder_highest_score(self):
        n = 100
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": [1.0] * 25 + [0.0] * 25 + [1.0] * 25 + [0.0] * 25,
            "integrity_index": [0.8] * 25 + [0.3] * 25 + [0.5] * 25 + [0.2] * 25,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": ["L"] * 50 + ["M"] * 50,
            "NUMBER_OFFERS": [1] * 25 + [5] * 25 + [1] * 25 + [5] * 25,
        })
        result = analyze_award_criteria(scores, meta)
        l_single = result[(result["crit_code"] == "L") & result["is_single_bidder"]]
        assert l_single["mean_integrity"].iloc[0] > 0.7


class TestAnalyzeBidderGroups:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5, 0.5, 0.5, 0.5],
            "integrity_index": [0.5, 0.5, 0.5, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_AWARDED_TO_A_GROUP": ["Y", "N", "Y", "N"],
            "NUMBER_OFFERS": [3, 3, 1, 1],
        })
        result = analyze_bidder_groups(scores, meta)
        assert "is_group" in result.columns
        assert "mean_offers" in result.columns
        assert len(result) == 2

    def test_groups_have_more_offers(self):
        """Bietergemeinschaften: mehr Angebote (Wettbewerbssimulation-Hypothese)"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "ind_1_single_bidder": [0.3] * 10 + [0.7] * 10,
            "integrity_index": [0.4] * 10 + [0.5] * 10,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "B_AWARDED_TO_A_GROUP": ["Y"] * 10 + ["N"] * 10,
            "NUMBER_OFFERS": [5] * 10 + [2] * 10,
        })
        result = analyze_bidder_groups(scores, meta)
        grp_offers = result.loc[result["is_group"], "mean_offers"].iloc[0]
        no_grp_offers = result.loc[~result["is_group"], "mean_offers"].iloc[0]
        assert grp_offers > no_grp_offers


class TestAnalyzeEuFunds:
    def test_returns_comparison(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "integrity_index": [0.5, 0.3, 0.6, 0.2],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_EU_FUNDS": ["Y", "N", "Y", "N"],
        })
        result = analyze_eu_funds(scores, meta)
        assert "is_eu_funded" in result.columns
        assert "mean_integrity" in result.columns

    def test_per_indicator_breakdown(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5] * 4,
            "ind_2_short_deadline": [0.5] * 4,
            "ind_3_procedure_transparency": [0.5] * 4,
            "ind_4_repeat_winner": [0.5] * 4,
            "ind_5_price_anomaly": [0.5] * 4,
            "ind_6_contract_splitting": [0.5] * 4,
            "ind_8_contract_amendments": [0.5] * 4,
            "integrity_index": [0.5] * 4,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_EU_FUNDS": ["Y", "N", "Y", "N"],
        })
        result = analyze_eu_funds(scores, meta)
        assert "mean_ind_1_single_bidder" in result.columns


class TestAnalyzeContextFlags:
    def test_returns_all_flags(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_1_single_bidder": [0.5] * 4,
            "integrity_index": [0.5] * 4,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "B_ELECTRONIC_AUCTION": ["Y", "N", "Y", "N"],
            "B_SUBCONTRACTED": ["Y", "Y", "N", "N"],
        })
        result = analyze_context_flags(
            scores, meta, flags=["B_ELECTRONIC_AUCTION", "B_SUBCONTRACTED"]
        )
        assert "flag_name" in result.columns
        assert set(result["flag_name"]) == {
            "B_ELECTRONIC_AUCTION",
            "B_SUBCONTRACTED",
        }

    def test_p_values_present(self):
        n = 40
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": np.random.RandomState(42).rand(n),
            "integrity_index": np.random.RandomState(42).rand(n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "B_ELECTRONIC_AUCTION": ["Y"] * (n // 2) + ["N"] * (n // 2),
        })
        result = analyze_context_flags(
            scores, meta, flags=["B_ELECTRONIC_AUCTION"]
        )
        assert "p_value_integrity" in result.columns


class TestAnalyzeGeographicProximity:
    def test_returns_distance_stats(self):
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "CAE_POSTAL_CODE": ["10115", "80331", "10115"],
            "WIN_POSTAL_CODE": ["10117", "20095", "80331"],
        })
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3],
            "integrity_index": [0.3, 0.7, 0.5],
        })
        result = analyze_geographic_proximity(scores, meta)
        assert "same_plz_prefix" in result.columns
        assert "mean_integrity" in result.columns

    def test_same_region_lower_score(self):
        """Lokale Vergabe = Normalfall → niedrigere Scores erwartet"""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "integrity_index": [0.2] * 10 + [0.6] * 10,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(20),
            "CAE_POSTAL_CODE": ["10115"] * 10 + ["10115"] * 10,
            "WIN_POSTAL_CODE": ["10117"] * 10 + ["80331"] * 10,
        })
        result = analyze_geographic_proximity(scores, meta)
        local = result.loc[result["same_plz_prefix"], "mean_integrity"].iloc[0]
        remote = result.loc[~result["same_plz_prefix"], "mean_integrity"].iloc[0]
        assert local < remote


class TestLowBallAmendment:
    def test_returns_interaction_score(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "ind_5_price_anomaly": [0.9, 0.1, 0.9, 0.1],
            "ind_8_contract_amendments": [0.9, 0.9, 0.1, 0.1],
            "integrity_index": [0.5] * 4,
        })
        result = compute_lowball_amendment_interaction(scores)
        assert "interaction_score" in result.columns
        top = result.sort_values("interaction_score", ascending=False).iloc[0]
        assert top["ind_5_price_anomaly"] > 0.5
        assert top["ind_8_contract_amendments"] > 0.5

    def test_quantifies_top_n(self):
        n = 100
        rng = np.random.RandomState(42)
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_5_price_anomaly": rng.rand(n),
            "ind_8_contract_amendments": rng.rand(n),
            "integrity_index": rng.rand(n),
        })
        result = compute_lowball_amendment_interaction(scores, top_n=10)
        assert len(result) == 10


class TestSingleBidderProcedure:
    def test_crosstab_by_procedure(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "ind_1_single_bidder": [1.0, 0.0, 1.0, 0.0, 1.0, 0.0],
            "integrity_index": [0.5] * 6,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "TOP_TYPE": ["OPE", "OPE", "NOC", "NOC", "AWP", "AWP"],
            "NUMBER_OFFERS": [1, 5, 1, 3, 1, 1],
        })
        result = analyze_single_bidder_by_procedure(scores, meta)
        assert "procedure" in result.columns
        assert "single_bidder_rate" in result.columns
        ope_rate = result.loc[
            result["procedure"] == "OPE", "single_bidder_rate"
        ].iloc[0]
        awp_rate = result.loc[
            result["procedure"] == "AWP", "single_bidder_rate"
        ].iloc[0]
        assert ope_rate <= awp_rate


class TestCleanPairsFromConfounders:
    def test_removes_framework_pairs(self):
        pairs = pd.DataFrame({
            "buyer": ["A", "B", "C"],
            "supplier": ["X", "Y", "Z"],
            "pair_count": [10, 8, 5],
            "mean_score": [0.7, 0.6, 0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(6),
            "CAE_NAME": ["A", "A", "B", "B", "C", "C"],
            "WIN_NAME": ["X", "X", "Y", "Y", "Z", "Z"],
            "B_FRA_AGREEMENT": ["Y", "Y", "N", "N", "N", "N"],
            "B_ON_BEHALF": ["N", "N", "N", "N", "N", "N"],
        })
        result = clean_pairs_from_confounders(pairs, meta)
        assert "pct_framework" in result.columns
        ax = result[(result["buyer"] == "A") & (result["supplier"] == "X")]
        assert ax["pct_framework"].iloc[0] == 1.0

    def test_flags_central_purchasing(self):
        pairs = pd.DataFrame({
            "buyer": ["A", "B"],
            "supplier": ["X", "Y"],
            "pair_count": [10, 8],
            "mean_score": [0.7, 0.6],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(4),
            "CAE_NAME": ["A", "A", "B", "B"],
            "WIN_NAME": ["X", "X", "Y", "Y"],
            "B_FRA_AGREEMENT": ["N", "N", "N", "N"],
            "B_ON_BEHALF": ["Y", "Y", "N", "N"],
        })
        result = clean_pairs_from_confounders(pairs, meta)
        assert "pct_central" in result.columns
        ax = result[(result["buyer"] == "A") & (result["supplier"] == "X")]
        assert ax["pct_central"].iloc[0] == 1.0


class TestEnrichOpeSample:
    def test_returns_enriched_columns(self):
        sample = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2],
            "integrity_index": [0.7, 0.6],
            "ted_url": ["http://ted.europa.eu/1", "http://ted.europa.eu/2"],
        })
        result = enrich_ope_sample(sample, fetch_texts=False)
        assert "classification" in result.columns
        assert "notes" in result.columns

    def test_classification_defaults_to_unreviewed(self):
        sample = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.7],
            "ted_url": ["http://ted.europa.eu/1"],
        })
        result = enrich_ope_sample(sample, fetch_texts=False)
        assert result["classification"].iloc[0] == "unreviewed"


class TestHardenAllFindings:
    def test_returns_summary_table(self):
        findings = {
            "H1_central": {"p_value": 0.001, "effect_size": 0.15},
            "H2_crit_code": {"p_value": 0.03, "effect_size": 0.08},
            "H6_framework": {"p_value": 0.0001, "effect_size": 0.25},
        }
        result = harden_all_findings(findings, n_tests=9)
        assert "bonferroni_p" in result.columns
        assert "significant_after_correction" in result.columns

    def test_bonferroni_rejects_weak_findings(self):
        findings = {
            "H_weak": {"p_value": 0.04, "effect_size": 0.02},
        }
        result = harden_all_findings(findings, n_tests=9)
        weak = result[result["hypothesis"] == "H_weak"]
        assert not weak["significant_after_correction"].iloc[0]


class TestPlaceholderIndicatorCorrelation:
    """Tests fuer analyze_placeholder_indicator_correlation()."""

    def _make_test_data(self, n=200):
        """Erstellt Test-DataFrames mit bekanntem PH-Status."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": np.random.default_rng(42).uniform(0, 1, n),
            "ind_2_short_deadline": np.random.default_rng(43).uniform(0, 1, n),
            "ind_3_procedure_transparency": np.random.default_rng(44).uniform(0, 1, n),
            "ind_4_repeat_winner": np.random.default_rng(45).uniform(0, 1, n),
            "ind_5_price_anomaly": [np.nan] * (n // 2) + list(np.random.default_rng(46).uniform(0, 1, n // 2)),
            "ind_6_contract_splitting": np.random.default_rng(47).uniform(0, 1, n),
            "ind_8_contract_amendments": np.random.default_rng(48).uniform(0, 1, n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            # Erste 50 = Platzhalter (VALUE < 100), Rest = echte Werte
            "VALUE_EURO": [0.01] * 50 + [50000.0 + i * 1000 for i in range(n - 50)],
        })
        return scores, meta

    def test_returns_all_indicators(self):
        """Ergebnis enthaelt Zeile fuer jeden Indikator."""
        scores, meta = self._make_test_data()
        result = analyze_placeholder_indicator_correlation(scores, meta)
        assert len(result) == 7
        expected_cols = {"indicator", "mean_ph", "mean_non_ph", "diff",
                         "mannwhitney_p", "cohens_d", "n_ph", "n_non_ph"}
        assert expected_cols.issubset(set(result.columns))

    def test_placeholder_flag_correct(self):
        """PH-Gruppe basiert auf VALUE_EURO < threshold."""
        scores, meta = self._make_test_data(n=100)
        result = analyze_placeholder_indicator_correlation(scores, meta, threshold=100.0)
        # 50 PH-Auftraege (VALUE=0.01), 50 Nicht-PH
        row = result[result["indicator"] == "ind_1_single_bidder"].iloc[0]
        assert row["n_ph"] == 50
        assert row["n_non_ph"] == 50

    def test_empty_group_handled(self):
        """Wenn eine Gruppe leer → kein Crash, leeres Ergebnis."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(10),
            "ind_1_single_bidder": [0.5] * 10,
        })
        # Alle VALUE_EURO > 100 → keine PH-Gruppe
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(10),
            "VALUE_EURO": [50000.0] * 10,
        })
        result = analyze_placeholder_indicator_correlation(scores, meta)
        assert len(result) == 0 or all(pd.isna(result["mannwhitney_p"]))

    def test_bonferroni_applied(self):
        """p_bonferroni = p * n_testbare_indikatoren."""
        scores, meta = self._make_test_data()
        result = analyze_placeholder_indicator_correlation(scores, meta)
        assert "p_bonferroni" in result.columns
        n_tests = result["mannwhitney_p"].notna().sum()
        for _, row in result.iterrows():
            if pd.notna(row["mannwhitney_p"]):
                assert row["p_bonferroni"] == pytest.approx(
                    min(row["mannwhitney_p"] * n_tests, 1.0), abs=1e-10
                )

    def test_cohens_d_sign(self):
        """Bei systematisch hoeheren PH-Scores ist Cohen's d positiv."""
        n = 200
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "ind_1_single_bidder": [0.9] * 50 + [0.1] * 150,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "VALUE_EURO": [0.01] * 50 + [50000.0] * 150,
        })
        result = analyze_placeholder_indicator_correlation(scores, meta)
        row = result[result["indicator"] == "ind_1_single_bidder"].iloc[0]
        assert row["cohens_d"] > 0  # PH hat hoehere Scores
        assert row["diff"] > 0


# --- Tests fuer H2 Vertiefung ---


class TestAnalyzeCriteriaProcedureInteraction:
    """CRIT_CODE x TOP_TYPE Interaktion."""

    def _make_data(self, n=400, seed=42):
        rng = np.random.default_rng(seed)
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
            "ind_1_single_bidder": rng.uniform(0, 1, n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": rng.choice(["L", "M"], n, p=[0.6, 0.4]),
            "TOP_TYPE": rng.choice(["OPE", "NIC"], n, p=[0.8, 0.2]),
            "NUMBER_OFFERS": rng.integers(1, 10, n).astype(float),
        })
        return scores, meta

    def test_returns_groups(self):
        scores, meta = self._make_data()
        result = analyze_criteria_procedure_interaction(scores, meta)
        assert "groups" in result
        assert isinstance(result["groups"], pd.DataFrame)
        assert len(result["groups"]) >= 2  # Mindestens 2 Gruppen

    def test_kruskal_p_value(self):
        scores, meta = self._make_data()
        result = analyze_criteria_procedure_interaction(scores, meta)
        assert "kruskal_p" in result
        assert 0.0 <= result["kruskal_p"] <= 1.0

    def test_pairwise_bonferroni(self):
        scores, meta = self._make_data()
        result = analyze_criteria_procedure_interaction(scores, meta)
        assert "pairwise" in result
        for pw in result["pairwise"]:
            assert "p_corrected" in pw
            assert pw["p_corrected"] >= pw["p_value"] - 1e-10

    def test_edge_case_missing_group(self):
        """Nur OPE+L → kein Crash, weniger Gruppen."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(50),
            "integrity_index": [0.5] * 50,
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(50),
            "CRIT_CODE": ["L"] * 50,
            "TOP_TYPE": ["OPE"] * 50,
            "NUMBER_OFFERS": [5.0] * 50,
        })
        result = analyze_criteria_procedure_interaction(scores, meta)
        assert "groups" in result
        assert len(result["groups"]) == 1


class TestAnalyzeCriteriaTemporalTrend:
    """CRIT_CODE Verteilung ueber Zeit."""

    def _make_meta(self, n=600, seed=42):
        rng = np.random.default_rng(seed)
        years = rng.choice([2018, 2019, 2020, 2021, 2022, 2023], n)
        # Trend: spaetere Jahre mehr "M"
        crit = []
        for y in years:
            p_m = 0.2 + (y - 2018) * 0.05
            crit.append(rng.choice(["L", "M"], p=[1 - p_m, p_m]))
        return pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": crit,
            "YEAR": years,
            "NUMBER_OFFERS": rng.integers(1, 10, n).astype(float),
        })

    def test_returns_all_years(self):
        meta = self._make_meta()
        result = analyze_criteria_temporal(meta)
        assert isinstance(result, pd.DataFrame)
        assert set(result["year"]) == {2018, 2019, 2020, 2021, 2022, 2023}

    def test_pct_sum_approximately_one(self):
        meta = self._make_meta()
        result = analyze_criteria_temporal(meta)
        for _, row in result.iterrows():
            assert row["pct_L"] + row["pct_M"] == pytest.approx(1.0, abs=0.01)

    def test_trend_p_numeric(self):
        meta = self._make_meta()
        result = analyze_criteria_temporal(meta)
        assert hasattr(result, "attrs")
        assert "trend_rho" in result.attrs
        assert "trend_p" in result.attrs
        assert isinstance(result.attrs["trend_p"], float)


class TestAnalyzeCriteriaMatched:
    """PSM fuer CRIT_CODE Effekt."""

    def _make_data(self, n=400, seed=42):
        rng = np.random.default_rng(seed)
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": rng.choice(["L", "M"], n, p=[0.6, 0.4]),
            "NUMBER_OFFERS": rng.integers(1, 10, n).astype(float),
            "VALUE_EURO": rng.uniform(100_000, 10_000_000, n),
            "CPV": rng.choice(["45210000", "45310000"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES"], n, p=[0.8, 0.2]),
            "TAL_LOCATION_NUTS": rng.choice(["DE1", "DE2", "DE3"], n),
            "YEAR": rng.choice([2019, 2020, 2021, 2022], n),
        })
        return scores, meta

    def test_returns_ate(self):
        scores, meta = self._make_data()
        result = analyze_criteria_matched(scores, meta)
        assert "ate" in result
        assert isinstance(result["ate"], float)

    def test_known_effect(self):
        """Synthetisch: L hat 2 weniger Angebote als M."""
        rng = np.random.default_rng(42)
        n = 600
        crit = rng.choice(["L", "M"], n, p=[0.5, 0.5])
        offers = np.where(np.array(crit) == "L", 3.0, 5.0) + rng.normal(0, 0.5, n)
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "CRIT_CODE": crit,
            "NUMBER_OFFERS": offers,
            "VALUE_EURO": rng.uniform(100_000, 10_000_000, n),
            "CPV": rng.choice(["45210000", "45310000"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES"], n, p=[0.8, 0.2]),
            "TAL_LOCATION_NUTS": rng.choice(["DE1", "DE2"], n),
            "YEAR": rng.choice([2020, 2021], n),
        })
        result = analyze_criteria_matched(scores, meta, caliper=0.5)
        # L hat weniger Angebote → ATE negativ
        assert result["ate"] < 0

    def test_balance_check(self):
        scores, meta = self._make_data()
        result = analyze_criteria_matched(scores, meta)
        assert "balance" in result
        assert isinstance(result["balance"], pd.DataFrame)

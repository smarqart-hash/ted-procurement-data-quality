"""Tests fuer statistische Haertung (Null-Hypothesen, Multiple Comparisons, Zirkularitaet)."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.statistical_hardening import (
    compute_score_without_indicator,
    compute_splitting_p_value,
    correct_regional_comparisons,
    find_pairs_without_circularity,
    simulate_splitting_null_distribution,
)


# --- Monte-Carlo Splitting ---


class TestSimulateSplittingNull:
    """Null-Verteilung fuer Splitting-Cluster."""

    def _make_meta(self, n=100, n_buyers=5, seed=42):
        """Hilfsfunktion: Erzeugt realistische Meta-Daten."""
        rng = np.random.default_rng(seed)
        buyers = [f"Buyer_{i}" for i in range(n_buyers)]
        dates = pd.date_range("2020-01-01", periods=365, freq="D")
        chosen_dates = pd.DatetimeIndex(rng.choice(dates, n))
        return pd.DataFrame({
            "CAE_NAME": rng.choice(buyers, n),
            "CPV": rng.choice([45210000, 45310000], n),
            "VALUE_EURO": rng.uniform(500_000, 3_000_000, n),
            "DT_DISPATCH": chosen_dates.strftime("%d/%m/%y"),
            "YEAR": [2020] * n,
        })

    def test_returns_expected_keys(self):
        meta = self._make_meta(n=50)
        result = simulate_splitting_null_distribution(meta, n_simulations=10)
        assert "null_distribution" in result
        assert "mean_expected" in result
        assert "std_expected" in result
        assert "percentiles" in result
        assert "n_groups" in result

    def test_null_distribution_length_matches_n_simulations(self):
        meta = self._make_meta(n=50)
        result = simulate_splitting_null_distribution(meta, n_simulations=50)
        assert len(result["null_distribution"]) == 50

    def test_empty_meta_returns_empty(self):
        meta = pd.DataFrame(columns=["CAE_NAME", "CPV", "VALUE_EURO", "DT_DISPATCH", "YEAR"])
        result = simulate_splitting_null_distribution(meta, n_simulations=10)
        assert result["n_groups"] == 0
        assert result["mean_expected"] == 0.0

    def test_single_record_groups_produce_no_clusters(self):
        """Gruppen mit nur 1 Record koennen keine Cluster bilden."""
        meta = pd.DataFrame({
            "CAE_NAME": ["A", "B", "C"],
            "CPV": [45210000, 45310000, 45410000],
            "VALUE_EURO": [2e6, 2e6, 2e6],
            "DT_DISPATCH": ["01/03/20", "15/03/20", "01/04/20"],
            "YEAR": [2020, 2020, 2020],
        })
        result = simulate_splitting_null_distribution(meta, n_simulations=10)
        assert result["n_groups"] == 0

    def test_reproducible_with_seed(self):
        meta = self._make_meta(n=80)
        r1 = simulate_splitting_null_distribution(meta, n_simulations=20, seed=123)
        r2 = simulate_splitting_null_distribution(meta, n_simulations=20, seed=123)
        np.testing.assert_array_equal(r1["null_distribution"], r2["null_distribution"])

    def test_null_distribution_is_non_negative(self):
        meta = self._make_meta(n=100)
        result = simulate_splitting_null_distribution(meta, n_simulations=50)
        assert (result["null_distribution"] >= 0).all()


class TestComputeSplittingPValue:
    """p-Wert-Berechnung fuer Splitting."""

    def test_high_observed_low_p_value(self):
        """Sehr hohe beobachtete Anzahl sollte niedrigen p-Wert ergeben."""
        null_result = {
            "null_distribution": np.array([1, 2, 1, 3, 2, 1, 2, 1, 3, 2]),
            "mean_expected": 1.8,
        }
        result = compute_splitting_p_value(observed_count=100, null_result=null_result)
        assert result["p_value"] == 0.0
        assert result["significant_005"] is True
        assert result["significant_001"] is True

    def test_low_observed_high_p_value(self):
        """Beobachtung unter dem Median der Null-Verteilung → hoher p-Wert."""
        null_result = {
            "null_distribution": np.array([10, 12, 8, 15, 11, 9, 13, 14, 10, 12]),
            "mean_expected": 11.4,
        }
        result = compute_splitting_p_value(observed_count=5, null_result=null_result)
        assert result["p_value"] == 1.0
        assert result["significant_005"] is False

    def test_ratio_calculation(self):
        null_result = {
            "null_distribution": np.array([10, 10, 10]),
            "mean_expected": 10.0,
        }
        result = compute_splitting_p_value(observed_count=30, null_result=null_result)
        assert result["ratio"] == 3.0

    def test_empty_null_distribution(self):
        null_result = {
            "null_distribution": np.array([]),
            "mean_expected": 0.0,
        }
        result = compute_splitting_p_value(observed_count=10, null_result=null_result)
        assert result["p_value"] == 1.0


# --- Multiple Comparisons ---


class TestCorrectRegionalComparisons:
    """Bonferroni/BH-Korrektur fuer regionale Vergleiche."""

    def _make_regional(self, n_regions=16):
        """Hilfsfunktion: Regionale Scores mit bekannten Werten."""
        regions = [f"DE{i}" for i in range(n_regions)]
        counts = [500] * n_regions
        # Ein Ausreisser (Index 0), Rest um 0.23
        means = [0.23] * n_regions
        means[0] = 0.29  # "Bremen"-Ausreisser
        return pd.DataFrame({
            "region": regions,
            "count": counts,
            "mean_score": means,
            "std_score": [0.09] * n_regions,
            "p90_score": [0.35] * n_regions,
        })

    def test_bonferroni_adds_expected_columns(self):
        df = self._make_regional()
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000)
        assert "z_score" in result.columns
        assert "p_value" in result.columns
        assert "p_corrected" in result.columns
        assert "significant" in result.columns
        assert "effect_size_d" in result.columns

    def test_bonferroni_corrects_p_values(self):
        """Bonferroni multipliziert p-Werte mit Anzahl Vergleiche."""
        df = self._make_regional(n_regions=16)
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000, method="bonferroni")
        # p_corrected sollte >= p_value sein
        for _, row in result.iterrows():
            assert row["p_corrected"] >= row["p_value"] - 1e-10

    def test_small_effect_not_significant_after_correction(self):
        """Kleiner Effekt bei 16 Vergleichen sollte nach Bonferroni nicht signifikant sein."""
        df = self._make_regional(n_regions=16)
        # Setze alle means sehr nah beieinander
        df["mean_score"] = 0.23 + np.linspace(0, 0.005, 16)
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000, method="bonferroni")
        # Keiner sollte signifikant sein bei so kleinem Effekt
        assert result["significant"].sum() <= 2

    def test_large_effect_significant_after_correction(self):
        """Grosser Effekt sollte auch nach Bonferroni signifikant bleiben."""
        df = pd.DataFrame({
            "region": ["DE0", "DE1", "DE2"],
            "count": [5000, 5000, 5000],
            "mean_score": [0.40, 0.23, 0.23],
            "std_score": [0.09, 0.09, 0.09],
            "p90_score": [0.35, 0.35, 0.35],
        })
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000, method="bonferroni")
        # DE0 mit mean 0.40 vs. national 0.23 sollte signifikant sein
        de0 = result[result["region"] == "DE0"]
        assert bool(de0.iloc[0]["significant"]) is True

    def test_bh_method_works(self):
        df = self._make_regional()
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000, method="bh")
        assert "p_corrected" in result.columns
        assert all(result["p_corrected"] <= 1.0)
        assert all(result["p_corrected"] >= 0.0)

    def test_effect_size_d_calculation(self):
        """Cohen's d = (mean_region - mean_national) / std_national."""
        df = pd.DataFrame({
            "region": ["DE0"],
            "count": [1000],
            "mean_score": [0.32],
            "std_score": [0.09],
            "p90_score": [0.35],
        })
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000)
        expected_d = (0.32 - 0.23) / 0.09
        assert result.iloc[0]["effect_size_d"] == pytest.approx(expected_d, abs=0.01)

    def test_empty_input(self):
        df = pd.DataFrame(columns=["region", "count", "mean_score", "std_score", "p90_score"])
        result = correct_regional_comparisons(df, 0.23, 0.09, 50000)
        assert len(result) == 0

    def test_invalid_method_raises(self):
        df = self._make_regional(n_regions=3)
        with pytest.raises(ValueError, match="Unbekannte Methode"):
            correct_regional_comparisons(df, 0.23, 0.09, 50000, method="holm")


# --- Zirkularitaets-Check ---


class TestComputeScoreWithoutIndicator:
    """Score-Berechnung ohne zirkulaeren Indikator."""

    def test_excludes_indicator(self):
        scores = pd.DataFrame({
            "ind_1_single_bidder": [0.5],
            "ind_2_short_deadline": [0.3],
            "ind_3_procedure_transparency": [0.0],
            "ind_4_repeat_winner": [0.9],
            "ind_5_price_anomaly": [0.2],
            "ind_6_contract_splitting": [0.1],
            "ind_8_contract_amendments": [0.0],
        })
        result = compute_score_without_indicator(scores, "ind_4_repeat_winner")
        # Mean ohne ind_4: (0.5+0.3+0.0+0.2+0.1+0.0) / 6 = 1.1/6
        expected = (0.5 + 0.3 + 0.0 + 0.2 + 0.1 + 0.0) / 6
        assert result.iloc[0] == pytest.approx(expected, abs=0.001)

    def test_invalid_indicator_raises(self):
        scores = pd.DataFrame({"ind_1_single_bidder": [0.5]})
        with pytest.raises(ValueError, match="Unbekannter Indikator"):
            compute_score_without_indicator(scores, "ind_99_fake")

    def test_result_lower_when_excluded_is_high(self):
        """Wenn der ausgeschlossene Indikator hoch war, sinkt der Score."""
        scores = pd.DataFrame({
            "ind_1_single_bidder": [0.1],
            "ind_2_short_deadline": [0.1],
            "ind_3_procedure_transparency": [0.1],
            "ind_4_repeat_winner": [0.9],
            "ind_5_price_anomaly": [0.1],
            "ind_6_contract_splitting": [0.1],
            "ind_8_contract_amendments": [0.1],
        })
        original = scores[
            ["ind_1_single_bidder", "ind_2_short_deadline", "ind_3_procedure_transparency",
             "ind_4_repeat_winner", "ind_5_price_anomaly", "ind_6_contract_splitting",
             "ind_8_contract_amendments"]
        ].mean(axis=1)
        cleaned = compute_score_without_indicator(scores, "ind_4_repeat_winner")
        assert cleaned.iloc[0] < original.iloc[0]


class TestFindPairsWithoutCircularity:
    """Buyer-Supplier-Paare mit bereinigtem Score."""

    def _make_data(self):
        """Hilfsfunktion: Paare mit hohem Repeat-Winner-Score."""
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "integrity_index": [0.45, 0.45, 0.45, 0.1, 0.1],
            "ind_1_single_bidder": [0.1, 0.1, 0.1, 0.1, 0.1],
            "ind_2_short_deadline": [0.1, 0.1, 0.1, 0.1, 0.1],
            "ind_3_procedure_transparency": [0.0, 0.0, 0.0, 0.0, 0.0],
            "ind_4_repeat_winner": [0.95, 0.95, 0.95, 0.1, 0.1],
            "ind_5_price_anomaly": [0.1, 0.1, 0.1, 0.1, 0.1],
            "ind_6_contract_splitting": [0.05, 0.05, 0.05, 0.05, 0.05],
            "ind_8_contract_amendments": [0.0, 0.0, 0.0, 0.0, 0.0],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5],
            "CAE_NAME": ["BuyerA", "BuyerA", "BuyerA", "BuyerB", "BuyerB"],
            "WIN_NAME": ["SupX", "SupX", "SupX", "SupY", "SupZ"],
            "VALUE_EURO": [1e6, 2e6, 3e6, 1e6, 2e6],
        })
        return scores, meta

    def test_returns_tuple(self):
        scores, meta = self._make_data()
        result = find_pairs_without_circularity(scores, meta, min_count=3, min_score=0.0)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_cleaned_score_lower_than_original(self):
        """Bereinigter Score sollte niedriger sein wenn ind_4 hoch war."""
        scores, meta = self._make_data()
        pairs_df, _ = find_pairs_without_circularity(scores, meta, min_count=3, min_score=0.0)
        if len(pairs_df) > 0:
            row = pairs_df.iloc[0]
            assert row["mean_score_clean"] < row["mean_score_original"]

    def test_drops_pairs_that_were_only_circular(self):
        """Paare die NUR durch ind_4 auffaellig waren, sollten wegfallen."""
        scores, meta = self._make_data()
        # min_score=0.35 — Original-Score ist ~0.45, bereinigt ~0.058
        _, n_dropped = find_pairs_without_circularity(
            scores, meta, min_count=3, min_score=0.35,
        )
        # BuyerA+SupX hat original ~0.45 aber bereinigt ~0.058 → faellt raus
        assert n_dropped >= 1

    def test_includes_score_delta(self):
        scores, meta = self._make_data()
        pairs_df, _ = find_pairs_without_circularity(scores, meta, min_count=3, min_score=0.0)
        assert "score_delta" in pairs_df.columns

    def test_empty_when_no_pairs(self):
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "integrity_index": [0.5],
            "ind_1_single_bidder": [0.5],
            "ind_4_repeat_winner": [0.5],
        })
        meta = pd.DataFrame({
            "ID_NOTICE_CAN": [1],
            "CAE_NAME": ["A"],
            "WIN_NAME": ["X"],
            "VALUE_EURO": [1e6],
        })
        pairs_df, n_dropped = find_pairs_without_circularity(scores, meta, min_count=3)
        assert len(pairs_df) == 0

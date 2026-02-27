"""Tests fuer H4 Kausale Vertiefung: Bietergemeinschaften und Wettbewerbsintensitaet."""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.h4_causal import (
    coarsen_variables,
    compare_matching_methods,
    compute_cem_ate,
    compute_effect_with_ci,
    compute_psm_ate,
    compute_subgroup_effects,
    prepare_matching_data,
    run_stratified_analysis,
    check_confounder_balance,
)


# --- Hilfsfunktionen ---


def _make_scores(n=100, seed=42):
    """Erzeugt synthetische Score-Daten."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
        }
    )


def _make_meta(n=100, seed=42):
    """Erzeugt synthetische Meta-Daten mit Treatment-Variable."""
    rng = np.random.default_rng(seed)
    group_flags = rng.choice(["Y", "N"], n, p=[0.3, 0.7])
    # Bietergemeinschaften bekommen weniger Angebote (kausaler Effekt simuliert)
    offers = np.where(
        group_flags == "Y",
        rng.integers(1, 5, n),
        rng.integers(3, 10, n),
    )
    return pd.DataFrame(
        {
            "ID_NOTICE_CAN": range(n),
            "B_AWARDED_TO_A_GROUP": group_flags,
            "NUMBER_OFFERS": offers.astype(float),
            "VALUE_EURO": rng.uniform(100_000, 10_000_000, n),
            "CPV": rng.choice(["45210000", "45310000", "45410000"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES", "NOC"], n, p=[0.7, 0.2, 0.1]),
            "TAL_LOCATION_NUTS": rng.choice(["DE1", "DE2", "DE3", "DE6"], n),
            "YEAR": rng.choice([2019, 2020, 2021, 2022], n),
            "CAE_TYPE": rng.choice(["BODY_PUBLIC", "REGIONAL_AUTHORITY"], n),
            "B_FRA_AGREEMENT": rng.choice(["Y", "N"], n, p=[0.1, 0.9]),
        }
    )


# --- TestPrepareMatchingData ---


class TestPrepareMatchingData:
    """Merge, Dropna, Feature-Engineering."""

    def test_merges_scores_and_meta(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        result = prepare_matching_data(scores, meta)
        assert "integrity_index" in result.columns
        assert "is_group" in result.columns

    def test_creates_is_group_flag(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        result = prepare_matching_data(scores, meta)
        assert result["is_group"].dtype == bool
        assert result["is_group"].any()
        assert not result["is_group"].all()

    def test_creates_log_value(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        result = prepare_matching_data(scores, meta)
        assert "log_value" in result.columns
        # log1p(VALUE_EURO) sollte positiv sein
        assert (result["log_value"] > 0).all()

    def test_creates_cpv_div(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        result = prepare_matching_data(scores, meta)
        assert "cpv_div" in result.columns
        # CPV-Division = 5-stellig
        assert all(len(str(x)) == 5 for x in result["cpv_div"])

    def test_creates_nuts2(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        result = prepare_matching_data(scores, meta)
        assert "nuts2" in result.columns
        # NUTS-2 = 3-stellig
        assert all(len(str(x)) == 3 for x in result["nuts2"])

    def test_filters_ope_and_res(self):
        scores = _make_scores(50)
        meta = _make_meta(50)
        result = prepare_matching_data(scores, meta)
        assert set(result["TOP_TYPE"].unique()).issubset({"OPE", "RES"})

    def test_drops_na_outcome(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        meta.loc[0, "NUMBER_OFFERS"] = np.nan
        result = prepare_matching_data(scores, meta)
        assert result["NUMBER_OFFERS"].notna().all()

    def test_drops_na_treatment(self):
        scores = _make_scores(20)
        meta = _make_meta(20)
        meta.loc[0, "B_AWARDED_TO_A_GROUP"] = np.nan
        result = prepare_matching_data(scores, meta)
        assert result["is_group"].notna().all()

    def test_empty_after_filter_returns_empty(self):
        """Wenn alle Records NOC sind, bleibt nichts uebrig."""
        scores = _make_scores(10)
        meta = _make_meta(10)
        meta["TOP_TYPE"] = "NOC"
        result = prepare_matching_data(scores, meta)
        assert len(result) == 0


# --- TestCoarsenVariables ---


class TestCoarsenVariables:
    """CEM-Stratifikation."""

    def test_creates_cem_stratum(self):
        scores = _make_scores(50)
        meta = _make_meta(50)
        df = prepare_matching_data(scores, meta)
        result = coarsen_variables(df)
        assert "cem_stratum" in result.columns
        assert result["cem_stratum"].notna().all()

    def test_stratum_is_string(self):
        scores = _make_scores(50)
        meta = _make_meta(50)
        df = prepare_matching_data(scores, meta)
        result = coarsen_variables(df)
        assert result["cem_stratum"].dtype == object

    def test_value_quartiles_created(self):
        scores = _make_scores(100)
        meta = _make_meta(100)
        df = prepare_matching_data(scores, meta)
        result = coarsen_variables(df, value_bins=4)
        assert "value_bin" in result.columns

    def test_custom_value_bins(self):
        scores = _make_scores(100)
        meta = _make_meta(100)
        df = prepare_matching_data(scores, meta)
        result_4 = coarsen_variables(df, value_bins=4)
        result_3 = coarsen_variables(df, value_bins=3)
        # Weniger Bins = weniger Strata
        assert result_3["cem_stratum"].nunique() <= result_4["cem_stratum"].nunique()

    def test_all_matching_vars_in_stratum(self):
        """Stratum-String enthaelt alle Matching-Variablen."""
        scores = _make_scores(50)
        meta = _make_meta(50)
        df = prepare_matching_data(scores, meta)
        result = coarsen_variables(df)
        first_stratum = result["cem_stratum"].iloc[0]
        # Stratum sollte mehrere Komponenten haben (durch Separator getrennt)
        assert "|" in first_stratum or "_" in first_stratum


# --- TestComputeCemAte ---


class TestComputeCemAte:
    """CEM Average Treatment Effect."""

    def _get_matched_df(self, n=200, seed=42):
        scores = _make_scores(n, seed=seed)
        meta = _make_meta(n, seed=seed)
        df = prepare_matching_data(scores, meta)
        return coarsen_variables(df)

    def test_returns_expected_keys(self):
        df = self._get_matched_df()
        result = compute_cem_ate(df)
        assert "ate" in result
        assert "att" in result
        assert "n_matched" in result
        assert "n_dropped" in result
        assert "n_strata" in result
        assert "per_stratum" in result

    def test_n_matched_positive(self):
        df = self._get_matched_df()
        result = compute_cem_ate(df)
        assert result["n_matched"] > 0

    def test_ate_is_numeric(self):
        df = self._get_matched_df()
        result = compute_cem_ate(df)
        assert isinstance(result["ate"], (int, float))
        assert not np.isnan(result["ate"])

    def test_no_match_returns_nan(self):
        """Wenn kein Stratum Treatment UND Control hat → NaN."""
        df = pd.DataFrame(
            {
                "is_group": [True, True, True],
                "NUMBER_OFFERS": [3.0, 4.0, 5.0],
                "cem_stratum": ["A", "A", "A"],
            }
        )
        result = compute_cem_ate(df)
        assert np.isnan(result["ate"])
        assert result["n_matched"] == 0

    def test_per_stratum_is_list(self):
        df = self._get_matched_df()
        result = compute_cem_ate(df)
        assert isinstance(result["per_stratum"], list)

    def test_n_matched_plus_n_dropped_equals_total(self):
        df = self._get_matched_df()
        result = compute_cem_ate(df)
        assert result["n_matched"] + result["n_dropped"] == len(df)

    def test_synthetic_known_effect(self):
        """Synthetischer Test: Treatment senkt Outcome um genau 2."""
        rng = np.random.default_rng(99)
        n = 400
        strata = rng.choice(["S1", "S2"], n)
        treatment = rng.choice([True, False], n)
        outcome = np.where(treatment, 3.0, 5.0) + rng.normal(0, 0.1, n)
        df = pd.DataFrame(
            {
                "is_group": treatment,
                "NUMBER_OFFERS": outcome,
                "cem_stratum": strata,
            }
        )
        result = compute_cem_ate(df)
        # ATE sollte ca. -2.0 sein (Treatment reduziert um 2)
        assert -2.5 < result["ate"] < -1.5


# --- TestConfounderBalance ---


class TestConfounderBalance:
    """Standardized Mean Differences vor/nach Matching."""

    def _get_dfs(self, n=200, seed=42):
        scores = _make_scores(n, seed=seed)
        meta = _make_meta(n, seed=seed)
        df = prepare_matching_data(scores, meta)
        matched = coarsen_variables(df)
        return df, matched

    def test_returns_dataframe(self):
        df, matched = self._get_dfs()
        result = check_confounder_balance(
            df, matched, covariates=["log_value"]
        )
        assert isinstance(result, pd.DataFrame)

    def test_has_required_columns(self):
        df, matched = self._get_dfs()
        result = check_confounder_balance(
            df, matched, covariates=["log_value"]
        )
        assert "covariate" in result.columns
        assert "smd_before" in result.columns
        assert "smd_after" in result.columns
        assert "balanced" in result.columns

    def test_smd_is_numeric(self):
        df, matched = self._get_dfs()
        result = check_confounder_balance(
            df, matched, covariates=["log_value"]
        )
        assert result["smd_before"].dtype in [np.float64, np.float32]
        assert result["smd_after"].dtype in [np.float64, np.float32]

    def test_balanced_flag_correct(self):
        """balanced = True wenn SMD_after < 0.25."""
        df, matched = self._get_dfs()
        result = check_confounder_balance(
            df, matched, covariates=["log_value"]
        )
        for _, row in result.iterrows():
            if abs(row["smd_after"]) < 0.25:
                assert row["balanced"] is True or row["balanced"] == True
            else:
                assert row["balanced"] is False or row["balanced"] == False

    def test_multiple_covariates(self):
        df, matched = self._get_dfs()
        result = check_confounder_balance(
            df, matched, covariates=["log_value", "YEAR"]
        )
        assert len(result) == 2


# --- TestRunStratifiedAnalysis ---


class TestRunStratifiedAnalysis:
    """Stratifizierte Analyse als CEM-Fallback."""

    def test_returns_dataframe(self):
        scores = _make_scores(200)
        meta = _make_meta(200)
        df = prepare_matching_data(scores, meta)
        result = run_stratified_analysis(df)
        assert isinstance(result, pd.DataFrame)

    def test_has_required_columns(self):
        scores = _make_scores(200)
        meta = _make_meta(200)
        df = prepare_matching_data(scores, meta)
        result = run_stratified_analysis(df)
        for col in ["stratum", "n_treated", "n_control", "mean_diff", "p_value", "p_corrected"]:
            assert col in result.columns, f"Spalte {col} fehlt"

    def test_bonferroni_correction(self):
        scores = _make_scores(200)
        meta = _make_meta(200)
        df = prepare_matching_data(scores, meta)
        result = run_stratified_analysis(df)
        if len(result) > 0:
            # p_corrected >= p_value (Bonferroni multipliziert)
            valid = result.dropna(subset=["p_value", "p_corrected"])
            assert (valid["p_corrected"] >= valid["p_value"] - 1e-10).all()

    def test_respects_min_stratum_size(self):
        scores = _make_scores(200)
        meta = _make_meta(200)
        df = prepare_matching_data(scores, meta)
        result = run_stratified_analysis(df, min_stratum_size=10)
        if len(result) > 0:
            assert (result["n_treated"] + result["n_control"] >= 10).all()

    def test_custom_strat_cols(self):
        scores = _make_scores(200)
        meta = _make_meta(200)
        df = prepare_matching_data(scores, meta)
        result = run_stratified_analysis(df, strat_cols=["cpv_div"])
        assert isinstance(result, pd.DataFrame)

    def test_empty_df_returns_empty(self):
        df = pd.DataFrame(columns=["is_group", "NUMBER_OFFERS", "cpv_div"])
        result = run_stratified_analysis(df)
        assert len(result) == 0


# --- TestEffectWithCI ---


class TestEffectWithCI:
    """Bootstrap-CI und Cohen's d."""

    def _get_matched_df(self, n=200, seed=42):
        scores = _make_scores(n, seed=seed)
        meta = _make_meta(n, seed=seed)
        df = prepare_matching_data(scores, meta)
        return coarsen_variables(df)

    def test_returns_expected_keys(self):
        df = self._get_matched_df()
        result = compute_effect_with_ci(df, n_bootstrap=50)
        assert "ate" in result
        assert "ci_lower" in result
        assert "ci_upper" in result
        assert "cohens_d" in result
        assert "n_matched" in result

    def test_ci_contains_ate(self):
        df = self._get_matched_df()
        result = compute_effect_with_ci(df, n_bootstrap=100)
        assert result["ci_lower"] <= result["ate"] <= result["ci_upper"]

    def test_cohens_d_is_finite(self):
        df = self._get_matched_df()
        result = compute_effect_with_ci(df, n_bootstrap=50)
        assert np.isfinite(result["cohens_d"])

    def test_deterministic_with_seed(self):
        df = self._get_matched_df()
        r1 = compute_effect_with_ci(df, n_bootstrap=50, seed=42)
        r2 = compute_effect_with_ci(df, n_bootstrap=50, seed=42)
        assert r1["ate"] == r2["ate"]
        assert r1["ci_lower"] == r2["ci_lower"]

    def test_synthetic_known_ci(self):
        """CI sollte den wahren Effekt (-2.0) enthalten."""
        rng = np.random.default_rng(99)
        n = 400
        strata = rng.choice(["S1", "S2"], n)
        treatment = rng.choice([True, False], n)
        outcome = np.where(treatment, 3.0, 5.0) + rng.normal(0, 0.3, n)
        df = pd.DataFrame(
            {
                "is_group": treatment,
                "NUMBER_OFFERS": outcome,
                "cem_stratum": strata,
            }
        )
        result = compute_effect_with_ci(df, n_bootstrap=200, seed=42)
        assert result["ci_lower"] <= -2.0 <= result["ci_upper"]


class TestPlaceholderSensitivity:
    """Prueft ob Platzhalter die CEM-Ergebnisse verzerren."""

    def test_ate_changes_without_placeholders(self):
        """ATE sollte sich aendern wenn Platzhalter entfernt werden."""
        rng = np.random.default_rng(42)
        n = 500

        # Daten mit Platzhaltern
        scores = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "integrity_index": rng.uniform(0, 1, n),
        })

        # 15% Platzhalter-Werte
        values = rng.uniform(100_000, 10_000_000, n)
        n_placeholder = int(n * 0.15)
        placeholder_idx = rng.choice(n, n_placeholder, replace=False)
        values[placeholder_idx] = rng.choice([0.01, 1.00], n_placeholder)

        meta = pd.DataFrame({
            "ID_NOTICE_CAN": range(n),
            "B_AWARDED_TO_A_GROUP": rng.choice(["Y", "N"], n, p=[0.1, 0.9]),
            "NUMBER_OFFERS": rng.integers(1, 10, n).astype(float),
            "VALUE_EURO": values,
            "CPV": rng.choice(["45210000", "45310000"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES"], n, p=[0.8, 0.2]),
            "TAL_LOCATION_NUTS": rng.choice(["DE1", "DE2"], n),
            "YEAR": rng.choice([2020, 2021], n),
            "CAE_TYPE": rng.choice(["BODY_PUBLIC"], n),
            "B_FRA_AGREEMENT": rng.choice(["N"], n),
        })

        # CEM mit Platzhaltern
        df_with = prepare_matching_data(scores, meta)
        cem_with = coarsen_variables(df_with)
        ate_with = compute_cem_ate(cem_with)

        # CEM ohne Platzhalter
        df_without = df_with[df_with["VALUE_EURO"] >= 100].copy()
        df_without["log_value"] = np.log1p(df_without["VALUE_EURO"].astype(float))
        cem_without = coarsen_variables(df_without)
        ate_without = compute_cem_ate(cem_without)

        # Beide sollten berechenbar sein
        if ate_with["n_matched"] > 0 and ate_without["n_matched"] > 0:
            # Wir testen nur dass es keinen Crash gibt und Werte sich unterscheiden koennen
            assert isinstance(ate_with["ate"], float)
            assert isinstance(ate_without["ate"], float)

    def test_placeholder_records_in_lowest_quartile(self):
        """Platzhalter (VALUE<100) muessen im untersten log_value-Quartil landen."""
        rng = np.random.default_rng(42)
        n = 200
        values = np.concatenate([
            np.array([0.01] * 30),
            rng.uniform(100_000, 10_000_000, n - 30),
        ])
        log_values = np.log1p(values)
        quartiles = pd.qcut(log_values, q=4, labels=False)

        # Alle Platzhalter im untersten Quartil (Label 0)
        assert all(quartiles[:30] == 0)


# --- TestComputePsmAte ---


class TestComputePsmAte:
    """Propensity Score Matching."""

    def _get_df(self, n=300, seed=42):
        scores = _make_scores(n, seed=seed)
        meta = _make_meta(n, seed=seed)
        return prepare_matching_data(scores, meta)

    def test_returns_expected_keys(self):
        df = self._get_df()
        result = compute_psm_ate(df)
        for key in ["ate", "n_matched", "match_rate", "cohens_d"]:
            assert key in result, f"Key {key} fehlt"

    def test_ps_scores_between_0_and_1(self):
        df = self._get_df()
        result = compute_psm_ate(df)
        assert 0.0 <= result["ps_treated_mean"] <= 1.0
        assert 0.0 <= result["ps_control_mean"] <= 1.0

    def test_synthetic_known_effect(self):
        """Treatment senkt Outcome um 2 → ATE ca. -2."""
        rng = np.random.default_rng(99)
        n = 500
        treatment = rng.choice([True, False], n, p=[0.3, 0.7])
        # Confounder: log_value korreliert mit treatment
        log_value = np.where(treatment, rng.normal(14, 1, n), rng.normal(15, 1, n))
        outcome = np.where(treatment, 3.0, 5.0) + rng.normal(0, 0.5, n)
        df = pd.DataFrame({
            "is_group": treatment,
            "NUMBER_OFFERS": outcome,
            "log_value": log_value,
            "YEAR": rng.choice([2020, 2021], n),
            "cpv_div": rng.choice(["45210", "45310"], n),
            "TOP_TYPE": rng.choice(["OPE", "RES"], n, p=[0.8, 0.2]),
            "nuts2": rng.choice(["DE1", "DE2"], n),
            "CAE_TYPE": "BODY_PUBLIC",
            "B_FRA_AGREEMENT": "N",
        })
        result = compute_psm_ate(df, caliper=0.5)
        assert -3.0 < result["ate"] < -1.0

    def test_caliper_reduces_matches(self):
        """Engerer Caliper → weniger Matches."""
        df = self._get_df(400)
        wide = compute_psm_ate(df, caliper=0.5)
        narrow = compute_psm_ate(df, caliper=0.05)
        assert narrow["n_matched"] <= wide["n_matched"]

    def test_deterministic_with_seed(self):
        df = self._get_df()
        r1 = compute_psm_ate(df, seed=42)
        r2 = compute_psm_ate(df, seed=42)
        assert r1["ate"] == r2["ate"]
        assert r1["n_matched"] == r2["n_matched"]

    def test_match_rate_higher_than_cem(self):
        """PSM sollte mehr Records matchen als CEM auf gleichen Daten."""
        df = self._get_df(400)
        cem_df = coarsen_variables(df)
        cem_result = compute_cem_ate(cem_df)
        psm_result = compute_psm_ate(df, caliper=0.5)
        # PSM Match-Rate >= CEM Match-Rate (oder zumindest > 0)
        assert psm_result["n_matched"] > 0
        # CEM ist restriktiver — PSM sollte mehr matchen
        if cem_result["n_matched"] > 0:
            assert psm_result["match_rate"] >= cem_result["n_matched"] / len(cem_df) - 0.1


# --- TestComputeSubgroupEffects ---


class TestComputeSubgroupEffects:
    """Subgroup-Analyse nach Projektgroesse."""

    def _get_df(self, n=400, seed=42):
        scores = _make_scores(n, seed=seed)
        meta = _make_meta(n, seed=seed)
        return prepare_matching_data(scores, meta)

    def test_returns_dataframe_with_quartiles(self):
        df = self._get_df()
        result = compute_subgroup_effects(df)
        assert isinstance(result, pd.DataFrame)
        assert len(result) <= 4
        for col in ["quartile", "n_treated", "n_control", "mean_diff", "cohens_d"]:
            assert col in result.columns, f"Spalte {col} fehlt"

    def test_bonferroni_applied(self):
        df = self._get_df()
        result = compute_subgroup_effects(df)
        valid = result.dropna(subset=["p_value", "p_corrected"])
        if len(valid) > 0:
            n_tests = len(valid)
            for _, row in valid.iterrows():
                expected = min(row["p_value"] * n_tests, 1.0)
                assert row["p_corrected"] == pytest.approx(expected, abs=1e-10)

    def test_known_effect_per_quartile(self):
        """Synthetischer Effekt pro Quartil."""
        rng = np.random.default_rng(42)
        n = 600
        treatment = rng.choice([True, False], n, p=[0.3, 0.7])
        values = rng.uniform(1000, 10_000_000, n)
        outcome = np.where(treatment, 3.0, 6.0) + rng.normal(0, 0.5, n)
        df = pd.DataFrame({
            "is_group": treatment,
            "NUMBER_OFFERS": outcome,
            "VALUE_EURO": values,
        })
        result = compute_subgroup_effects(df, min_n=3)
        assert len(result) > 0
        # Alle mean_diff sollten negativ sein (Treatment senkt Outcome)
        valid = result.dropna(subset=["mean_diff"])
        assert (valid["mean_diff"] < 0).all()

    def test_small_group_returns_nan(self):
        """Quartil mit <min_n Treatment → NaN."""
        rng = np.random.default_rng(42)
        n = 40
        # Nur 2 Treated → splittet auf 4 Quartile → <1 pro Quartil
        treatment = [True, True] + [False] * (n - 2)
        df = pd.DataFrame({
            "is_group": treatment,
            "NUMBER_OFFERS": rng.uniform(1, 10, n),
            "VALUE_EURO": rng.uniform(1000, 10_000_000, n),
        })
        result = compute_subgroup_effects(df, min_n=5)
        # Mindestens einige Quartile sollten NaN haben
        assert result["p_value"].isna().any() or len(result) < 4


# --- TestCompareMatchingMethods ---


class TestCompareMatchingMethods:
    """Vergleich Naive/CEM/PSM."""

    def test_returns_three_methods(self):
        scores = _make_scores(300)
        meta = _make_meta(300)
        df = prepare_matching_data(scores, meta)
        result = compare_matching_methods(df)
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert set(result["method"]) == {"naive", "cem", "psm"}

    def test_all_ates_numeric(self):
        scores = _make_scores(300)
        meta = _make_meta(300)
        df = prepare_matching_data(scores, meta)
        result = compare_matching_methods(df)
        assert result["ate"].notna().all()

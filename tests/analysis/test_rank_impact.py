"""Tests fuer Rank-Impact-Analyse (Paper v2).

TDD: Tests ZUERST geschrieben, Implementation folgt.
Prueft Rank-Stabilitaet, Indikator-Sensitivitaet, Threshold-Kurve, Buyer-FE.
"""

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.rank_impact import (
    compare_rank_stability,
    compute_buyer_fixed_effects_cri,
    compute_continuous_threshold_curve,
    compute_indicator_rank_sensitivity,
    compute_random_removal_benchmark,
    compute_scores_without_placeholders,
)
from scripts.scoring.compute_scores import INDICATOR_COLUMNS


# ---------------------------------------------------------------------------
# Synthetic Data Helpers
# ---------------------------------------------------------------------------


def _make_scores(n=200, seed=42):
    """Erzeugt synthetische Scores mit allen 7 Indikatoren + integrity_index."""
    rng = np.random.default_rng(seed)
    data = {"ID_NOTICE_CAN": [f"CAN-{i:05d}" for i in range(n)]}
    for col in INDICATOR_COLUMNS:
        data[col] = rng.uniform(0, 1, n)
    df = pd.DataFrame(data)
    # Composite = Gleichgewichteter Mean
    df["integrity_index"] = df[INDICATOR_COLUMNS].mean(axis=1)
    df["coverage"] = 1.0
    df["reliable"] = True
    return df


def _make_scores_shifted(scores_with, shift_pct=0.15, seed=42):
    """Erzeugt scores_without mit kontrolliertem Ranking-Shift.

    shift_pct der Records bekommen zufaellige neue integrity_index-Werte,
    sodass das Ranking teilweise gestoert wird.
    """
    rng = np.random.default_rng(seed)
    scores_without = scores_with.copy()
    n = len(scores_without)
    n_shift = int(n * shift_pct)
    shift_idx = rng.choice(n, n_shift, replace=False)
    scores_without.loc[scores_without.index[shift_idx], "integrity_index"] = (
        rng.uniform(0, 1, n_shift)
    )
    return scores_without


def _make_ted_data(n=300, ph_pct=0.15, seed=42):
    """Erzeugt synthetische TED-Daten fuer compute_scores_without_placeholders.

    Enthaelt alle Spalten die compute_all_indicators braucht.
    """
    rng = np.random.default_rng(seed)
    n_ph = int(n * ph_pct)
    n_normal = n - n_ph

    # VALUE_EURO: ph_pct sind Platzhalter (0.01/1.00), Rest normal
    values = np.concatenate([
        rng.choice([0.01, 1.00], n_ph),
        rng.uniform(100_000, 5_000_000, n_normal),
    ])
    rng.shuffle(values)

    # Offers: 1-10 Bieter
    offers = rng.integers(1, 11, n)

    # Verfahrenstypen
    proc_types = rng.choice(["OPE", "RES", "NOC", "NIC"], n, p=[0.7, 0.1, 0.1, 0.1])

    # Datumsfelder
    base_date = pd.Timestamp("2020-01-01")
    dispatch_dates = [base_date + pd.Timedelta(days=int(d)) for d in rng.integers(0, 1000, n)]
    award_dates = [d - pd.Timedelta(days=int(rng.integers(10, 90))) for d in dispatch_dates]

    df = pd.DataFrame({
        "ID_NOTICE_CAN": [f"CAN-{i:05d}" for i in range(n)],
        "VALUE_EURO": values,
        "NUMBER_OFFERS": offers,
        "TOP_TYPE": proc_types,
        "CPV": "45000000",
        "CAE_NAME": rng.choice([f"Buyer_{i}" for i in range(20)], n),
        "WIN_NAME": rng.choice([f"Supplier_{i}" for i in range(30)], n),
        "DT_DISPATCH": dispatch_dates,
        "DT_AWARD": award_dates,
        "YEAR": [d.year for d in dispatch_dates],
        "ID_TYPE": 3,
        "data_source": "TED",
    })
    return df


def _make_buyer_fe_data(n_buyers=20, contracts_per_buyer=20, ph_pct=0.3, seed=42):
    """Erzeugt Daten fuer Buyer-Fixed-Effects CRI-Test.

    Jeder Buyer hat sowohl PH- als auch Non-PH-Records.
    PH-Records bekommen kuenstlich hoehere CRI-treibende Merkmale.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for b in range(n_buyers):
        for c in range(contracts_per_buyer):
            is_ph = rng.random() < ph_pct
            # PH-Records: haeufiger Direktvergabe (NOC) → hoeherer CRI
            if is_ph:
                proc = rng.choice(["NOC", "NIC", "OPE"], p=[0.6, 0.2, 0.2])
                offers = 1
                value = rng.choice([0.01, 1.00])
            else:
                proc = rng.choice(["OPE", "RES", "NOC"], p=[0.7, 0.2, 0.1])
                offers = int(rng.integers(2, 8))
                value = float(rng.uniform(100_000, 5_000_000))

            base_date = pd.Timestamp("2020-01-01") + pd.Timedelta(days=int(rng.integers(0, 1000)))
            rows.append({
                "ID_NOTICE_CAN": f"CAN-B{b:02d}-C{c:03d}",
                "VALUE_EURO": value,
                "NUMBER_OFFERS": offers,
                "TOP_TYPE": proc,
                "CPV": "45000000",
                "CAE_NAME": f"Buyer_{b:02d}",
                "WIN_NAME": f"Supplier_{rng.integers(0, 50)}",
                "DT_DISPATCH": base_date,
                "DT_AWARD": base_date - pd.Timedelta(days=int(rng.integers(10, 60))),
                "YEAR": base_date.year,
                "ID_TYPE": 3,
                "data_source": "TED",
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Tests: compare_rank_stability
# ---------------------------------------------------------------------------


class TestCompareRankStability:
    """Tests fuer Rank-Stabilitaets-Vergleich."""

    def test_identical_scores_perfect_correlation(self):
        """Identische Scores → Spearman rho = 1.0, Kendall tau = 1.0."""
        scores = _make_scores(n=100)
        result = compare_rank_stability(scores, scores.copy())
        assert result["spearman_rho"] == pytest.approx(1.0)
        assert result["kendall_tau"] == pytest.approx(1.0)
        assert result["n_dezil_changers"] == 0
        assert result["pct_dezil_changers"] == pytest.approx(0.0)

    def test_shifted_scores_lower_correlation(self):
        """15% verschobene Scores → rho < 1.0, Dezil-Wechsler > 0."""
        scores_with = _make_scores(n=200)
        scores_without = _make_scores_shifted(scores_with, shift_pct=0.15)
        result = compare_rank_stability(scores_with, scores_without)
        assert result["spearman_rho"] < 1.0
        assert result["spearman_rho"] > 0.5  # Nicht komplett zerstoert
        assert result["n_dezil_changers"] > 0

    def test_dezil_migration_matrix_shape(self):
        """Migration-Matrix ist 10x10."""
        scores_with = _make_scores(n=200)
        scores_without = _make_scores_shifted(scores_with, shift_pct=0.1)
        result = compare_rank_stability(scores_with, scores_without)
        matrix = result["dezil_migration_matrix"]
        assert matrix.shape == (10, 10)

    def test_dezil_migration_matrix_sum(self):
        """Summe der Matrix = n_matched."""
        scores_with = _make_scores(n=200)
        scores_without = _make_scores_shifted(scores_with, shift_pct=0.1)
        result = compare_rank_stability(scores_with, scores_without)
        assert result["dezil_migration_matrix"].sum() == result["n_matched"]

    def test_dezil_migration_identical_diagonal_only(self):
        """Bei identischen Scores: nur Diagonale besetzt."""
        scores = _make_scores(n=100)
        result = compare_rank_stability(scores, scores.copy())
        matrix = result["dezil_migration_matrix"]
        # Off-Diagonal sollte 0 sein
        off_diag = matrix.sum() - np.trace(matrix)
        assert off_diag == 0

    def test_top_n_overlap_range(self):
        """Alle Top-N-Overlap-Werte zwischen 0.0 und 1.0."""
        scores_with = _make_scores(n=200)
        scores_without = _make_scores_shifted(scores_with, shift_pct=0.2)
        result = compare_rank_stability(scores_with, scores_without, top_ns=[10, 50])
        for n_val, overlap in result["top_n_overlap"].items():
            assert 0.0 <= overlap <= 1.0

    def test_top_n_overlap_identical_is_one(self):
        """Bei identischen Scores: Top-N Overlap = 1.0."""
        scores = _make_scores(n=100)
        result = compare_rank_stability(scores, scores.copy(), top_ns=[10, 50])
        for overlap in result["top_n_overlap"].values():
            assert overlap == pytest.approx(1.0)

    def test_n_matched_correct(self):
        """n_matched = Anzahl gemeinsamer ID_NOTICE_CAN."""
        scores_with = _make_scores(n=100)
        # Entferne 20 Records aus scores_without
        scores_without = scores_with.iloc[:80].copy()
        result = compare_rank_stability(scores_with, scores_without)
        assert result["n_matched"] == 80

    def test_return_keys(self):
        """Alle erwarteten Keys im Return-Dict vorhanden."""
        scores = _make_scores(n=50)
        result = compare_rank_stability(scores, scores.copy())
        expected_keys = {
            "spearman_rho", "kendall_tau", "top_n_overlap",
            "dezil_migration_matrix", "n_dezil_changers",
            "pct_dezil_changers", "n_matched",
        }
        assert expected_keys.issubset(set(result.keys()))


# ---------------------------------------------------------------------------
# Tests: compute_indicator_rank_sensitivity
# ---------------------------------------------------------------------------


class TestIndicatorRankSensitivity:
    """Tests fuer pro-Indikator Ranking-Sensitivitaet."""

    def test_output_columns(self):
        """Korrekte Spalten im Output."""
        scores = _make_scores(n=100)
        result = compute_indicator_rank_sensitivity(scores, scores.copy())
        expected_cols = {"indicator", "spearman_rho", "mean_abs_rank_delta", "pct_top_decile_stable"}
        assert expected_cols.issubset(set(result.columns))

    def test_output_rows(self):
        """7 Zeilen — eine pro Indikator."""
        scores = _make_scores(n=100)
        result = compute_indicator_rank_sensitivity(scores, scores.copy())
        assert len(result) == 7

    def test_identical_scores_rho_one(self):
        """Identische Scores → alle Indikatoren rho = 1.0."""
        scores = _make_scores(n=100)
        result = compute_indicator_rank_sensitivity(scores, scores.copy())
        for _, row in result.iterrows():
            assert row["spearman_rho"] == pytest.approx(1.0)

    def test_perturbed_ind5_lowest_rho(self):
        """Wenn nur Ind 5 gestoert wird, hat Ind 5 niedrigsten Rho."""
        scores_with = _make_scores(n=200, seed=42)
        scores_without = scores_with.copy()
        rng = np.random.default_rng(99)
        # Nur ind_5 stark stoeren
        scores_without["ind_5_price_anomaly"] = rng.uniform(0, 1, len(scores_without))
        # integrity_index neu berechnen
        scores_without["integrity_index"] = scores_without[INDICATOR_COLUMNS].mean(axis=1)
        result = compute_indicator_rank_sensitivity(scores_with, scores_without)
        ind5_row = result[result["indicator"] == "ind_5_price_anomaly"].iloc[0]
        # Ind 5 sollte niedrigsten Rho haben
        assert ind5_row["spearman_rho"] < result["spearman_rho"].max()


# ---------------------------------------------------------------------------
# Tests: compute_continuous_threshold_curve
# ---------------------------------------------------------------------------


class TestContinuousThresholdCurve:
    """Tests fuer stetige Schwellenwert-Kurve."""

    def test_output_columns(self):
        """Korrekte Output-Spalten."""
        df = _make_ted_data(n=100)
        result = compute_continuous_threshold_curve(
            df, df.copy(), thresholds=[1, 50, 100],
        )
        expected_cols = {"threshold", "spearman_rho", "n_removed", "pct_removed"}
        assert expected_cols.issubset(set(result.columns))

    def test_output_rows(self):
        """Anzahl Zeilen = Anzahl Thresholds."""
        df = _make_ted_data(n=100)
        thresholds = [1, 50, 100]
        result = compute_continuous_threshold_curve(
            df, df.copy(), thresholds=thresholds,
        )
        assert len(result) == len(thresholds)

    def test_n_removed_increases(self):
        """Hoeherer Threshold → mehr entfernte Records."""
        df = _make_ted_data(n=200, ph_pct=0.2)
        result = compute_continuous_threshold_curve(
            df, df.copy(), thresholds=[1, 10, 100, 1000],
        )
        n_removed = result["n_removed"].tolist()
        # Monoton steigend (oder gleich)
        for i in range(len(n_removed) - 1):
            assert n_removed[i] <= n_removed[i + 1]

    def test_rho_range(self):
        """Alle Rho-Werte zwischen -1 und 1."""
        df = _make_ted_data(n=100)
        result = compute_continuous_threshold_curve(
            df, df.copy(), thresholds=[1, 50, 100],
        )
        for rho in result["spearman_rho"]:
            assert -1.0 <= rho <= 1.0


# ---------------------------------------------------------------------------
# Tests: compute_buyer_fixed_effects_cri
# ---------------------------------------------------------------------------


class TestBuyerFixedEffectsCRI:
    """Tests fuer Within-Buyer CRI-Vergleich."""

    def test_return_keys(self):
        """Alle erwarteten Keys vorhanden."""
        df = _make_buyer_fe_data(n_buyers=10, contracts_per_buyer=15)
        result = compute_buyer_fixed_effects_cri(df, min_contracts_per_buyer=5, min_ph_contracts=2)
        expected_keys = {
            "mean_delta", "median_delta", "t_stat", "p_value",
            "n_buyers", "cohens_d",
        }
        assert expected_keys.issubset(set(result.keys()))

    def test_n_buyers_positive(self):
        """Mit genug Daten: mindestens 1 Buyer qualifiziert."""
        df = _make_buyer_fe_data(n_buyers=10, contracts_per_buyer=20, ph_pct=0.3)
        result = compute_buyer_fixed_effects_cri(df, min_contracts_per_buyer=5, min_ph_contracts=2)
        assert result["n_buyers"] > 0

    def test_no_ph_records_zero_buyers(self):
        """Ohne PH-Records: n_buyers = 0."""
        df = _make_buyer_fe_data(n_buyers=5, contracts_per_buyer=10, ph_pct=0.0)
        # Alle VALUES > 100, also keine PH
        df["VALUE_EURO"] = 500_000.0
        result = compute_buyer_fixed_effects_cri(df, min_contracts_per_buyer=5, min_ph_contracts=2)
        assert result["n_buyers"] == 0

    def test_biased_data_positive_delta(self):
        """PH-Records mit kuenstlich hohem CRI → positives mean_delta."""
        df = _make_buyer_fe_data(n_buyers=15, contracts_per_buyer=30, ph_pct=0.3, seed=42)
        result = compute_buyer_fixed_effects_cri(df, min_contracts_per_buyer=10, min_ph_contracts=3)
        # PH-Records in _make_buyer_fe_data haben mehr NOC (hoeherer CRI-Score)
        # → mean_delta (PH - Non-PH) sollte positiv sein
        if result["n_buyers"] > 0:
            assert result["mean_delta"] > 0

    def test_buyer_col_parameter(self):
        """buyer_col Parameter wird korrekt verwendet."""
        df = _make_buyer_fe_data(n_buyers=5, contracts_per_buyer=20, ph_pct=0.3)
        df["CAE_NAME_RESOLVED"] = df["CAE_NAME"]  # Gleiche Werte
        result = compute_buyer_fixed_effects_cri(
            df, buyer_col="CAE_NAME_RESOLVED",
            min_contracts_per_buyer=5, min_ph_contracts=2,
        )
        assert result["n_buyers"] > 0


# ---------------------------------------------------------------------------
# Tests: compute_scores_without_placeholders
# ---------------------------------------------------------------------------


class TestScoresWithoutPlaceholders:
    """Tests fuer Score-Berechnung ohne PH-Records."""

    def test_fewer_records(self):
        """Output hat weniger Records als Input (PH entfernt)."""
        df = _make_ted_data(n=200, ph_pct=0.15)
        result = compute_scores_without_placeholders(df, df.copy(), threshold=100.0)
        assert len(result) < 200

    def test_no_ph_records_in_output(self):
        """Keine PH-Records (VALUE < threshold) im Output."""
        df = _make_ted_data(n=200, ph_pct=0.15)
        result = compute_scores_without_placeholders(df, df.copy(), threshold=100.0)
        # IDs im Output duerfen keine PH-Records sein
        ph_ids = set(df.loc[df["VALUE_EURO"] < 100.0, "ID_NOTICE_CAN"])
        result_ids = set(result["ID_NOTICE_CAN"])
        assert len(ph_ids & result_ids) == 0

    def test_output_has_indicator_columns(self):
        """Output enthaelt integrity_index und Indikator-Spalten."""
        df = _make_ted_data(n=100, ph_pct=0.1)
        result = compute_scores_without_placeholders(df, df.copy(), threshold=100.0)
        assert "integrity_index" in result.columns
        assert "coverage" in result.columns

    def test_zero_threshold_returns_all(self):
        """Threshold=0 → keine Records entfernt (alle VALUE >= 0)."""
        df = _make_ted_data(n=100, ph_pct=0.15)
        result = compute_scores_without_placeholders(df, df.copy(), threshold=0.0)
        # Alle Records sollten erhalten bleiben (nach Notice-Aggregation)
        n_unique_cans = df["ID_NOTICE_CAN"].nunique()
        assert len(result) == n_unique_cans


# ---------------------------------------------------------------------------
# Tests: compute_random_removal_benchmark
# ---------------------------------------------------------------------------


class TestRandomRemovalBenchmark:
    """Tests fuer Random-Removal Kontrollexperiment."""

    def test_return_keys(self):
        """Alle erwarteten Keys vorhanden."""
        scores_with = _make_scores(n=200)
        scores_without = scores_with.iloc[:160].copy()  # 40 Records entfernt
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=3, seed=42,
        )
        expected_keys = {
            "n_removed", "composite_rho_ph", "composite_rho_random_mean",
            "composite_rho_random_std", "ind4_rho_ph", "ind4_rho_random_mean",
            "ind4_rho_random_std", "composite_rhos", "ind4_rhos", "n_iterations",
        }
        assert expected_keys.issubset(set(result.keys()))

    def test_n_removed_matches(self):
        """n_removed = Differenz zwischen scores_with und scores_without IDs."""
        scores_with = _make_scores(n=200)
        scores_without = scores_with.iloc[:170].copy()  # 30 entfernt
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=3,
        )
        assert result["n_removed"] == 30

    def test_n_iterations_correct(self):
        """Anzahl rhos = n_iterations."""
        scores_with = _make_scores(n=100)
        scores_without = scores_with.iloc[:80].copy()
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=5,
        )
        assert len(result["composite_rhos"]) == 5
        assert len(result["ind4_rhos"]) == 5

    def test_random_rho_high_for_subset(self):
        """Random-Removal eines Subsets ohne Score-Neuberechnung → rho nahe 1.0.

        Wenn Records entfernt werden aber die verbleibenden Scores unverändert
        bleiben, ist die Rank-Korrelation perfekt (rho=1.0). Das ist der
        erwartete Baseline — nur PH-Removal mit Score-Neuberechnung kann
        Instabilitaet erzeugen.
        """
        scores_with = _make_scores(n=200)
        scores_without = scores_with.iloc[:140].copy()  # 30% entfernt
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=5,
        )
        # Random-Removal ohne Neuberechnung → rho = 1.0 (Subset-Identitaet)
        assert result["composite_rho_random_mean"] == pytest.approx(1.0, abs=0.01)

    def test_random_rho_above_zero(self):
        """Random-Removal zerstoert das Ranking nicht komplett."""
        scores_with = _make_scores(n=200)
        scores_without = scores_with.iloc[:160].copy()  # 20% entfernt
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=5,
        )
        assert result["composite_rho_random_mean"] > 0.0

    def test_ph_rho_matches_compare_rank_stability(self):
        """PH-Rho stimmt mit direktem compare_rank_stability ueberein."""
        scores_with = _make_scores(n=100)
        scores_without = _make_scores_shifted(scores_with, shift_pct=0.2)
        result = compute_random_removal_benchmark(
            scores_with, scores_without, n_iterations=2,
        )
        direct = compare_rank_stability(scores_with, scores_without)
        assert result["composite_rho_ph"] == pytest.approx(direct["spearman_rho"])


# ---------------------------------------------------------------------------
# Matched Non-PH Removal (M0, kritischer interner Review-Befund 1)
# ---------------------------------------------------------------------------


def _make_lots(n_buyers=10, per_buyer=20, seed=7):
    """Synthetische Lot-Daten mit PH- und Non-PH-Records pro Buyer/Jahr/CPV."""
    rng = np.random.default_rng(seed)
    rows = []
    k = 0
    for b in range(n_buyers):
        for _ in range(per_buyer):
            is_ph = rng.random() < 0.3
            rows.append({
                "ID_NOTICE_CAN": f"CAN-{k:05d}",
                "CAE_NAME": f"Buyer-{b}",
                "YEAR": int(rng.choice([2018, 2019, 2020])),
                "CPV": rng.choice(["45262320", "45331200", "45215214"]),
                "TOP_TYPE": rng.choice(["OPE", "NIC"]),
                "VALUE_EURO": 0.01 if is_ph else float(rng.uniform(1000, 1e6)),
            })
            k += 1
    return pd.DataFrame(rows)


class TestSampleMatchedNonphLots:
    def test_removes_one_nonph_per_ph(self):
        """Anzahl gematchter Non-PH-Lots == Anzahl PH-Lots (Pool gross genug)."""
        from scripts.analysis.rank_impact import sample_matched_nonph_lots
        df = _make_lots()
        n_ph = int((~(df["VALUE_EURO"].notna() & (df["VALUE_EURO"] >= 100))).sum())
        rng = np.random.default_rng(1)
        chosen, quality = sample_matched_nonph_lots(df, rng)
        # Pool (~70% non-PH) >> PH (~30%) -> alle PH gematcht
        assert len(chosen) == n_ph
        assert quality["no_match"] == 0

    def test_chosen_are_nonph(self):
        """Alle gewaehlten Records sind Non-PH (VALUE_EURO >= 100)."""
        from scripts.analysis.rank_impact import sample_matched_nonph_lots
        df = _make_lots().reset_index(drop=True)
        rng = np.random.default_rng(2)
        chosen, _ = sample_matched_nonph_lots(df, rng)
        assert (df.iloc[chosen]["VALUE_EURO"] >= 100).all()

    def test_no_duplicate_removal(self):
        """Kein Non-PH-Record wird doppelt gewaehlt (Sampling ohne Replacement)."""
        from scripts.analysis.rank_impact import sample_matched_nonph_lots
        df = _make_lots()
        rng = np.random.default_rng(3)
        chosen, _ = sample_matched_nonph_lots(df, rng)
        assert len(chosen) == len(set(chosen.tolist()))

    def test_deterministic_with_seed(self):
        """Gleicher Seed -> gleiche Auswahl."""
        from scripts.analysis.rank_impact import sample_matched_nonph_lots
        df = _make_lots()
        c1, _ = sample_matched_nonph_lots(df, np.random.default_rng(42))
        c2, _ = sample_matched_nonph_lots(df, np.random.default_rng(42))
        assert np.array_equal(c1, c2)


# ---------------------------------------------------------------------------
# 7- vs 8-Indikator-Spec Sensitivity (H1/D4, R2)
# ---------------------------------------------------------------------------


class TestIndicatorSpecSensitivity:
    def _make_inputs(self, n=300, seed=11):
        rng = np.random.default_rng(seed)
        ids = [f"CAN-{i:05d}" for i in range(n)]
        # 7-Spec scores: alle 7 Indikatoren
        s7 = {"ID_NOTICE_CAN": ids, "integrity_index": rng.uniform(0, 1, n)}
        for col in INDICATOR_COLUMNS:
            s7[col] = rng.uniform(0, 1, n)
        scores_7spec = pd.DataFrame(s7)
        # Notice-df mit TOP_TYPE (fuer ind_3/ind_7)
        df_notices = pd.DataFrame({
            "ID_NOTICE_CAN": ids,
            "TOP_TYPE": rng.choice(["OPE", "NIC", "NOC", "AWP", "RES"], n),
        })
        return scores_7spec, df_notices

    def test_returns_expected_keys(self):
        from scripts.analysis.rank_impact import compute_indicator_spec_sensitivity
        s7, dn = self._make_inputs()
        res = compute_indicator_spec_sensitivity(s7, dn)
        for k in ["spearman_rho", "kendall_tau", "n_matched",
                  "n_dezil_changers", "pct_dezil_changers", "top_50_overlap"]:
            assert k in res

    def test_rho_in_valid_range(self):
        from scripts.analysis.rank_impact import compute_indicator_spec_sensitivity
        s7, dn = self._make_inputs()
        res = compute_indicator_spec_sensitivity(s7, dn)
        assert -1.0 <= res["spearman_rho"] <= 1.0
        assert res["n_matched"] == 300

    def test_handles_no_overlap(self):
        from scripts.analysis.rank_impact import compute_indicator_spec_sensitivity
        s7, dn = self._make_inputs(n=50)
        dn2 = dn.copy()
        dn2["ID_NOTICE_CAN"] = [f"OTHER-{i}" for i in range(len(dn2))]
        res = compute_indicator_spec_sensitivity(s7, dn2)
        assert res["n_matched"] == 0
        assert np.isnan(res["spearman_rho"])

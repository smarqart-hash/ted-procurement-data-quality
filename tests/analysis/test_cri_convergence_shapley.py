"""Tests fuer C1b — Shapley-Attribution der C1-Zerlegung (Reihenfolgeabhaengigkeit).

Synthetisch: 16 Teilmengen, Shapley-Summe = Gesamtdifferenz Kern -> Voll, Uebereinstimmung
Teilmengen-Formel vs. Permutations-Mittel, min/max = Extrema ueber Reihenfolgen,
C1-Sequenz identisch mit cumulative_sequence aus cri_convergence, Tie-Sensitivitaet.
"""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cri_convergence import (
    SEVEN_COLS,
    compute_cri_on_notices,
    cumulative_sequence,
    join_cri_with_scores,
)
from scripts.analysis.cri_convergence_shapley import (
    C1_ORDER,
    CORE_KEY,
    EXTENSION_LABELS,
    REVERSED_ORDER,
    all_subsets,
    canonical_subset,
    marginal_contributions,
    ordering_marginals,
    rank_metrics_with_ties,
    run_both_populations_shapley,
    run_shapley,
    sequence_metrics,
    shapley_from_orderings,
    shapley_values,
    subset_columns,
    subset_key,
    subset_metrics,
    tie_sensitivity_summary,
    top_overlap_rank_min,
)


def _make_notices(n: int = 150, seed: int = 3) -> pd.DataFrame:
    """Notice-Level-df mit allen Inputs fuer compute_cri_proxy (wie test_cri_convergence)."""
    rng = np.random.default_rng(seed)
    base = pd.Timestamp("2020-01-01")
    dispatch = [base + pd.Timedelta(days=int(d)) for d in rng.integers(0, 700, n)]
    award = [d + pd.Timedelta(days=int(x)) for d, x in zip(dispatch, rng.integers(5, 200, n))]
    return pd.DataFrame(
        {
            "ID_NOTICE_CAN": np.arange(1, n + 1),
            "NUMBER_OFFERS": rng.integers(1, 9, n).astype(float),
            "TOP_TYPE": rng.choice(["OPE", "RES", "NIC", "NOC"], n, p=[0.7, 0.1, 0.1, 0.1]),
            "DT_DISPATCH": dispatch,
            "DT_AWARD": award,
            "CPV": "45000000",
            "ID_TYPE": 3,
            "VALUE_EURO": rng.uniform(1e5, 5e6, n),
        }
    )


def _make_scores_from_cri(cri: pd.DataFrame, seed: int = 5) -> pd.DataFrame:
    """Scores mit exakt reimplementiertem Kern; Erweiterungen zufaellig (+ etwas NaN)."""
    rng = np.random.default_rng(seed)
    n = len(cri)
    scores = pd.DataFrame(
        {
            "ID_NOTICE_CAN": cri["ID_NOTICE_CAN"].values,
            "ind_1_single_bidder": cri["cri_single_bidder"].values,
            "ind_2_short_deadline": cri["cri_decision_period"].values,
            "ind_3_procedure_transparency": cri["cri_procedure_max"].values,
            "ind_4_repeat_winner": rng.uniform(0, 1, n),
            "ind_8_contract_amendments": rng.uniform(0, 1, n),
            "ind_6_contract_splitting": rng.uniform(0, 1, n),
            "ind_5_price_anomaly": rng.uniform(0, 1, n),
            "reliable": True,
        }
    )
    scores.loc[scores.index[::7], "ind_5_price_anomaly"] = np.nan
    scores["integrity_index"] = scores[SEVEN_COLS].mean(axis=1, skipna=True)
    return scores


def _merged(n: int = 150) -> pd.DataFrame:
    cri = compute_cri_on_notices(_make_notices(n))
    return join_cri_with_scores(cri, _make_scores_from_cri(cri))


def _synthetic_subset_results(value_fn) -> dict[tuple[str, ...], dict]:
    """Handgebaute subset_results mit Wertfunktion v(S); alle Metrik-Keys tragen v(S)."""
    metric_keys = (
        "spearman_rho",
        "kendall_tau",
        "top_1pct_overlap",
        "top_5pct_overlap",
        "top_5pct_overlap_rankmin",
    )
    results: dict[tuple[str, ...], dict] = {}
    for labels in all_subsets():
        value = value_fn(frozenset(labels))
        results[labels] = {
            "key": subset_key(labels),
            "labels": list(labels),
            "n_indicators": 3 + len(labels),
            "n_pairs": 100,
            **{key: value for key in metric_keys},
        }
    return results


class TestSubsets:
    def test_sixteen_subsets_unique_and_ordered(self):
        subsets = all_subsets()
        assert len(subsets) == 16
        assert len(set(subsets)) == 16
        assert subsets[0] == ()
        assert subsets[-1] == EXTENSION_LABELS
        sizes = [len(s) for s in subsets]
        assert sizes == sorted(sizes)

    def test_subset_key_canonical_order(self):
        assert subset_key(()) == CORE_KEY
        assert subset_key(("ind_5", "ind_8")) == "core_3+ind_8+ind_5"
        assert canonical_subset(frozenset({"ind_5", "ind_4"})) == ("ind_4", "ind_5")
        with pytest.raises(ValueError, match="Unbekannte"):
            subset_key(("ind_9",))

    def test_subset_columns_full_equals_seven(self):
        assert subset_columns(()) == SEVEN_COLS[:3]
        assert set(subset_columns(EXTENSION_LABELS)) == set(SEVEN_COLS)

    def test_subset_metrics_on_synthetic_data(self):
        results = subset_metrics(_merged())
        assert len(results) == 16
        core = results[()]
        full = results[EXTENSION_LABELS]
        assert core["spearman_rho"] > 0.95
        assert full["spearman_rho"] < core["spearman_rho"]
        for entry in results.values():
            assert "top_5pct_overlap_rankmin" in entry
            assert "top_5pct_tie_diff" in entry
            assert entry["n_indicators"] == 3 + len(entry["labels"])


class TestShapley:
    def test_sum_equals_total_difference_additive_function(self):
        # Additive Wertfunktion: Shapley = exakt der Einzelbeitrag, min = max
        weights = {"ind_8": 0.01, "ind_4": -0.18, "ind_6": -0.001, "ind_5": -0.04}
        results = _synthetic_subset_results(lambda s: 0.9 + sum(weights[l] for l in s))
        out = shapley_values(results, "spearman_rho")
        assert out["sum_check_abs_diff"] < 1e-12
        assert out["total_difference"] == pytest.approx(sum(weights.values()))
        for label, expected in weights.items():
            ext = out["per_extension"][label]
            assert ext["shapley"] == pytest.approx(expected)
            assert ext["min_marginal"] == pytest.approx(expected)
            assert ext["max_marginal"] == pytest.approx(expected)
            assert ext["range_marginal"] == pytest.approx(0.0)

    def test_sum_equals_total_difference_interacting_function(self):
        # Nicht-additiv: v(S) = Produkt-Interaktion -> Reihenfolgeabhaengigkeit sichtbar
        def value(s: frozenset[str]) -> float:
            v = 1.0
            if "ind_4" in s:
                v -= 0.2
            if "ind_5" in s:
                v -= 0.05 if "ind_4" in s else 0.15
            if "ind_6" in s and "ind_4" in s:
                v -= 0.03
            return v

        results = _synthetic_subset_results(value)
        out = shapley_values(results, "spearman_rho")
        assert out["sum_check_abs_diff"] < 1e-12
        assert out["total_difference"] == pytest.approx(value(frozenset(EXTENSION_LABELS)) - 1.0)
        ext_5 = out["per_extension"]["ind_5"]
        assert ext_5["min_marginal"] == pytest.approx(-0.15)
        assert ext_5["max_marginal"] == pytest.approx(-0.05)
        assert ext_5["range_marginal"] == pytest.approx(0.10)
        assert -0.15 < ext_5["shapley"] < -0.05
        assert out["per_extension"]["ind_8"]["shapley"] == pytest.approx(0.0)

    def test_subset_formula_matches_permutation_mean(self):
        rng = np.random.default_rng(11)
        table = {frozenset(s): float(rng.uniform(0.5, 1.0)) for s in all_subsets()}
        results = _synthetic_subset_results(lambda s: table[s])
        formula = shapley_values(results, "spearman_rho")["per_extension"]
        by_orderings = shapley_from_orderings(results, "spearman_rho")
        for label in EXTENSION_LABELS:
            assert formula[label]["shapley"] == pytest.approx(by_orderings[label], abs=1e-12)

    def test_min_max_are_extrema_over_orderings(self):
        rng = np.random.default_rng(12)
        table = {frozenset(s): float(rng.uniform(0.5, 1.0)) for s in all_subsets()}
        results = _synthetic_subset_results(lambda s: table[s])
        out = shapley_values(results, "spearman_rho")["per_extension"]
        rows = ordering_marginals(results, "spearman_rho")
        assert len(rows) == 24
        assert len({tuple(r["order"]) for r in rows}) == 24
        for label in EXTENSION_LABELS:
            values = [r["marginals"][label] for r in rows]
            assert out[label]["min_marginal"] == pytest.approx(min(values))
            assert out[label]["max_marginal"] == pytest.approx(max(values))

    def test_marginal_contributions_eight_per_extension_and_weights(self):
        results = _synthetic_subset_results(lambda s: 1.0)
        marginals = marginal_contributions(results, "spearman_rho")
        for label in EXTENSION_LABELS:
            rows = marginals[label]
            assert len(rows) == 8
            assert sum(r["n_orderings"] for r in rows) == 24
            assert sum(r["shapley_weight"] for r in rows) == pytest.approx(1.0)
            assert all(label not in r["preceding"] for r in rows)

    def test_incomplete_subsets_raise(self):
        results = _synthetic_subset_results(lambda s: 1.0)
        del results[("ind_8",)]
        with pytest.raises(ValueError, match="unvollstaendig"):
            shapley_values(results, "spearman_rho")


class TestSequences:
    def test_c1_order_matches_cumulative_sequence(self):
        merged = _merged(200)
        subsets = subset_metrics(merged)
        rows = sequence_metrics(subsets, C1_ORDER)
        reference = cumulative_sequence(merged)
        assert [r["step"] for r in rows] == [r["step"] for r in reference]
        for ours, ref in zip(rows, reference):
            assert ours["spearman_rho"] == pytest.approx(ref["spearman_rho"], abs=1e-12)
            assert ours["kendall_tau"] == pytest.approx(ref["kendall_tau"], abs=1e-12)
            assert ours["top_5pct_overlap"] == pytest.approx(ref["top_5pct_overlap"])
            if np.isnan(ref["delta_rho_vs_previous"]):
                assert np.isnan(ours["delta_spearman_rho"])
            else:
                assert ours["delta_spearman_rho"] == pytest.approx(ref["delta_rho_vs_previous"])

    def test_reversed_order_same_endpoints_different_path(self):
        rng = np.random.default_rng(13)
        table = {frozenset(s): float(rng.uniform(0.5, 1.0)) for s in all_subsets()}
        results = _synthetic_subset_results(lambda s: table[s])
        forward = sequence_metrics(results, C1_ORDER)
        backward = sequence_metrics(results, REVERSED_ORDER)
        assert [r["step"] for r in backward] == ["core_3", "+ind_5", "+ind_6", "+ind_4", "+ind_8"]
        assert forward[0]["spearman_rho"] == backward[0]["spearman_rho"]
        assert forward[-1]["spearman_rho"] == backward[-1]["spearman_rho"]
        assert forward[1]["spearman_rho"] != backward[1]["spearman_rho"]
        total_fwd = sum(r["delta_spearman_rho"] for r in forward[1:])
        total_bwd = sum(r["delta_spearman_rho"] for r in backward[1:])
        assert total_fwd == pytest.approx(total_bwd)

    def test_sequence_rejects_non_permutation(self):
        results = _synthetic_subset_results(lambda s: 1.0)
        with pytest.raises(ValueError, match="Permutation"):
            sequence_metrics(results, ("ind_8", "ind_4", "ind_6"))


class TestTieSensitivity:
    def test_rank_min_includes_all_tied_at_boundary(self):
        # a: Platz 3 ist dreifach gebunden (Werte 8); C1 nimmt nur den ersten
        a = pd.Series([10, 9, 8, 8, 8, 1, 2, 3, 4, 5], dtype=float)
        b = pd.Series([10, 9, 1, 8, 2, 3, 4, 5, 6, 7], dtype=float)
        rm = top_overlap_rank_min(a, b, 0.3)
        assert rm["k"] == 3
        assert rm["n_top_a"] == 5
        assert rm["n_top_b"] == 3
        assert rm["share_k"] == pytest.approx(3 / 3)
        metrics = rank_metrics_with_ties(a, b)
        # n = 10 -> k = 1 fuer beide Fractions; Maximum eindeutig -> keine Tie-Differenz
        assert metrics["top_5pct_k"] == 1
        assert metrics["top_1pct_overlap"] == 1.0
        assert metrics["top_1pct_tie_diff"] == 0.0

    def test_tie_diff_zero_without_ties(self):
        a = pd.Series(np.linspace(0, 1, 200))
        b = pd.Series(np.linspace(0, 1, 200) ** 2)
        metrics = rank_metrics_with_ties(a, b)
        assert metrics["top_5pct_tie_diff"] == 0.0
        assert metrics["top_1pct_tie_diff"] == 0.0
        assert metrics["top_5pct_rankmin_n_a"] == metrics["top_5pct_k"]

    def test_tie_diff_positive_with_boundary_ties(self):
        tail = np.linspace(0, 0.9, 80)
        a = pd.Series(np.concatenate([np.ones(20), tail]))
        b = pd.Series(np.concatenate([np.ones(20), tail[::-1]]))
        metrics = rank_metrics_with_ties(a, b)
        # k = 5, aber 20 gebundene Maxima -> rank-min nimmt alle 20 in beide Top-Mengen;
        # C1 (keep='first') nimmt in beiden die ersten 5 -> Overlap 1.0
        assert metrics["top_5pct_k"] == 5
        assert metrics["top_5pct_rankmin_n_a"] == 20
        assert metrics["top_5pct_rankmin_n_b"] == 20
        assert metrics["top_5pct_overlap"] == 1.0
        assert metrics["top_5pct_overlap_rankmin"] == pytest.approx(20 / 5)
        assert metrics["top_5pct_rankmin_jaccard"] == pytest.approx(1.0)
        assert metrics["top_5pct_tie_diff"] == pytest.approx(3.0)

    def test_summary_keys(self):
        subsets = subset_metrics(_merged(120))
        summary = tie_sensitivity_summary(subsets)
        assert set(summary) == {"1pct", "5pct"}
        for entry in summary.values():
            assert entry["max_abs_tie_diff"] >= 0
            assert 0 <= entry["n_subsets_with_nonzero_diff"] <= 16


class TestRun:
    def test_run_shapley_structure(self):
        out = run_shapley(_merged(120))
        assert out["n_subsets"] == 16
        assert len(out["subsets"]) == 16
        assert set(out["sequences"]) == {"c1_order", "reversed_order"}
        for metric, result in out["shapley"].items():
            assert result["sum_check_abs_diff"] < 1e-9, metric
            assert set(result["per_extension"]) == set(EXTENSION_LABELS)

    def test_populations_split(self):
        merged = _merged(80)
        mask = pd.Series([i % 4 == 0 for i in range(len(merged))])
        out = run_both_populations_shapley(merged, mask)
        assert out["all_reliable"]["n_notices"] == 80
        assert out["non_placeholder"]["n_placeholder_removed"] == 20
        assert out["non_placeholder"]["n_notices"] == 60
        with pytest.raises(ValueError, match="placeholder_mask"):
            run_both_populations_shapley(merged, pd.Series([False] * 3))

    def test_orderings_include_both_reference_orders(self):
        results = _synthetic_subset_results(lambda s: 1.0)
        orders = {tuple(r["order"]) for r in ordering_marginals(results, "spearman_rho")}
        assert C1_ORDER in orders
        assert REVERSED_ORDER in orders
        assert len(orders) == len(list(itertools.permutations(EXTENSION_LABELS)))

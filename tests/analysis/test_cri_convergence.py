"""Tests fuer C1 — Konvergenz CRI-Proxy vs. 7-Indikator-Framework.

Synthetische Mini-Daten: Join-Logik, Overlap, Komponentenpaare, kumulative Sequenz,
Populations-Split. Keine echten Parquets noetig.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.cri_convergence import (
    CORE_COLS,
    CUMULATIVE_SEQUENCE,
    SEVEN_COLS,
    component_pair_correlations,
    composite_comparisons,
    compute_cri_on_notices,
    cumulative_sequence,
    join_cri_with_scores,
    mean_composite,
    rank_metrics,
    run_both_populations,
    run_convergence,
    top_overlap,
)


def _make_notices(n: int = 120, seed: int = 3) -> pd.DataFrame:
    """Notice-Level-df mit allen Inputs fuer compute_cri_proxy."""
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
    """Scores, deren Kern exakt den CRI-Komponenten entspricht; Erweiterungen zufaellig."""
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
    scores["integrity_index"] = scores[SEVEN_COLS].mean(axis=1, skipna=True)
    return scores


class TestComputeCriOnNotices:
    def test_adds_procedure_max(self):
        cri = compute_cri_on_notices(_make_notices())
        expected = cri[["cri_procedure_type", "cri_no_call"]].max(axis=1)
        pd.testing.assert_series_equal(cri["cri_procedure_max"], expected, check_names=False)

    def test_rejects_duplicate_notice_ids(self):
        df = _make_notices(20)
        df.loc[1, "ID_NOTICE_CAN"] = df.loc[0, "ID_NOTICE_CAN"]
        with pytest.raises(ValueError, match="duplizierte ID_NOTICE_CAN"):
            compute_cri_on_notices(df)


class TestJoin:
    def test_inner_join_and_reliable_filter(self):
        cri = compute_cri_on_notices(_make_notices(50))
        scores = _make_scores_from_cri(cri)
        # 5 Notices unreliable, 10 Notices fehlen in scores
        scores.loc[:4, "reliable"] = False
        scores = scores.iloc[:-10]
        merged = join_cri_with_scores(cri, scores, reliable_only=True)
        assert len(merged) == 50 - 5 - 10
        assert not set(scores.loc[:4, "ID_NOTICE_CAN"]) & set(merged["ID_NOTICE_CAN"])

    def test_reliable_false_keeps_all(self):
        cri = compute_cri_on_notices(_make_notices(30))
        scores = _make_scores_from_cri(cri)
        scores.loc[:4, "reliable"] = False
        merged = join_cri_with_scores(cri, scores, reliable_only=False)
        assert len(merged) == 30

    def test_rejects_duplicate_scores(self):
        cri = compute_cri_on_notices(_make_notices(10))
        scores = _make_scores_from_cri(cri)
        scores = pd.concat([scores, scores.iloc[[0]]], ignore_index=True)
        with pytest.raises(ValueError, match="duplizierte ID_NOTICE_CAN"):
            join_cri_with_scores(cri, scores)

    def test_rejects_missing_columns(self):
        cri = compute_cri_on_notices(_make_notices(10))
        scores = _make_scores_from_cri(cri).drop(columns=["ind_5_price_anomaly"])
        with pytest.raises(ValueError, match="fehlen Spalten"):
            join_cri_with_scores(cri, scores)


class TestRankMetrics:
    def test_top_overlap_known_sets(self):
        a = pd.Series([10, 9, 8, 1, 2, 3, 4, 5, 6, 7], dtype=float)
        b = pd.Series([10, 9, 1, 8, 2, 3, 4, 5, 6, 7], dtype=float)
        share, k = top_overlap(a, b, 0.3)
        assert k == 3
        assert share == pytest.approx(2 / 3)

    def test_top_overlap_min_k_one(self):
        a = pd.Series([1.0, 2.0, 3.0])
        share, k = top_overlap(a, a, 0.01)
        assert k == 1
        assert share == 1.0

    def test_identical_series_perfect(self):
        a = pd.Series(np.linspace(0, 1, 200))
        m = rank_metrics(a, a)
        assert m["spearman_rho"] == pytest.approx(1.0)
        assert m["kendall_tau"] == pytest.approx(1.0)
        assert m["top_1pct_overlap"] == 1.0
        assert m["top_5pct_overlap"] == 1.0
        assert m["n_pairs"] == 200

    def test_pairwise_nan_exclusion(self):
        a = pd.Series([1.0, 2.0, np.nan, 4.0, 5.0])
        b = pd.Series([1.0, np.nan, 3.0, 4.0, 5.0])
        m = rank_metrics(a, b)
        assert m["n_pairs"] == 3

    def test_too_few_pairs_gives_nan(self):
        m = rank_metrics(pd.Series([1.0, 2.0]), pd.Series([2.0, 1.0]))
        assert m["n_pairs"] == 2
        assert np.isnan(m["spearman_rho"])


class TestComponentPairs:
    def test_identical_reimplementation_detected(self):
        cri = compute_cri_on_notices(_make_notices())
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        rows = component_pair_correlations(merged)
        assert [r["pair"] for r in rows] == [
            "single_bidder",
            "decision_period",
            "procedure_transparency",
        ]
        for r in rows:
            assert r["share_identical"] == pytest.approx(1.0)
            assert r["spearman_rho"] == pytest.approx(1.0)

    def test_divergent_component_not_identical(self):
        cri = compute_cri_on_notices(_make_notices())
        scores = _make_scores_from_cri(cri)
        scores["ind_1_single_bidder"] = 1.0 - scores["ind_1_single_bidder"]
        merged = join_cri_with_scores(cri, scores)
        row = component_pair_correlations(merged)[0]
        assert row["share_identical"] < 0.5
        assert row["spearman_rho"] < 0


class TestCumulativeSequence:
    def test_sequence_order_and_columns(self):
        steps = [s for s, _ in CUMULATIVE_SEQUENCE]
        assert steps == ["core_3", "+ind_8", "+ind_4", "+ind_6", "+ind_5"]
        assert CUMULATIVE_SEQUENCE[0][1] == CORE_COLS
        assert set(CUMULATIVE_SEQUENCE[-1][1]) == set(SEVEN_COLS)
        for (_, prev), (_, curr) in zip(CUMULATIVE_SEQUENCE, CUMULATIVE_SEQUENCE[1:]):
            assert set(prev) < set(curr)
            assert len(curr) == len(prev) + 1

    def test_core_perfect_then_divergence_grows(self):
        cri = compute_cri_on_notices(_make_notices(300))
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        rows = cumulative_sequence(merged)
        assert rows[0]["step"] == "core_3"
        # Kern exakt reimplementiert, aber CRI-Composite mittelt 4 Komponenten
        # (procedure_type und no_call getrennt) — rho hoch, nicht zwingend 1
        assert rows[0]["spearman_rho"] > 0.95
        assert np.isnan(rows[0]["delta_rho_vs_previous"])
        # Zufaellige Erweiterungen senken die Korrelation monoton
        rhos = [r["spearman_rho"] for r in rows]
        assert rhos[-1] < rhos[0]
        for r in rows[1:]:
            assert r["delta_rho_vs_previous"] == pytest.approx(
                r["spearman_rho"] - rows[rows.index(r) - 1]["spearman_rho"]
            )

    def test_mean_composite_skipna(self):
        df = pd.DataFrame({"a": [1.0, np.nan, np.nan], "b": [0.0, 0.5, np.nan]})
        out = mean_composite(df, ["a", "b"])
        assert out.iloc[0] == pytest.approx(0.5)
        assert out.iloc[1] == pytest.approx(0.5)
        assert np.isnan(out.iloc[2])


class TestComposites:
    def test_three_composites_reported(self):
        cri = compute_cri_on_notices(_make_notices())
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        rows = composite_comparisons(merged)
        assert [r["composite"] for r in rows] == [
            "integrity_index_7",
            "process_composite_5",
            "core_composite_3",
        ]
        rho_7 = rows[0]["spearman_rho"]
        rho_core = rows[2]["spearman_rho"]
        assert rho_core > rho_7


class TestPopulations:
    def test_split_by_placeholder_mask(self):
        cri = compute_cri_on_notices(_make_notices(80))
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        mask = pd.Series([i % 4 == 0 for i in range(len(merged))])
        result = run_both_populations(merged, mask)
        assert result["all_reliable"]["n_notices"] == 80
        assert result["non_placeholder"]["n_placeholder_removed"] == 20
        assert result["non_placeholder"]["n_notices"] == 60

    def test_mask_length_mismatch_raises(self):
        cri = compute_cri_on_notices(_make_notices(20))
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        with pytest.raises(ValueError, match="placeholder_mask"):
            run_both_populations(merged, pd.Series([False] * 5))

    def test_run_convergence_keys(self):
        cri = compute_cri_on_notices(_make_notices(40))
        merged = join_cri_with_scores(cri, _make_scores_from_cri(cri))
        out = run_convergence(merged)
        assert set(out) == {
            "n_notices",
            "n_cri_composite_available",
            "component_pairs",
            "composites",
            "cumulative_sequence",
        }

"""Tests fuer B1.1b -- selektionskorrigierter Permutationstest.

Synthetische Mini-Daten: Permutation bleibt innerhalb der Strata, das Wertkanal-Tripel
bleibt gekoppelt, Kleinst-Strata bleiben unpermutiert, Composite/Top-N entsprechen der
pandas-Referenz, p-Wert-Berechnung mit +1-Korrektur. Plus ein End-to-End-Lauf auf
synthetischen Daten (kein Zugriff auf die echten Parquets noetig).

Die synthetischen Frames spiegeln die Realdaten: scores (ID + 7 Indikatoren +
integrity_index) traegt KEINE Metadaten; TOP_TYPE, VALUE_EURO, CPV, DT_DISPATCH kommen
ausschliesslich aus clean (Lot-Ebene, dupliziert).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.ph_top50_permutation_null import (
    METRIC_KEYS,
    MIN_STRATUM_SIZE,
    PH_COL,
    STRATUM_COL,
    PermutationInputs,
    attach_strata,
    build_permutation_null,
    classify_position,
    composite_from_channels,
    derive_cohort,
    missingness_pattern,
    permutation_p_values,
    permute_within_strata,
    prepare_open_procedure,
    process_channel_sums,
    retention_metrics,
    run_null,
    select_top_n_positions,
    strata_summary,
    summarize_null,
)
from scripts.analysis.top50_indicator_breakdown import INDICATOR_COLS, join_scores_with_metadata

CLEAN_COLS = ["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO", "CPV", "DT_DISPATCH"]


def _synthetic_frames(n: int, seed: int = 11) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(scores, clean) wie die Realdaten geschnitten; clean mit Lot-Duplikaten."""
    rng = np.random.default_rng(seed)
    ids = np.arange(1000, 1000 + n)
    scores = pd.DataFrame({"ID_NOTICE_CAN": ids})
    for col in INDICATOR_COLS:
        vals = rng.random(n)
        vals[rng.random(n) < 0.15] = np.nan
        scores[col] = vals
    scores["integrity_index"] = scores[INDICATOR_COLS].mean(axis=1, skipna=True)
    clean = pd.DataFrame(
        {
            "ID_NOTICE_CAN": ids,
            "TOP_TYPE": np.where(rng.random(n) < 0.9, "OPE", "NIC"),
            "VALUE_EURO": np.where(rng.random(n) < 0.3, 0.01, rng.uniform(1e5, 1e7, n)),
            "CPV": rng.choice([45111000, 45210000, 45233000], n),
            "DT_DISPATCH": rng.choice(["15/03/19", "20/09/19", "01/02/21"], n),
        }
    )
    clean = pd.concat([clean, clean], ignore_index=True)  # Lot-Duplikate
    return scores, clean


# --------------------------------------------------------------------------- #
# Permutation innerhalb Strata + Kopplung                                      #
# --------------------------------------------------------------------------- #


def test_permutation_stays_within_strata():
    """Jeder Record erhaelt das Tripel eines Records aus demselben Stratum."""
    rng = np.random.default_rng(1)
    strata = np.array([0, 0, 0, 1, 1, 2, 2, 2, 2, 3])
    for _ in range(50):
        perm = permute_within_strata(strata, rng)
        assert sorted(perm.tolist()) == list(range(len(strata)))  # Bijektion
        assert np.array_equal(strata[perm], strata)


def test_singleton_strata_stay_unpermuted():
    """Strata der Groesse 1 bilden auf sich selbst ab."""
    rng = np.random.default_rng(2)
    strata = np.array([0, 1, 1, 2, 3, 3, 3, 4])
    singletons = np.array([0, 3, 7])
    for _ in range(50):
        perm = permute_within_strata(strata, rng)
        assert np.array_equal(perm[singletons], singletons)


def test_permutation_actually_shuffles_large_strata():
    """Innerhalb eines grossen Stratums ist die Permutation nicht immer die Identitaet."""
    rng = np.random.default_rng(3)
    strata = np.zeros(40, dtype=np.int64)
    perms = [permute_within_strata(strata, rng) for _ in range(5)]
    assert any(not np.array_equal(p, np.arange(40)) for p in perms)


def test_value_channel_triple_stays_coupled():
    """Nach Permutation ist die Multimenge der Tripel (ind_5, ind_6, ph) unveraendert."""
    rng = np.random.default_rng(4)
    ind5 = np.array([0.1, 0.2, np.nan, 0.4, 0.5, 0.6])
    ind6 = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5])
    ph = np.array([True, False, True, False, False, True])
    strata = np.array([0, 0, 0, 1, 1, 1])
    perm = permute_within_strata(strata, rng)

    def _triples(a5: np.ndarray, a6: np.ndarray, aph: np.ndarray) -> list[tuple]:
        # NaN -> -1, damit Tupel-Gleichheit definiert ist
        return sorted(zip(np.nan_to_num(a5, nan=-1.0).tolist(), a6.tolist(), aph.tolist()))

    assert _triples(ind5, ind6, ph) == _triples(ind5[perm], ind6[perm], ph[perm])
    # Jedes empfangene Tripel stammt als Ganzes von genau einem Quell-Record.
    for i, src in enumerate(perm):
        assert np.nan_to_num(ind5[perm][i], nan=-1.0) == np.nan_to_num(ind5[src], nan=-1.0)
        assert ind6[perm][i] == ind6[src]
        assert ph[perm][i] == ph[src]


def test_seed_makes_permutation_reproducible():
    strata = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    a = permute_within_strata(strata, np.random.default_rng(7))
    b = permute_within_strata(strata, np.random.default_rng(7))
    assert np.array_equal(a, b)


# --------------------------------------------------------------------------- #
# Composite + Top-N gegen pandas-Referenz                                      #
# --------------------------------------------------------------------------- #


def test_composite_matches_pandas_skipna_mean():
    scores, _ = _synthetic_frames(200)
    proc_sum, proc_cnt = process_channel_sums(scores)
    comp = composite_from_channels(
        proc_sum,
        proc_cnt,
        scores["ind_5_price_anomaly"].to_numpy(),
        scores["ind_6_contract_splitting"].to_numpy(),
    )
    ref = scores[INDICATOR_COLS].mean(axis=1, skipna=True).to_numpy()
    np.testing.assert_allclose(comp, ref, rtol=0, atol=1e-12)


def test_composite_all_nan_gives_nan():
    comp = composite_from_channels(
        np.array([0.0]), np.array([0]), np.array([np.nan]), np.array([np.nan])
    )
    assert np.isnan(comp[0])


def test_select_top_n_matches_paper_method_with_ties_and_nan():
    """Ties -> kleinere ID zuerst; NaN zuletzt; identisch zu sort_values + head."""
    comp = np.array([0.5, np.nan, 0.9, 0.9, 0.7, 0.9])
    ids = np.array([30, 10, 25, 20, 40, 22])
    top = select_top_n_positions(comp, ids, 4)
    ref = (
        pd.DataFrame({"s": comp, "ID_NOTICE_CAN": ids})
        .sort_values(["s", "ID_NOTICE_CAN"], ascending=[False, True], kind="mergesort")
        .head(4)
        .index.to_numpy()
    )
    assert top.tolist() == ref.tolist() == [3, 5, 2, 4]


# --------------------------------------------------------------------------- #
# Kenngroessen + p-Werte                                                       #
# --------------------------------------------------------------------------- #


def test_retention_metrics_counts_and_median():
    thresholds = {"top_50": 50, "top_500": 500, "top_1pct": 936}
    ph_top = np.array([True, True, False, True])
    rank5 = np.array([10.0, 400.0, 1.0, 5000.0])
    pct5 = np.array([99.9, 99.5, 100.0, 40.0])
    m = dict(zip(METRIC_KEYS, retention_metrics(ph_top, rank5, pct5, thresholds)))
    assert m["n_ph_in_top50"] == 3
    assert m["n_in_5er_top50"] == 1
    assert m["n_in_5er_top500"] == 2
    assert m["n_in_5er_top1pct"] == 2
    assert m["share_in_5er_top500"] == pytest.approx(2 / 3)
    assert m["median_pct_5er"] == pytest.approx(99.5)


def test_retention_metrics_no_placeholders_gives_nan_shares():
    thresholds = {"top_50": 50, "top_500": 500, "top_1pct": 936}
    metrics = retention_metrics(
        np.array([False, False]), np.array([1.0, 2.0]), np.array([100.0, 99.0]), thresholds
    )
    m = dict(zip(METRIC_KEYS, metrics))
    assert m["n_ph_in_top50"] == 0 and m["n_in_5er_top50"] == 0
    assert np.isnan(m["share_in_5er_top50"]) and np.isnan(m["median_pct_5er"])


def test_permutation_p_values_plus_one_correction():
    null = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    p = permutation_p_values(5.0, null)
    assert p["p_ge"] == pytest.approx((1 + 1) / 6, abs=1e-6)
    assert p["p_le"] == pytest.approx((1 + 5) / 6, abs=1e-6)
    assert p["p_two_sided"] == pytest.approx(min(1.0, 2 * 2 / 6), abs=1e-6)
    assert p["n_valid"] == 5
    # Beobachtung weit ausserhalb: kleinstmoegliches p = 1/(B+1), zweiseitig 2/(B+1)
    far = permutation_p_values(99.0, null)
    assert far["p_ge"] == pytest.approx(1 / 6, abs=1e-6)
    assert far["p_two_sided"] == pytest.approx(2 / 6, abs=1e-6)
    # Beobachtung mittig: zweiseitig auf 1 gedeckelt
    assert permutation_p_values(3.0, null)["p_two_sided"] == 1.0


def test_permutation_p_values_ignore_nan_and_handle_empty():
    p = permutation_p_values(2.0, np.array([np.nan, 1.0, 3.0]))
    assert p["n_valid"] == 2
    assert permutation_p_values(2.0, np.array([np.nan]))["p_two_sided"] is None
    assert permutation_p_values(np.nan, np.array([1.0]))["p_two_sided"] is None


def test_summarize_and_classify_position():
    null = np.linspace(0, 100, 1001)
    s = summarize_null(null)
    assert s["mean"] == pytest.approx(50.0)
    assert s["q025"] == pytest.approx(2.5) and s["q975"] == pytest.approx(97.5)
    assert classify_position(1.0, s) == "below"
    assert classify_position(99.0, s) == "above"
    assert classify_position(50.0, s) == "within"
    assert classify_position(np.nan, s) == "undefined"


# --------------------------------------------------------------------------- #
# Strata-Bildung                                                               #
# --------------------------------------------------------------------------- #


def test_derive_cohort_dayfirst_and_unknown():
    cohorts = derive_cohort(pd.Series(["15/03/19", "20/09/19", None]))
    assert cohorts.tolist() == ["2019-H1", "2019-H2", "UNK"]


def test_missingness_pattern_bit_order():
    df = pd.DataFrame({"a": [1.0, np.nan], "b": [np.nan, np.nan], "c": [1.0, 1.0]})
    assert missingness_pattern(df, ["a", "b", "c"]).tolist() == ["010", "110"]


def test_prepare_open_procedure_builds_strata_and_counts_small_strata():
    scores, clean = _synthetic_frames(60)
    ope = prepare_open_procedure(scores, clean)
    n_ope = int((clean.drop_duplicates("ID_NOTICE_CAN")["TOP_TYPE"] == "OPE").sum())
    assert len(ope) == n_ope
    assert ope[STRATUM_COL].str.count(r"\|").eq(2).all()
    assert ope[PH_COL].sum() == int((ope["VALUE_EURO"] < 100).sum())
    summary = strata_summary(ope)
    sizes = ope[STRATUM_COL].value_counts()
    assert summary["n_strata"] == len(sizes)
    assert summary["n_records_unpermuted"] == int(sizes[sizes < MIN_STRATUM_SIZE].sum())
    assert summary["n_cohorts"] == ope["cohort"].nunique()
    assert set(summary["cohorts"]) <= {"2019-H1", "2019-H2", "2021-H1"}


def test_attach_strata_rejects_missing_cpv_and_clashing_columns():
    scores, clean = _synthetic_frames(5)
    ope = join_scores_with_metadata(scores, clean)
    with pytest.raises(ValueError, match="ohne CPV"):
        attach_strata(ope, clean[clean["ID_NOTICE_CAN"] < 1003])
    with pytest.raises(ValueError, match="traegt bereits"):
        attach_strata(ope.assign(CPV=45000000), clean)


# --------------------------------------------------------------------------- #
# End-to-End synthetisch                                                       #
# --------------------------------------------------------------------------- #


def test_identity_permutation_reproduces_paper_selection_and_null_shape():
    scores, clean = _synthetic_frames(300, seed=21)
    result = build_permutation_null(scores, clean, n_perm=30, seed=5, n_top=20)
    assert result["observed_top_matches_paper_selection"] is True
    assert result["n_perm"] == 30 and result["n_top"] == 20
    draws = result["null_draws"]["stratified"]["n_ph_in_top50"]
    assert len(draws) == 30
    assert all(0 <= d <= 20 for d in draws)
    for key in METRIC_KEYS:
        assert key in result["stratified"] and key in result["global"]
        assert result["stratified"][key]["position"] in {"within", "below", "above", "undefined"}


def test_run_null_with_all_singleton_strata_equals_observed():
    """Ein Stratum pro Record = Identitaet -> jede Null-Zeile == beobachtet."""
    scores, clean = _synthetic_frames(80, seed=3)
    ope = prepare_open_procedure(scores, clean)
    ope[STRATUM_COL] = [f"s{i}" for i in range(len(ope))]  # alle Singletons
    inputs = PermutationInputs(ope, n_top=10)
    observed, _ = inputs.evaluate(np.arange(len(ope)))
    null = run_null(inputs, n_perm=5, seed=0, stratified=True)
    for row in null:
        np.testing.assert_array_equal(np.nan_to_num(row, nan=-1), np.nan_to_num(observed, nan=-1))

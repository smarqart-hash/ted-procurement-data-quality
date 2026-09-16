"""Tests fuer B1.2 -- Composite-Spezifikationsvarianten (synthetische Mini-Daten).

Prueft Varianten (a)-(d), NaN-Handling im zweistufigen Composite (d), Complete-Case-Filter,
Rangvergleichs-Metriken, Dominanz-Mass und Platzhalter-Join.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from scripts.analysis.composite_spec_variants import (
    IND5_COL,
    PROCESS_COLS,
    PROCESS_DIM_COL,
    SPEC_A,
    SPEC_B,
    SPEC_C,
    SPEC_D,
    VALUE_DIM_COL,
    attach_placeholder_flag,
    compare_rankings,
    compute_variants,
    effective_weight_distribution,
    ind5_dominance_top_percent,
    ind5_process_correlation,
    select_complete_case,
    select_reliable,
    selection_statistics,
    two_stage_composite,
    verify_reference,
)
from scripts.analysis.top50_indicator_breakdown import INDICATOR_COLS

NAN = np.nan


def _scores(rows: list[list[float]], reliable: list[bool] | None = None) -> pd.DataFrame:
    """Score-DataFrame in INDICATOR_COLS-Reihenfolge; integrity_index = skipna-Mittel."""
    df = pd.DataFrame(rows, columns=INDICATOR_COLS)
    df.insert(0, "ID_NOTICE_CAN", range(1, len(rows) + 1))
    df["coverage"] = df[INDICATOR_COLS].notna().mean(axis=1)
    df["integrity_index"] = df[INDICATOR_COLS].mean(axis=1)
    df["reliable"] = df["coverage"] >= 0.5 if reliable is None else reliable
    return df


@pytest.fixture
def mini_scores() -> pd.DataFrame:
    # Spalten: ind_1, ind_2, ind_3, ind_4, ind_5, ind_6, ind_8
    return _scores(
        [
            [1.0, 0.8, 0.0, 0.5, 0.9, 0.1, 0.0],  # 1 complete
            [0.2, 0.3, 0.0, 0.4, NAN, 0.0, 0.0],  # 2 ind_5 NaN (Platzhalter-Muster)
            [0.6, NAN, 1.0, 0.7, 0.2, 0.3, 1.0],  # 3 ind_2 NaN
            [0.1, 0.1, 0.0, 0.1, 0.1, 0.0, 0.0],  # 4 complete, niedrig
            [NAN, NAN, 0.0, NAN, NAN, 0.0, 0.0],  # 5 nur 3 berechenbar -> nicht reliable
            [0.9, 0.9, 0.3, 0.9, 0.2, 0.9, 0.0],  # 6 complete, prozess hoch
        ]
    )


def test_spec_a_reproduces_integrity_index(mini_scores):
    variants = compute_variants(mini_scores)
    check = verify_reference(variants)
    assert check["max_abs_deviation"] < 1e-12
    assert check["n_exceeding_tolerance"] == 0
    assert check["n_nan_mismatch"] == 0


def test_spec_b_and_c_exclude_value_indicators(mini_scores):
    variants = compute_variants(mini_scores)
    row = variants.iloc[0]
    assert row[SPEC_A] == pytest.approx(np.mean([1.0, 0.8, 0.0, 0.5, 0.9, 0.1, 0.0]))
    assert row[SPEC_B] == pytest.approx(np.mean([1.0, 0.8, 0.0, 0.5, 0.1, 0.0]))
    assert row[SPEC_C] == pytest.approx(np.mean([1.0, 0.8, 0.0, 0.5, 0.0]))
    # Record 2: ind_5 NaN -> (a) und (b) identisch (skipna), beide ohne ind_5
    row2 = variants.iloc[1]
    assert row2[SPEC_A] == pytest.approx(row2[SPEC_B])


def test_two_stage_composite_both_dimensions(mini_scores):
    out = two_stage_composite(mini_scores)
    row = out.iloc[0]
    assert row[PROCESS_DIM_COL] == pytest.approx(np.mean([1.0, 0.8, 0.0, 0.5, 0.0]))
    assert row[VALUE_DIM_COL] == pytest.approx(np.mean([0.9, 0.1]))
    assert row[SPEC_D] == pytest.approx(0.5 * row[PROCESS_DIM_COL] + 0.5 * row[VALUE_DIM_COL])


def test_two_stage_composite_value_partially_missing_uses_skipna(mini_scores):
    # Record 2: ind_5 NaN, ind_6 = 0 -> Wert-Dimension = 0.0 (skipna), nicht NaN
    out = two_stage_composite(mini_scores)
    row = out.iloc[1]
    assert row[VALUE_DIM_COL] == pytest.approx(0.0)
    assert row[SPEC_D] == pytest.approx(0.5 * row[PROCESS_DIM_COL])


def test_two_stage_composite_value_dimension_nan_falls_back_to_process():
    df = _scores([[0.4, 0.6, 0.0, 0.2, NAN, NAN, 0.0]])
    out = two_stage_composite(df)
    assert np.isnan(out.iloc[0][VALUE_DIM_COL])
    assert out.iloc[0][SPEC_D] == pytest.approx(np.mean([0.4, 0.6, 0.0, 0.2, 0.0]))


def test_two_stage_composite_process_dimension_nan_falls_back_to_value():
    df = _scores([[NAN, NAN, NAN, NAN, 0.8, 0.2, NAN]])
    out = two_stage_composite(df)
    assert np.isnan(out.iloc[0][PROCESS_DIM_COL])
    assert out.iloc[0][SPEC_D] == pytest.approx(0.5)


def test_two_stage_composite_all_nan_stays_nan():
    df = _scores([[NAN] * 7])
    out = two_stage_composite(df)
    assert np.isnan(out.iloc[0][SPEC_D])


def test_complete_case_filter(mini_scores):
    p1 = select_complete_case(mini_scores)
    assert list(p1["ID_NOTICE_CAN"]) == [1, 4, 6]
    assert p1[INDICATOR_COLS].notna().all().all()


def test_reliable_filter(mini_scores):
    p2 = select_reliable(mini_scores)
    assert 5 not in set(p2["ID_NOTICE_CAN"])
    assert len(p2) == 5


def test_effective_weight_distribution(mini_scores):
    dist = effective_weight_distribution(mini_scores, INDICATOR_COLS)
    assert dist == pytest.approx({"k=3": 1 / 6, "k=6": 2 / 6, "k=7": 3 / 6})
    assert sum(dist.values()) == pytest.approx(1.0)


def test_compare_rankings_identical_columns():
    df = _scores([[0.1 * i, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for i in range(1, 21)])
    df["copy"] = df["integrity_index"]
    df[SPEC_A] = df["integrity_index"]
    res = compare_rankings(df, SPEC_A, "copy", top_ns=[5], top_percents={"top_10pct": 10.0})
    assert res["n_matched"] == 20
    assert res["spearman_rho"] == pytest.approx(1.0)
    assert res["kendall_tau"] == pytest.approx(1.0)
    assert res["top_5_overlap"] == pytest.approx(1.0)
    assert res["top_10pct_overlap"] == pytest.approx(1.0)
    assert res["top_10pct_n"] == 2
    assert res["n_dezil_changers"] == 0


def test_compare_rankings_reversed_columns():
    df = _scores([[0.1 * i, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for i in range(1, 21)])
    df[SPEC_A] = df["integrity_index"]
    df["rev"] = -df["integrity_index"]
    res = compare_rankings(df, SPEC_A, "rev", top_ns=[5], top_percents={"top_10pct": 10.0})
    assert res["spearman_rho"] == pytest.approx(-1.0)
    assert res["top_5_overlap"] == pytest.approx(0.0)
    assert res["pct_dezil_changers"] > 0.9


def test_compare_rankings_drops_nan_and_handles_small_n():
    df = _scores(
        [[0.5, NAN, 0.0, 0.0, 0.0, 0.0, 0.0], [NAN] * 7, [0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]
    )
    df[SPEC_A] = df["integrity_index"]
    df["alt"] = df["integrity_index"]
    res = compare_rankings(df, SPEC_A, "alt")
    assert res["n_matched"] == 2
    assert np.isnan(res["spearman_rho"])


def test_ind5_dominance_top_percent():
    # 10 Records; Top-10% = 1 Record (Record mit hoechstem (a))
    rows = [[0.1, 0.1, 0.0, 0.1, 0.9, 0.0, 0.0]]  # ind_5 dominiert, hoechster Composite
    rows += [[0.05, 0.05, 0.0, 0.05, 0.05, 0.0, 0.0] for _ in range(8)]
    rows += [[0.3, 0.1, 0.0, 0.1, 0.3, 0.0, 0.0]]  # Tie ind_5 == ind_1
    df = compute_variants(_scores(rows))
    dom = ind5_dominance_top_percent(df, percent=10.0)
    assert dom["n_top"] == 1
    assert dom["n_ind5_max_strict"] == 1
    assert dom["share_ind5_max_strict"] == pytest.approx(1.0)
    assert dom["n_population"] == 10
    # Population: 1 strikt (Record 1) + 1 Tie (Record 10)
    assert dom["share_ind5_max_strict_population"] == pytest.approx(0.1)


def test_ind5_process_correlation_perfect_and_small_n():
    rows = [[0.1 * i, 0.0, 0.0, 0.0, 0.1 * i, 0.0, 0.0] for i in range(1, 6)]
    df = compute_variants(_scores(rows))
    res = ind5_process_correlation(df)
    assert res["n"] == 5
    assert res["spearman_rho"] == pytest.approx(1.0)
    small = ind5_process_correlation(df.iloc[:2])
    assert np.isnan(small["spearman_rho"])


def test_attach_placeholder_flag_and_selection_statistics(mini_scores):
    clean = pd.DataFrame(
        {
            "ID_NOTICE_CAN": [1, 2, 3, 4, 5, 6],
            "VALUE_EURO": [5000.0, 0.01, 99.0, 250.0, NAN, 1e6],
        }
    )
    flagged = attach_placeholder_flag(mini_scores, clean)
    assert list(flagged["is_placeholder"]) == [False, True, True, False, False, False]
    assert list(flagged["value_is_null"]) == [False, False, False, False, True, False]

    p1 = select_complete_case(flagged)
    stats_ = selection_statistics(flagged, p1)
    assert stats_["n_total"] == 6
    assert stats_["n_subset"] == 3
    assert stats_["placeholder_share_total"] == pytest.approx(2 / 6)
    assert stats_["placeholder_share_subset"] == pytest.approx(0.0)
    assert stats_["reliable_share_subset"] == pytest.approx(1.0)


def test_attach_placeholder_flag_rejects_unmatched_or_duplicate(mini_scores):
    clean_dup = pd.DataFrame({"ID_NOTICE_CAN": [1, 1], "VALUE_EURO": [1.0, 2.0]})
    with pytest.raises(ValueError, match="nicht eindeutig"):
        attach_placeholder_flag(mini_scores, clean_dup)
    clean_short = pd.DataFrame({"ID_NOTICE_CAN": [1, 2], "VALUE_EURO": [1.0, 2.0]})
    with pytest.raises(ValueError, match="ohne clean-Partner"):
        attach_placeholder_flag(mini_scores, clean_short)


def test_missing_columns_raise():
    df = pd.DataFrame({"ID_NOTICE_CAN": [1], IND5_COL: [0.5]})
    with pytest.raises(KeyError, match="Fehlende Spalten"):
        compute_variants(df)
    with pytest.raises(KeyError):
        effective_weight_distribution(df, PROCESS_COLS)

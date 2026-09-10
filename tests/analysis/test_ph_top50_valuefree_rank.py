"""Tests fuer B1.1 -- Perzentil-Test der Alternativhypothese R3.1b.

Logik-Tests mit synthetischen Mini-Daten (Perzentil-Logik, Budget-Zaehlung, Ausschluss von
ind_5 + ind_6) + ein Integrationstest gegen die echten v1.1-Daten (46/50), der geskippt
wird, wenn die Parquets fehlen (gitignored, nur im Haupt-Repo vorhanden).
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import pytest

from scripts.analysis.ph_top50_valuefree_rank import (
    SCORE_5_COL,
    SCORE_6_COL,
    SIX_COLS,
    VALUEFREE_COLS,
    assert_46_ph_reproduction,
    budget_thresholds,
    build_valuefree_rank,
    check_six_score_sanity,
    compute_valuefree_scores,
    count_within_budgets,
    percentile_distribution,
    rank_and_percentile,
)
from scripts.analysis.top50_indicator_breakdown import INDICATOR_COLS

_DATA_ROOT = Path(
    os.environ.get(
        "OSINT_DATA_ROOT",
        Path(__file__).resolve().parents[2] / "data" / "processed",
    )
)
_SCORES_V11 = _DATA_ROOT / "integrity_scores_v1.1.parquet"
_CLEAN = _DATA_ROOT / "ted_cpv45_de_2018_2023_clean.parquet"
_REAL_DATA = _SCORES_V11.exists() and _CLEAN.exists()


def _make_scores(rows: list[dict]) -> pd.DataFrame:
    """Synthetischer Score-DataFrame; fehlende Indikatoren -> 0."""
    df = pd.DataFrame(rows)
    for col in INDICATOR_COLS + ["integrity_index"]:
        if col not in df.columns:
            df[col] = 0.0
    return df


# --------------------------------------------------------------------------- #
# Score-Definition                                                             #
# --------------------------------------------------------------------------- #


def test_valuefree_cols_exclude_ind5_and_ind6():
    """5er-Score = ind_1, ind_2, ind_3, ind_4, ind_8; 6er nur ohne ind_5."""
    assert VALUEFREE_COLS == [
        "ind_1_single_bidder",
        "ind_2_short_deadline",
        "ind_3_procedure_transparency",
        "ind_4_repeat_winner",
        "ind_8_contract_amendments",
    ]
    assert "ind_5_price_anomaly" not in SIX_COLS
    assert "ind_6_contract_splitting" in SIX_COLS
    assert len(SIX_COLS) == 6


def test_compute_valuefree_scores_ignores_value_channel():
    """Extreme ind_5/ind_6 duerfen den 5er-Score nicht bewegen; 6er nur via ind_6."""
    row = {"ID_NOTICE_CAN": "A"}
    row.update({c: 0.2 for c in INDICATOR_COLS})
    row["ind_5_price_anomaly"] = 1.0
    row["ind_6_contract_splitting"] = 1.0
    out = compute_valuefree_scores(_make_scores([row]))
    assert out.loc[0, SCORE_5_COL] == pytest.approx(0.2)
    assert out.loc[0, SCORE_6_COL] == pytest.approx((5 * 0.2 + 1.0) / 6)


def test_compute_valuefree_scores_skips_nan():
    """Mittel ueber verfuegbare Indikatoren (skipna), wie der v1.1-Composite."""
    row = {"ID_NOTICE_CAN": "A"}
    row.update({c: 0.5 for c in INDICATOR_COLS})
    row["ind_1_single_bidder"] = None
    out = compute_valuefree_scores(_make_scores([row]))
    assert out.loc[0, SCORE_5_COL] == pytest.approx(0.5)


def test_compute_valuefree_scores_rejects_missing_columns():
    """Fehlende Indikator-Spalte -> KeyError, keine stille Teilberechnung."""
    df = pd.DataFrame({"ID_NOTICE_CAN": ["A"], "ind_1_single_bidder": [0.1]})
    with pytest.raises(KeyError, match="fehlen"):
        compute_valuefree_scores(df)


# --------------------------------------------------------------------------- #
# Rang + Perzentil                                                             #
# --------------------------------------------------------------------------- #


def test_rank_and_percentile_top_is_100():
    """Rang 1 = hoechster Score; Perzentil 100 = Spitze, 100/n = Ende."""
    df = pd.DataFrame({"ID_NOTICE_CAN": list("ABCD"), "s": [0.9, 0.1, 0.5, 0.7]})
    out = rank_and_percentile(df, "s")
    assert out["s_rank"].tolist() == [1.0, 4.0, 3.0, 2.0]
    assert out["s_percentile"].tolist() == pytest.approx([100.0, 25.0, 50.0, 75.0])


def test_rank_and_percentile_ties_average():
    """Bindungen erhalten den mittleren Rang (method='average')."""
    df = pd.DataFrame({"ID_NOTICE_CAN": list("ABC"), "s": [0.9, 0.9, 0.1]})
    out = rank_and_percentile(df, "s")
    assert out["s_rank"].tolist() == [1.5, 1.5, 3.0]


def test_rank_and_percentile_rejects_nan():
    """NaN-Score hat keinen definierten Rang -> ValueError."""
    df = pd.DataFrame({"ID_NOTICE_CAN": list("AB"), "s": [0.9, None]})
    with pytest.raises(ValueError, match="NaN"):
        rank_and_percentile(df, "s")


# --------------------------------------------------------------------------- #
# Budgets                                                                      #
# --------------------------------------------------------------------------- #


def test_budget_thresholds_absolute_and_relative():
    """Absolute Budgets fix, relative aus n abgerundet, mindestens 1."""
    t = budget_thresholds(10_000)
    assert t == {
        "top_50": 50,
        "top_100": 100,
        "top_500": 500,
        "top_1pct": 100,
        "top_5pct": 500,
        "top_10pct": 1000,
    }
    assert budget_thresholds(30)["top_1pct"] == 1  # floor(0.3) -> min 1
    with pytest.raises(ValueError):
        budget_thresholds(0)


def test_count_within_budgets_inclusive():
    """rank <= Schwelle zaehlt inklusiv; ausserhalb liegende Raenge nicht."""
    ranks = pd.Series([1.0, 50.0, 51.0, 100.0, 2000.0])
    counts = count_within_budgets(ranks, budget_thresholds(10_000))
    assert counts["top_50"] == 2
    assert counts["top_100"] == 4
    assert counts["top_500"] == 4
    assert counts["top_10pct"] == 4  # 1000 < 2000


def test_percentile_distribution_quantiles():
    """min/p25/median/p75/max einer Serie."""
    dist = percentile_distribution(pd.Series([10.0, 20.0, 30.0, 40.0, 50.0]))
    assert dist == {"min": 10.0, "p25": 20.0, "median": 30.0, "p75": 40.0, "max": 50.0}
    with pytest.raises(ValueError):
        percentile_distribution(pd.Series([], dtype=float))


# --------------------------------------------------------------------------- #
# End-to-End synthetisch                                                        #
# --------------------------------------------------------------------------- #


def _synthetic_universe() -> tuple[pd.DataFrame, pd.DataFrame]:
    """OPE-Universum mit 10 Records: 2 PH-Records nur via ind_5/ind_6 oben, 1 NIC-Record."""
    rows = []
    # P1/P2: Platzhalter, prozessual mittel (0.3), aber ind_5/ind_6 = 1 -> Original-Spitze.
    for pid in ("P1", "P2"):
        row = {"ID_NOTICE_CAN": pid, "integrity_index": 0.9}
        row.update({c: 0.3 for c in INDICATOR_COLS})
        row["ind_5_price_anomaly"] = 1.0
        row["ind_6_contract_splitting"] = 1.0
        rows.append(row)
    # N1: Nicht-Platzhalter, prozessual hoch (0.8), Original-Top-3.
    row = {"ID_NOTICE_CAN": "N1", "integrity_index": 0.85}
    row.update({c: 0.8 for c in INDICATOR_COLS})
    row["ind_5_price_anomaly"] = 0.0
    row["ind_6_contract_splitting"] = 0.0
    rows.append(row)
    # R1..R6: Rest, prozessual absteigend 0.7 .. 0.2, Wertkanal 0.
    # R3 = 0.55 (nicht 0.5): 0.5 * 5 / 6 waere ein Float-Tie mit dem 6er-Score von P1/P2.
    for i, val in enumerate((0.7, 0.6, 0.55, 0.4, 0.35, 0.2), start=1):
        row = {"ID_NOTICE_CAN": f"R{i}", "integrity_index": val * 0.5}
        row.update({c: val for c in INDICATOR_COLS})
        row["ind_5_price_anomaly"] = 0.0
        row["ind_6_contract_splitting"] = 0.0
        rows.append(row)
    # X1: NIC, hoechster Score, muss ausserhalb des OPE-Universums bleiben.
    row = {"ID_NOTICE_CAN": "X1", "integrity_index": 1.0}
    row.update({c: 1.0 for c in INDICATOR_COLS})
    rows.append(row)
    scores = _make_scores(rows)

    clean = pd.DataFrame(
        {
            "ID_NOTICE_CAN": ["P1", "P1", "P2", "N1", "R1", "R2", "R3", "R4", "R5", "R6", "X1"],
            "TOP_TYPE": ["OPE"] * 10 + ["NIC"],
            "VALUE_EURO": [0.01, 0.01, 1.0, 5e6, 3e6, None, 2e6, 4e6, 1e6, 7e6, 9e6],
        }
    )
    return scores, clean


def test_build_valuefree_rank_synthetic():
    """PH-Records fallen ohne Wertkanal aus der Spitze; Nicht-PH-Referenz bleibt oben."""
    scores, clean = _synthetic_universe()
    result = build_valuefree_rank(scores, clean, n_orig=3)

    assert result["n_ope"] == 9  # X1 (NIC) ausgeschlossen, P1-Lot-Dup dedupliziert
    assert result["n_ph_orig"] == 2
    assert result["n_nonph_orig"] == 1
    assert result["n_clean_notices"] == 10

    # 5er-Score: P1/P2 = 0.3 -> Rang 7.5 (Ties average; R5=0.35 vor ihnen, R6=0.2 dahinter).
    ph5 = result[SCORE_5_COL]["placeholder"]
    assert ph5["rank_distribution"]["median"] == 7.5
    assert ph5["percentile_distribution"]["median"] == pytest.approx((9 + 1 - 7.5) / 9 * 100)
    assert ph5["budget_counts"]["top_1pct"] == 0  # Schwelle 1 -> nur N1
    # Tie-Diagnose: min-Methode gibt 7, max 8 -> alle drei ausserhalb top_1pct.
    assert ph5["tie_sensitivity"]["min"]["top_1pct"] == 0
    assert ph5["tie_sensitivity"]["max"]["top_1pct"] == 0

    # 6er-Score: P1/P2 = (5*0.3 + 1.0)/6 = 0.4167 -> hinter N1, R1, R2, R3 (0.458): Rang 5.5.
    ph6 = result[SCORE_6_COL]["placeholder"]
    assert ph6["rank_distribution"]["min"] == 5.5

    # Nicht-PH-Referenz N1: hoechster 5er-Score -> Rang 1, Perzentil 100.
    nonph5 = result[SCORE_5_COL]["non_placeholder"]
    assert nonph5["n"] == 1
    assert nonph5["rank_distribution"]["min"] == 1.0
    assert nonph5["percentile_distribution"]["max"] == 100.0
    assert nonph5["budget_counts"]["top_1pct"] == 1

    # Wertkanal-Diagnose: ind_6 = 1 > Prozess-Mittel 0.3 -> hebt beide PH (6er > 5er);
    # beide ausserhalb 5er-Top-1% (Schwelle 1), keiner davon im 6er-Top-1% (Rang 5.5 > 1).
    diag = result["value_channel_diagnostics"]
    assert diag["n_ind6_lifts"] == 2
    assert diag["n_ind6_dilutes"] == 0 and diag["n_ind6_neutral"] == 0
    assert diag["n_ind6_nan"] == 0
    assert diag["n_outside_5er_top1pct"] == 2
    assert diag["n_outside_5er_top1pct_inside_6er_top1pct"] == 0
    assert diag["ope_ind6_mean"] == pytest.approx(2.0 / 9, abs=1e-4)  # nur P1/P2 haben ind_6 = 1
    assert diag["outside_5er_top1pct_ind6_min"] == 1.0
    assert diag["outside_5er_top1pct_ind6_max"] == 1.0
    assert diag["indicator_means"]["ind_5_price_anomaly"] == 1.0
    assert diag["indicator_means"]["ind_1_single_bidder"] == pytest.approx(0.3)

    # Sanity, Paper-Methode (6er, head(3)): N1, R1, R2 -> 0 PH bleiben. Die Rangmethode
    # zaehlt dagegen rank <= 50 und liefert im 9er-Universum trivial beide PH-Records (2):
    # genau die Differenz, die build_valuefree_rank als Methoden-Vergleich ausweist.
    assert result["sanity_six_score_top50"] == 0
    assert result["sanity_six_score_top50_rank_method"] == 2


def test_build_valuefree_rank_requires_nonph_reference():
    """Ohne Nicht-PH-Record in der Original-Top-N gibt es keine Referenz -> ValueError."""
    scores, clean = _synthetic_universe()
    with pytest.raises(ValueError, match="Referenz"):
        build_valuefree_rank(scores, clean, n_orig=2)  # Top-2 = P1, P2


# --------------------------------------------------------------------------- #
# Sanity-Helfer                                                                #
# --------------------------------------------------------------------------- #


def test_assert_46_ph_reproduction():
    assert_46_ph_reproduction(46)
    with pytest.raises(AssertionError, match="Erwartet 46"):
        assert_46_ph_reproduction(45)


def test_check_six_score_sanity_reports_instead_of_raising():
    ok = check_six_score_sanity(1)
    assert ok["ok"] is True and ok["found"] == 1
    bad = check_six_score_sanity(5)
    assert bad["ok"] is False
    assert "ABWEICHUNG" in bad["message"]


# --------------------------------------------------------------------------- #
# Integration (echte Daten, geskippt ohne Parquets)                            #
# --------------------------------------------------------------------------- #


@pytest.mark.skipif(not _REAL_DATA, reason="v1.1-Parquets nicht vorhanden (gitignored)")
def test_real_data_reproduces_46_of_50():
    """STOPP-Kriterium auf echten Daten: 46/50 PH in Original-Top-50; n_ope = 93.619."""
    scores = pd.read_parquet(_SCORES_V11)
    clean = pd.read_parquet(_CLEAN, columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"])
    result = build_valuefree_rank(scores, clean, n_orig=50)
    assert_46_ph_reproduction(int(result["n_ph_orig"]))
    assert result["n_nonph_orig"] == 4
    assert result[SCORE_5_COL]["placeholder"]["n"] == 46

"""Tests fuer D1 — Per-Indikator-Aufschluesselung der Top-50 Open-Procedure-Records.

Logik-Tests mit synthetischen Fixtures + Integrationstest gegen die echten v1.1-Daten
(46/50-Reproduktion). Der Integrationstest wird geskippt, wenn die Parquets fehlen
(skipped when the parquet files are absent).
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import pytest

from scripts.analysis.top50_indicator_breakdown import (
    INDICATOR_COLS,
    VALUE_DEPENDENT,
    assert_92pct_reproduction,
    build_breakdown,
    conditioning_baselines,
    deduplicate_clean,
    is_placeholder,
    join_scores_with_metadata,
    leave_out_ind5_recompute,
    per_indicator_stats,
    placeholder_value_counts,
    select_top_n_open_procedure,
)

# --- Pfad zu echten Daten (Haupt-Repo; gitignored, im Worktree nicht vorhanden) ---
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
    """Baut einen synthetischen Score-DataFrame; fehlende Indikatoren -> 0."""
    df = pd.DataFrame(rows)
    for col in INDICATOR_COLS + ["integrity_index"]:
        if col not in df.columns:
            df[col] = 0.0
    return df


# --------------------------------------------------------------------------- #
# Logik-Tests (synthetisch)                                                    #
# --------------------------------------------------------------------------- #


def test_is_placeholder_excludes_null():
    """NULL ist DRITTER Bucket, kein Platzhalter; <100 & notna ist Platzhalter."""
    s = pd.Series([0.01, 1.0, 99.99, 100.0, 5000.0, None])
    mask = is_placeholder(s)
    assert mask.tolist() == [True, True, True, False, False, False]


def test_deduplicate_clean_deterministic():
    """Lot-Dups werden auf eine Zeile pro ID_NOTICE_CAN reduziert, deterministisch."""
    clean = pd.DataFrame(
        {
            "ID_NOTICE_CAN": ["B", "A", "A", "B", "C"],
            "TOP_TYPE": ["OPE", "OPE", "OPE", "OPE", "NIC"],
            "VALUE_EURO": [10.0, 0.01, 0.01, 10.0, 500.0],
        }
    )
    out1 = deduplicate_clean(clean)
    out2 = deduplicate_clean(clean.sample(frac=1, random_state=7))  # Reihenfolge egal
    assert list(out1["ID_NOTICE_CAN"]) == ["A", "B", "C"]
    assert out1.equals(out2)


def test_join_preserves_score_rowcount():
    """Join darf Zeilenzahl der scores nicht aufblaehen (Lot-Dup-Falle)."""
    scores = _make_scores([{"ID_NOTICE_CAN": "A"}, {"ID_NOTICE_CAN": "B"}])
    clean = pd.DataFrame(
        {
            "ID_NOTICE_CAN": ["A", "A", "B"],  # A doppelt (Lots)
            "TOP_TYPE": ["OPE", "OPE", "NIC"],
            "VALUE_EURO": [0.01, 0.01, 100.0],
        }
    )
    merged = join_scores_with_metadata(scores, clean)
    assert len(merged) == 2


def test_join_rejects_duplicate_scores():
    """Duplizierte ID in scores verletzt Notice-Level-Annahme -> ValueError."""
    scores = _make_scores([{"ID_NOTICE_CAN": "A"}, {"ID_NOTICE_CAN": "A"}])
    clean = pd.DataFrame(
        {"ID_NOTICE_CAN": ["A"], "TOP_TYPE": ["OPE"], "VALUE_EURO": [0.01]}
    )
    with pytest.raises(ValueError, match="dupliziert"):
        join_scores_with_metadata(scores, clean)


def test_select_top_n_only_open_procedure():
    """Nur OPE-Records werden gewaehlt, hoechster Score zuerst."""
    merged = _make_scores(
        [
            {"ID_NOTICE_CAN": "A", "integrity_index": 0.9, "TOP_TYPE": "OPE"},
            {"ID_NOTICE_CAN": "B", "integrity_index": 0.95, "TOP_TYPE": "NIC"},
            {"ID_NOTICE_CAN": "C", "integrity_index": 0.8, "TOP_TYPE": "OPE"},
        ]
    )
    top = select_top_n_open_procedure(merged, n=2)
    assert list(top["ID_NOTICE_CAN"]) == ["A", "C"]  # B (NIC) ausgeschlossen


def test_select_top_n_deterministic_tiebreak():
    """Bei Score-Bindung entscheidet ID_NOTICE_CAN (stabil, reproduzierbar)."""
    merged = _make_scores(
        [
            {"ID_NOTICE_CAN": "Z", "integrity_index": 0.5, "TOP_TYPE": "OPE"},
            {"ID_NOTICE_CAN": "A", "integrity_index": 0.5, "TOP_TYPE": "OPE"},
        ]
    )
    top = select_top_n_open_procedure(merged, n=1)
    assert top.iloc[0]["ID_NOTICE_CAN"] == "A"


def test_per_indicator_stats_classifies_value_dependent():
    """ind_5 + ind_6 als value-dependent markiert, Rest nicht."""
    row = {"ID_NOTICE_CAN": "A"}
    row.update({c: 0.5 for c in INDICATOR_COLS})
    top = _make_scores([row])
    stats = per_indicator_stats(top)
    vd = dict(zip(stats["indicator"], stats["value_dependent"]))
    assert vd["ind_5_price_anomaly"] is True
    assert vd["ind_6_contract_splitting"] is True
    assert vd["ind_1_single_bidder"] is False
    assert set(stats["indicator"]) == set(INDICATOR_COLS)


def test_placeholder_value_counts():
    """Value-Counts zaehlen nur Platzhalter (<100 & notna)."""
    top = _make_scores(
        [
            {"ID_NOTICE_CAN": "A", "VALUE_EURO": 0.01},
            {"ID_NOTICE_CAN": "B", "VALUE_EURO": 0.01},
            {"ID_NOTICE_CAN": "C", "VALUE_EURO": 1.0},
            {"ID_NOTICE_CAN": "D", "VALUE_EURO": 5000.0},  # kein PH
            {"ID_NOTICE_CAN": "E", "VALUE_EURO": None},  # NULL, kein PH
        ]
    )
    vc = placeholder_value_counts(top)
    assert vc == {0.01: 2, 1.0: 1}


def test_conditioning_baselines_four_groups():
    """Vier Gruppen, ind_1/ind_4-Means; beweist Conditioning-on-top-tail."""
    merged = _make_scores(
        [
            # globale PH: niedrige ind_1/ind_4 (wie Table 8: kein globaler Unterschied)
            {"ID_NOTICE_CAN": "P1", "VALUE_EURO": 0.01, "ind_1_single_bidder": 0.1, "ind_4_repeat_winner": 0.1, "TOP_TYPE": "OPE"},
            {"ID_NOTICE_CAN": "P2", "VALUE_EURO": 0.01, "ind_1_single_bidder": 0.1, "ind_4_repeat_winner": 0.1, "TOP_TYPE": "OPE"},
            # non-PH: aehnlich
            {"ID_NOTICE_CAN": "N1", "VALUE_EURO": 5000.0, "ind_1_single_bidder": 0.1, "ind_4_repeat_winner": 0.1, "TOP_TYPE": "OPE"},
        ]
    )
    # Top: ein PH mit hohen Werten (Conditioning), ein non-PH
    top = _make_scores(
        [
            {"ID_NOTICE_CAN": "P1", "VALUE_EURO": 0.01, "ind_1_single_bidder": 0.9, "ind_4_repeat_winner": 0.9},
            {"ID_NOTICE_CAN": "N1", "VALUE_EURO": 5000.0, "ind_1_single_bidder": 0.2, "ind_4_repeat_winner": 0.2},
        ]
    )
    bl = conditioning_baselines(merged, top)
    groups = set(bl["group"])
    assert groups == {
        "ope_placeholder",
        "ope_non_placeholder",
        "top50_placeholder",
        "top50_non_placeholder",
    }
    top_ph = bl[bl["group"] == "top50_placeholder"].iloc[0]
    assert top_ph["mean_ind_1"] == 0.9  # in der Top-Auswahl hoch


def test_leave_out_ind5_counts_survivors():
    """Leave-one-out: ohne ind_5 faellt der reine-ind_5-Record raus."""
    # A: nur durch ind_5 hoch (PH). B: durch ind_1 hoch (echt). C: durch ind_2 hoch (non-PH).
    # Ohne ind_5 faellt A (alle anderen Indikatoren 0) hinter C zurueck -> raus aus Top-2.
    merged = _make_scores(
        [
            {"ID_NOTICE_CAN": "A", "VALUE_EURO": 0.01, "ind_5_price_anomaly": 1.0, "TOP_TYPE": "OPE", "integrity_index": 0.9},
            {"ID_NOTICE_CAN": "B", "VALUE_EURO": 5000.0, "ind_1_single_bidder": 1.0, "TOP_TYPE": "OPE", "integrity_index": 0.85},
            {"ID_NOTICE_CAN": "C", "VALUE_EURO": 5000.0, "ind_2_short_deadline": 0.5, "TOP_TYPE": "OPE", "integrity_index": 0.3},
        ]
    )
    out = leave_out_ind5_recompute(merged, ["A", "B"], n=2)
    # A war PH und nur durch ind_5 oben -> faellt ohne ind_5 hinter B und C
    assert out["n_original_ph_in_top"] == 1  # nur A war PH
    assert out["ph_in_top50_without_ind5"] == 0  # A faellt raus (B+C ueberholen)
    assert "score_definition" in out


# --------------------------------------------------------------------------- #
# Integrationstest gegen echte v1.1-Daten (46/50-Reproduktion)                 #
# --------------------------------------------------------------------------- #


@pytest.mark.skipif(not _REAL_DATA, reason="v1.1/clean Parquets nicht verfuegbar (gitignored)")
def test_reproduces_46_of_50_on_real_data():
    """STOPP-Kriterium: exakte Reproduktion 46/50 + value-counts {0.01:44,0.1:1,1.0:1}."""
    scores = pd.read_parquet(_SCORES_V11)
    clean = pd.read_parquet(_CLEAN, columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"])
    result = build_breakdown(scores, clean, n=50)

    assert result["n_placeholder_in_top"] == 46
    assert result["placeholder_value_counts"] == {0.01: 44, 0.1: 1, 1.0: 1}
    assert_92pct_reproduction(result)  # darf nicht werfen


@pytest.mark.skipif(not _REAL_DATA, reason="v1.1/clean Parquets nicht verfuegbar (gitignored)")
def test_dedup_basis_is_98563():
    """Dedup-Basis (clean) deckt die 98.563 Score-Records ab, Join bleibt stabil."""
    scores = pd.read_parquet(_SCORES_V11)
    clean = pd.read_parquet(_CLEAN, columns=["ID_NOTICE_CAN", "TOP_TYPE", "VALUE_EURO"])
    merged = join_scores_with_metadata(scores, clean)
    assert len(merged) == len(scores) == 98563
    assert merged["TOP_TYPE"].isna().sum() == 0  # alle Scores haben Metadaten

"""Rank stability of value-free indicator subsets under value-unusable-record removal.

Companion to run_random_removal_recompute.py, whose "composite excluding ind_4" uses
six indicators INCLUDING the value-dependent ind_5 (price anomaly) and ind_6 (contract
splitting). This script reports the same Spearman rho for the value-free sets that the
manuscript attributes the stability to (R2 headline channel pass, 2026-09-10):

  - core4: ind_1, ind_2, ind_3, ind_8  (three process indicators + contract amendments)
  - core3: ind_1, ind_2, ind_3          (three process indicators)
  - six:   ind_1, ind_2, ind_3, ind_5, ind_6, ind_8 (control = run_random_removal_recompute)

Same method as compute_composite_without_ind4_rho: equal-weight mean per notice
(skip-NaN), inner join on ID_NOTICE_CAN between integrity_scores.parquet (original) and
integrity_scores_without_ph.parquet (pipeline recomputed after removing VALUE_EURO < 100
or null lots), dropna, scipy spearmanr.

Usage: python scripts/analysis/run_core_rank_stability.py [out.json]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
DEFAULT_OUT = ROOT / "runs" / "P1-R2-headline-2026-09-10" / "h7_core_rank_stability.json"

SETS = {
    "core3_process": [
        "ind_1_single_bidder",
        "ind_2_short_deadline",
        "ind_3_procedure_transparency",
    ],
    "core4_value_free": [
        "ind_1_single_bidder",
        "ind_2_short_deadline",
        "ind_3_procedure_transparency",
        "ind_8_contract_amendments",
    ],
    "six_excluding_ind4": [
        "ind_1_single_bidder",
        "ind_2_short_deadline",
        "ind_3_procedure_transparency",
        "ind_5_price_anomaly",
        "ind_6_contract_splitting",
        "ind_8_contract_amendments",
    ],
}


def composite_rho(
    scores_with: pd.DataFrame, scores_without: pd.DataFrame, cols: list[str]
) -> dict:
    def comp(df: pd.DataFrame) -> pd.Series:
        return df.set_index("ID_NOTICE_CAN")[cols].mean(axis=1)

    merged = pd.concat(
        [comp(scores_with).rename("a"), comp(scores_without).rename("b")], axis=1, join="inner"
    ).dropna()
    rho = float(stats.spearmanr(merged["a"], merged["b"])[0])
    top1 = max(1, int(round(len(merged) * 0.01)))
    top_a = set(merged["a"].nlargest(top1).index)
    top_b = set(merged["b"].nlargest(top1).index)
    return {
        "indicators": cols,
        "n_common_notices": int(len(merged)),
        "spearman_rho": rho,
        "top1pct_overlap": len(top_a & top_b) / top1,
    }


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    scores_with = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    scores_without = pd.read_parquet(DATA_DIR / "integrity_scores_without_ph.parquet")
    result = {
        "test": "core_rank_stability_under_value_unusable_removal",
        "inputs": ["integrity_scores.parquet", "integrity_scores_without_ph.parquet"],
        "method": (
            "equal-weight mean per notice (skip-NaN), inner join on ID_NOTICE_CAN, spearmanr"
        ),
        "sets": {
            name: composite_rho(scores_with, scores_without, cols) for name, cols in SETS.items()
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    for name, r in result["sets"].items():
        print(
            f"{name:20s} n={r['n_common_notices']:6d} "
            f"rho={r['spearman_rho']:.6f} top1%={r['top1pct_overlap']:.3f}"
        )
    print(f"saved: {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

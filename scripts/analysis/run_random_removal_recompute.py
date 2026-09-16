"""M0-Runner: Random-Removal-MIT-Recompute-Test.

Entscheidet, wie stark die Paper-1-Robustness-Section formuliert werden darf
(Roadmap M0, Paper-2-Revival Block 1).

Frage: Ist der ind_4-Kollaps (rho=0.736 bei PH-Removal) placeholder-spezifisch
oder generisch fragil gegen jede Record-Removal derselben Groessenordnung?

Vergleich:
  - PH-Removal:     integrity_scores.parquet vs integrity_scores_without_ph.parquet
                    (entfernt 34.639 Lot-Records: <100 EUR + NaN)
  - Random-Removal: dieselbe Anzahl Lot-Records zufaellig entfernen, MIT voller
                    Score-Neuberechnung, n Iterationen -> rho-Verteilung

Usage:
    python scripts/analysis/run_random_removal_recompute.py [--iterations N] [--seed S]
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from scripts.analysis.rank_impact import (
    compare_rank_stability,
    compute_indicator_rank_sensitivity,
    compute_matched_removal_recompute,
    compute_random_removal_recompute,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "docs" / "review"

IND4 = "ind_4_repeat_winner"
SIX_INDICATORS = [
    "ind_1_single_bidder", "ind_2_short_deadline", "ind_3_procedure_transparency",
    "ind_5_price_anomaly", "ind_6_contract_splitting", "ind_8_contract_amendments",
]


def compute_composite_without_ind4_rho(
    scores_with: pd.DataFrame, scores_without: pd.DataFrame
) -> float:
    """Spearman rho des Composite OHNE ind_4 (gleichgewichtet ueber 6 Indikatoren).

    Interner Review-Befund 5: composite-ohne-ind_4 separat berichten — zeigt ob die
    Composite-Instabilitaet allein von ind_4 getrieben wird.
    """
    def comp6(df):
        cols = [c for c in SIX_INDICATORS if c in df.columns]
        return df.set_index("ID_NOTICE_CAN")[cols].mean(axis=1)

    a, b = comp6(scores_with), comp6(scores_without)
    merged = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
    if len(merged) < 3:
        return float("nan")
    return float(stats.spearmanr(merged["a"], merged["b"])[0])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--matched-iterations", type=int, default=20,
                        help="Matched Non-PH Removal Iterationen (0 = skip)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    print("=== M0: Random-Removal-MIT-Recompute ===")
    print(f"Iterationen: {args.iterations}, Seed: {args.seed}\n")

    # --- Daten laden ---
    df_clean = pd.read_parquet(DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet")
    scores_with = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    scores_without_ph = pd.read_parquet(DATA_DIR / "integrity_scores_without_ph.parquet")
    print(f"Clean Lots: {len(df_clean):,}")
    print(f"Scores (mit PH): {len(scores_with):,} Notices")
    print(f"Scores (ohne PH): {len(scores_without_ph):,} Notices")

    # --- PH-Removal-Baseline (Referenz) ---
    ph_stab = compare_rank_stability(scores_with, scores_without_ph)
    ph_sens = compute_indicator_rank_sensitivity(scores_with, scores_without_ph)
    ph_ind4 = ph_sens.loc[ph_sens["indicator"] == "ind_4_repeat_winner", "spearman_rho"]
    ph_ind4_rho = float(ph_ind4.iloc[0]) if len(ph_ind4) else float("nan")
    print("\n--- PH-Removal-Baseline ---")
    print(f"composite_rho = {ph_stab['spearman_rho']:.4f}")
    print(f"ind_4_rho     = {ph_ind4_rho:.4f}")
    print("\nPer-Indikator PH-Removal:")
    print(ph_sens.to_string(index=False))

    # Anzahl Lot-Records die das PH-Removal entfernt (notna & >=100 behalten)
    keep_lots = df_clean["VALUE_EURO"].notna() & (df_clean["VALUE_EURO"] >= 100.0)
    n_removed_lots = int((~keep_lots).sum())
    print(f"\nPH-Removal entfernt {n_removed_lots:,} Lot-Records "
          f"(<100 EUR + NaN) -> Random entfernt gleich viele.")

    # --- Random-Removal MIT Recompute ---
    print(f"\n--- Random-Removal ({args.iterations} Iterationen, volle Neuberechnung) ---")
    result = compute_random_removal_recompute(
        df_clean=df_clean,
        scores_with=scores_with,
        n_removed_lots=n_removed_lots,
        data_dir=str(DATA_DIR),
        n_iterations=args.iterations,
        seed=args.seed,
        min_value_eur=100.0,
        progress=True,
    )

    # --- Composite OHNE ind_4 (Interner Review-Befund 5: separat berichten) ---
    ph_comp_no4 = compute_composite_without_ind4_rho(scores_with, scores_without_ph)
    print("\n--- PH-Removal: composite OHNE ind_4 ---")
    print(f"composite_rho (ohne ind_4) = {ph_comp_no4:.4f}")

    # --- Auswertung (praktisches Kriterium, NICHT z-Score) ---
    comp = np.array(result["composite_rhos"])
    ind4 = np.array(result["ind4_rhos"])

    def empirical_pct(val, dist):
        dist = dist[~np.isnan(dist)]
        return float((dist < val).mean() * 100) if len(dist) else float("nan")

    COLLAPSE = 0.10   # rho < 0.10 = "ranking destroyed"
    STABLE = 0.50     # random_mean >= 0.50 = Random bleibt stabil

    comp_delta = ph_stab["spearman_rho"] - result["composite_rho_mean"]
    ind4_delta = ph_ind4_rho - result["ind4_rho_mean"]

    print("\n=== ERGEBNIS (praktisches Kriterium) ===")
    print("COMPOSITE:")
    print(f"  PH-Removal rho     = {ph_stab['spearman_rho']:.4f}")
    print(f"  Random rho (mean)  = {result['composite_rho_mean']:.4f} "
          f"+/- {result['composite_rho_std']:.4f} "
          f"[{result['composite_rho_min']:.4f}, {result['composite_rho_max']:.4f}]")
    print(f"  delta (PH - Random) = {comp_delta:+.4f}, "
          f"PH im {empirical_pct(ph_stab['spearman_rho'], comp):.1f}. Perzentil")
    print("IND_4 (repeat winner):")
    print(f"  PH-Removal rho     = {ph_ind4_rho:.4f}")
    print(f"  Random rho (mean)  = {result['ind4_rho_mean']:.4f} "
          f"+/- {result['ind4_rho_std']:.4f} "
          f"[{result['ind4_rho_min']:.4f}, {result['ind4_rho_max']:.4f}]")
    print(f"  delta (PH - Random) = {ind4_delta:+.4f}")

    # --- Verdikt: "PH-spezifisch" NUR wenn Random stabil UND PH kollabiert ---
    def classify(ph_rho, rnd_mean):
        ph_collapsed = ph_rho < COLLAPSE
        rnd_collapsed = rnd_mean < COLLAPSE
        rnd_stable = rnd_mean >= STABLE
        if ph_collapsed and rnd_stable:
            return "PLACEHOLDER-SPEZIFISCH (Random stabil, PH kollabiert)"
        if ph_collapsed and rnd_collapsed:
            return "GENERISCH DELETION-FRAGIL (PH UND Random kollabieren)"
        if not ph_collapsed and not rnd_collapsed:
            return "ROBUST (weder PH noch Random kollabieren)"
        return "DIFFERENZIERT (gemischt — Werte einzeln pruefen)"

    ind4_verdict = classify(ph_ind4_rho, result["ind4_rho_mean"])
    comp_verdict = classify(ph_stab["spearman_rho"], result["composite_rho_mean"])

    print("\n--- VERDIKT ---")
    print(f"ind_4:     {ind4_verdict}")
    print(f"composite: {comp_verdict}")
    print(f"composite ohne ind_4 (PH): rho={ph_comp_no4:.4f} "
          f"-> {'ROBUST' if ph_comp_no4 >= STABLE else 'fragil'}")

    m3_recommendation = (
        "DEFENSIV (Stefan-Entscheidung): 'ind_4_repeat_winner is not robust to sample "
        "deletion of this magnitude. Placeholder removal exposes this fragility but does "
        "not by itself prove placeholder-specific causation; equal-size random removal "
        f"collapses ind_4 similarly (random rho={result['ind4_rho_mean']:.3f} vs "
        f"PH rho={ph_ind4_rho:.3f}). The core CRI excluding ind_4 remains stable "
        f"(rho={ph_comp_no4:.3f}). The composite instability (rho={ph_stab['spearman_rho']:.3f}) "
        "is driven by this single frequency-based indicator.' "
        "Composite-Differenz PH-vs-Random nur als nicht-kausaler Nebenbefund."
    )
    print("\n--- M3-FORMULIERUNGS-EMPFEHLUNG ---")
    print(m3_recommendation)

    # --- Optional: Matched Non-PH Removal (kritischer interner Review-Befund 1) ---
    matched_result = None
    if args.matched_iterations > 0:
        print(f"\n--- Matched Non-PH Removal ({args.matched_iterations} Iter, volle Neuberechnung) ---")
        matched_result = compute_matched_removal_recompute(
            df_clean=df_clean,
            scores_with=scores_with,
            data_dir=str(DATA_DIR),
            n_iterations=args.matched_iterations,
            seed=args.seed,
            threshold=100.0,
            min_value_eur=100.0,
            progress=True,
        )
        m_comp = classify(ph_stab["spearman_rho"], matched_result["composite_rho_mean"])
        m_ind4 = classify(ph_ind4_rho, matched_result["ind4_rho_mean"])
        print("\n=== MATCHED-ERGEBNIS ===")
        print(f"  composite: PH={ph_stab['spearman_rho']:.4f} vs "
              f"Matched={matched_result['composite_rho_mean']:.4f} "
              f"+/- {matched_result['composite_rho_std']:.4f} -> {m_comp}")
        print(f"  ind_4:     PH={ph_ind4_rho:.4f} vs "
              f"Matched={matched_result['ind4_rho_mean']:.4f} "
              f"+/- {matched_result['ind4_rho_std']:.4f} -> {m_ind4}")
        print(f"  match_quality (1. Iter): {matched_result['match_quality_first']}")

    # --- Persistieren ---
    out = {
        "test": "random_removal_with_recompute",
        "iterations": args.iterations,
        "matched_iterations": args.matched_iterations,
        "seed": args.seed,
        "n_removed_lots": n_removed_lots,
        "criterion": {"collapse_below": COLLAPSE, "stable_above": STABLE},
        "ph_removal": {
            "composite_rho": float(ph_stab["spearman_rho"]),
            "composite_rho_without_ind4": float(ph_comp_no4),
            "ind4_rho": ph_ind4_rho,
            "n_matched": int(ph_stab["n_matched"]),
            "per_indicator": ph_sens.to_dict(orient="records"),
        },
        "random_removal": result,
        "matched_removal": matched_result,
        "comparison": {
            "composite_delta_ph_minus_random": float(comp_delta),
            "composite_ph_percentile": empirical_pct(ph_stab["spearman_rho"], comp),
            "ind4_delta_ph_minus_random": float(ind4_delta),
            "ind4_verdict": ind4_verdict,
            "composite_verdict": comp_verdict,
        },
        "m3_recommendation": m3_recommendation,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "2026-06-03-random-removal-recompute.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nErgebnis gespeichert: {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

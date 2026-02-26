"""Fuehrt alle 3 statistischen Haertungen gegen echte Daten aus.

Ergebnisse werden als JSON und Markdown ausgegeben.

Verwendung:
    python scripts/analysis/run_hardening.py
"""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analysis.cluster_investigation import (
    compute_regional_scores,
    find_splitting_clusters,
    find_suspicious_pairs,
)
from scripts.analysis.statistical_hardening import (
    compute_score_without_indicator,
    compute_splitting_p_value,
    correct_regional_comparisons,
    find_pairs_without_circularity,
    simulate_splitting_null_distribution,
)
from scripts.scoring.config_loader import load_scoring_config


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"
SCORES_PATH = PROJECT_ROOT / "data" / "processed" / "integrity_scores.parquet"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "review" / "2026-02-26-hardening-results.md"


def main():
    config = load_scoring_config()
    print(f"=== Statistische Haertung v1.2 ===\n")

    # Daten laden
    print("Lade Daten...")
    meta = pd.read_parquet(CLEAN_PATH)
    scores = pd.read_parquet(SCORES_PATH)
    print(f"  Meta: {len(meta):,} Records")
    print(f"  Scores: {len(scores):,} Records")

    results = {}

    # --- 1. Monte-Carlo fuer Splitting ---
    print("\n--- 1. Monte-Carlo Splitting-Simulation ---")
    print("  Berechne beobachtete Cluster...")
    observed_clusters = find_splitting_clusters(
        scores, meta, min_splitting_score=0.3, window_days=60,
    )
    n_observed = len(observed_clusters)
    n_close = len(observed_clusters[observed_clusters["threshold_proximity_pct"] <= 1.3])
    print(f"  Beobachtet: {n_observed} Cluster gesamt, {n_close} mit <= 1.3% Proximity")

    print("  Starte Monte-Carlo (200 Simulationen)...")
    t0 = time.time()
    null_result = simulate_splitting_null_distribution(
        meta, n_simulations=200, window_days=60, proximity_pct=1.3, seed=42,
    )
    duration = time.time() - t0
    print(f"  Dauer: {duration:.0f}s")
    print(f"  Null-Verteilung: Mean={null_result['mean_expected']:.1f}, "
          f"Std={null_result['std_expected']:.1f}")
    print(f"  Perzentile: {null_result['percentiles']}")

    p_result = compute_splitting_p_value(n_close, null_result)
    print(f"  Beobachtet: {p_result['observed']}, Erwartet: {p_result['expected']}")
    print(f"  Ratio: {p_result['ratio']}x, p-Wert: {p_result['p_value']}")
    print(f"  Signifikant (0.05): {p_result['significant_005']}")
    print(f"  Signifikant (0.01): {p_result['significant_001']}")

    results["splitting"] = {
        "observed_total": n_observed,
        "observed_close": n_close,
        "null_mean": null_result["mean_expected"],
        "null_std": null_result["std_expected"],
        "null_percentiles": null_result["percentiles"],
        "n_groups": null_result["n_groups"],
        "p_value": p_result["p_value"],
        "ratio": p_result["ratio"],
        "significant_005": p_result["significant_005"],
        "significant_001": p_result["significant_001"],
        "duration_s": round(duration, 1),
    }

    # --- 2. Bonferroni fuer Regionale Vergleiche ---
    print("\n--- 2. Bonferroni-Korrektur Regionale Scores ---")
    regional = compute_regional_scores(scores, meta, level="nuts2", min_count=10)
    national_mean = float(scores["integrity_index"].mean())
    national_std = float(scores["integrity_index"].std())
    total_n = len(scores)
    print(f"  National: Mean={national_mean:.4f}, Std={national_std:.4f}, N={total_n:,}")
    print(f"  Regionen: {len(regional)}")

    corrected = correct_regional_comparisons(
        regional, national_mean, national_std, total_n,
        method="bonferroni", alpha=0.05,
    )

    print(f"\n  Ergebnisse (sortiert nach p_corrected):")
    for _, row in corrected.iterrows():
        sig_marker = " ***" if row["significant"] else ""
        print(f"    {row['region']:5s} n={int(row['count']):6,} "
              f"mean={row['mean_score']:.4f} z={row['z_score']:+7.2f} "
              f"p_corr={row['p_corrected']:.6f} d={row['effect_size_d']:+.3f}{sig_marker}")

    n_significant = int(corrected["significant"].sum())
    print(f"\n  Signifikant nach Bonferroni (alpha=0.05): {n_significant}/{len(corrected)}")

    # Auch BH berechnen
    corrected_bh = correct_regional_comparisons(
        regional, national_mean, national_std, total_n,
        method="bh", alpha=0.05,
    )
    n_significant_bh = int(corrected_bh["significant"].sum())
    print(f"  Signifikant nach BH (alpha=0.05): {n_significant_bh}/{len(corrected_bh)}")

    results["regional"] = {
        "national_mean": round(national_mean, 4),
        "national_std": round(national_std, 4),
        "total_n": total_n,
        "n_regions": len(corrected),
        "n_significant_bonferroni": n_significant,
        "n_significant_bh": n_significant_bh,
        "regions": corrected.to_dict(orient="records"),
    }

    # --- 3. Zirkularitaets-Check Buyer-Supplier-Paare ---
    print("\n--- 3. Zirkularitaets-Check: Paare ohne ind_4 ---")

    # Original-Paare
    original_pairs = find_suspicious_pairs(
        scores, meta, min_count=3, min_score=0.35, min_value_eur=100.0,
    )
    n_original = len(original_pairs)
    print(f"  Original-Paare (mit ind_4): {n_original}")

    # Bereinigte Paare
    clean_pairs, n_dropped = find_pairs_without_circularity(
        scores, meta, min_count=3, min_score=0.35, min_value_eur=100.0,
    )
    n_clean = len(clean_pairs)
    print(f"  Bereinigte Paare (ohne ind_4): {n_clean}")
    print(f"  Weggefallen durch Bereinigung: {n_dropped}")
    print(f"  Reduktion: {n_dropped}/{n_original} = {n_dropped/max(n_original,1)*100:.1f}%")

    if len(clean_pairs) > 0:
        print(f"\n  Top-10 bereinigte Paare:")
        top10 = clean_pairs.head(10)
        for _, row in top10.iterrows():
            print(f"    {row['CAE_NAME'][:40]:40s} × {row['WIN_NAME'][:30]:30s} "
                  f"n={int(row['count']):3d} clean={row['mean_score_clean']:.3f} "
                  f"orig={row['mean_score_original']:.3f} delta={row['score_delta']:+.3f}")

    results["circularity"] = {
        "original_pairs": n_original,
        "clean_pairs": n_clean,
        "dropped": n_dropped,
        "reduction_pct": round(n_dropped / max(n_original, 1) * 100, 1),
        "top10_clean": clean_pairs.head(10).to_dict(orient="records") if len(clean_pairs) > 0 else [],
    }

    # --- Ergebnisse speichern ---
    print("\n=== Speichere Ergebnisse ===")

    # Markdown-Report
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("# Statistische Haertung — Ergebnisse\n\n")
        f.write(f"> Datum: 2026-02-26\n")
        f.write(f"> Scoring: v{config.version}\n")
        f.write(f"> Datenbasis: {total_n:,} Records\n\n")

        f.write("## 1. Monte-Carlo Splitting-Cluster\n\n")
        f.write(f"- **Beobachtet:** {n_close} Cluster mit <= 1.3% Schwellenwert-Naehe\n")
        f.write(f"- **Erwartet (Zufall):** {null_result['mean_expected']:.1f} "
                f"(Std: {null_result['std_expected']:.1f})\n")
        f.write(f"- **Ratio:** {p_result['ratio']}x\n")
        f.write(f"- **p-Wert:** {p_result['p_value']}\n")
        f.write(f"- **Signifikant (alpha=0.05):** {p_result['significant_005']}\n")
        f.write(f"- **Signifikant (alpha=0.01):** {p_result['significant_001']}\n")
        if p_result["significant_005"]:
            f.write(f"\n**Interpretation:** Die beobachtete Anzahl Splitting-Cluster "
                    f"liegt signifikant ueber der Zufallserwartung. Das Finding haelt.\n")
        else:
            f.write(f"\n**Interpretation:** Die beobachtete Anzahl Splitting-Cluster "
                    f"liegt NICHT signifikant ueber der Zufallserwartung. "
                    f"Das Finding ist ein Base-Rate-Artefakt.\n")

        f.write("\n## 2. Regionale Vergleiche (Bonferroni)\n\n")
        f.write(f"- **National:** Mean={national_mean:.4f}, Std={national_std:.4f}\n")
        f.write(f"- **Regionen getestet:** {len(corrected)}\n")
        f.write(f"- **Signifikant (Bonferroni, alpha=0.05):** {n_significant}\n")
        f.write(f"- **Signifikant (BH, alpha=0.05):** {n_significant_bh}\n\n")
        f.write("| Region | n | Mean | z-Score | p (korrigiert) | Cohen's d | Sig. |\n")
        f.write("|--------|---|------|---------|----------------|-----------|------|\n")
        for _, row in corrected.iterrows():
            sig = "Ja" if row["significant"] else "Nein"
            f.write(f"| {row['region']} | {int(row['count']):,} | {row['mean_score']:.4f} | "
                    f"{row['z_score']:+.2f} | {row['p_corrected']:.6f} | "
                    f"{row['effect_size_d']:+.3f} | {sig} |\n")

        f.write("\n## 3. Zirkularitaets-Check (Paare ohne ind_4)\n\n")
        f.write(f"- **Original-Paare (mit ind_4):** {n_original}\n")
        f.write(f"- **Bereinigte Paare (ohne ind_4):** {n_clean}\n")
        f.write(f"- **Weggefallen:** {n_dropped} ({results['circularity']['reduction_pct']}%)\n")
        f.write(f"\n**Interpretation:** {results['circularity']['reduction_pct']}% der Paare "
                f"waren NUR durch den zirkulaeren Repeat-Winner-Indikator auffaellig.\n")

        if len(clean_pairs) > 0:
            f.write("\n### Top-10 bereinigte Paare\n\n")
            f.write("| Buyer | Supplier | n | Score (clean) | Score (orig) | Delta |\n")
            f.write("|-------|----------|---|---------------|--------------|-------|\n")
            for _, row in clean_pairs.head(10).iterrows():
                f.write(f"| {row['CAE_NAME'][:40]} | {row['WIN_NAME'][:30]} | "
                        f"{int(row['count'])} | {row['mean_score_clean']:.3f} | "
                        f"{row['mean_score_original']:.3f} | {row['score_delta']:+.3f} |\n")

    print(f"  Markdown: {OUTPUT_PATH}")

    # JSON
    json_path = OUTPUT_PATH.with_suffix(".json")
    # Konvertiere numpy-Typen zu Python-Typen
    def convert(obj):
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.bool_,)):
            return bool(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return obj

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=convert)
    print(f"  JSON: {json_path}")

    print("\n=== Fertig ===")


if __name__ == "__main__":
    main()

"""H2 Live-Analyse: Vergabekriterium (CRIT_CODE L vs M) auf echten Daten.

Fuehrt 3 Analysen aus:
1. Interaktion CRIT_CODE x TOP_TYPE auf NUMBER_OFFERS
2. Temporale Verteilung CRIT_CODE ueber Jahre
3. PSM-Matching (caliper=0.2 + Sensitivitaet caliper=0.1)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Projektroot zum Path hinzufuegen
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from scripts.analysis.full_sweep import (
    analyze_criteria_matched,
    analyze_criteria_procedure_interaction,
    analyze_criteria_temporal,
)


def _to_serializable(obj):
    """Konvertiert numpy/pandas-Typen fuer JSON."""
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, pd.DataFrame):
        return obj.to_dict(orient="records")
    if isinstance(obj, np.bool_):
        return bool(obj)
    raise TypeError(f"Nicht serialisierbar: {type(obj)}")


def main():
    # --- Daten laden ---
    scores_path = project_root / "data" / "processed" / "integrity_scores.parquet"
    meta_path = project_root / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"

    print("=== H2 Live-Analyse: Vergabekriterium ===\n")
    print(f"Scores: {scores_path}")
    print(f"Meta:   {meta_path}")

    scores = pd.read_parquet(scores_path)
    meta = pd.read_parquet(meta_path)

    print(f"\nScores: {len(scores):,} Records")
    print(f"Meta:   {len(meta):,} Records")
    print(f"CRIT_CODE Verteilung:\n{meta['CRIT_CODE'].value_counts()}\n")

    results = {}

    # --- 1. Interaktion CRIT_CODE x TOP_TYPE ---
    print("--- 1. Interaktion CRIT_CODE x TOP_TYPE ---")
    try:
        interaction = analyze_criteria_procedure_interaction(scores, meta)
        print(f"Gruppen:\n{interaction['groups'].to_string(index=False)}")
        print(f"Kruskal-Wallis p = {interaction['kruskal_p']:.2e}")
        print("Paarweise Vergleiche:")
        for pw in interaction["pairwise"]:
            sig = "***" if pw["p_corrected"] < 0.001 else "**" if pw["p_corrected"] < 0.01 else "*" if pw["p_corrected"] < 0.05 else "n.s."
            print(f"  {pw['group_1']} vs {pw['group_2']}: diff={pw['mean_diff']:+.3f}, p_corr={pw['p_corrected']:.4f} {sig}")

        results["interaction"] = {
            "groups": interaction["groups"],
            "kruskal_p": interaction["kruskal_p"],
            "pairwise": interaction["pairwise"],
        }
    except Exception as e:
        print(f"FEHLER: {e}")
        results["interaction"] = {"error": str(e)}

    # --- 2. Temporal ---
    print("\n--- 2. Temporale Verteilung ---")
    try:
        temporal = analyze_criteria_temporal(meta)
        print(temporal.to_string(index=False))
        print(f"Trend (Spearman): rho={temporal.attrs['trend_rho']:.3f}, p={temporal.attrs['trend_p']:.4f}")

        results["temporal"] = {
            "yearly": temporal,
            "trend_rho": temporal.attrs["trend_rho"],
            "trend_p": temporal.attrs["trend_p"],
        }
    except Exception as e:
        print(f"FEHLER: {e}")
        results["temporal"] = {"error": str(e)}

    # --- 3a. PSM caliper=0.2 ---
    print("\n--- 3a. PSM Matched (caliper=0.2) ---")
    try:
        matched_02 = analyze_criteria_matched(scores, meta, caliper=0.2)
        print(f"ATE:        {matched_02['ate']:.4f}")
        print(f"n_matched:  {matched_02['n_matched']:,}")
        print(f"match_rate: {matched_02['match_rate']:.1%}")
        print(f"Cohen's d:  {matched_02['cohens_d']:.4f}")
        if isinstance(matched_02["balance"], pd.DataFrame) and len(matched_02["balance"]) > 0:
            print(f"Balance:\n{matched_02['balance'].to_string(index=False)}")

        results["matched_02"] = {
            "ate": matched_02["ate"],
            "n_matched": matched_02["n_matched"],
            "match_rate": matched_02["match_rate"],
            "cohens_d": matched_02["cohens_d"],
            "caliper": 0.2,
            "balance": matched_02["balance"],
        }
    except Exception as e:
        print(f"FEHLER: {e}")
        results["matched_02"] = {"error": str(e)}

    # --- 3b. PSM caliper=0.1 (Sensitivitaet) ---
    print("\n--- 3b. PSM Matched (caliper=0.1, Sensitivitaet) ---")
    try:
        matched_01 = analyze_criteria_matched(scores, meta, caliper=0.1)
        print(f"ATE:        {matched_01['ate']:.4f}")
        print(f"n_matched:  {matched_01['n_matched']:,}")
        print(f"match_rate: {matched_01['match_rate']:.1%}")
        print(f"Cohen's d:  {matched_01['cohens_d']:.4f}")
        if isinstance(matched_01["balance"], pd.DataFrame) and len(matched_01["balance"]) > 0:
            print(f"Balance:\n{matched_01['balance'].to_string(index=False)}")

        results["matched_01"] = {
            "ate": matched_01["ate"],
            "n_matched": matched_01["n_matched"],
            "match_rate": matched_01["match_rate"],
            "cohens_d": matched_01["cohens_d"],
            "caliper": 0.1,
            "balance": matched_01["balance"],
        }
    except Exception as e:
        print(f"FEHLER: {e}")
        results["matched_01"] = {"error": str(e)}

    # --- JSON speichern ---
    output_path = project_root / "data" / "processed" / "h2_live_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=_to_serializable)
    print(f"\n=== Ergebnisse gespeichert: {output_path} ===")

    # --- Zusammenfassung ---
    print("\n" + "=" * 60)
    print("ZUSAMMENFASSUNG H2: Vergabekriterium (L vs M)")
    print("=" * 60)

    if "error" not in results.get("interaction", {}):
        print(f"\n1. Interaktion: Kruskal-Wallis p = {results['interaction']['kruskal_p']:.2e}")
        sig_pairs = [p for p in results["interaction"]["pairwise"] if p["p_corrected"] < 0.05]
        print(f"   {len(sig_pairs)}/{len(results['interaction']['pairwise'])} Paare signifikant (Bonferroni)")

    if "error" not in results.get("temporal", {}):
        print(f"\n2. Temporal: Trend rho={results['temporal']['trend_rho']:.3f}, p={results['temporal']['trend_p']:.4f}")
        sig = "SIGNIFIKANT" if results["temporal"]["trend_p"] < 0.05 else "nicht signifikant"
        print(f"   Trend L-Anteil ueber Zeit: {sig}")

    for key, label in [("matched_02", "0.2"), ("matched_01", "0.1")]:
        if "error" not in results.get(key, {}):
            r = results[key]
            effect = "large" if abs(r["cohens_d"]) >= 0.8 else "medium" if abs(r["cohens_d"]) >= 0.5 else "small" if abs(r["cohens_d"]) >= 0.2 else "negligible"
            print(f"\n3. PSM (caliper={label}): ATE={r['ate']:.4f}, d={r['cohens_d']:.4f} ({effect})")
            print(f"   n_matched={r['n_matched']:,}, match_rate={r['match_rate']:.1%}")


if __name__ == "__main__":
    main()

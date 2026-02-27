"""H4 Live-Analyse: PSM, CEM, Subgroup-Effekte auf echten Daten.

Fuehrt die vollstaendige H4-Kausalanalyse aus:
- PSM mit verschiedenen Calipern (0.1, 0.2, 0.5)
- Subgroup-Effekte nach VALUE_EURO-Quartil
- Methodenvergleich (Naive vs CEM vs PSM)
- Sensitivitaetscheck: MIT und OHNE Platzhalter (VALUE_EURO >= 100)
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# Projekt-Root fuer Imports
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.analysis.h4_causal import (
    compare_matching_methods,
    compute_psm_ate,
    compute_subgroup_effects,
    prepare_matching_data,
)


def _sanitize(obj):
    """Konvertiert numpy-Typen fuer JSON-Serialisierung."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj) if not np.isnan(obj) else None
    if isinstance(obj, np.ndarray):
        return _sanitize(obj.tolist())
    if isinstance(obj, tuple):
        return _sanitize(list(obj))
    if isinstance(obj, float) and np.isnan(obj):
        return None
    if isinstance(obj, pd.DataFrame):
        return _sanitize(obj.to_dict(orient="records"))
    return obj


def run_analysis(scores_path: Path, meta_path: Path) -> dict:
    """Fuehrt die vollstaendige H4-Analyse aus."""
    results = {}

    # --- Daten laden ---
    print("=== H4 Live-Analyse ===\n")
    print("Lade Daten...")
    scores = pd.read_parquet(scores_path)
    meta = pd.read_parquet(meta_path)
    print(f"  Scores: {scores.shape[0]:,} Records")
    print(f"  Meta:   {meta.shape[0]:,} Records\n")

    # --- Zwei Varianten: MIT und OHNE Platzhalter ---
    variants = {
        "mit_platzhalter": {"filter": None},
        "ohne_platzhalter": {"filter": 100},
    }

    for variant_name, config in variants.items():
        print(f"--- Variante: {variant_name} ---")
        t0 = time.time()

        # Daten vorbereiten
        meta_v = meta.copy()
        if config["filter"] is not None:
            n_before = len(meta_v)
            meta_v = meta_v[meta_v["VALUE_EURO"] >= config["filter"]].copy()
            n_after = len(meta_v)
            print(f"  Platzhalter-Filter: {n_before:,} -> {n_after:,} ({n_before - n_after:,} entfernt)")

        df = prepare_matching_data(scores, meta_v)
        n_total = len(df)
        n_treated = df["is_group"].sum()
        n_control = n_total - n_treated
        print(f"  Nach prepare_matching_data: {n_total:,} Records ({n_treated:,} treated, {n_control:,} control)")

        variant_results = {
            "n_total": int(n_total),
            "n_treated": int(n_treated),
            "n_control": int(n_control),
        }

        # --- PSM mit verschiedenen Calipern ---
        print("  PSM Caliper-Sensitivitaet...")
        psm_results = {}
        for caliper in [0.1, 0.2, 0.5]:
            print(f"    Caliper={caliper}...", end=" ", flush=True)
            psm = compute_psm_ate(df, caliper=caliper)
            psm_results[f"caliper_{caliper}"] = psm
            print(f"ATE={psm['ate']:.3f}, n_matched={psm['n_matched']:,}, "
                  f"d={psm['cohens_d']:.3f}" if psm['n_matched'] > 0 else "KEIN MATCH")
        variant_results["psm"] = psm_results

        # --- Subgroup-Effekte ---
        print("  Subgroup-Effekte nach VALUE_EURO-Quartil...")
        subgroup = compute_subgroup_effects(df)
        variant_results["subgroup_effects"] = subgroup
        if len(subgroup) > 0:
            for _, row in subgroup.iterrows():
                sig = "***" if row.get("p_corrected", 1) < 0.05 else ""
                d_str = f"d={row['cohens_d']:.3f}" if pd.notna(row.get("cohens_d")) else "d=n/a"
                print(f"    Q{int(row['quartile'])}: [{row['range_min']:,.0f} – {row['range_max']:,.0f}] "
                      f"n_t={int(row['n_treated']):,} n_c={int(row['n_control']):,} "
                      f"diff={row['mean_diff']:.3f} {d_str} {sig}")

        # --- Methodenvergleich ---
        print("  Methodenvergleich (Naive vs CEM vs PSM)...")
        comparison = compare_matching_methods(df)
        variant_results["method_comparison"] = comparison
        for _, row in comparison.iterrows():
            print(f"    {row['method']:>6s}: ATE={row['ate']:.3f}, "
                  f"n={int(row['n_matched']):,}, d={row['cohens_d']:.3f}")

        elapsed = time.time() - t0
        variant_results["elapsed_s"] = round(elapsed, 1)
        print(f"  Dauer: {elapsed:.1f}s\n")

        results[variant_name] = variant_results

    # --- Zusammenfassung ---
    print("=" * 60)
    print("ZUSAMMENFASSUNG")
    print("=" * 60)
    for vname, vdata in results.items():
        print(f"\n  {vname}:")
        print(f"    N={vdata['n_total']:,} ({vdata['n_treated']:,} treated)")
        psm_02 = vdata["psm"].get("caliper_0.2", {})
        print(f"    PSM(0.2): ATE={psm_02.get('ate', 'n/a'):.3f}, "
              f"n_matched={psm_02.get('n_matched', 0):,}, "
              f"d={psm_02.get('cohens_d', 'n/a'):.3f}")
        comp = vdata.get("method_comparison", pd.DataFrame())
        if isinstance(comp, pd.DataFrame) and len(comp) > 0:
            for _, row in comp.iterrows():
                print(f"    {row['method']:>6s}: ATE={row['ate']:.3f}, d={row['cohens_d']:.3f}")

    # --- Confounder-Reduktion ---
    mit = results["mit_platzhalter"]
    ohne = results["ohne_platzhalter"]
    mit_naive = None
    mit_cem = None
    ohne_naive = None
    ohne_cem = None
    for vname, vdata in [("mit", mit), ("ohne", ohne)]:
        comp = vdata.get("method_comparison")
        if isinstance(comp, pd.DataFrame):
            for _, row in comp.iterrows():
                if row["method"] == "naive":
                    if vname == "mit":
                        mit_naive = row["ate"]
                    else:
                        ohne_naive = row["ate"]
                elif row["method"] == "cem":
                    if vname == "mit":
                        mit_cem = row["ate"]
                    else:
                        ohne_cem = row["ate"]

    print("\n  Confounder-Reduktion:")
    if mit_naive and mit_cem:
        red = (1 - abs(mit_cem) / abs(mit_naive)) * 100 if mit_naive != 0 else 0
        print(f"    MIT PH: Naive={mit_naive:.3f} → CEM={mit_cem:.3f} ({red:.1f}% Reduktion)")
    if ohne_naive and ohne_cem:
        red = (1 - abs(ohne_cem) / abs(ohne_naive)) * 100 if ohne_naive != 0 else 0
        print(f"    OHNE PH: Naive={ohne_naive:.3f} → CEM={ohne_cem:.3f} ({red:.1f}% Reduktion)")

    mit_psm = mit["psm"].get("caliper_0.2", {}).get("ate")
    ohne_psm = ohne["psm"].get("caliper_0.2", {}).get("ate")
    if mit_psm and ohne_psm:
        print(f"    PSM(0.2): MIT={mit_psm:.3f} vs OHNE={ohne_psm:.3f} "
              f"(Delta={abs(mit_psm - ohne_psm):.3f})")

    return results


def main():
    """Hauptfunktion: Lade Daten, fuehre Analyse aus, speichere JSON."""
    scores_path = PROJECT_ROOT / "data" / "processed" / "integrity_scores.parquet"
    meta_path = PROJECT_ROOT / "data" / "processed" / "ted_cpv45_de_2018_2023_clean.parquet"

    if not scores_path.exists():
        print(f"FEHLER: {scores_path} nicht gefunden")
        sys.exit(1)
    if not meta_path.exists():
        print(f"FEHLER: {meta_path} nicht gefunden")
        sys.exit(1)

    results = run_analysis(scores_path, meta_path)

    # JSON speichern
    output_path = PROJECT_ROOT / "data" / "processed" / "h4_live_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(_sanitize(results), f, indent=2, ensure_ascii=False, default=str)

    print(f"\nErgebnisse gespeichert: {output_path}")


if __name__ == "__main__":
    main()

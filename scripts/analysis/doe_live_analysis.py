"""DÖE Live-Analyse: Platzhalter-Statistiken und H4-Replikation.

Lädt alle 14 DÖE-Monate, berechnet PH-Raten, Temporal-Trend und H4-Replikation.
Ergebnisse werden als JSON gespeichert.
"""

import json
import sys
from pathlib import Path

# Projekt-Root zum Path hinzufuegen
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.analysis.doe_crosscheck import (
    compute_doe_placeholder_stats,
    compute_doe_temporal_trend,
    parse_doe_zip,
    replicate_h4_in_doe,
)


def main() -> None:
    doe_dir = PROJECT_ROOT / "data" / "raw" / "doe"
    output_path = PROJECT_ROOT / "data" / "processed" / "doe_live_results.json"

    # 1. Alle 14 doe_*.csv.zip laden (test-Datei ausschliessen)
    zip_files = sorted(doe_dir.glob("doe_*.csv.zip"))
    print(f"Gefunden: {len(zip_files)} DÖE-Archive")

    all_datasets = []
    for zf in zip_files:
        # Monat aus Dateiname extrahieren: doe_2023-11.csv.zip → 2023-11
        month = zf.stem.replace("doe_", "").replace(".csv", "")
        print(f"  Lade {zf.name} (Monat: {month})...")
        data = parse_doe_zip(zf, month=month)
        all_datasets.append(data)

    # 2. Pro Monat Platzhalter-Statistiken berechnen
    all_stats = []
    for data in all_datasets:
        stats = compute_doe_placeholder_stats(data, cpv_filter="45")
        all_stats.append(stats)

    # 3. monthly_stats Liste erstellen (nach Monat sortiert)
    monthly_stats = sorted(
        [
            {
                "month": s.month,
                "ph_rate": s.placeholder_rate_valid,
                "n": s.total_notices,
                "cpv45_notices": s.cpv45_notices,
                "results_with_value": s.results_with_value,
                "results_null": s.results_null,
                "placeholders": s.placeholders,
                "ph_rate_total": s.placeholder_rate_total,
            }
            for s in all_stats
        ],
        key=lambda x: x["month"],
    )

    # 4. Temporal-Trend berechnen
    trend = compute_doe_temporal_trend(monthly_stats)

    # 5. H4-Replikation
    h4_result = replicate_h4_in_doe(all_datasets, cpv_filter="45")

    # 6. Ergebnisse als JSON speichern
    results = {
        "monthly_stats": monthly_stats,
        "temporal_trend": {
            "slope": trend["slope"],
            "intercept": trend["intercept"],
            "spearman_rho": trend["spearman_rho"],
            "spearman_p": trend["spearman_p"],
        },
        "h4_replication": {
            k: (
                v
                if not isinstance(v, float) or not (v != v)
                else None
            )
            for k, v in h4_result.items()
            if k != "data_available" or True
        },
        "meta": {
            "n_months": len(zip_files),
            "months_range": f"{monthly_stats[0]['month']} bis {monthly_stats[-1]['month']}",
            "total_notices": sum(s["n"] for s in monthly_stats),
            "total_cpv45": sum(s["cpv45_notices"] for s in monthly_stats),
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)

    print(f"\nErgebnisse gespeichert: {output_path}")

    # 7. Zusammenfassung drucken
    print("\n" + "=" * 70)
    print("DÖE LIVE-ANALYSE — ZUSAMMENFASSUNG")
    print("=" * 70)

    print(f"\nZeitraum: {results['meta']['months_range']}")
    print(f"Monate: {results['meta']['n_months']}")
    print(f"Gesamt-Notices: {results['meta']['total_notices']:,}")
    print(f"CPV-45-Notices: {results['meta']['total_cpv45']:,}")

    print("\n--- Monatliche PH-Raten (CPV 45, bezogen auf Records mit Wert) ---")
    print(f"{'Monat':<10} {'N CPV45':>8} {'Mit Wert':>10} {'PH':>6} {'PH-Rate':>10}")
    print("-" * 50)
    for s in monthly_stats:
        print(
            f"{s['month']:<10} {s['cpv45_notices']:>8} "
            f"{s['results_with_value']:>10} {s['placeholders']:>6} "
            f"{s['ph_rate']:>9.1%}"
        )

    print(f"\n--- Temporal-Trend ---")
    print(f"Slope:        {trend['slope']:.6f} pro Monat")
    print(f"Intercept:    {trend['intercept']:.4f}")
    print(f"Spearman rho: {trend['spearman_rho']:.3f}")
    print(f"Spearman p:   {trend['spearman_p']:.4f}")

    print(f"\n--- H4-Replikation (Bietergemeinschaften in DÖE) ---")
    for k, v in h4_result.items():
        if isinstance(v, float):
            if v != v:  # NaN check
                print(f"{k}: NaN")
            else:
                print(f"{k}: {v:.4f}")
        else:
            print(f"{k}: {v}")

    print("\n" + "=" * 70)
    print("DONE")


if __name__ == "__main__":
    main()

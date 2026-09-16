"""H1/D4-Runner: 7- vs 8-Indikator-Spec Rank-Correlation (revision analysis).

Frage: Aendert der Merge von ind_3 (Verfahrenstyp) + ind_7 (keine Bekanntmachung)
zu procedure_transparency = max(ind_3, ind_7) das Ranking? Oder ist es nur eine
Redundanz-Bereinigung ohne Ranking-Effekt?

Vergleicht den publizierten 7-Spec-Composite (integrity_scores.parquet) mit einem
rekonstruierten 8-Spec-Composite (ind_3 und ind_7 als zwei separate, gleichgewichtete
Indikatoren) auf demselben Notice-Level-df.

Usage:
    python -m scripts.analysis.run_indicator_spec_sensitivity
"""
import json
from pathlib import Path

import pandas as pd

from scripts.analysis.deepdive import apply_entity_mapping
from scripts.analysis.rank_impact import compute_indicator_spec_sensitivity
from scripts.scoring.compute_scores import aggregate_to_notice_level

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "docs" / "review"


def main() -> None:
    print("=== H1: 7- vs 8-Indikator-Spec Rank-Correlation ===\n")

    df_clean = pd.read_parquet(DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet")
    scores_7spec = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    print(f"Clean Lots: {len(df_clean):,}")
    print(f"7-Spec Scores: {len(scores_7spec):,} Notices")

    # Notice-Level-df erzeugen (wie Standard-Pipeline) — ind_3/ind_7 brauchen TOP_TYPE
    df_notices = aggregate_to_notice_level(df_clean)
    df_notices = apply_entity_mapping(
        df_notices,
        buyer_mapping_path=str(DATA_DIR / "entity_mapping_buyers.parquet"),
        supplier_mapping_path=str(DATA_DIR / "entity_mapping_suppliers.parquet"),
    )
    print(f"Notices aggregiert: {len(df_notices):,}\n")

    result = compute_indicator_spec_sensitivity(scores_7spec, df_notices)

    print("=== ERGEBNIS ===")
    print(f"  Spearman rho       = {result['spearman_rho']:.4f}")
    print(f"  Kendall tau        = {result['kendall_tau']:.4f}")
    print(f"  matched notices    = {result['n_matched']:,}")
    print(f"  Dezil-Wechsler     = {result['n_dezil_changers']:,} "
          f"({result['pct_dezil_changers']*100:.1f}%)")
    print(f"  Top-50 Overlap     = {result['top_50_overlap']*100:.1f}%")

    rho = result["spearman_rho"]
    if rho >= 0.95:
        verdict = ("Der ind_3/ind_7-Merge aendert das Ranking praktisch nicht "
                   f"(rho={rho:.3f}). Die Design-Entscheidung ist eine reine "
                   "Redundanz-Bereinigung ohne Ranking-Effekt — bestaetigt R2-Antwort.")
    elif rho >= 0.85:
        verdict = (f"Der Merge hat einen kleinen Ranking-Effekt (rho={rho:.3f}). "
                   "Vertretbar, aber im Text als Sensitivitaet ausweisen.")
    else:
        verdict = (f"Der Merge aendert das Ranking substanziell (rho={rho:.3f}). "
                   "Design-Entscheidung muss ausfuehrlich begruendet werden.")
    print(f"\n--- VERDIKT ---\n{verdict}")

    out = {
        "test": "indicator_spec_sensitivity_7_vs_8",
        "result": result,
        "verdict": verdict,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "2026-06-04-indicator-spec-sensitivity.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nErgebnis gespeichert: {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

"""C1-Runner: Konvergenz CRI-Proxy vs. 7-Indikator-Framework (Minor Revision R2, R3.2c).

Notice-Level-Pfad wie run_indicator_spec_sensitivity: aggregate_to_notice_level ->
apply_entity_mapping -> compute_cri_proxy. Inner Join mit integrity_scores.parquet
(v1.2, reliable == True). Platzhalter-Maske auf Notice-Ebene nach B1-Konvention
(deduplicate_clean + is_placeholder: VALUE_EURO < 100 UND notna).

Schreibt runs/P1-R2-measurements-2026-09-09/c1_cri_convergence.{json,md}.

Usage:
    python -m scripts.analysis.run_cri_convergence
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analysis.cri_convergence import (
    CUMULATIVE_SEQUENCE,
    INTEGRITY_INDEX_COL,
    SEVEN_COLS,
    compute_cri_on_notices,
    join_cri_with_scores,
    mean_composite,
    run_both_populations,
)
from scripts.analysis.deepdive import apply_entity_mapping
from scripts.analysis.top50_indicator_breakdown import deduplicate_clean, is_placeholder
from scripts.scoring.compute_scores import aggregate_to_notice_level

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "runs" / "P1-R2-measurements-2026-09-09"
OUT_STEM = "c1_cri_convergence"


def _fmt(value: float, digits: int = 4) -> str:
    """Zahl fuer Markdown formatieren; NaN als 'n/a' (konsolensicher)."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "n/a"
    return f"{value:.{digits}f}"


def _pairs_table(rows: list[dict]) -> str:
    lines = [
        "| Paar | CRI-Komponente | Framework-Indikator | n | Spearman rho | Anteil identisch |",
        "|---|---|---|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['pair']} | {r['cri_component']} | {r['framework_indicator']} | "
            f"{r['n_pairs']:,} | {_fmt(r['spearman_rho'])} | {_fmt(r['share_identical'], 3)} |"
        )
    return "\n".join(lines)


def _composites_table(rows: list[dict]) -> str:
    lines = [
        "| Composite | Definition | n | Spearman rho | Kendall tau | Top-1% Overlap (k) | Top-5% Overlap (k) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['composite']} | {r['definition']} | {r['n_pairs']:,} | "
            f"{_fmt(r['spearman_rho'])} | {_fmt(r['kendall_tau'])} | "
            f"{_fmt(r['top_1pct_overlap'], 3)} ({r['top_1pct_k']}) | "
            f"{_fmt(r['top_5pct_overlap'], 3)} ({r['top_5pct_k']}) |"
        )
    return "\n".join(lines)


def _sequence_table(rows: list[dict]) -> str:
    lines = [
        "| Schritt | #Ind | n | Spearman rho | Delta rho | Kendall tau | Top-5% Overlap |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['step']} | {r['n_indicators']} | {r['n_pairs']:,} | "
            f"{_fmt(r['spearman_rho'])} | {_fmt(r['delta_rho_vs_previous'])} | "
            f"{_fmt(r['kendall_tau'])} | {_fmt(r['top_5pct_overlap'], 3)} |"
        )
    return "\n".join(lines)


def _population_section(title: str, pop: dict) -> str:
    extra = ""
    if "n_placeholder_removed" in pop:
        extra = f" (Platzhalter-Notices entfernt: {pop['n_placeholder_removed']:,})"
    return "\n".join(
        [
            f"## {title}",
            "",
            f"n = {pop['n_notices']:,} Notices nach Join{extra}; "
            f"CRI-Composite berechenbar: {pop['n_cri_composite_available']:,}.",
            "",
            "### Komponentenpaare",
            "",
            _pairs_table(pop["component_pairs"]),
            "",
            "### Composite-Vergleiche (CRI-Composite vs.)",
            "",
            _composites_table(pop["composites"]),
            "",
            "### Kumulative Sequenz Kern(3) -> +ind_8 -> +ind_4 -> +ind_6 -> +ind_5",
            "",
            _sequence_table(pop["cumulative_sequence"]),
            "",
        ]
    )


def _interpretation(result: dict) -> str:
    """Drei nuechterne Saetze aus den Zahlen der All-reliable-Population."""
    pop = result["populations"]["all_reliable"]
    seq = {r["step"]: r for r in pop["cumulative_sequence"]}
    comp = {r["composite"]: r for r in pop["composites"]}
    deltas = {s: seq[s]["delta_rho_vs_previous"] for s in ("+ind_8", "+ind_4", "+ind_6", "+ind_5")}
    largest_step = min(deltas, key=lambda s: deltas[s])
    sentence_1 = (
        f"Der 3-Kern-Composite korreliert mit dem CRI-Proxy mit rho = "
        f"{_fmt(seq['core_3']['spearman_rho'], 3)}, der 7er-Composite mit rho = "
        f"{_fmt(comp['integrity_index_7']['spearman_rho'], 3)}; die Differenz entsteht "
        f"vollstaendig entlang der Erweiterungssequenz, groesster Einzelschritt {largest_step} "
        f"(Delta rho = {_fmt(deltas[largest_step], 3)})."
    )
    sentence_2 = (
        "Diese Konvergenz ist konstruktionsbedingt (geteilte Komponenten ind_1/ind_2/ind_3 "
        "bzw. deren CRI-Gegenstuecke) und liefert KEINE Evidenz fuer Validitaet des "
        "Frameworks oder des Proxys; ob das Framework den CRI verbessert, repliziert oder "
        "verschlechtert, bleibt damit unbeantwortet."
    )
    sentence_3 = (
        "Die Messung quantifiziert lediglich, welcher Anteil der Divergenz zum CRI-Kern aus "
        "welcher Erweiterung (ind_8, ind_4, ind_6, ind_5) stammt; die Nicht-Platzhalter-"
        "Population dient als Sensitivitaetscheck, nicht als Validierung."
    )
    return " ".join([sentence_1, sentence_2, sentence_3])


def build_markdown(result: dict) -> str:
    meta = result["meta"]
    parts = [
        "# C1 — Konvergenz CRI-Proxy vs. 7-Indikator-Framework (DAP-2026-0083, R3.2c)",
        "",
        f"Datum: {meta['date']} · Skript: `python -m scripts.analysis.run_cri_convergence`",
        "",
        "**Grenze:** Keine Validierung. Konvergenz ist konstruktionsbedingt "
        "(geteilte Kernkomponenten). Misst nur, wie viel Divergenz aus den Erweiterungen stammt.",
        "",
        "## Setup",
        "",
        f"- Lots (clean): {meta['n_lots_clean']:,}; Notices nach aggregate_to_notice_level: "
        f"{meta['n_notices_aggregated']:,}",
        f"- Scores v1.2: {meta['n_scores_total']:,} Notices, davon reliable: {meta['n_scores_reliable']:,}",
        f"- Inner Join (reliable): {meta['n_joined_reliable']:,} Notices",
        f"- Platzhalter-Notices im Join (B1-Konvention, erstes Los, VALUE_EURO < 100 & notna): "
        f"{meta['n_placeholder_in_join']:,}",
        f"- Sanity integrity_index == mean skipna(7 Indikatoren): max |Diff| = "
        f"{_fmt(meta['integrity_index_max_abs_diff'], 6)}",
        "- CRI-Proxy: `compute_cri_proxy` (use_temporal=False fuer single bidder/decision "
        "period); Framework v1.2: use_temporal=True; ind_3 = max(procedure_type, no_call)",
        "",
        _population_section("Population A: alle reliable Notices", result["populations"]["all_reliable"]),
        _population_section(
            "Population B: nur Nicht-Platzhalter-Notices", result["populations"]["non_placeholder"]
        ),
        "## Interpretation",
        "",
        result["interpretation"],
        "",
    ]
    return "\n".join(parts)


def main() -> None:
    print("=== C1: Konvergenz CRI-Proxy vs. 7-Indikator-Framework ===\n")

    df_clean = pd.read_parquet(DATA_DIR / "ted_cpv45_de_2018_2023_clean.parquet")
    scores = pd.read_parquet(DATA_DIR / "integrity_scores.parquet")
    print(f"Clean Lots: {len(df_clean):,}")
    print(f"Scores v1.2: {len(scores):,} Notices, reliable: {int(scores['reliable'].sum()):,}")

    # Notice-Level wie Standard-Pipeline (Entity-Mapping fuer CRI irrelevant, aber
    # identischer df wie in run_indicator_spec_sensitivity)
    df_notices = aggregate_to_notice_level(df_clean)
    df_notices = apply_entity_mapping(
        df_notices,
        buyer_mapping_path=str(DATA_DIR / "entity_mapping_buyers.parquet"),
        supplier_mapping_path=str(DATA_DIR / "entity_mapping_suppliers.parquet"),
    )
    print(f"Notices aggregiert: {len(df_notices):,}")

    cri = compute_cri_on_notices(df_notices)
    merged = join_cri_with_scores(cri, scores, reliable_only=True)
    print(f"Inner Join (reliable): {len(merged):,} Notices")

    # Sanity: integrity_index entspricht mean skipna der 7 Indikatoren
    recomputed = mean_composite(merged, SEVEN_COLS)
    max_abs_diff = float((recomputed - merged[INTEGRITY_INDEX_COL]).abs().max())
    print(f"Sanity integrity_index vs mean(7): max |Diff| = {max_abs_diff:.6f}")

    # Platzhalter-Maske auf Notice-Ebene (B1-Konvention)
    clean_dedup = deduplicate_clean(df_clean)[["ID_NOTICE_CAN", "VALUE_EURO"]]
    value_map = merged[["ID_NOTICE_CAN"]].merge(clean_dedup, on="ID_NOTICE_CAN", how="left")
    if len(value_map) != len(merged):
        raise ValueError("Platzhalter-Join hat Zeilenzahl veraendert")
    ph_mask = is_placeholder(value_map["VALUE_EURO"])
    print(f"Platzhalter-Notices im Join: {int(ph_mask.sum()):,}\n")

    populations = run_both_populations(merged, ph_mask)

    result: dict = {
        "measurement": "C1_cri_convergence",
        "meta": {
            "date": "2026-09-09",
            "n_lots_clean": int(len(df_clean)),
            "n_notices_aggregated": int(len(df_notices)),
            "n_scores_total": int(len(scores)),
            "n_scores_reliable": int(scores["reliable"].sum()),
            "n_joined_reliable": int(len(merged)),
            "n_placeholder_in_join": int(ph_mask.sum()),
            "integrity_index_max_abs_diff": max_abs_diff,
            "placeholder_definition": "VALUE_EURO < 100 & notna, erstes Los je Notice (deduplicate_clean)",
            "cri_proxy": "compute_cri_proxy: mean skipna(single_bidder, procedure_type, no_call, decision_period), use_temporal=False",
            "cumulative_sequence": [step for step, _ in CUMULATIVE_SEQUENCE],
        },
        "populations": populations,
    }
    result["interpretation"] = _interpretation(result)

    for pop_name in ("all_reliable", "non_placeholder"):
        pop = populations[pop_name]
        print(f"--- {pop_name} (n={pop['n_notices']:,}) ---")
        for r in pop["component_pairs"]:
            print(f"  Paar {r['pair']:<24} rho={r['spearman_rho']:.4f} identisch={r['share_identical']:.3f}")
        for r in pop["composites"]:
            print(f"  {r['composite']:<22} rho={r['spearman_rho']:.4f} tau={r['kendall_tau']:.4f} "
                  f"top1%={r['top_1pct_overlap']:.3f} top5%={r['top_5pct_overlap']:.3f}")
        for r in pop["cumulative_sequence"]:
            print(f"  seq {r['step']:<8} rho={r['spearman_rho']:.4f} delta={_fmt(r['delta_rho_vs_previous'])}")
        print()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / f"{OUT_STEM}.json"
    md_path = OUT_DIR / f"{OUT_STEM}.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(build_markdown(result), encoding="utf-8")
    print(f"Ergebnis gespeichert: {json_path.relative_to(ROOT)}")
    print(f"Ergebnis gespeichert: {md_path.relative_to(ROOT)}")
    print(f"\n{result['interpretation']}")


if __name__ == "__main__":
    main()
